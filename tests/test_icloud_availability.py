import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class ICloudAvailabilityContract(unittest.TestCase):
    def test_build_keeps_icloud_entitlements_for_the_signer(self):
        project = (ROOT / 'apple/ClashClient/project.yml').read_text()
        self.assertIn('com.apple.developer.icloud-services', project)
        self.assertIn('com.apple.developer.icloud-container-identifiers', project)
        self.assertIn('iCloud.org.mogai.clash', project)
        identifiers = (ROOT / 'apple/ClashClient/Shared/ClashAppIdentifiers.swift').read_text()
        self.assertIn('iCloudContainer = "iCloud.org.mogai.clash"', identifiers)
        workflow = (ROOT / '.github/workflows/ios.yml').read_text()
        self.assertNotIn('--without-ios-icloud', workflow)

    def test_runtime_checks_signed_profile_and_account_before_enabling(self):
        source = (ROOT / 'apple/ClashClient/Sources/ConfigUI/ICloudAutoBackup.swift').read_text()
        self.assertIn('profileEntitlements', source)
        self.assertIn('com.apple.developer.icloud-container-identifiers', source)
        self.assertIn('ubiquityIdentityToken', source)
        self.assertIn('} ?? false', source)
        self.assertIn('CloudKitBackupRecordSink.accountIsAvailable', source)
        sink = (ROOT / 'apple/ClashClientKit/Sources/ClashClientKit/CloudKitBackupRecordSink.swift').read_text()
        self.assertIn('accountStatus()', sink)
        self.assertIn('if !available { self.switchOff() }', source)

    def test_backup_ui_hides_icloud_when_the_signature_lacks_it(self):
        source = (ROOT / 'apple/ClashClient/Sources/ConfigUI/BackupRestoreView.swift').read_text()
        self.assertIn('autoBackup.isAvailable', source)


if __name__ == '__main__':
    unittest.main()
