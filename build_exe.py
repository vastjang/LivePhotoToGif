import PyInstaller.__main__
import os
import sys
from moviepy.config import change_settings
import imageio_ffmpeg
import moviepy.editor as mp
import shutil

# 获取当前目录
current_dir = os.path.dirname(os.path.abspath(__file__))

# 创建输出目录
output_dir = os.path.join(current_dir, 'output')
if not os.path.exists(output_dir):
    os.makedirs(output_dir)

# 获取 FFMPEG 路径
ffmpeg_path = imageio_ffmpeg.get_ffmpeg_exe()
print(f"FFMPEG path: {ffmpeg_path}")

# 设置 FFMPEG 配置
change_settings({"FFMPEG_BINARY": ffmpeg_path})

# 获取图标路径
icon_path = os.path.join(current_dir, 'app.ico')
if not os.path.exists(icon_path):
    print("警告：未找到图标文件 app.ico")
    icon_path = None

# 获取 moviepy 配置目录
moviepy_dir = os.path.dirname(mp.__file__)
print(f"Moviepy directory: {moviepy_dir}")

# 定义主程序文件
main_file = os.path.join(current_dir, 'live_to_gif_gui.py')

# 创建临时目录来存放配置文件
temp_dir = os.path.join(current_dir, 'temp_config')
if not os.path.exists(temp_dir):
    os.makedirs(temp_dir)

# 复制 moviepy 配置文件
config_file = os.path.join(moviepy_dir, 'config_defaults.py')
if os.path.exists(config_file):
    shutil.copy2(config_file, os.path.join(temp_dir, 'config_defaults.py'))

# 创建临时目录来存放 FFMPEG
ffmpeg_temp_dir = os.path.join(current_dir, 'temp_ffmpeg')
if not os.path.exists(ffmpeg_temp_dir):
    os.makedirs(ffmpeg_temp_dir)

# 复制 FFMPEG 到临时目录
ffmpeg_name = os.path.basename(ffmpeg_path)
ffmpeg_temp_path = os.path.join(ffmpeg_temp_dir, ffmpeg_name)
shutil.copy2(ffmpeg_path, ffmpeg_temp_path)

# 创建 imageio_ffmpeg 目录结构
imageio_temp_dir = os.path.join(current_dir, 'temp_imageio')
if not os.path.exists(imageio_temp_dir):
    os.makedirs(os.path.join(imageio_temp_dir, 'binaries'))

# 复制 FFMPEG 到 imageio_ffmpeg 目录
shutil.copy2(ffmpeg_path, os.path.join(imageio_temp_dir, 'binaries', ffmpeg_name))

# PyInstaller参数
params = [
    '--name=LivePhotoToGIF',
    '--noconsole',      # 不显示控制台窗口
    '--onefile',        # 打包成单个文件
    '--clean',          # 清理临时文件
    '--noconfirm',      # 覆盖现有文件
    f'--distpath={output_dir}',  # 指定输出目录
    '--add-data', f'{os.path.join(current_dir, "convert_live_to_gif.py")};.',  # 添加依赖文件
    '--add-data', f'{temp_dir};moviepy',  # 添加 moviepy 配置
    '--add-binary', f'{ffmpeg_temp_path};.',  # 添加 FFMPEG 到根目录
    '--add-binary', f'{ffmpeg_temp_path};imageio_ffmpeg/binaries',  # 添加 FFMPEG 到 imageio_ffmpeg 目录
    '--add-data', f'{imageio_temp_dir};imageio_ffmpeg',  # 添加 imageio_ffmpeg 目录结构
    '--collect-all', 'imageio_ffmpeg',  # 收集所有 imageio_ffmpeg 相关文件
    '--collect-all', 'moviepy',  # 收集所有 moviepy 相关文件
]

# 添加图标
if icon_path:
    params.append(f'--icon={icon_path}')

# 添加主程序文件
params.append(main_file)

# 添加必要的隐藏导入
hidden_imports = [
    '--hidden-import=pillow_heif',
    '--hidden-import=moviepy',
    '--hidden-import=moviepy.editor',
    '--hidden-import=moviepy.config',
    '--hidden-import=moviepy.video.io.ffmpeg_writer',
    '--hidden-import=moviepy.video.io.ffmpeg_reader',
    '--hidden-import=moviepy.video.VideoClip',
    '--hidden-import=moviepy.video.io.VideoFileClip',
    '--hidden-import=tqdm',
    '--hidden-import=PIL',
    '--hidden-import=PIL.Image',
    '--hidden-import=PIL.ImageDraw',
    '--hidden-import=PIL.ImageFont',
    '--hidden-import=imageio',
    '--hidden-import=imageio.plugins.ffmpeg',
    '--hidden-import=imageio_ffmpeg',
    '--hidden-import=imageio_ffmpeg._utils',
    '--hidden-import=proglog',
]
params.extend(hidden_imports)

# 运行打包命令
print("\n开始打包...")
try:
    PyInstaller.__main__.run(params)
    print("\n打包完成！可执行文件位于 output 目录中。")
except Exception as e:
    print(f"\n打包过程中出现错误: {str(e)}")

# 清理临时文件
if os.path.exists(temp_dir):
    shutil.rmtree(temp_dir)
if os.path.exists(ffmpeg_temp_dir):
    shutil.rmtree(ffmpeg_temp_dir)
if os.path.exists(imageio_temp_dir):
    shutil.rmtree(imageio_temp_dir)

print("\n注意：程序已经包含 FFMPEG，无需额外安装。") 