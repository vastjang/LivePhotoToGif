import Photos
import MobileCoreServices
import ImageIO

@objc class LivePhotoConverter: NSObject {
    @objc func convertToGif(imagePath: String) -> String? {
        guard let asset = fetchPHAsset(for: imagePath) else { return nil }
        
        // 创建临时文件路径
        let temporaryDirectory = FileManager.default.temporaryDirectory
        let gifURL = temporaryDirectory.appendingPathComponent(UUID().uuidString + ".gif")
        
        // 请求Live Photo资源
        let options = PHLivePhotoRequestOptions()
        options.deliveryMode = .highQualityFormat
        
        PHImageManager.default().requestLivePhoto(for: asset,
                                                targetSize: PHImageManagerMaximumSize,
                                                contentMode: .aspectFit,
                                                options: options) { (livePhoto, info) in
            guard let livePhoto = livePhoto else { return }
            
            // 获取视频资源
            PHAssetResource.assetResources(for: livePhoto).forEach { resource in
                if resource.type == .pairedVideo {
                    let options = PHAssetResourceRequestOptions()
                    PHAssetResourceManager.default().requestData(for: resource,
                                                              options: options) { (data) in
                        self.createGif(from: data, to: gifURL)
                    }
                }
            }
        }
        
        return gifURL.path
    }
    
    private func fetchPHAsset(for imagePath: String) -> PHAsset? {
        let fetchOptions = PHFetchOptions()
        fetchOptions.includeHiddenAssets = true
        
        let fetchResult = PHAsset.fetchAssets(withLocalIdentifiers: [imagePath], options: fetchOptions)
        return fetchResult.firstObject
    }
    
    private func createGif(from videoData: Data, to gifURL: URL) {
        guard let source = CGImageSourceCreateWithData(videoData as CFData, nil) else { return }
        
        let frameCount = CGImageSourceGetCount(source)
        let fileProperties: [String: Any] = [
            kCGImagePropertyGIFDictionary as String: [
                kCGImagePropertyGIFLoopCount as String: 0,
                kCGImagePropertyGIFHasGlobalColorMap as String: true
            ]
        ]
        
        guard let destination = CGImageDestinationCreateWithURL(
            gifURL as CFURL,
            kUTTypeGIF,
            frameCount,
            nil
        ) else { return }
        
        let frameProperties: [String: Any] = [
            kCGImagePropertyGIFDictionary as String: [
                kCGImagePropertyGIFDelayTime as String: 0.1
            ]
        ]
        
        CGImageDestinationSetProperties(destination, fileProperties as CFDictionary)
        
        for i in 0..<frameCount {
            if let imageRef = CGImageSourceCreateImageAtIndex(source, i, nil) {
                CGImageDestinationAddImage(destination, imageRef, frameProperties as CFDictionary)
            }
        }
        
        CGImageDestinationFinalize(destination)
    }
} 