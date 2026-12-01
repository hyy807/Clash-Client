import Foundation

@main struct ProvisionedAppGroupsTests {
    static func main() throws {
        let original = "group.io.github.hyy807.clash"
        let replacement = "group.com.dev.shared"
        let key = "com.apple.security.application-groups"
        let plist = try PropertyListSerialization.data(
            fromPropertyList: ["Entitlements": [key: [replacement]]], format: .xml, options: 0
        )
        var envelope = Data([0x30, 0x82, 0x00, 0x01])
        envelope.append(plist)
        envelope.append(contentsOf: [0x00, 0x01])
        let groups = ClashProvisionedAppGroups.read(envelope)
        precondition(groups == [replacement])
        precondition(ClashProvisionedAppGroups.select(hint: original, provisioned: groups) == replacement)
        precondition(ClashProvisionedAppGroups.select(hint: original, provisioned: [replacement, original]) == original)
        precondition(ClashProvisionedAppGroups.select(hint: nil, provisioned: [replacement, original]) == nil)
        precondition(ClashProvisionedAppGroups.select(hint: original, provisioned: []) == nil)
        precondition(ClashProvisionedAppGroups.select(hint: original, provisioned: nil) == original)
        precondition(ClashProvisionedAppGroups.select(hint: "$(CLASH_APP_GROUP)", provisioned: ["group.*"]) == nil)
        precondition(ClashProvisionedAppGroups.read(Data("<?xml incomplete".utf8)) == nil)
        let other = "group.com.dev.other"
        let onlyReplacement: (String) -> Bool = { $0 == replacement }
        precondition(ClashProvisionedAppGroups.select(hint: original, provisioned: [original, replacement], canOpen: onlyReplacement) == replacement)
        precondition(ClashProvisionedAppGroups.select(hint: original, provisioned: [replacement, other], canOpen: { _ in true }) == nil)
        precondition(ClashProvisionedAppGroups.select(hint: replacement, provisioned: [replacement, other], canOpen: { _ in true }) == replacement)
        precondition(ClashProvisionedAppGroups.select(hint: original, provisioned: [replacement], canOpen: { _ in false }) == nil)
        precondition(ClashProvisionedAppGroups.select(hint: replacement, provisioned: [], canOpen: onlyReplacement) == nil)
        print("App Group provisioning tests passed")
    }
}
