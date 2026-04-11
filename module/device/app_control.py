#!/usr/bin/env python3
"""
应用控制模块
"""

import subprocess
import os

# 确保使用CREATE_NO_WINDOW参数，避免打开cmd窗口
if os.name == 'nt':
    CREATE_NO_WINDOW = subprocess.CREATE_NO_WINDOW
else:
    CREATE_NO_WINDOW = 0

class AppControl:
    """应用控制类"""
    
    def __init__(self, config=None):
        """初始化应用控制类
        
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
            # 尝试直接使用adb命令（如果在PATH中）
            try:
                import subprocess
                result = subprocess.run(['adb', '--version'], capture_output=True, timeout=5, creationflags=CREATE_NO_WINDOW)
                if result.returncode == 0:
                    self.adb_path = 'adb'
            except:
                pass
    
    def app_start(self, package_name, activity=None):
        """启动应用
        
        Args:
            package_name: 包名
            activity: 活动名
            
        Returns:
            bool: 是否成功
        """
        try:
            cmd = [self.adb_path]
            if self.device_serial:
                cmd.extend(['-s', self.device_serial])
            
            if activity:
                cmd.extend(['shell', 'am', 'start', '-n', f"{package_name}/{activity}"])
            else:
                cmd.extend(['shell', 'monkey', '-p', package_name, '1'])
            
            result = subprocess.run(cmd, capture_output=True, timeout=10, creationflags=CREATE_NO_WINDOW)
            return result.returncode == 0
        except Exception as e:
            print(f"启动应用失败: {e}")
            return False
    
    def app_stop(self, package_name):
        """停止应用
        
        Args:
            package_name: 包名
            
        Returns:
            bool: 是否成功
        """
        try:
            cmd = [self.adb_path]
            if self.device_serial:
                cmd.extend(['-s', self.device_serial])
            cmd.extend(['shell', 'am', 'force-stop', package_name])
            
            result = subprocess.run(cmd, capture_output=True, timeout=5, creationflags=CREATE_NO_WINDOW)
            return result.returncode == 0
        except Exception as e:
            print(f"停止应用失败: {e}")
            return False
