#!/usr/bin/env python3
"""
设备控制模块
"""

import time
import collections
from module.device.screenshot import Screenshot
from module.device.control import Control
from module.device.app_control import AppControl
from module.base.timer import Timer
from module.base.exceptions import NetworkError, DeviceResponseError
from module.base.logger import Logger

class GameStuckError(Exception):
    """游戏卡住异常"""
    pass

class GameTooManyClickError(Exception):
    """点击次数过多异常"""
    pass

class Device(Screenshot, Control, AppControl):
    """设备类，集成截图、控制和应用管理功能"""
    _screen_size_checked = False
    detect_record = set()
    click_record = collections.deque(maxlen=15)
    stuck_timer = Timer(60, count=60).start()
    stuck_timer_long = Timer(180, count=180).start()
    stuck_long_wait_list = []
    
    def __init__(self, config=None):
        """初始化设备
        
        Args:
            config: 配置对象
        """
        self.config = config
        
        # 从配置中读取日志级别和设备号
        log_level = 'INFO'
        device_serial = 'emulator-5554'
        adb_path = r"D:\Program\adb.exe"
        if self.config:
            log_level = self.config.get('logging.level', 'INFO')
            device_serial = self.config.get('device.device_serial', 'emulator-5554')
            adb_path = self.config.get('device.adb_path', r"D:\Program\adb.exe")
        
        # 初始化日志记录器
        self.logger = Logger(log_level=log_level)
        
        # 显式初始化所有父类，确保都接收到config
        Screenshot.__init__(self, config)
        Control.__init__(self, config)
        AppControl.__init__(self, config)
        
        # 设置设备号和adb路径（确保从配置读取的值被应用）
        self.device_serial = device_serial
        self.adb_path = adb_path
        
        self.screenshot_interval_set()
    
    def screenshot(self):
        """获取屏幕截图
        
        Returns:
            np.ndarray: 截图
        """
        # 禁用卡住检测，因为与自动化模式不兼容
        # self.stuck_record_check()
        return super().screenshot()
    
    def screenshot_interval_set(self, interval=None):
        """设置截图间隔
        
        Args:
            interval: 间隔时间（秒）
        """
        if interval is None:
            interval = 0.1
        self.screenshot_interval = interval
    
    def adjust_screenshot_interval(self, action_type):
        """根据操作类型调整截图间隔
        
        Args:
            action_type: 操作类型，如 'normal', 'waiting', 'fast'
        """
        if action_type == 'fast':
            # 快速操作，使用最小间隔
            self.screenshot_interval_set(0.1)
        elif action_type == 'waiting':
            # 等待状态，使用较大间隔
            self.screenshot_interval_set(0.5)
        elif action_type == 'slow':
            # 慢速操作，使用最大间隔
            self.screenshot_interval_set(1.0)
        else:
            # 正常操作，使用默认间隔
            self.screenshot_interval_set()
    
    def stuck_record_add(self, button):
        """添加卡住检测记录
        
        Args:
            button: 按钮
        """
        self.detect_record.add(str(button))
    
    def stuck_record_clear(self):
        """清除卡住检测记录"""
        self.detect_record = set()
        self.stuck_timer.reset()
        self.stuck_timer_long.reset()
    
    def stuck_record_check(self):
        """检查设备是否卡住
        
        Raises:
            GameStuckError: 设备卡住
        """
        reached = self.stuck_timer.reached()
        reached_long = self.stuck_timer_long.reached()
        
        if not reached:
            return False
        if not reached_long:
            for button in self.stuck_long_wait_list:
                if button in self.detect_record:
                    return False
        
        print('Wait too long')
        print(f'Waiting for {self.detect_record}')
        self.stuck_record_clear()
        
        raise GameStuckError('Wait too long')
    
    def handle_control_check(self, button):
        """处理控制检查
        
        Args:
            button: 按钮
        """
        self.stuck_record_clear()
        # 注释掉点击记录检查，取消对同一按钮连续点击的限制
        # self.click_record_add(button)
        # self.click_record_check()
    
    def click_record_add(self, button):
        """添加点击记录
        
        Args:
            button: 按钮
        """
        self.click_record.append(str(button))
    
    def click_record_clear(self):
        """清除点击记录"""
        self.click_record.clear()
    
    def click_record_check(self):
        """检查点击记录
        
        Raises:
            GameTooManyClickError: 点击次数过多
        """
        count = collections.Counter(self.click_record).most_common(2)
        if count and count[0][1] >= 12:
            print(f'Too many click for a button: {count[0][0]}')
            print(f'History click: {[str(prev) for prev in self.click_record]}')
            self.click_record_clear()
            raise GameTooManyClickError(f'Too many click for a button: {count[0][0]}')
        if len(count) >= 2 and count[0][1] >= 6 and count[1][1] >= 6:
            print(f'Too many click between 2 buttons: {count[0][0]}, {count[1][0]}')
            print(f'History click: {[str(prev) for prev in self.click_record]}')
            self.click_record_clear()
            raise GameTooManyClickError(f'Too many click between 2 buttons: {count[0][0]}, {count[1][0]}')
    
    def tap(self, x, y):
        """执行点击操作
        
        Args:
            x: x坐标
            y: y坐标
            
        Returns:
            bool: 是否成功
        """
        self.handle_control_check(f'TAP({x},{y})')
        return super().tap(x, y)

