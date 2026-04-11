#!/usr/bin/env python3
"""
配置管理模块
"""

import json
import os

class Config:
    """配置类"""
    
    def __init__(self, config_file='config.json'):
        """初始化配置
        
        Args:
            config_file: 配置文件路径
        """
        self.config_file = config_file
        self.config = self.load_config()
    
    def load_config(self):
        """加载配置
        
        Returns:
            dict: 配置
        """
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception as e:
                print(f"加载配置失败: {e}")
                return self.get_default_config()
        else:
            return self.get_default_config()
    
    def get_default_config(self):
        """获取默认配置
        
        Returns:
            dict: 默认配置
        """
        return {
            'device': {
                'adb_path': r"D:\Program\adb.exe",
                'device_serial': "emulator-5554"
            },
            'image_recognition': {
                'threshold': 0.55
            },
            'automation': {
                'bow_interval': 10,
                'max_failures': 3
            },
            'logging': {
                'level': 'INFO'
            }
        }
    
    def save_config(self):
        """保存配置
        
        Returns:
            bool: 是否成功
        """
        try:
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(self.config, f, indent=4, ensure_ascii=False)
            return True
        except Exception as e:
            print(f"保存配置失败: {e}")
            return False
    
    def get(self, key, default=None):
        """获取配置值
        
        Args:
            key: 键
            default: 默认值
            
        Returns:
            配置值
        """
        keys = key.split('.')
        value = self.config
        for k in keys:
            if k in value:
                value = value[k]
            else:
                return default
        return value
    
    def set(self, key, value):
        """设置配置值
        
        Args:
            key: 键
            value: 值
        """
        keys = key.split('.')
        config = self.config
        for k in keys[:-1]:
            if k not in config:
                config[k] = {}
            config = config[k]
        config[keys[-1]] = value
