import sys
import os
from PyQt6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                            QHBoxLayout, QPushButton, QLabel, QLineEdit, 
                            QComboBox, QSpinBox, QFileDialog, QMessageBox,
                            QScrollArea, QListWidget, QListWidgetItem,
                            QGroupBox, QTextEdit, QFormLayout)
from PyQt6.QtCore import Qt, QTimer, QSize
from PyQt6.QtGui import QMovie, QPixmap, QImage, QTransform
import pillow_heif
from convert_live_to_gif import LivePhotoConverter
from datetime import datetime

# 注册 HEIF 文件支持
pillow_heif.register_heif_opener()

class LiveToGifGUI(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Live Photo 转 GIF")
        self.setGeometry(100, 100, 1200, 800)  # 增加窗口大小
        
        # 创建中央部件
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # 创建主布局
        main_layout = QVBoxLayout()
        central_widget.setLayout(main_layout)
        
        # 创建上部区域（预览和进度）
        top_layout = QHBoxLayout()
        
        # 左侧区域（进度信息）
        left_panel = QWidget()
        left_layout = QVBoxLayout()
        left_panel.setLayout(left_layout)
        left_panel.setFixedWidth(400)
        
        # 进度信息区域
        progress_group = QGroupBox("处理进度")
        progress_layout = QVBoxLayout()
        self.log_text = QTextEdit()
        self.log_text.setReadOnly(True)
        self.log_text.setMinimumHeight(300)
        progress_layout.addWidget(self.log_text)
        progress_group.setLayout(progress_layout)
        left_layout.addWidget(progress_group)
        
        # 文件列表
        file_group = QGroupBox("文件列表")
        file_layout = QVBoxLayout()
        self.file_list = QListWidget()
        self.file_list.setMinimumHeight(200)
        self.file_list.itemSelectionChanged.connect(self.update_preview)
        file_layout.addWidget(self.file_list)
        
        # 文件操作按钮
        button_layout = QHBoxLayout()
        self.add_button = QPushButton("添加文件...")
        self.add_button.clicked.connect(self.add_files)
        button_layout.addWidget(self.add_button)
        
        self.remove_button = QPushButton("移除选中")
        self.remove_button.clicked.connect(self.remove_selected)
        button_layout.addWidget(self.remove_button)
        
        self.clear_button = QPushButton("清空列表")
        self.clear_button.clicked.connect(self.clear_list)
        button_layout.addWidget(self.clear_button)
        
        file_layout.addLayout(button_layout)
        file_group.setLayout(file_layout)
        left_layout.addWidget(file_group)
        
        top_layout.addWidget(left_panel)
        
        # 右侧区域（预览）
        right_panel = QWidget()
        right_layout = QVBoxLayout()
        right_panel.setLayout(right_layout)
        
        # 预览区域
        preview_group = QGroupBox("预览")
        preview_layout = QVBoxLayout()
        
        # 原图预览区域
        image_preview_layout = QVBoxLayout()
        image_preview_label = QLabel("原图预览")
        image_preview_layout.addWidget(image_preview_label)
        
        # 左侧预览（原图）
        self.preview_label = QLabel()
        self.preview_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.preview_label.setMinimumSize(400, 400)
        self.preview_label.setStyleSheet("QLabel { background-color: #f0f0f0; border: 1px solid #ccc; }")
        image_preview_layout.addWidget(self.preview_label)
        
        # 旋转按钮
        rotate_layout = QHBoxLayout()
        self.rotate_left_button = QPushButton("↺ 逆时针旋转")
        self.rotate_left_button.clicked.connect(self.rotate_image_left)
        rotate_layout.addWidget(self.rotate_left_button)
        
        self.rotate_right_button = QPushButton("↻ 顺时针旋转")
        self.rotate_right_button.clicked.connect(self.rotate_image_right)
        rotate_layout.addWidget(self.rotate_right_button)
        
        self.reset_rotate_button = QPushButton("重置旋转")
        self.reset_rotate_button.clicked.connect(self.reset_rotation)
        rotate_layout.addWidget(self.reset_rotate_button)
        
        image_preview_layout.addLayout(rotate_layout)
        preview_layout.addLayout(image_preview_layout)
        
        # 右侧预览（GIF）
        gif_preview_label = QLabel("GIF预览")
        preview_layout.addWidget(gif_preview_label)
        
        self.gif_preview_label = QLabel()
        self.gif_preview_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.gif_preview_label.setMinimumSize(400, 400)
        self.gif_preview_label.setStyleSheet("QLabel { background-color: #f0f0f0; border: 1px solid #ccc; }")
        preview_layout.addWidget(self.gif_preview_label)
        
        preview_group.setLayout(preview_layout)
        right_layout.addWidget(preview_group)
        
        top_layout.addWidget(right_panel)
        main_layout.addLayout(top_layout)
        
        # 创建设置区域
        settings_group = QGroupBox("转换设置")
        settings_layout = QFormLayout()
        
        # 输出路径设置
        output_path_layout = QHBoxLayout()
        self.output_path_edit = QLineEdit()
        self.output_path_edit.setReadOnly(True)
        output_path_layout.addWidget(self.output_path_edit)
        
        self.browse_button = QPushButton("浏览...")
        self.browse_button.clicked.connect(self.browse_output_path)
        output_path_layout.addWidget(self.browse_button)
        
        settings_layout.addRow("输出路径:", output_path_layout)
        
        # 水印设置
        self.watermark_text_edit = QLineEdit()
        settings_layout.addRow("水印文字:", self.watermark_text_edit)
        
        # 水印位置选择
        self.watermark_position_combo = QComboBox()
        self.watermark_position_combo.addItems(["左上", "右上", "左下", "右下", "中间"])
        settings_layout.addRow("水印位置:", self.watermark_position_combo)
        
        # 大小限制设置
        self.size_limit_spin = QSpinBox()
        self.size_limit_spin.setRange(100, 10000)
        self.size_limit_spin.setValue(300)
        self.size_limit_spin.setSuffix(" KB")
        settings_layout.addRow("大小限制:", self.size_limit_spin)
        
        settings_group.setLayout(settings_layout)
        main_layout.addWidget(settings_group)
        
        # 创建转换按钮和状态栏
        bottom_layout = QHBoxLayout()
        
        self.convert_button = QPushButton("开始转换")
        self.convert_button.clicked.connect(self.start_conversion)
        bottom_layout.addWidget(self.convert_button)
        
        self.status_label = QLabel("就绪")
        bottom_layout.addWidget(self.status_label)
        
        main_layout.addLayout(bottom_layout)
        
        # 初始化变量
        self.last_converted_gif = None
        self.gif_movie = None
        
        # 设置默认输出路径
        default_output = os.path.join(os.path.expanduser("~"), "Desktop", "LivePhotos_GIF")
        self.output_path_edit.setText(default_output)

    def log_message(self, message):
        """添加日志消息"""
        self.log_text.append(f"[{datetime.now().strftime('%H:%M:%S')}] {message}")
        # 滚动到底部
        self.log_text.verticalScrollBar().setValue(
            self.log_text.verticalScrollBar().maximum()
        )
        # 刷新界面
        QApplication.processEvents()

    def add_files(self):
        """添加文件到列表"""
        # 先选择图片文件
        image_files, _ = QFileDialog.getOpenFileNames(
            self,
            "选择Live Photos图片文件",
            "",
            "图片文件 (*.jpg *.jpeg *.heic)"
        )
        
        if not image_files:
            return
            
        # 清空列表
        self.file_list.clear()
        
        # 为每个图片文件查找对应的视频文件
        for image_file in image_files:
            base_name = os.path.splitext(os.path.basename(image_file))[0]
            image_dir = os.path.dirname(image_file)
            
            # 查找对应的视频文件
            video_file = None
            for ext in ['.mov', '.MOV']:
                video_path = os.path.join(image_dir, base_name + ext)
                if os.path.exists(video_path):
                    video_file = video_path
                    break
            
            if video_file:
                # 创建列表项并设置显示文本
                item_text = f"图片: {os.path.basename(image_file)}\n视频: {os.path.basename(video_file)}\n路径: {image_dir}"
                item = QListWidgetItem(item_text)
                
                # 存储文件路径数据和旋转角度
                item.setData(Qt.ItemDataRole.UserRole, {
                    'image': image_file,
                    'video': video_file,
                    'rotation': 0  # 初始旋转角度为0
                })
                
                # 添加到列表
                self.file_list.addItem(item)
            else:
                QMessageBox.warning(self, "警告", f"未找到 {base_name} 对应的视频文件")
        
        # 添加文件后，自动选择第一个文件并显示预览
        if self.file_list.count() > 0:
            self.file_list.setCurrentItem(self.file_list.item(0))
            self.update_preview()
    
    def browse_output_path(self):
        folder = QFileDialog.getExistingDirectory(self, "选择输出文件夹")
        if folder:
            self.output_path_edit.setText(folder)
    
    def update_preview(self):
        """更新预览区域"""
        selected_items = self.file_list.selectedItems()
        if not selected_items:
            self.preview_label.clear()
            self.gif_preview_label.clear()
            return
            
        item = selected_items[0]
        files = item.data(Qt.ItemDataRole.UserRole)
        
        # 显示原图预览（支持HEIC格式和旋转）
        try:
            # 使用PIL加载图片（支持HEIC）
            from PIL import Image as PILImage, ImageOps
            pil_image = PILImage.open(files['image'])
            
            # 处理EXIF旋转信息（自动校正图片方向）
            try:
                pil_image = ImageOps.exif_transpose(pil_image)
            except (AttributeError, KeyError, TypeError):
                # 如果没有EXIF信息，继续
                pass
            
            # 应用用户设置的旋转
            rotation = files.get('rotation', 0)
            if rotation != 0:
                # PIL的rotate是逆时针的，所以顺时针旋转需要取负值
                # rotation为正表示顺时针，所以需要取负值来转换为逆时针
                pil_image = pil_image.rotate(-rotation, expand=True, resample=PILImage.Resampling.BICUBIC)
            
            # 转换为QImage
            if pil_image.mode == 'RGBA':
                qimage = QImage(pil_image.tobytes('raw', 'RGBA'), pil_image.width, pil_image.height, QImage.Format.Format_RGBA8888)
            elif pil_image.mode == 'RGB':
                qimage = QImage(pil_image.tobytes('raw', 'RGB'), pil_image.width, pil_image.height, QImage.Format.Format_RGB888)
            else:
                pil_image = pil_image.convert('RGB')
                qimage = QImage(pil_image.tobytes('raw', 'RGB'), pil_image.width, pil_image.height, QImage.Format.Format_RGB888)
            
            # 转换为QPixmap并缩放
            pixmap = QPixmap.fromImage(qimage)
            if not pixmap.isNull():
                scaled_pixmap = pixmap.scaled(
                    self.preview_label.size(),
                    Qt.AspectRatioMode.KeepAspectRatio,
                    Qt.TransformationMode.SmoothTransformation
                )
                self.preview_label.setPixmap(scaled_pixmap)
            else:
                self.preview_label.setText("无法加载图片")
        except Exception as e:
            # 如果PIL加载失败，尝试使用QPixmap直接加载
            try:
                pixmap = QPixmap(files['image'])
                if not pixmap.isNull():
                    # 应用旋转
                    rotation = files.get('rotation', 0)
                    if rotation != 0:
                        transform = QTransform()
                        transform.rotate(rotation)
                        pixmap = pixmap.transformed(transform)
                    
                    scaled_pixmap = pixmap.scaled(
                        self.preview_label.size(),
                        Qt.AspectRatioMode.KeepAspectRatio,
                        Qt.TransformationMode.SmoothTransformation
                    )
                    self.preview_label.setPixmap(scaled_pixmap)
                else:
                    self.preview_label.setText(f"无法加载图片: {str(e)}")
            except Exception as e2:
                self.preview_label.setText(f"无法加载图片: {str(e2)}")
        
        # 显示GIF预览（如果存在）
        gif_path = os.path.join(
            self.output_path_edit.text(),
            os.path.splitext(os.path.basename(files['image']))[0] + '.gif'
        )
        
        # 检查GIF文件是否存在且是当前选中项对应的GIF
        if os.path.exists(gif_path) and gif_path == self.last_converted_gif:
            try:
                # 停止之前的动画
                if self.gif_movie:
                    self.gif_movie.stop()
                    self.gif_movie.deleteLater()
                
                # 创建新的动画
                self.gif_movie = QMovie(gif_path)
                
                # 检查GIF是否有效
                if not self.gif_movie.isValid():
                    self.log_message(f"警告: GIF文件 {os.path.basename(gif_path)} 格式无效")
                    self.gif_preview_label.clear()
                    return
                
                # 获取动画尺寸
                movie_size = self.gif_movie.frameRect().size()
                
                # 如果尺寸无效，尝试从文件直接读取
                if movie_size.width() <= 0 or movie_size.height() <= 0:
                    try:
                        from PIL import Image
                        with Image.open(gif_path) as img:
                            movie_size = QSize(img.size[0], img.size[1])
                            self.log_message(f"从PIL读取GIF尺寸: {movie_size.width()}x{movie_size.height()}")
                    except Exception as e:
                        self.log_message(f"无法读取GIF尺寸: {str(e)}")
                        self.gif_preview_label.clear()
                        return
                
                # 获取帧数
                frame_count = self.gif_movie.frameCount()
                if frame_count <= 0:
                    try:
                        from PIL import Image
                        with Image.open(gif_path) as img:
                            frame_count = img.n_frames
                            self.log_message(f"从PIL读取帧数: {frame_count}")
                    except Exception as e:
                        self.log_message(f"无法读取GIF帧数: {str(e)}")
                        self.gif_preview_label.clear()
                        return
                
                self.log_message(f"GIF信息: {frame_count} 帧, 尺寸: {movie_size.width()}x{movie_size.height()}")
                
                # 计算缩放大小
                preview_size = self.gif_preview_label.size()
                if preview_size.width() <= 0 or preview_size.height() <= 0:
                    self.log_message("警告: 预览区域尺寸无效")
                    self.gif_preview_label.clear()
                    return
                
                # 计算缩放比例
                width_ratio = preview_size.width() / movie_size.width()
                height_ratio = preview_size.height() / movie_size.height()
                scale_ratio = min(width_ratio, height_ratio) * 0.9  # 留出一些边距
                
                # 设置缩放后的大小
                new_width = int(movie_size.width() * scale_ratio)
                new_height = int(movie_size.height() * scale_ratio)
                
                # 设置动画大小
                self.gif_movie.setScaledSize(QSize(new_width, new_height))
                
                # 设置到标签并开始播放
                self.gif_preview_label.setMovie(self.gif_movie)
                
                # 设置动画循环播放
                self.gif_movie.setCacheMode(QMovie.CacheMode.CacheAll)
                self.gif_movie.setSpeed(100)  # 正常速度
                
                # 设置循环次数为无限次
                self.gif_movie.setProperty("loopCount", -1)
                
                # 开始播放
                self.gif_movie.start()
                
                # 强制更新界面
                self.gif_preview_label.update()
                QApplication.processEvents()
                
            except Exception as e:
                self.log_message(f"加载GIF时发生错误: {str(e)}")
                self.gif_preview_label.clear()
        else:
            self.gif_preview_label.clear()
            
    def rotate_image_left(self):
        """逆时针旋转90度"""
        selected_items = self.file_list.selectedItems()
        if not selected_items:
            return
        
        item = selected_items[0]
        files = item.data(Qt.ItemDataRole.UserRole)
        current_rotation = files.get('rotation', 0)
        new_rotation = (current_rotation - 90) % 360
        files['rotation'] = new_rotation
        item.setData(Qt.ItemDataRole.UserRole, files)
        self.update_preview()
        self.log_message(f"图片已逆时针旋转90度，当前角度: {new_rotation}°")
    
    def rotate_image_right(self):
        """顺时针旋转90度"""
        selected_items = self.file_list.selectedItems()
        if not selected_items:
            return
        
        item = selected_items[0]
        files = item.data(Qt.ItemDataRole.UserRole)
        current_rotation = files.get('rotation', 0)
        new_rotation = (current_rotation + 90) % 360
        files['rotation'] = new_rotation
        item.setData(Qt.ItemDataRole.UserRole, files)
        self.update_preview()
        self.log_message(f"图片已顺时针旋转90度，当前角度: {new_rotation}°")
    
    def reset_rotation(self):
        """重置旋转角度"""
        selected_items = self.file_list.selectedItems()
        if not selected_items:
            return
        
        item = selected_items[0]
        files = item.data(Qt.ItemDataRole.UserRole)
        files['rotation'] = 0
        item.setData(Qt.ItemDataRole.UserRole, files)
        self.update_preview()
        self.log_message("图片旋转已重置")
    
    def resizeEvent(self, event):
        """处理窗口大小改变事件"""
        super().resizeEvent(event)
        self.update_preview()
    
    def start_conversion(self):
        """开始转换过程"""
        if not self.file_list:
            self.log_message("请先添加文件！")
            return

        # 获取输出路径
        output_path = self.output_path_edit.text()
        if not output_path:
            self.log_message("请选择输出文件夹！")
            return

        # 获取水印设置
        watermark_text = self.watermark_text_edit.text()
        watermark_position = self.watermark_position_combo.currentText()
        
        # 获取大小限制
        size_limit = self.size_limit_spin.value() * 1024  # 转换为字节
        
        try:
            # 创建转换器实例
            converter = LivePhotoConverter(
                input_folder="",  # 不使用输入文件夹
                output_folder=output_path,
                watermark_text=watermark_text if watermark_text else None,
                watermark_position=watermark_position,
                size_limit=size_limit,
                progress_callback=self.log_message  # 传入日志回调函数
            )
            
            self.log_message("开始转换过程...")
            self.log_message(f"输出文件夹: {output_path}")
            if watermark_text:
                self.log_message(f"水印设置: {watermark_text} ({watermark_position})")
            self.log_message(f"大小限制: {size_limit/1024:.1f}KB")
            
            # 禁用开始按钮
            self.convert_button.setEnabled(False)
            self.convert_button.setText("转换中...")
            
            # 处理每个文件
            success_count = 0
            fail_count = 0
            last_success_gif = None
            
            for i in range(self.file_list.count()):
                item = self.file_list.item(i)
                files = item.data(Qt.ItemDataRole.UserRole)
                
                # 选择当前处理的文件
                self.file_list.setCurrentItem(item)
                QApplication.processEvents()  # 确保UI更新
                
                rotation_angle = files.get('rotation', 0)
                self.log_message(f"\n开始处理第 {i+1}/{self.file_list.count()} 个文件:")
                self.log_message(f"图片: {os.path.basename(files['image'])}")
                self.log_message(f"视频: {os.path.basename(files['video'])}")
                if rotation_angle != 0:
                    self.log_message(f"旋转角度: {rotation_angle}°")
                
                success, result = converter.convert_to_gif({
                    'image': files['image'],
                    'video': files['video'],
                    'base_name': os.path.splitext(os.path.basename(files['image']))[0],
                    'rotation': rotation_angle  # 传递旋转角度
                })
                
                if success:
                    success_count += 1
                    self.log_message(f"✓ 成功: {os.path.basename(result)}")
                    # 更新最后成功转换的GIF路径
                    last_success_gif = result
                    # 更新预览
                    self.last_converted_gif = last_success_gif
                    self.update_preview()
                    QApplication.processEvents()  # 确保UI更新
                else:
                    fail_count += 1
                    self.log_message(f"✗ 失败: {result}")
                
                # 更新进度
                total = self.file_list.count()
                progress = ((success_count + fail_count) / total) * 100
                self.status_label.setText(f"进度: {progress:.1f}% ({success_count + fail_count}/{total})")
                QApplication.processEvents()  # 确保UI更新
            
            # 显示最终结果
            self.log_message(f"\n转换完成!")
            self.log_message(f"成功: {success_count} 个文件")
            self.log_message(f"失败: {fail_count} 个文件")
            
            # 转换完成后，选择最后一个成功转换的文件
            if last_success_gif:
                for i in range(self.file_list.count()):
                    item = self.file_list.item(i)
                    files = item.data(Qt.ItemDataRole.UserRole)
                    gif_path = os.path.join(
                        output_path,
                        os.path.splitext(os.path.basename(files['image']))[0] + '.gif'
                    )
                    if gif_path == last_success_gif:
                        self.file_list.setCurrentItem(item)
                        self.last_converted_gif = last_success_gif
                        self.update_preview()
                        break
            
        except Exception as e:
            self.log_message(f"发生错误: {str(e)}")
        
        finally:
            # 恢复按钮状态
            self.convert_button.setEnabled(True)
            self.convert_button.setText("开始转换")
            self.status_label.setText("就绪")

    def remove_selected(self):
        """移除选中的文件"""
        selected_items = self.file_list.selectedItems()
        if not selected_items:
            return
            
        for item in selected_items:
            self.file_list.takeItem(self.file_list.row(item))
        
        # 更新预览
        self.update_preview()
        
    def clear_list(self):
        """清空文件列表"""
        self.file_list.clear()
        self.preview_label.clear()
        self.gif_preview_label.clear()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = LiveToGifGUI()
    window.show()
    sys.exit(app.exec()) 