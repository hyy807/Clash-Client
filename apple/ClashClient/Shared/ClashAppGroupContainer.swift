import Foundation

 
 
extension ClashAppIdentifiers {
     
     
     
     
     
     
     
     
     
     
     
     
     
     
     
     
     
     
     
     
     
     
     
     
     
     
     
     
     
     
     
    static let appGroupContainer: URL? = {
        guard !appGroup.isEmpty else { return nil }
        let root = FileManager.default
            .containerURL(forSecurityApplicationGroupIdentifier: appGroup)
#if os(tvOS)
        return root?
            .appendingPathComponent("Library", isDirectory: true)
            .appendingPathComponent("Caches", isDirectory: true)
#else
        return root
#endif
    }()
}
