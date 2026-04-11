#!/usr/bin/env python3
"""
设备控制模块
"""

import subprocess
import os
from module.base.exceptions import NetworkError, DeviceResponseError
from module.base.logger import Logger

# 确保使用CREATE_NO_WINDOW参数，避免打开cmd窗口
if os.name == 'nt':
    CREATE_NO_WINDOW = subprocess.CREATE_NO_WINDOW
else:
    CREATE_NO_WINDOW = 0

class Control:
    """控制类"""
    
    def __init__(self, config=None):
        """初始化控制类
        
        Args:
            config: 配置对象
        """
        self.config = config
        # 从配置获取设备号和adb路径，如果没有则使用默认值
        self.adb_path = r"D:\Program\adb.exe"
        self.device_serial = "emulator-5554"
        if config:
            self.device_serial = config.get('device.device_serial', 'emulator-5554')
            self.adb_path = config.get('device.adb_path', r"D:\Program\adb.exe")
        
        # 尝试从系统环境变量中查找ADB
        import os
        if not os.path.exists(self.adb_path):
            self.logger.info(f"ADB path not found at {self.adb_path}, trying to find from environment variables")
            # 尝试直接使用adb命令（如果在PATH中）
            try:
                import subprocess
                result = subprocess.run(['adb', '--version'], capture_output=True, timeout=5, creationflags=CREATE_NO_WINDOW)
                if result.returncode == 0:
                    self.adb_path = 'adb'
                    self.logger.info("Found ADB in system PATH")
            except:
                pass
        
        # 初始化日志记录器
        self.logger = Logger(log_level=Logger.INFO)
    
    def tap(self, x, y):
        """执行点击操作
        
        Args:
            x: x坐标
            y: y坐标
            
        Returns:
            bool: 是否成功
        """
        try:
            cmd = [self.adb_path]
            if self.device_serial:
                cmd.extend(['-s', self.device_serial])
            cmd.extend(['shell', 'input', 'tap', str(x), str(y)])
            
            result = subprocess.run(cmd, capture_output=True, timeout=5, creationflags=CREATE_NO_WINDOW)
            if result.returncode == 0:
                return True
            else:
                self.logger.warning(f"点击操作返回非零状态码: {result.returncode}")
                return False
        except subprocess.TimeoutExpired as e:
            self.logger.error(f"点击操作超时: {e}")
            raise NetworkError(f"点击操作超时: {e}")
        except Exception as e:
            self.logger.error(f"点击失败: {e}")
            return False
    
    def swipe(self, x1, y1, x2, y2, duration=500):
        """执行滑动操作
        
        Args:
            x1: 起始x坐标
            y1: 起始y坐标
            x2: 结束x坐标
            y2: 结束y坐标
            duration: 滑动时间(ms)
            
        Returns:
            bool: 是否成功
        """
        try:
            cmd = [self.adb_path]
            if self.device_serial:
                cmd.extend(['-s', self.device_serial])
            cmd.extend(['shell', 'input', 'swipe', str(x1), str(y1), str(x2), str(y2), str(duration)])
            
            result = subprocess.run(cmd, capture_output=True, timeout=5, creationflags=CREATE_NO_WINDOW)
            if result.returncode == 0:
                return True
            else:
                self.logger.warning(f"滑动操作返回非零状态码: {result.returncode}")
                return False
        except subprocess.TimeoutExpired as e:
            self.logger.error(f"滑动操作超时: {e}")
            raise NetworkError(f"滑动操作超时: {e}")
        except Exception as e:
            self.logger.error(f"滑动失败: {e}")
            return False
    
    def press_key(self, key):
        """执行按键操作
        
        Args:
            key: 按键
            
        Returns:
            bool: 是否成功
        """
        try:
            cmd = [self.adb_path]
            if self.device_serial:
                cmd.extend(['-s', self.device_serial])
            cmd.extend(['shell', 'input', 'keyevent', str(key)])
            
            result = subprocess.run(cmd, capture_output=True, timeout=5, creationflags=CREATE_NO_WINDOW)
            if result.returncode == 0:
                return True
            else:
                self.logger.warning(f"按键操作返回非零状态码: {result.returncode}")
                return False
        except subprocess.TimeoutExpired as e:
            self.logger.error(f"按键操作超时: {e}")
            raise NetworkError(f"按键操作超时: {e}")
        except Exception as e:
            self.logger.error(f"按键失败: {e}")
            return False
