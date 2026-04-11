#!/usr/bin/env python3
"""
屏幕截图模块
"""

import cv2
import subprocess
import os
import time
import numpy as np

# 确保使用CREATE_NO_WINDOW参数，避免打开cmd窗口
if os.name == 'nt':
    CREATE_NO_WINDOW = subprocess.CREATE_NO_WINDOW
else:
    CREATE_NO_WINDOW = 0
from module.base.utils import get_color, image_size
from module.base.exceptions import NetworkError, DeviceResponseError
from module.base.logger import Logger

class Screenshot:
    """截图类"""
    _screen_size_checked = False
    _screen_black_checked = False
    _screenshot_interval = 0.1
    _last_save_time = {}
    image = None
    
    def __init__(self, config=None):
        """初始化截图类
        
        Args:
            config: 配置对象
        """
        self.config = config
        self.adb_path = r"D:\Program\adb.exe"
        # 从配置获取设备号，如果没有则使用默认值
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
        
        self.screenshot_interval = 0.1  # 默认截图间隔
        self.min_screenshot_interval = 0.1  # 最小截图间隔
        self.max_screenshot_interval = 1.0  # 最大截图间隔
        self.last_screenshot_time = 0
        # 从配置中读取日志级别
        log_level = 'INFO'
        if config:
            log_level = config.get('logging.level', 'INFO')
        # 初始化日志记录器
        self.logger = Logger(log_level=log_level)
    
    @property
    def screenshot_methods(self):
        """截图方法映射"""
        return {
            'ADB': self.screenshot_adb,
        }
    
    def screenshot(self):
        """获取屏幕截图
        
        Returns:
            np.ndarray: 截图
        """
        try:
            # 截图间隔控制
            current_time = time.time()
            if current_time - self.last_screenshot_time < self.screenshot_interval:
                time.sleep(self.screenshot_interval - (current_time - self.last_screenshot_time))
            
            for _ in range(2):
                # 使用ADB截图方法
                self.image = self.screenshot_adb()
                
                if self.check_screen_size() and self.check_screen_black():
                    break
                else:
                    continue
            
            self.last_screenshot_time = time.time()
            return self.image
        except subprocess.TimeoutExpired as e:
            self.logger.error(f"截图操作超时: {e}")
            raise NetworkError(f"截图操作超时: {e}")
        except Exception as e:
            self.logger.error(f"截图操作异常: {e}")
            # 返回一个默认的黑色图像，避免程序崩溃
            return np.zeros((720, 1280, 3), dtype=np.uint8)
    
    def screenshot_adb(self):
        """使用ADB命令截图
        
        Returns:
            np.ndarray: 截图
        """
        temp_file = './temp_screenshot.png'
        try:
            # 执行截图命令
            cmd = [self.adb_path]
            if self.device_serial:
                cmd.extend(['-s', self.device_serial])
            cmd.extend(['shell', 'screencap', '/sdcard/screenshot.png'])
            
            subprocess.run(cmd, capture_output=True, timeout=10, creationflags=CREATE_NO_WINDOW)
            
            # 拉取截图到本地
            cmd = [self.adb_path]
            if self.device_serial:
                cmd.extend(['-s', self.device_serial])
            cmd.extend(['pull', '/sdcard/screenshot.png', temp_file])
            
            subprocess.run(cmd, capture_output=True, timeout=10, creationflags=CREATE_NO_WINDOW)
            
            # 读取截图
            img = cv2.imread(temp_file)
            if img is not None:
                return img
            else:
                self.logger.warning("读取截图失败，返回默认黑色图像")
                return np.zeros((720, 1280, 3), dtype=np.uint8)
        except subprocess.TimeoutExpired as e:
            self.logger.error(f"ADB截图命令超时: {e}")
            raise NetworkError(f"ADB截图命令超时: {e}")
        except Exception as e:
            self.logger.error(f"ADB截图失败: {e}")
            return np.zeros((720, 1280, 3), dtype=np.uint8)
        finally:
            # 清理临时文件
            if os.path.exists(temp_file):
                try:
                    os.remove(temp_file)
                except Exception as e:
                    self.logger.warning(f"删除临时文件失败: {e}")
    
    def check_screen_size(self):
        """检查屏幕尺寸
        
        Returns:
            bool: 是否有效
        """
        if self._screen_size_checked:
            return True
        
        # 检查屏幕尺寸
        width, height = image_size(self.image)
        print(f'Screen_size: {width}x{height}')
        
        # 支持常见的屏幕尺寸
        valid_sizes = [(1280, 720), (720, 1280), (1920, 1080), (1080, 1920)]
        if (width, height) in valid_sizes:
            self._screen_size_checked = True
            return True
        else:
            print(f'Resolution not supported: {width}x{height}')
            return False
    
    def check_screen_black(self):
        """检查屏幕是否黑屏
        
        Returns:
            bool: 是否有效
        """
        if self._screen_black_checked:
            return True
        
        # 检查屏幕颜色
        color = get_color(self.image, area=(0, 0, 100, 100))
        if sum(color) < 1:
            print(f'Received pure black screenshots from emulator, color: {color}')
            self._screen_black_checked = False
            return False
        else:
            self._screen_black_checked = True
            return True
    
    def image_save(self, file=None):
        """保存图像
        
        Args:
            file: 保存路径
        """
        if file is None:
            file = f'{int(time.time() * 1000)}.png'
        if self.image is not None:
            cv2.imwrite(file, self.image)
    
    def screenshot_interval_set(self, interval=None):
        """设置截图间隔
        
        Args:
            interval: 间隔时间（秒）
        """
        if interval is None:
            interval = 0.1
        # 确保间隔在有效范围内
        self.screenshot_interval = max(self.min_screenshot_interval, min(interval, self.max_screenshot_interval))
        self.logger.debug(f"截图间隔已设置为: {self.screenshot_interval} 秒")
    
    def adjust_screenshot_interval(self, action_type):
        """根据操作类型调整截图间隔
        
        Args:
            action_type: 操作类型，如 'normal', 'waiting', 'fast'
        """
        if action_type == 'fast':
            # 快速操作，使用最小间隔
            self.screenshot_interval_set(self.min_screenshot_interval)
        elif action_type == 'waiting':
            # 等待状态，使用较大间隔
            self.screenshot_interval_set(0.5)
        elif action_type == 'slow':
            # 慢速操作，使用最大间隔
            self.screenshot_interval_set(self.max_screenshot_interval)
        else:
            # 正常操作，使用默认间隔
            self.screenshot_interval_set()

