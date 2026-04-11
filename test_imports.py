#!/usr/bin/env python3
"""
测试导入和基本功能
"""

print("测试导入...")

# 测试导入各个模块
try:
    from module.config.config import Config
    print("OK Config 导入成功")
except Exception as e:
    print(f"ERROR Config 导入失败: {e}")

try:
    from module.device.device import Device
    print("OK Device 导入成功")
except Exception as e:
    print(f"ERROR Device 导入失败: {e}")

try:
    from module.automation.brush import BrushMode
    print("OK BrushMode 导入成功")
except Exception as e:
    print(f"ERROR BrushMode 导入失败: {e}")

try:
    from module.automation.peer import PeerMode
    print("OK PeerMode 导入成功")
except Exception as e:
    print(f"ERROR PeerMode 导入失败: {e}")

try:
    from module.base.image_recognition import ImageRecognition
    print("OK ImageRecognition 导入成功")
except Exception as e:
    print(f"ERROR ImageRecognition 导入失败: {e}")

# 测试基本功能
print("\n测试基本功能...")

try:
    config = Config()
    print("OK Config 初始化成功")
except Exception as e:
    print(f"ERROR Config 初始化失败: {e}")

try:
    device = Device()
    print("OK Device 初始化成功")
except Exception as e:
    print(f"ERROR Device 初始化失败: {e}")

try:
    image_recognition = ImageRecognition()
    print("OK ImageRecognition 初始化成功")
    print(f"  加载的模板数量: {len(image_recognition.templates)}")
except Exception as e:
    print(f"ERROR ImageRecognition 初始化失败: {e}")

print("\n测试完成")
