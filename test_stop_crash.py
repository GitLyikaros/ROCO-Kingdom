#!/usr/bin/env python3
"""
测试程序停止时是否会崩溃
"""

import time
from module.config.config import Config
from module.device.device import Device
from module.automation.brush import BrushMode
from module.automation.peer import PeerMode

class TestThread:
    """测试线程类"""
    
    def __init__(self):
        self.logs = []
    
    def log(self, message):
        """记录日志"""
        print(message)
        self.logs.append(message)

    @property
    def log_signal(self):
        """模拟log_signal"""
        return self
    
    def emit(self, message):
        """模拟emit方法"""
        self.log(message)

print("测试程序停止时是否会崩溃...")

# 测试1: 测试BrushMode的停止
print("\n测试1: 测试BrushMode的停止")
try:
    config = Config()
    device = Device(config)
    test_thread = TestThread()
    brush_mode = BrushMode(device, config, test_thread)
    
    # 启动
    brush_mode.start()
    print("BrushMode 已启动")
    
    # 运行一小段时间
    time.sleep(2)
    
    # 停止
    brush_mode.stop()
    print("BrushMode 已停止")
    
    print("测试1 成功: BrushMode 停止正常")
except Exception as e:
    print(f"测试1 失败: {str(e)}")

# 测试2: 测试PeerMode的停止
print("\n测试2: 测试PeerMode的停止")
try:
    config = Config()
    device = Device(config)
    test_thread = TestThread()
    peer_mode = PeerMode(device, config, test_thread)
    
    # 启动
    peer_mode.start()
    print("PeerMode 已启动")
    
    # 运行一小段时间
    time.sleep(2)
    
    # 停止
    peer_mode.stop()
    print("PeerMode 已停止")
    
    print("测试2 成功: PeerMode 停止正常")
except Exception as e:
    print(f"测试2 失败: {str(e)}")

# 测试3: 测试截图操作
print("\n测试3: 测试截图操作")
try:
    config = Config()
    device = Device(config)
    
    # 测试截图
    screenshot = device.screenshot()
    print(f"截图获取成功，尺寸: {screenshot.shape}")
    
    print("测试3 成功: 截图操作正常")
except Exception as e:
    print(f"测试3 失败: {str(e)}")

print("\n测试完成")
