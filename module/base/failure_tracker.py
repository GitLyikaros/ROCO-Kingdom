#!/usr/bin/env python3
"""
失败记录器
"""

class FailureTracker:
    """失败记录器"""
    
    def __init__(self):
        """初始化失败记录器"""
        self.failures = {}
    
    def record_failure(self, key):
        """记录失败
        
        Args:
            key: 失败记录的键
        """
        if key not in self.failures:
            self.failures[key] = 0
        self.failures[key] += 1
    
    def get_failure_count(self, key):
        """获取失败次数
        
        Args:
            key: 失败记录的键
            
        Returns:
            int: 失败次数
        """
        return self.failures.get(key, 0)
    
    def clear_failure(self, key):
        """清除失败记录
        
        Args:
            key: 失败记录的键
        """
        if key in self.failures:
            del self.failures[key]
    
    def clear_all_failures(self):
        """清除所有失败记录"""
        self.failures.clear()
    
    def has_failure(self, key):
        """检查是否有失败记录
        
        Args:
            key: 失败记录的键
            
        Returns:
            bool: 是否有失败记录
        """
        return key in self.failures and self.failures[key] > 0
