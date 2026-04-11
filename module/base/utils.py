#!/usr/bin/env python3
"""
通用工具函数
"""

import cv2
import numpy as np

def get_color(image, area):
    """获取区域颜色
    
    Args:
        image: 图像
        area: 区域 (x1, y1, x2, y2)
        
    Returns:
        tuple: 颜色 (r, g, b)
    """
    x1, y1, x2, y2 = area
    roi = image[y1:y2, x1:x2]
    return tuple(np.mean(roi, axis=(0, 1)).astype(int))

def color_similar(color1, color2, threshold=10):
    """检查颜色是否相似
    
    Args:
        color1: 颜色1 (r, g, b)
        color2: 颜色2 (r, g, b)
        threshold: 阈值
        
    Returns:
        bool: 是否相似
    """
    return all(abs(c1 - c2) <= threshold for c1, c2 in zip(color1, color2))

def crop(image, area, copy=True):
    """裁剪图像
    
    Args:
        image: 图像
        area: 区域 (x1, y1, x2, y2)
        copy: 是否复制
        
    Returns:
        np.ndarray: 裁剪后的图像
    """
    x1, y1, x2, y2 = area
    x1 = max(0, x1)
    y1 = max(0, y1)
    x2 = min(image.shape[1], x2)
    y2 = min(image.shape[0], y2)
    
    if copy:
        return image[y1:y2, x1:x2].copy()
    else:
        return image[y1:y2, x1:x2]

def rgb2luma(image):
    """转换为亮度通道
    
    Args:
        image: 图像
        
    Returns:
        np.ndarray: 亮度通道
    """
    return cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

def area_offset(area, offset):
    """偏移区域
    
    Args:
        area: 区域 (x1, y1, x2, y2)
        offset: 偏移量 (dx, dy)
        
    Returns:
        tuple: 偏移后的区域
    """
    x1, y1, x2, y2 = area
    dx, dy = offset
    return (x1 + dx, y1 + dy, x2 + dx, y2 + dy)

def image_size(image):
    """获取图像尺寸
    
    Args:
        image: 图像
        
    Returns:
        tuple: (宽度, 高度)
    """
    return (image.shape[1], image.shape[0])

def save_image(image, file):
    """保存图像
    
    Args:
        image: 图像
        file: 保存路径
    """
    cv2.imwrite(file, image)

