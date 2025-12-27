import 'package:flutter/services.dart';

class LivePhotoConverter {
  static const MethodChannel _channel = MethodChannel('live_photo_to_gif');

  static Future<String?> convertToGif(String imagePath) async {
    try {
      final String? result = await _channel.invokeMethod('convertToGif', {
        'imagePath': imagePath,
      });
      return result;
    } on PlatformException catch (e) {
      print('转换失败: ${e.message}');
      return null;
    }
  }
} 