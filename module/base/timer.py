#!/usr/bin/env python3
"""
定时器模块
"""

import time

class Timer:
    """定时器类"""
    
    def __init__(self, limit, count=None):
        """初始化定时器
        
        Args:
            limit: 时间限制（秒）
            count: 计数限制
        """
        self.limit = limit
        self.count = count
        self.reset()
    
    def reset(self):
        """重置定时器"""
        self.start_time = time.time()
        self.start_count = 0
    
    def start(self):
        """启动定时器
        
        Returns:
            Timer: 自身
        """
        self.reset()
        return self
    
    def reached(self):
        """检查是否达到时间限制
        
        Returns:
            bool: 是否达到
        """
        if self.count is not None:
            self.start_count += 1
            if self.start_count >= self.count:
                return True
        return time.time() - self.start_time >= self.limit
