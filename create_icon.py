import base64
from io import BytesIO
from PIL import Image

def create_icon_from_base64(base64_string):
    # 解码base64数据
    image_data = base64.b64decode(base64_string)
    
    # 从二进制数据创建图像
    img = Image.open(BytesIO(image_data))
    
    # 确保图像是RGBA模式
    if img.mode != 'RGBA':
        img = img.convert('RGBA')
    
    # 创建不同尺寸的图标
    icon_sizes = [(16, 16), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)]
    
    # 保存为ICO文件
    img.save('app.ico', format='ICO', sizes=icon_sizes)

if __name__ == '__main__':
    # 这里放置base64编码的图片数据
    base64_image = """
    [这里是base64编码的图片数据]
    """
    
    create_icon_from_base64(base64_image) 