import PyInstaller.__main__
import os
import sys

# 获取当前目录
current_dir = os.path.dirname(os.path.abspath(__file__))

# 定义打包参数
params = [
    'live_to_gif_gui.py',  # 主程序文件
    '--name=LiveToGif',    # 生成的exe名称
    '--windowed',          # 不显示控制台窗口
    '--onefile',           # 打包成单个文件
    '--icon=icon.ico',     # 程序图标（如果有的话）
    '--add-data=venv/Lib/site-packages/pillow_heif;pillow_heif',  # 添加HEIF支持
    '--add-data=venv/Lib/site-packages/imageio_ffmpeg;imageio_ffmpeg',  # 添加FFMPEG支持
    '--hidden-import=PIL._tkinter_finder',  # 添加PIL的隐藏导入
    '--hidden-import=imageio.plugins.ffmpeg',  # 添加imageio的隐藏导入
    '--clean',             # 清理临时文件
]

# 执行打包
PyInstaller.__main__.run(params) 