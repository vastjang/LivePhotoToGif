import Photos
import MobileCoreServices
import ImageIO

class LivePhotoConverter {
    static func convertToGif(from livePhoto: PHLivePhoto, completion: @escaping (URL?) -> Void) {
        // 创建临时文件路径
        let temporaryDirectory = FileManager.default.temporaryDirectory
        let gifURL = temporaryDirectory.appendingPathComponent(UUID().uuidString + ".gif")
        
        // 获取Live Photo资源
        PHAssetResource.assetResources(for: livePhoto).forEach { resource in
            if resource.type == .pairedVideo {
                // 创建GIF
                if let videoData = try? Data(contentsOf: resource.url) {
                    createGif(from: videoData, to: gifURL) { success in
                        completion(success ? gifURL : nil)
                    }
                }
            }
        }
    }
    
    private static func createGif(from videoData: Data, to gifURL: URL, completion: @escaping (Bool) -> Void) {
        let options: [String: Any] = [
            kCGImagePropertyGIFDictionary as String: [
                kCGImagePropertyGIFLoopCount as String: 0,
                kCGImagePropertyGIFHasGlobalColorMap as String: true
            ]
        ]
        
        guard let destination = CGImageDestinationCreateWithURL(gifURL as CFURL, kUTTypeGIF, frameCount, options as CFDictionary) else {
            completion(false)
            return
        }
        
        // 设置GIF属性
        let frameProperties: [String: Any] = [
            kCGImagePropertyGIFDictionary as String: [
                kCGImagePropertyGIFDelayTime as String: 0.1
            ]
        ]
        
        // 添加帧
        for frame in frames {
            CGImageDestinationAddImage(destination, frame, frameProperties as CFDictionary)
        }
        
        // 完成GIF创建
        if CGImageDestinationFinalize(destination) {
            completion(true)
        } else {
            completion(false)
        }
    }
} 