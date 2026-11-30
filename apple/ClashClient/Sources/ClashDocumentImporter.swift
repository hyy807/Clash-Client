import SwiftUI
import UniformTypeIdentifiers

#if os(iOS)
import UIKit
#endif

extension View {
    func clashDocumentImporter(
        isPresented: Binding<Bool>,
        allowedContentTypes: [UTType],
        allowsMultipleSelection: Bool,
        onCompletion: @escaping (Result<[URL], Error>) -> Void
    ) -> some View {
#if os(iOS)
        modifier(ClashDocumentImporter(
            isPresented: isPresented, contentTypes: allowedContentTypes,
            allowsMultipleSelection: allowsMultipleSelection, onCompletion: onCompletion
        ))
#else
        fileImporter(isPresented: isPresented, allowedContentTypes: allowedContentTypes,
                     allowsMultipleSelection: allowsMultipleSelection, onCompletion: onCompletion)
#endif
    }

    func clashDocumentImporter(
        isPresented: Binding<Bool>,
        allowedContentTypes: [UTType],
        onCompletion: @escaping (Result<URL, Error>) -> Void
    ) -> some View {
        clashDocumentImporter(isPresented: isPresented, allowedContentTypes: allowedContentTypes,
                              allowsMultipleSelection: false) { result in
            onCompletion(result.flatMap { urls in
                guard let url = urls.first else { return .failure(CocoaError(.fileReadUnknown)) }
                return .success(url)
            })
        }
    }
}

#if os(iOS)
private struct ClashDocumentImporter: ViewModifier {
    @Binding var isPresented: Bool
    let contentTypes: [UTType]
    let allowsMultipleSelection: Bool
    let onCompletion: (Result<[URL], Error>) -> Void
    @State private var pickedURLs: [URL]?

    func body(content: Content) -> some View {
        content.sheet(isPresented: $isPresented, onDismiss: deliverSelection) {
            ClashNativeDocumentPicker(contentTypes: contentTypes, allowsMultipleSelection: allowsMultipleSelection) { urls in
                pickedURLs = urls
                isPresented = false
            }
        }
    }

    private func deliverSelection() {
        guard let urls = pickedURLs else { return }
        pickedURLs = nil
        onCompletion(.success(urls))
    }
}

private struct ClashNativeDocumentPicker: UIViewControllerRepresentable {
    let contentTypes: [UTType]
    let allowsMultipleSelection: Bool
    let onSelection: ([URL]?) -> Void

    func makeUIViewController(context: Context) -> UIDocumentPickerViewController {
        let picker = UIDocumentPickerViewController(forOpeningContentTypes: contentTypes, asCopy: true)
        picker.allowsMultipleSelection = allowsMultipleSelection
        picker.delegate = context.coordinator
        return picker
    }

    func updateUIViewController(_ picker: UIDocumentPickerViewController, context: Context) {
        context.coordinator.onSelection = onSelection
    }

    func makeCoordinator() -> Coordinator { Coordinator(onSelection: onSelection) }

    @MainActor final class Coordinator: NSObject, UIDocumentPickerDelegate {
        var onSelection: ([URL]?) -> Void

        init(onSelection: @escaping ([URL]?) -> Void) { self.onSelection = onSelection }

        func documentPicker(_ controller: UIDocumentPickerViewController, didPickDocumentsAt urls: [URL]) {
            onSelection(urls.isEmpty ? nil : urls)
        }

        func documentPickerWasCancelled(_ controller: UIDocumentPickerViewController) {
            onSelection(nil)
        }
    }
}
#endif
