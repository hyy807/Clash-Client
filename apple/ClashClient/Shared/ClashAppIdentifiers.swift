import Foundation
 
 
 
 
 
 
 
 

enum ClashAppIdentifiers {
     
    static let base = "org.example.clash"

     
    static let appBundleID = "org.example.clash"

     
    static let macAppBundleID = "org.example.clash"

     
    static let tvAppBundleID = "org.example.clash"

     
    static var packetTunnelExtensionBundleID: String {
#if os(iOS)
        let current = Bundle.main
        let host: Bundle? = current.bundleURL.pathExtension == "appex"
            ? Bundle(url: current.bundleURL.deletingLastPathComponent().deletingLastPathComponent())
            : current
        if let identifier = host?.bundleIdentifier { return identifier + ".extension" }
#endif
        return "org.example.clash.extension"
    }

     
    static let macPacketTunnelExtensionBundleID = "org.example.clash.packet-tunnel"

     
    static let controlsExtensionBundleID = "org.example.clash.controls"

     
    static let shareExtensionBundleID = "org.example.clash.share"

     
    static let tvPacketTunnelExtensionBundleID = "org.example.clash.tvextension"

     
     
     
     
     
     
     
     
    static var appGroup: String {
#if os(iOS)
        return signingAppGroup
#else
        return "group.org.example.clash"
#endif
    }

#if os(iOS)
    private static let signingAppGroup: String = {
        let hint = Bundle.main.object(forInfoDictionaryKey: "ClashAppGroup") as? String
        let groups = Bundle.main.url(forResource: "embedded", withExtension: "mobileprovision")
            .flatMap { try? Data(contentsOf: $0) }
            .flatMap(ClashProvisionedAppGroups.read)
        return ClashProvisionedAppGroups.select(hint: hint, provisioned: groups) {
            FileManager.default.containerURL(forSecurityApplicationGroupIdentifier: $0) != nil
        } ?? ""
    }()
#endif

     
     
     
     
     
     
     
     
     
     
     
     
     
    static var defaultsSuite: String {


        return appGroup
    }



     
    static let iCloudContainer = "iCloud.org.example.clash"

     
    static var backgroundRefreshTask: String {
#if os(iOS)
        if let identifier = Bundle.main.bundleIdentifier { return identifier + ".refresh" }
#endif
        return "org.example.clash.refresh"
    }

    static let keychainService = "org.example.clash.credentials"
}

// Development and Ad Hoc builds carry a CMS envelope containing an XML
// provisioning plist. Use it only as a group-name hint: iOS still enforces
// the executable's signed entitlements when we open the container.
enum ClashProvisionedAppGroups {
    static func read(_ envelope: Data) -> [String]? {
        guard let start = envelope.range(of: Data("<?xml".utf8)),
              let end = envelope.range(of: Data("</plist>".utf8), in: start.upperBound..<envelope.endIndex),
              let profile = (try? PropertyListSerialization.propertyList(
                  from: envelope[start.lowerBound..<end.upperBound], options: [], format: nil
              )) as? [String: Any],
              let entitlements = profile["Entitlements"] as? [String: Any] else { return nil }
        return entitlements["com.apple.security.application-groups"] as? [String] ?? []
    }

    static func select(hint: String?, provisioned: [String]?, canOpen: (String) -> Bool = { _ in true }) -> String? {
        func isGroup(_ value: String) -> Bool {
            value.range(of: #"^group\.[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)*$"#, options: .regularExpression) != nil
        }
        let hint = hint.flatMap { isGroup($0) ? $0 : nil }
        guard let provisioned else { return hint.flatMap { canOpen($0) ? $0 : nil } }
        let groups = Set(provisioned.filter(isGroup))
        if let hint, groups.contains(hint), canOpen(hint) { return hint }
        // Re-signing profiles often authorize several groups. Choose the first
        // accessible group in stable order so every target using that profile
        // resolves the same shared container without an IPA-specific hint.
        return groups.sorted().first(where: canOpen)
    }
}
