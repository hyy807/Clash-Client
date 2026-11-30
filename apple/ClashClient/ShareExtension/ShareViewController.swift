import SwiftUI
import UniformTypeIdentifiers
import UIKit

private enum ShareImportSymbol: String {
    case document = "doc.badge.plus"
}

private enum ShareImportError: LocalizedError {
    case missingYAML
    case signingGroupUnavailable

    var errorDescription: String? {
        switch self {
        case .missingYAML: return "The shared item does not contain a YAML configuration."
        case .signingGroupUnavailable:
            return "The signing profile must grant the same App Group to Clash and its Share Extension."
        }
    }
}

final class ShareViewController: UIViewController {
    override func viewDidLoad() {
        super.viewDidLoad()
        view.backgroundColor = .systemGroupedBackground
        preferredContentSize = CGSize(width: 0, height: 330)

        let content = ShareImportView(
            importAction: { [weak self] in try await self?.importConfiguration() },
            cancelAction: { [weak self] in self?.cancel() }
        )
        let hosting = UIHostingController(rootView: content)
        addChild(hosting)
        hosting.view.translatesAutoresizingMaskIntoConstraints = false
        view.addSubview(hosting.view)
        NSLayoutConstraint.activate([
            hosting.view.leadingAnchor.constraint(equalTo: view.leadingAnchor),
            hosting.view.trailingAnchor.constraint(equalTo: view.trailingAnchor),
            hosting.view.topAnchor.constraint(equalTo: view.topAnchor),
            hosting.view.bottomAnchor.constraint(equalTo: view.bottomAnchor),
        ])
        hosting.didMove(toParent: self)
    }

    private func importConfiguration() async throws {
        guard let inbox = ProfileShareInbox() else { throw ShareImportError.signingGroupUnavailable }
        try await enqueueYAMLFile(into: inbox)
        extensionContext?.completeRequest(returningItems: nil)
    }

     
     
     
     
    private func enqueueYAMLFile(into inbox: ProfileShareInbox) async throws {
        let providers = (extensionContext?.inputItems as? [NSExtensionItem] ?? [])
            .flatMap { $0.attachments ?? [] }
        let file = providers.first { $0.hasItemConformingToTypeIdentifier(UTType.fileURL.identifier) }
        if let yaml = providers.first(where: { $0.hasItemConformingToTypeIdentifier(UTType.yaml.identifier) }) {
            do {
                try await enqueueTypedYAML(yaml, into: inbox)
                return
            } catch {
                guard file != nil else { throw error }
            }
        }
        guard let file else { throw ShareImportError.missingYAML }
        try await withCheckedThrowingContinuation { (continuation: CheckedContinuation<Void, Error>) in
            file.loadItem(forTypeIdentifier: UTType.fileURL.identifier, options: nil) { item, error in
                continuation.resume(with: Result {
                    if let error { throw error }
                    let url = (item as? URL) ?? (item as? Data).flatMap { URL(dataRepresentation: $0, relativeTo: nil) }
                    guard let url, url.isFileURL, ["yaml", "yml"].contains(url.pathExtension.lowercased())
                    else { throw ShareImportError.missingYAML }
                    let scoped = url.startAccessingSecurityScopedResource()
                    defer { if scoped { url.stopAccessingSecurityScopedResource() } }
                    var coordinationError: NSError?
                    var result: Result<Void, Error> = .failure(ShareImportError.missingYAML)
                    NSFileCoordinator().coordinate(readingItemAt: url, options: [], error: &coordinationError) { readableURL in
                        result = Result { try inbox.enqueue(fileAt: readableURL) }
                    }
                    if let coordinationError { throw coordinationError }
                    try result.get()
                })
            }
        }
    }

    private func enqueueTypedYAML(_ provider: NSItemProvider, into inbox: ProfileShareInbox) async throws {
        try await withCheckedThrowingContinuation { (continuation: CheckedContinuation<Void, Error>) in
            provider.loadFileRepresentation(forTypeIdentifier: UTType.yaml.identifier) { url, error in
                continuation.resume(with: Result {
                    if let error { throw error }
                    guard let url else { throw ShareImportError.missingYAML }
                    try inbox.enqueue(fileAt: url)
                })
            }
        }
    }

    private func cancel() {
        extensionContext?.cancelRequest(withError: CocoaError(.userCancelled))
    }
}

private struct ShareImportView: View {
    let importAction: () async throws -> Void
    let cancelAction: () -> Void

    @State private var isWorking = false
    @State private var errorMessage = ""

    var body: some View {
        NavigationView {
            VStack(spacing: 20) {
                Image(systemName: ShareImportSymbol.document.rawValue)
                    .font(.system(size: 40, weight: .semibold))
                    .foregroundStyle(.tint)
                    .accessibilityHidden(true)
                Text("Import Configuration")
                    .font(.title2.weight(.semibold))
                Text("Clash will copy this YAML into protected storage and validate it with Mihomo the next time the app opens.")
                    .font(.subheadline)
                    .foregroundStyle(.secondary)
                    .multilineTextAlignment(.center)
                if !errorMessage.isEmpty {
                    Text(errorMessage)
                        .font(.footnote)
                        .foregroundStyle(.red)
                        .multilineTextAlignment(.center)
                }
                Spacer(minLength: 0)
            }
            .padding(24)
            .navigationTitle("Clash")
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .cancellationAction) {
                    Button("Cancel", action: cancelAction)
                        .disabled(isWorking)
                }
                ToolbarItem(placement: .confirmationAction) {
                    Button("Import", action: startImport)
                        .disabled(isWorking)
                }
            }
        }
        .navigationViewStyle(.stack)
    }

    private func startImport() {
        isWorking = true
        errorMessage = ""
        Task { @MainActor in
            do {
                try await importAction()
            } catch {
                errorMessage = error.localizedDescription
                isWorking = false
            }
        }
    }
}
