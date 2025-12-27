# Live Photo to GIF Converter

一个将 iPhone Live Photos 转换为 GIF 动画的桌面应用程序。

## 功能特性

- 🖼️ 支持 HEIC、JPG、JPEG 格式的图片文件
- 🎬 自动匹配同名的 MOV 视频文件
- 🔄 支持图片旋转功能，防止生成的 GIF 角度不正确
- 💧 支持添加文字水印，可自定义位置
- 📏 支持设置 GIF 文件大小限制
- 🎨 高质量 GIF 输出，保持动画流畅
- 👀 实时预览原图和生成的 GIF

## 系统要求

- Windows 10/11
- Python 3.10 或更高版本

## 安装步骤

1. 克隆仓库：
```bash
git clone https://github.com/yourusername/LiveToGif.git
cd LiveToGif
```

2. 创建虚拟环境：
```bash
python -m venv venv
venv\Scripts\activate
```

3. 安装依赖：
```bash
pip install -r requirements.txt
```

## 使用方法

### 运行 GUI 版本

```bash
python live_to_gif_gui.py
```

### 打包为可执行文件

```bash
python build_exe.py
```

打包后的可执行文件位于 `output` 目录中。

## 使用说明

1. 点击"添加文件..."按钮，选择 Live Photos 的图片文件（.jpg/.jpeg/.heic）
2. 程序会自动查找同名的视频文件（.mov/.MOV）
3. 在预览窗口中可以旋转图片，确保角度正确
4. 设置输出文件夹、水印文字和位置（可选）
5. 设置 GIF 文件大小限制（可选）
6. 点击"开始转换"按钮开始转换

## 技术栈

- Python 3.10+
- PyQt6 - GUI 框架
- PIL/Pillow - 图片处理
- pillow-heif - HEIC 格式支持
- moviepy - 视频处理
- opencv-python - 视频帧提取
- imageio - GIF 生成

## 许可证

MIT License

## 贡献

欢迎提交 Issue 和 Pull Request！

