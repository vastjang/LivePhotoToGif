import 'package:flutter/material.dart';
import 'package:image_picker/image_picker.dart';
import 'package:permission_handler/permission_handler.dart';
import 'dart:io';
import 'services/live_photo_converter.dart';

void main() {
  runApp(const MyApp());
}

class MyApp extends StatelessWidget {
  const MyApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'Live Photo to GIF',
      theme: ThemeData(
        primarySwatch: Colors.blue,
        useMaterial3: true,
      ),
      home: const HomeScreen(),
    );
  }
}

class HomeScreen extends StatefulWidget {
  const HomeScreen({super.key});

  @override
  State<HomeScreen> createState() => _HomeScreenState();
}

class _HomeScreenState extends State<HomeScreen> {
  final ImagePicker _picker = ImagePicker();
  File? _selectedImage;
  bool _converting = false;

  Future<void> _checkPermissions() async {
    final status = await Permission.photos.request();
    if (status.isDenied) {
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          const SnackBar(content: Text('需要照片访问权限才能继续')),
        );
      }
    }
  }

  Future<void> _pickImage() async {
    try {
      final XFile? image = await _picker.pickImage(source: ImageSource.gallery);
      if (image != null) {
        setState(() {
          _selectedImage = File(image.path);
        });
        await _convertToGif();
      }
    } catch (e) {
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(content: Text('选择图片失败: $e')),
        );
      }
    }
  }

  Future<void> _convertToGif() async {
    if (_selectedImage == null) return;

    setState(() {
      _converting = true;
    });

    try {
      final String? gifPath = await LivePhotoConverter.convertToGif(_selectedImage!.path);
      if (mounted) {
        if (gifPath != null) {
          ScaffoldMessenger.of(context).showSnackBar(
            const SnackBar(content: Text('GIF 转换完成！')),
          );
        } else {
          throw Exception('转换失败');
        }
      }
    } catch (e) {
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(content: Text('转换失败: $e')),
        );
      }
    } finally {
      setState(() {
        _converting = false;
      });
    }
  }

  @override
  void initState() {
    super.initState();
    _checkPermissions();
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Live Photo to GIF'),
      ),
      body: Center(
        child: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            if (_converting)
              const CircularProgressIndicator()
            else if (_selectedImage != null)
              Image.file(
                _selectedImage!,
                height: 200,
              ),
            const SizedBox(height: 20),
            ElevatedButton(
              onPressed: _converting ? null : _pickImage,
              child: Text(_converting ? '转换中...' : '选择 Live Photo'),
            ),
          ],
        ),
      ),
    );
  }
} 