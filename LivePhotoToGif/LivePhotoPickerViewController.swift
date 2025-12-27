import UIKit
import PhotosUI
import Photos

class LivePhotoPickerViewController: UIViewController {
    private let convertButton: UIButton = {
        let button = UIButton(type: .system)
        button.setTitle("选择Live Photo", for: .normal)
        button.translatesAutoresizingMaskIntoConstraints = false
        return button
    }()
    
    override func viewDidLoad() {
        super.viewDidLoad()
        setupUI()
        checkPhotoLibraryPermission()
    }
    
    private func setupUI() {
        view.backgroundColor = .systemBackground
        view.addSubview(convertButton)
        
        NSLayoutConstraint.activate([
            convertButton.centerXAnchor.constraint(equalTo: view.centerXAnchor),
            convertButton.centerYAnchor.constraint(equalTo: view.centerYAnchor)
        ])
        
        convertButton.addTarget(self, action: #selector(convertButtonTapped), for: .touchUpInside)
    }
    
    private func checkPhotoLibraryPermission() {
        PHPhotoLibrary.requestAuthorization { status in
            DispatchQueue.main.async {
                if status != .authorized {
                    self.showPermissionAlert()
                }
            }
        }
    }
    
    @objc private func convertButtonTapped() {
        let picker = PHPickerViewController(configuration: createPickerConfiguration())
        picker.delegate = self
        present(picker, animated: true)
    }
    
    private func createPickerConfiguration() -> PHPickerConfiguration {
        var config = PHPickerConfiguration()
        config.filter = .any(of: [.livePhotos])
        config.selectionLimit = 1
        return config
    }
    
    private func showPermissionAlert() {
        let alert = UIAlertController(
            title: "需要照片访问权限",
            message: "请在设置中允许访问照片库以选择Live Photos",
            preferredStyle: .alert
        )
        alert.addAction(UIAlertAction(title: "去设置", style: .default) { _ in
            if let url = URL(string: UIApplication.openSettingsURLString) {
                UIApplication.shared.open(url)
            }
        })
        alert.addAction(UIAlertAction(title: "取消", style: .cancel))
        present(alert, animated: true)
    }
}

extension LivePhotoPickerViewController: PHPickerViewControllerDelegate {
    func picker(_ picker: PHPickerViewController, didFinishPicking results: [PHPickerResult]) {
        picker.dismiss(animated: true)
        
        guard let result = results.first else { return }
        
        result.itemProvider.loadObject(ofClass: PHLivePhoto.self) { [weak self] object, error in
            if let livePhoto = object as? PHLivePhoto {
                DispatchQueue.main.async {
                    self?.convertLivePhotoToGif(livePhoto)
                }
            }
        }
    }
    
    private func convertLivePhotoToGif(_ livePhoto: PHLivePhoto) {
        LivePhotoConverter.convertToGif(from: livePhoto) { gifURL in
            DispatchQueue.main.async {
                if let url = gifURL {
                    self.shareGif(at: url)
                } else {
                    self.showError()
                }
            }
        }
    }
    
    private func shareGif(at url: URL) {
        let activityVC = UIActivityViewController(
            activityItems: [url],
            applicationActivities: nil
        )
        present(activityVC, animated: true)
    }
    
    private func showError() {
        let alert = UIAlertController(
            title: "转换失败",
            message: "无法将Live Photo转换为GIF",
            preferredStyle: .alert
        )
        alert.addAction(UIAlertAction(title: "确定", style: .default))
        present(alert, animated: true)
    }
} 