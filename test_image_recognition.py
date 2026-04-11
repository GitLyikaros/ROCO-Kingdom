#!/usr/bin/env python3
"""
测试图像识别功能
"""

import cv2
import numpy as np
from module.base.image_recognition import ImageRecognition
from module.device.device import Device

print("测试图像识别功能...")

# 初始化图像识别
image_recognition = ImageRecognition(threshold=0.55)
print(f"模板加载完成，共 {len(image_recognition.templates)} 个模板")

# 初始化设备
device = Device()

# 测试截图
print("\n测试截图功能...")
screenshot = device.screenshot()
if screenshot is not None:
    print(f"截图成功，尺寸: {screenshot.shape}")
    # 保存截图用于调试
    cv2.imwrite("test_screenshot.png", screenshot)
    print("截图已保存为 test_screenshot.png")
else:
    print("截图失败")
    exit(1)

# 测试匹配所有模板
print("\n测试匹配所有模板...")
template_names = list(image_recognition.templates.keys())
for template_name in template_names:
    print(f"\n测试匹配 {template_name}:")
    result = image_recognition.match_image(screenshot, template_name, max_retries=3)
    if result:
        print(f"  匹配成功: {result}")
    else:
        print(f"  匹配失败")

print("\n测试完成")
