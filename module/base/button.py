#!/usr/bin/env python3
"""
图像识别基础模块
"""

import cv2
import numpy as np
from module.base.utils import get_color, color_similar, crop, area_offset

class Button:
    """按钮类，用于图像识别"""
    
    def __init__(self, area, color=None, button=None, file=None, name=None):
        """初始化按钮
        
        Args:
            area: 按钮区域 (x1, y1, x2, y2)
            color: 按钮颜色 (r, g, b)
            button: 点击区域 (x1, y1, x2, y2)
            file: 模板文件路径
            name: 按钮名称
        """
        self.area = area
        self.color = color
        self.button = button or area
        self.file = file
        self.name = name or 'BUTTON'
        self.image = None
        self._match_init = False
    
    def __str__(self):
        """字符串表示"""
        return self.name
    
    def appear_on(self, image, threshold=10):
        """检查按钮是否出现在图像上
        
        Args:
            image: 图像
            threshold: 颜色阈值
            
        Returns:
            bool: 是否出现
        """
        if self.color is None:
            return False
        return color_similar(
            color1=get_color(image, self.area),
            color2=self.color,
            threshold=threshold
        )
    
    def match(self, image, offset=30, similarity=0.85):
        """模板匹配
        
        Args:
            image: 图像
            offset: 检测区域偏移
            similarity: 相似度阈值
            
        Returns:
            bool: 是否匹配
        """
        result = self.match_template(image, offset, similarity)
        return result is not None
    
    def match_template(self, image, offset=30, similarity=0.85):
        """模板匹配，返回匹配位置
        
        Args:
            image: 图像
            offset: 检测区域偏移
            similarity: 相似度阈值
            
        Returns:
            tuple: 匹配位置 (x, y) 或 None
        """
        self.ensure_template()
        
        if isinstance(offset, tuple):
            if len(offset) == 2:
                offset = np.array((-offset[0], -offset[1], offset[0], offset[1]))
            else:
                offset = np.array(offset)
        else:
            offset = np.array((-3, -offset, 3, offset))
        
        search_area = crop(image, offset + self.area, copy=False)
        
        res = cv2.matchTemplate(search_area, self.image, cv2.TM_CCOEFF_NORMED)
        _, sim, _, point = cv2.minMaxLoc(res)
        
        if sim > similarity:
            # 计算实际位置
            x = self.area[0] + offset[0] + point[0]
            y = self.area[1] + offset[1] + point[1]
            return (x, y)
        else:
            return None
    
    def ensure_template(self):
        """加载模板图像"""
        if not self._match_init:
            if self.file:
                self.image = cv2.imread(self.file)
                if self.image is None:
                    raise Exception(f"无法加载模板文件: {self.file}")
            self._match_init = True
    
    def click(self, device):
        """点击按钮
        
        Args:
            device: 设备对象
            
        Returns:
            bool: 是否成功
        """
        x = (self.button[0] + self.button[2]) // 2
        y = (self.button[1] + self.button[3]) // 2
        return device.tap(x, y)
    
    def offset(self, offset):
        """偏移按钮位置
        
        Args:
            offset: 偏移量 (dx, dy)
            
        Returns:
            Button: 新的按钮对象
        """
        new_area = area_offset(self.area, offset)
        new_button = area_offset(self.button, offset)
        return Button(
            area=new_area,
            color=self.color,
            button=new_button,
            file=self.file,
            name=self.name
        )

