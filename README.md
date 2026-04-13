# Rocokingdom Automation Tool

## 功能特性
- **同行模式**：自动进行同行流程，包括等待同行、同行中、战斗状态等
- **同行模式BETA（仅聚能）**：专注于战斗中的聚能操作
- **挂机鞠躬模式**：自动进行鞠躬操作，获取游戏资源
- **设备号自定义**：支持手动输入模拟器设备号
- **日志记录**：详细的日志输出，便于调试和问题排查
- **终端输出保存**：程序停止时自动保存最新100行终端输出到log.txt

## 安装指南
1. 确保已安装Python 3.7+和所需依赖
2. 克隆或下载项目到本地
3. 安装依赖：`pip install -r requirements.txt`
4. 确保ADB已正确配置并能连接到模拟器
5. 确保图像模板文件存在于`images`目录中

## 使用方法
1. 运行`main.py`启动GUI界面
2. 输入模拟器设备号（默认为emulator-5554）
3. 选择运行模式（同行模式、同行模式BETA或挂机鞠躬模式）
4. 对于挂机鞠躬模式，可以调整鞠躬间隔时间
5. 点击"Start"按钮开始自动化操作
6. 点击"Stop"按钮停止自动化操作

## 图像模板
项目需要以下图像模板（放置在`images`目录中）：
- action.png
- bow.png
- bow0.png
- catch.png
- charging.png
- escape.png
- escape_confirm.png
- escape_confirm_yes.png
- friend_search.png
- non_catch.png
- with_friend.png
- with_friend0.png
- with_friend_confirm.png

## 注意事项
- 确保模拟器分辨率为1280x720，以获得最佳匹配效果
- 确保游戏界面与模板图像一致，避免UI元素遮挡
- 运行过程中尽量不要干扰模拟器操作
- 如遇到匹配问题，可调整图像识别阈值或重新截图更新模板# ROCO-Kingdom
