class SceneDelegate: UIResponder, UIWindowSceneDelegate {
    var window: UIWindow?

    func scene(_ scene: UIScene, willConnectTo session: UISceneSession, options connectionOptions: UIScene.ConnectionOptions) {
        guard let windowScene = (scene as? UIWindowScene) else { return }
        
        // 创建窗口
        window = UIWindow(windowScene: windowScene)
        
        // 创建视图控制器
        let viewController = LivePhotoPickerViewController()
        
        // 设置为根视图控制器
        window?.rootViewController = viewController
        
        // 显示窗口
        window?.makeKeyAndVisible()
    }
    // ... 其他默认方法保持不变
} 