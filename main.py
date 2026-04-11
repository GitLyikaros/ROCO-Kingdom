#!/usr/bin/env python3
import sys
import time
from PyQt5.QtWidgets import QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel, QSpinBox, QCheckBox, QTextEdit, QLineEdit
from PyQt5.QtCore import QThread, pyqtSignal

from module.config.config import Config
from module.device.device import Device
from module.automation.brush import BrushMode
from module.automation.peer import PeerMode, PeerModeBeta

class TerminalOutputCapture:
    def __init__(self, max_lines=100):
        self.max_lines = max_lines
        self.buffer = []
        self.original_stdout = sys.stdout
        self.original_stderr = sys.stderr
        sys.stdout = self
        sys.stderr = self
    
    def write(self, text):
        if self.original_stdout:
            try:
                self.original_stdout.write(text)
            except:
                pass
        if text.strip():
            timestamp = time.strftime("%H:%M:%S")
            self.buffer.append(f"[{timestamp}] {text.strip()}")
            if len(self.buffer) > self.max_lines:
                self.buffer = self.buffer[-self.max_lines:]
    
    def flush(self):
        if self.original_stdout:
            try:
                self.original_stdout.flush()
            except:
                pass
    
    def save(self, filename="log.txt"):
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                for line in self.buffer:
                    f.write(line + '\n')
            print(f"Terminal output saved to {filename}")
        except Exception as e:
            print(f"Failed to save terminal output: {e}")
    
    def restore(self):
        sys.stdout = self.original_stdout
        sys.stderr = self.original_stderr

class AutomationThread(QThread):
    log_signal = pyqtSignal(str)
    
    def __init__(self, mode, device, config):
        super().__init__()
        self.mode = mode
        self.device = device
        self.config = config
        self.running = False
        
        if mode == 'brush':
            self.automation = BrushMode(device, config, self)
        elif mode == 'peer_beta':
            self.automation = PeerModeBeta(device, config, self)
        else:
            self.automation = PeerMode(device, config, self)
    
    def run(self):
        self.running = True
        self.automation.start()
        
        try:
            self.automation.run()
        except Exception as e:
            self.log_signal.emit(f"[ERROR] Automation thread exception: {str(e)}")
        finally:
            self.running = False
            self.automation.stop()
            self.log_signal.emit("[INFO] Automation thread stopped")
    
    def stop(self):
        self.log_signal.emit("[INFO] Stopping automation...")
        self.running = False
        if self.automation:
            self.automation.stop()
        self.log_signal.emit("[INFO] Automation stopped")

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Rocokingdom Automation Tool")
        self.setGeometry(100, 100, 800, 600)
        
        self.terminal_capture = TerminalOutputCapture(max_lines=100)
        self.config = Config()
        self.device = Device()
        self.automation_thread = None
        
        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)
        self.main_layout = QVBoxLayout(self.central_widget)
        
        self.create_device_serial_area()
        self.create_mode_selection()
        self.create_bow_interval_area()
        self.create_start_button()
        self.create_log_area()
        
    def closeEvent(self, event):
        self.terminal_capture.save()
        self.terminal_capture.restore()
        if self.automation_thread and self.automation_thread.isRunning():
            self.automation_thread.stop()
            self.automation_thread.wait()
        event.accept()
    
    def save_terminal_output(self):
        self.terminal_capture.save()
    
    def create_device_serial_area(self):
        device_serial_layout = QHBoxLayout()
        
        self.lbl_device_serial = QLabel("Device Serial:")
        self.txt_device_serial = QLineEdit()
        default_device_serial = self.config.get('device.device_serial', 'emulator-5554')
        self.txt_device_serial.setText(default_device_serial)
        self.txt_device_serial.setPlaceholderText("Please input emulator device serial")
        self.txt_device_serial.textChanged.connect(self.update_device_serial)
        
        device_serial_layout.addWidget(self.lbl_device_serial)
        device_serial_layout.addWidget(self.txt_device_serial)
        device_serial_layout.addStretch()
        
        self.main_layout.addLayout(device_serial_layout)
    
    def create_mode_selection(self):
        self.chk_peer = QCheckBox("Peer Mode")
        self.chk_peer.toggled.connect(self.toggle_peer)
        self.main_layout.addWidget(self.chk_peer)
        
        self.chk_peer_beta = QCheckBox("Peer Mode BETA (Charge only)")
        self.chk_peer_beta.toggled.connect(self.toggle_peer_beta)
        self.main_layout.addWidget(self.chk_peer_beta)
        
        self.chk_brush = QCheckBox("Auto Bow Mode")
        self.chk_brush.toggled.connect(self.toggle_brush)
        self.main_layout.addWidget(self.chk_brush)
    
    def create_bow_interval_area(self):
        bow_interval_layout = QHBoxLayout()
        
        self.lbl_bow_interval = QLabel("Bow Interval (sec):")
        self.spin_bow_interval = QSpinBox()
        self.spin_bow_interval.setRange(10, 60)
        self.spin_bow_interval.setValue(self.config.get('automation.bow_interval', 10))
        self.spin_bow_interval.valueChanged.connect(self.update_bow_interval)
        self.spin_bow_interval.setEnabled(False)
        
        bow_interval_layout.addWidget(self.lbl_bow_interval)
        bow_interval_layout.addWidget(self.spin_bow_interval)
        bow_interval_layout.addStretch()
        
        self.main_layout.addLayout(bow_interval_layout)
    
    def create_start_button(self):
        self.btn_start = QPushButton("Start")
        self.btn_start.clicked.connect(self.toggle_automation)
        self.main_layout.addWidget(self.btn_start)
    
    def create_log_area(self):
        self.log_text = QTextEdit()
        self.log_text.setReadOnly(True)
        self.main_layout.addWidget(self.log_text)
    
    def toggle_automation(self):
        if self.automation_thread and self.automation_thread.isRunning():
            self.automation_thread.stop()
            self.automation_thread.wait()
            self.btn_start.setText("Start")
            self.log(f"[INFO] Program stopped")
            self.save_terminal_output()
        else:
            if self.chk_brush.isChecked():
                mode = 'brush'
            elif self.chk_peer.isChecked():
                mode = 'peer'
            elif self.chk_peer_beta.isChecked():
                mode = 'peer_beta'
            else:
                self.log("[ERROR] Please select a running mode")
                return
            
            self.automation_thread = AutomationThread(mode, self.device, self.config)
            self.automation_thread.log_signal.connect(self.log)
            self.automation_thread.start()
            self.btn_start.setText("Stop")
            if mode == 'brush':
                self.log("[INFO] Starting Auto Bow mode")
            elif mode == 'peer_beta':
                self.log("[INFO] Starting Peer mode BETA (Charge only)")
            else:
                self.log("[INFO] Starting Peer mode")
    
    def toggle_brush(self, checked):
        if checked:
            self.chk_peer.setChecked(False)
            self.chk_peer_beta.setChecked(False)
            self.spin_bow_interval.setEnabled(True)
        else:
            self.spin_bow_interval.setEnabled(False)
    
    def toggle_peer(self, checked):
        if checked:
            self.chk_brush.setChecked(False)
            self.chk_peer_beta.setChecked(False)
    
    def toggle_peer_beta(self, checked):
        if checked:
            self.chk_brush.setChecked(False)
            self.chk_peer.setChecked(False)
    
    def update_bow_interval(self, value):
        self.config.set('automation.bow_interval', value)
        self.config.save_config()
    
    def update_device_serial(self, text):
        self.config.set('device.device_serial', text)
        self.config.save_config()
        if hasattr(self, 'device') and self.device:
            self.device.device_serial = text
    
    def log(self, message):
        timestamp = time.strftime("%H:%M:%S")
        log_line = f"[{timestamp}] {message}"
        self.log_text.append(log_line)
        self.log_text.verticalScrollBar().setValue(self.log_text.verticalScrollBar().maximum())
        print(log_line)

def main():
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()
