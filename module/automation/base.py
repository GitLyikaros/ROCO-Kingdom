#!/usr/bin/env python3
"""
自动化基础模块
"""

import time
from module.device.device import Device
from module.config.config import Config
from module.base.exceptions import NetworkError, DeviceResponseError, AutomationError
from module.base.logger import Logger

class AutomationBase:
    """自动化基础类"""
    
    def __init__(self, device=None, config=None, thread=None):
        """初始化自动化
        
        Args:
            device: 设备对象
            config: 配置对象
            thread: 自动化线程对象
        """
        self.device = device or Device()
        self.config = config or Config()
        self.running = False
        self.failure_count = 0
        self.max_failures = self.config.get('automation.max_failures', 3)
        self.current_state = None  # 当前状态
        self.state_history = []  # 状态历史
        # 从配置中读取日志级别
        log_level = self.config.get('logging.level', 'INFO')
        # 初始化日志记录器
        self.logger = Logger(log_level=log_level)
        # 线程对象
        self.thread = thread
    
    def start(self):
        """启动自动化"""
        self.running = True
        self.failure_count = 0
        self.current_state = None
        self.state_history = []
        self.logger.info("自动化启动")
    
    def stop(self):
        """停止自动化"""
        self.running = False
        self.logger.info("自动化停止")
    
    def check_failure(self):
        """检查失败次数
        
        Returns:
            bool: 是否达到最大失败次数
        """
        return self.failure_count >= self.max_failures
    
    def reset_failure(self):
        """重置失败次数"""
        self.failure_count = 0
        self.logger.debug("失败次数已重置")
    
    def increment_failure(self):
        """增加失败次数"""
        self.failure_count += 1
        self.logger.warning(f"失败次数增加: {self.failure_count}/{self.max_failures}")
    
    def sleep(self, seconds):
        """休眠
        
        Args:
            seconds: 秒数
        """
        time.sleep(seconds)
    
    def set_current_state(self, state):
        """设置当前状态
        
        Args:
            state: 状态名称
        """
        if self.current_state != state:
            self.current_state = state
            self.state_history.append(state)
            self.logger.info(f"状态切换: {state}")
    
    def handle_exception(self, e, context=""):
        """处理异常
        
        Args:
            e: 异常对象
            context: 上下文信息
        """
        error_message = f"{context}: {str(e)}"
        
        if isinstance(e, NetworkError):
            self.logger.error(f"网络错误: {error_message}")
            # 网络错误，可能需要重新连接
            self.sleep(5)  # 等待网络恢复
        elif isinstance(e, DeviceResponseError):
            self.logger.error(f"设备响应错误: {error_message}")
            # 设备响应错误，可能需要重新连接设备
            self.sleep(3)  # 等待设备恢复
        elif isinstance(e, AutomationError):
            self.logger.error(f"自动化错误: {error_message}")
        else:
            self.logger.error(f"未知错误: {error_message}")
        
        self.increment_failure()
        
        # 检查是否达到最大失败次数
        if self.check_failure():
            self.logger.critical(f"失败次数达到上限: {self.failure_count}/{self.max_failures}")
            return False
        
        return True
    
    def log(self, message):
        """记录日志
        
        Args:
            message: 日志消息
        """
        if self.thread and hasattr(self.thread, 'log_signal'):
            self.thread.log_signal.emit(message)
        else:
            print(message)
