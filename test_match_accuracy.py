#!/usr/bin/env python3
"""
测试匹配精度，在截图上标记匹配位置
"""

import cv2
import numpy as np
from module.base.image_recognition import ImageRecognition
from module.device.device import Device

print("测试匹配精度...")

# 初始化图像识别
# 使用0.96的阈值提高精度
image_recognition = ImageRecognition(threshold=0.96)
print(f"模板加载完成，共 {len(image_recognition.templates)} 个模板")

# 初始化设备
device = Device()

# 测试截图
print("\n测试截图功能...")
screenshot = device.screenshot()
if screenshot is not None:
    print(f"截图成功，尺寸: {screenshot.shape}")
    # 保存原始截图
    cv2.imwrite("original_screenshot.png", screenshot)
    print("原始截图已保存为 original_screenshot.png")
else:
    print("截图失败")
    exit(1)

# 复制截图用于标记
marked_screenshot = screenshot.copy()

# 测试匹配所有模板
print("\n测试匹配所有模板...")
template_names = list(image_recognition.templates.keys())
for template_name in template_names:
    print(f"\n测试匹配 {template_name}:")
    result = image_recognition.match_image(screenshot, template_name, max_retries=3)
    if result:
        print(f"  匹配成功: {result}")
        # 在截图上标记匹配位置
        x, y = result
        template = image_recognition.templates[template_name]
        h, w = template.shape[:2]
        # 绘制矩形
        cv2.rectangle(marked_screenshot, (x - w//2, y - h//2), (x + w//2, y + h//2), (0, 255, 0), 2)
        # 绘制中心点
        cv2.circle(marked_screenshot, (x, y), 5, (0, 0, 255), -1)
        # 添加文本
        cv2.putText(marked_screenshot, template_name, (x - w//2, y - h//2 - 10), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 1)
    else:
        print(f"  匹配失败")

# 保存标记后的截图
cv2.imwrite("marked_screenshot.png", marked_screenshot)
print("\n标记后的截图已保存为 marked_screenshot.png")
print("请查看 marked_screenshot.png 文件，检查匹配位置是否正确")

print("\n测试完成")
