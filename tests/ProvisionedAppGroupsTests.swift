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
        precondition(ClashProvisionedAppGroups.select(hint: nil, provisioned: [replacement, original]) == replacement)
        precondition(ClashProvisionedAppGroups.select(hint: original, provisioned: []) == nil)
        precondition(ClashProvisionedAppGroups.select(hint: original, provisioned: nil) == original)
        precondition(ClashProvisionedAppGroups.select(hint: "$(CLASH_APP_GROUP)", provisioned: ["group.*"]) == nil)
        precondition(ClashProvisionedAppGroups.read(Data("<?xml incomplete".utf8)) == nil)
        let other = "group.com.dev.other"
        let onlyReplacement: (String) -> Bool = { $0 == replacement }
        precondition(ClashProvisionedAppGroups.select(hint: original, provisioned: [original, replacement], canOpen: onlyReplacement) == replacement)
        precondition(ClashProvisionedAppGroups.select(hint: original, provisioned: [replacement, other], canOpen: { _ in true }) == other)
        precondition(ClashProvisionedAppGroups.select(hint: nil, provisioned: [replacement, other], canOpen: onlyReplacement) == replacement)
        // Profile order and Swift Set hash order must not change the shared selection.
        precondition(ClashProvisionedAppGroups.select(hint: nil, provisioned: [other, replacement]) == other)
        precondition(ClashProvisionedAppGroups.select(hint: replacement, provisioned: [replacement, other], canOpen: { _ in true }) == replacement)
        precondition(ClashProvisionedAppGroups.select(hint: original, provisioned: [replacement], canOpen: { _ in false }) == nil)
        precondition(ClashProvisionedAppGroups.select(hint: replacement, provisioned: [], canOpen: onlyReplacement) == nil)
        let five = ["group.57234YHGTV.8FK1", "group.57234YHGTV.VR2oAkX5", "group.57234YHGTV.2mFw", "group.57234YHGTV.nzg", "group.57234YHGTV.iilsxyst"]
        precondition(ClashProvisionedAppGroups.select(hint: nil, provisioned: five) == "group.57234YHGTV.2mFw")
        precondition(ClashProvisionedAppGroups.select(hint: nil, provisioned: five.reversed()) == "group.57234YHGTV.2mFw")
        print("App Group provisioning tests passed")
    }
}
