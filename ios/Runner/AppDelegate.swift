import UIKit
import Flutter

@UIApplicationMain
@objc class AppDelegate: FlutterAppDelegate {
    override func application(
        _ application: UIApplication,
        didFinishLaunchingWithOptions launchOptions: [UIApplication.LaunchOptionsKey: Any]?
    ) -> Bool {
        let controller : FlutterViewController = window?.rootViewController as! FlutterViewController
        let channel = FlutterMethodChannel(name: "live_photo_to_gif",
                                         binaryMessenger: controller.binaryMessenger)
        
        let converter = LivePhotoConverter()
        
        channel.setMethodCallHandler({
            (call: FlutterMethodCall, result: @escaping FlutterResult) -> Void in
            if call.method == "convertToGif" {
                guard let args = call.arguments as? [String: Any],
                      let imagePath = args["imagePath"] as? String else {
                    result(FlutterError(code: "INVALID_ARGUMENTS",
                                      message: "Missing or invalid arguments",
                                      details: nil))
                    return
                }
                
                if let gifPath = converter.convertToGif(imagePath: imagePath) {
                    result(gifPath)
                } else {
                    result(FlutterError(code: "CONVERSION_FAILED",
                                      message: "Failed to convert Live Photo to GIF",
                                      details: nil))
                }
            } else {
                result(FlutterMethodNotImplemented)
            }
        })
        
        GeneratedPluginRegistrant.register(with: self)
        return super.application(application, didFinishLaunchingWithOptions: launchOptions)
    }
} 