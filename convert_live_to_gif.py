import os
import sys
import shutil
from datetime import datetime
from PIL import Image, ImageDraw, ImageFont
import pillow_heif
import moviepy.editor as mp
from moviepy.config import change_settings
import imageio
import imageio_ffmpeg
from proglog import ProgressBarLogger
import cv2
import numpy as np

# 注册 HEIF 文件支持
pillow_heif.register_heif_opener()

class MyProgressBar(ProgressBarLogger):
    def __init__(self, callback=None):
        super().__init__()
        self.callback = callback
        self._last_message = ""
        
    def bars_callback(self, bar, attr, value, old_value=None):
        percentage = (value / self.bars[bar]['total']) * 100
        message = f"正在处理: {bar} - {percentage:.1f}% ({value}/{self.bars[bar]['total']})"
        if message != self._last_message and self.callback:
            self.callback(message)
            self._last_message = message
            
    def callback_message(self, message):
        if self.callback:
            self.callback(message)

def get_ffmpeg_path():
    """获取 FFMPEG 路径"""
    try:
        # 首先尝试从环境中获取
        ffmpeg_path = imageio_ffmpeg.get_ffmpeg_exe()
        
        # 如果是打包后的环境，检查可执行文件所在目录
        if getattr(sys, 'frozen', False):
            base_path = os.path.dirname(sys.executable)
            possible_paths = [
                os.path.join(base_path, 'ffmpeg.exe'),
                os.path.join(base_path, 'ffmpeg-win-x86_64-v7.1.exe'),
                os.path.join(base_path, 'imageio_ffmpeg', 'binaries', 'ffmpeg-win-x86_64-v7.1.exe')
            ]
            
            # 检查所有可能的路径
            for path in possible_paths:
                if os.path.exists(path):
                    ffmpeg_path = path
                    break
        
        if not ffmpeg_path or not os.path.exists(ffmpeg_path):
            raise Exception("找不到 FFMPEG，请确保程序完整性")
            
        return ffmpeg_path
    except Exception as e:
        raise Exception(f"FFMPEG 配置错误: {str(e)}")

class LivePhotoConverter:
    def __init__(self, input_folder, output_folder, watermark_text=None, watermark_position='右下', size_limit=300*1024, progress_callback=None):
        self.input_folder = input_folder
        self.output_folder = output_folder
        self.watermark_text = watermark_text
        self.watermark_position = watermark_position
        self.size_limit = size_limit
        self.progress_callback = progress_callback or (lambda x: None)  # 如果没有提供回调，使用空函数
        
        # 创建输出文件夹
        if not os.path.exists(output_folder):
            os.makedirs(output_folder)
            
        # 配置 FFMPEG
        try:
            self.ffmpeg_path = get_ffmpeg_path()
            change_settings({"FFMPEG_BINARY": self.ffmpeg_path})
            if self.progress_callback:
                self.progress_callback(f"FFMPEG 配置成功: {self.ffmpeg_path}")
        except Exception as e:
            if self.progress_callback:
                self.progress_callback(f"FFMPEG 配置失败: {str(e)}")
            raise

    def log(self, message):
        """输出日志信息"""
        self.progress_callback(message)

    def find_live_photos(self):
        """查找并匹配 Live Photos"""
        print("正在查找 Live Photos...")
        
        image_files = {}
        video_files = {}
        live_photos = []

        # 遍历所有文件
        for root, _, files in os.walk(self.input_folder):
            for file in files:
                lower_name = file.lower()
                full_path = os.path.join(root, file)
                base_name = os.path.splitext(file)[0]

                # 收集图片和视频文件
                if lower_name.endswith(('.heic', '.jpg', '.jpeg')):
                    image_files[base_name] = full_path
                elif lower_name.endswith('.mov'):
                    video_files[base_name] = full_path

        # 匹配 Live Photo 对
        for base_name, img_path in image_files.items():
            if base_name in video_files:
                live_photos.append({
                    'image': img_path,
                    'video': video_files[base_name],
                    'base_name': base_name
                })

        print(f"找到 {len(live_photos)} 个 Live Photos")
        return live_photos

    def add_watermark(self, image, text, position):
        """添加文字水印到图片"""
        if not text:
            return image
            
        # 创建可编辑的图片副本
        image = image.copy()
        draw = ImageDraw.Draw(image)
        
        # 获取图片大小
        img_width, img_height = image.size
        
        # 计算字体大小（图片高度的1/10）
        font_size = int(img_height / 10)
        
        # 设置中文字体
        try:
            # Windows系统字体路径
            font_paths = [
                "C:/Windows/Fonts/msyh.ttc",    # 微软雅黑
                "C:/Windows/Fonts/simhei.ttf",  # 黑体
                "C:/Windows/Fonts/simsun.ttc"   # 宋体
            ]
            font = None
            for path in font_paths:
                if os.path.exists(path):
                    font = ImageFont.truetype(path, font_size)
                    break
            if font is None:
                font = ImageFont.load_default()
        except:
            font = ImageFont.load_default()
            
        # 获取文字大小
        text_bbox = draw.textbbox((0, 0), text, font=font)
        text_width = text_bbox[2] - text_bbox[0]
        text_height = text_bbox[3] - text_bbox[1]
        
        # 计算水印位置（增加边距）
        margin = int(img_height * 0.02)  # 边距为图片高度的2%
        if position == "左上":
            x = margin
            y = margin
        elif position == "右上":
            x = img_width - text_width - margin
            y = margin
        elif position == "左下":
            x = margin
            y = img_height - text_height - margin
        elif position == "右下":
            x = img_width - text_width - margin
            y = img_height - text_height - margin
        elif position == "中间":
            x = (img_width - text_width) // 2
            y = (img_height - text_height) // 2
            
        # 增加文字阴影效果和描边以提高可见度
        shadow_offset = int(font_size * 0.05)  # 阴影偏移量为字体大小的5%
        # 绘制描边
        for offset_x in [-2, 2]:
            for offset_y in [-2, 2]:
                draw.text((x + offset_x, y + offset_y), text, font=font, fill=(0, 0, 0))
        # 绘制阴影
        draw.text((x + shadow_offset, y + shadow_offset), text, font=font, fill=(0, 0, 0))
        # 绘制主文本
        draw.text((x, y), text, font=font, fill=(255, 255, 255))
        
        return image

    def optimize_gif_size(self, gif_path, target_size):
        """优化GIF文件大小的同时保持动画效果"""
        if os.path.getsize(gif_path) <= target_size:
            return
            
        # 读取原始GIF
        gif = Image.open(gif_path)
        frames = []
        durations = []
        
        try:
            while True:
                frames.append(gif.copy())
                durations.append(gif.info.get('duration', 100))
                gif.seek(gif.tell() + 1)
        except EOFError:
            pass
        finally:
            gif.close()
            
        while os.path.getsize(gif_path) > target_size and len(frames) > 1:
            # 每次减少一半的帧数
            new_frames = frames[::2]
            new_durations = [d * 2 for d in durations[::2]]  # 相应地增加帧持续时间
            
            if len(new_frames) < 2:  # 如果帧数太少，就停止优化
                break
                
            # 保存优化后的GIF
            new_frames[0].save(
                gif_path,
                save_all=True,
                append_images=new_frames[1:],
                optimize=False,  # 禁用优化以保持动画质量
                duration=new_durations,
                loop=0,
                disposal=2,
                format='GIF'
            )
            
            frames = new_frames
            durations = new_durations

    def get_video_rotation(self, video_path):
        """检测视频的旋转元数据"""
        try:
            from moviepy.video.io.ffmpeg_reader import ffmpeg_parse_infos
            infos = ffmpeg_parse_infos(video_path, print_infos=False, check_duration=False)
            video_rotation = infos.get('video_rotation', 0)
            return video_rotation
        except Exception as e:
            self.log(f"无法检测视频旋转信息: {str(e)}")
            return 0
    
    def convert_to_gif(self, file_info):
        """将Live Photo转换为GIF"""
        try:
            image_path = file_info['image']
            video_path = file_info['video']
            base_name = file_info['base_name']
            user_rotation = file_info.get('rotation', 0)  # 获取用户设置的旋转角度
            
            self.log("正在读取视频文件...")
            
            # 检测视频的旋转元数据
            video_rotation = self.get_video_rotation(video_path)
            if video_rotation != 0:
                self.log(f"检测到视频旋转元数据: {video_rotation}°")
            
            # 计算总旋转角度（视频旋转 + 用户旋转）
            total_rotation = (video_rotation + user_rotation) % 360
            if total_rotation != 0:
                self.log(f"用户设置旋转: {user_rotation}°")
                self.log(f"总旋转角度: {total_rotation}° (视频旋转 {video_rotation}° + 用户旋转 {user_rotation}°)")
            
            # 读取视频
            cap = cv2.VideoCapture(video_path)
            if not cap.isOpened():
                return False, "无法打开视频文件"
            
            # 获取视频信息
            fps = cap.get(cv2.CAP_PROP_FPS)
            total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            
            # 检查视频帧尺寸
            if width == 0 or height == 0:
                cap.release()
                return False, "视频帧尺寸无效"
                
            self.log(f"视频信息: {total_frames} 帧, {fps} FPS, 尺寸: {width}x{height}")
            
            # 创建临时文件夹
            temp_dir = os.path.join(self.output_folder, f"temp_{base_name}")
            os.makedirs(temp_dir, exist_ok=True)
            self.log("创建临时文件夹用于存储帧...")
            
            try:
                # 提取帧（每2帧取1帧）
                frames = []
                frame_count = 0
                target_frames = total_frames // 2  # 目标帧数为原视频的一半
                
                while True:
                    ret, frame = cap.read()
                    if not ret:
                        break
                    
                    # 每2帧取1帧
                    if frame_count % 2 == 0:
                        # 转换BGR到RGB
                        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                        # 提高清晰度：使用双三次插值进行放大
                        h, w = frame_rgb.shape[:2]
                        frame_rgb = cv2.resize(frame_rgb, (w*2, h*2), interpolation=cv2.INTER_CUBIC)
                        
                        # 应用旋转（视频旋转 + 用户旋转）
                        if total_rotation != 0:
                            pil_frame = Image.fromarray(frame_rgb)
                            # PIL的rotate是逆时针的，所以顺时针旋转需要取负值
                            # rotation为正表示顺时针，所以需要取负值来转换为逆时针
                            pil_frame = pil_frame.rotate(-total_rotation, expand=True, resample=Image.Resampling.BICUBIC)
                            frame_rgb = np.array(pil_frame)
                        
                        frames.append(frame_rgb)
                        
                        if len(frames) % 5 == 0:  # 每5帧更新一次进度
                            self.log(f"正在提取帧: {len(frames)}/{target_frames}")
                    
                    frame_count += 1
                
                cap.release()
                self.log(f"成功提取 {len(frames)} 帧")
                
                if not frames:
                    return False, "未能从视频中提取到帧"
                
                # 添加水印
                if self.watermark_text:
                    self.log("正在添加水印...")
                    frames = [self.add_watermark(Image.fromarray(frame), self.watermark_text, self.watermark_position) for frame in frames]
                    frames = [np.array(frame) for frame in frames]  # 转换回numpy数组
                
                # 保存为GIF
                output_path = os.path.join(self.output_folder, f"{base_name}.gif")
                self.log("正在生成GIF文件...")
                
                # 首次尝试保存，使用较高的质量设置
                imageio.mimsave(
                    output_path,
                    frames,
                    format='GIF',
                    fps=fps/2,  # 帧率减半
                    quantizer='nq',  # 使用神经量化器提高质量
                    palettesize=256,  # 使用完整的调色板
                    subrectangles=True  # 启用子矩形优化
                )
                
                current_size = os.path.getsize(output_path)
                self.log(f"初始GIF大小: {current_size/1024:.1f}KB")
                
                # 如果超过大小限制，进行压缩
                if current_size > self.size_limit:
                    self.log("GIF文件超过大小限制，正在压缩...")
                    compression_ratio = 0.9
                    attempt = 1
                    
                    while current_size > self.size_limit and attempt <= 5:
                        # 压缩帧
                        new_frames = []
                        for frame in frames:
                            h, w = frame.shape[:2]
                            new_w = int(w * compression_ratio)
                            new_h = int(h * compression_ratio)
                            resized_frame = cv2.resize(frame, (new_w, new_h), interpolation=cv2.INTER_CUBIC)
                            new_frames.append(resized_frame)
                        
                        # 保存压缩后的GIF
                        imageio.mimsave(
                            output_path,
                            new_frames,
                            format='GIF',
                            fps=fps/2,
                            quantizer='nq',
                            palettesize=256,
                            subrectangles=True
                        )
                        
                        current_size = os.path.getsize(output_path)
                        self.log(f"压缩后大小 (尝试 {attempt}): {current_size/1024:.1f}KB")
                        
                        frames = new_frames
                        compression_ratio *= 0.9
                        attempt += 1
                
                self.log(f"最终文件大小: {os.path.getsize(output_path)/1024:.1f}KB")
                return True, output_path
                
            finally:
                # 清理临时文件
                if os.path.exists(temp_dir):
                    shutil.rmtree(temp_dir)
                    self.log("清理临时文件完成")
        
        except Exception as e:
            return False, str(e)

    def process_all(self):
        """处理所有找到的 Live Photos"""
        live_photos = self.find_live_photos()
        
        if not live_photos:
            print("未找到任何 Live Photos")
            return

        print("\n开始转换...")
        successful = 0
        failed = 0
        
        # 使用进度条显示转换进度
        for live_photo in tqdm(live_photos, desc="转换进度"):
            success, result = self.convert_to_gif(live_photo)
            
            if success:
                successful += 1
            else:
                failed += 1
                print(f"\n转换失败 {live_photo['base_name']}: {result}")

        print(f"\n转换完成！")
        print(f"成功: {successful}")
        print(f"失败: {failed}")
        print(f"输出文件夹: {os.path.abspath(self.output_folder)}")

def main():
    # 设置输入和输出文件夹
    input_folder = input("请输入 Live Photos 所在文件夹路径: ").strip('"')
    output_folder = os.path.join(
        os.path.dirname(input_folder),
        "LivePhotos_GIF_" + datetime.now().strftime("%Y%m%d_%H%M%S")
    )

    # 创建转换器并处理
    converter = LivePhotoConverter(input_folder, output_folder)
    converter.process_all()

if __name__ == "__main__":
    main()