#!/usr/bin/env python3
"""
日志记录模块
"""

import time
import os

class Logger:
    """日志记录类"""
    
    # 日志级别
    DEBUG = 0
    INFO = 1
    WARNING = 2
    ERROR = 3
    CRITICAL = 4
    
    # 日志级别名称
    LEVEL_NAMES = {
        DEBUG: "DEBUG",
        INFO: "INFO",
        WARNING: "WARNING",
        ERROR: "ERROR",
        CRITICAL: "CRITICAL"
    }
    
    def __init__(self, log_level=INFO, log_file=None):
        """初始化日志记录器
        
        Args:
            log_level: 日志级别
            log_file: 日志文件路径
        """
        # 处理字符串类型的日志级别
        if isinstance(log_level, str):
            log_level = self.level_from_string(log_level)
        
        self.log_level = log_level
        self.log_file = log_file
        
        # 如果指定了日志文件，确保目录存在
        if log_file:
            log_dir = os.path.dirname(log_file)
            if log_dir and not os.path.exists(log_dir):
                os.makedirs(log_dir)
    
    def level_from_string(self, level_str):
        """从字符串转换为日志级别
        
        Args:
            level_str: 日志级别字符串
            
        Returns:
            int: 日志级别
        """
        level_map = {
            'DEBUG': self.DEBUG,
            'INFO': self.INFO,
            'WARNING': self.WARNING,
            'ERROR': self.ERROR,
            'CRITICAL': self.CRITICAL
        }
        return level_map.get(level_str.upper(), self.INFO)
    
    def _log(self, level, message):
        """记录日志
        
        Args:
            level: 日志级别
            message: 日志消息
        """
        if level < self.log_level:
            return
        
        timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
        level_name = self.LEVEL_NAMES.get(level, "UNKNOWN")
        log_message = f"[{timestamp}] [{level_name}] {message}"
        
        # 输出到控制台
        print(log_message)
        
        # 输出到文件
        if self.log_file:
            try:
                with open(self.log_file, 'a', encoding='utf-8') as f:
                    f.write(log_message + '\n')
            except Exception as e:
                print(f"[ERROR] 写入日志文件失败: {e}")
    
    def debug(self, message):
        """记录调试日志
        
        Args:
            message: 日志消息
        """
        self._log(self.DEBUG, message)
    
    def info(self, message):
        """记录信息日志
        
        Args:
            message: 日志消息
        """
        self._log(self.INFO, message)
    
    def warning(self, message):
        """记录警告日志
        
        Args:
            message: 日志消息
        """
        self._log(self.WARNING, message)
    
    def error(self, message):
        """记录错误日志
        
        Args:
            message: 日志消息
        """
        self._log(self.ERROR, message)
    
    def critical(self, message):
        """记录严重错误日志
        
        Args:
            message: 日志消息
        """
        self._log(self.CRITICAL, message)
