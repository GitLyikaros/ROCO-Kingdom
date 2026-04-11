#!/usr/bin/env python3
"""
异常处理模块
"""

class NetworkError(Exception):
    """网络连接异常"""
    pass

class DeviceResponseError(Exception):
    """设备响应异常"""
    pass

class ImageRecognitionError(Exception):
    """图像识别异常"""
    pass

class AutomationError(Exception):
    """自动化异常"""
    pass
