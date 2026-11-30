import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
APP = ROOT / 'apple/ClashClient'


class IOSImportContract(unittest.TestCase):
    def test_ios_import_entry_points_use_native_picker(self):
        config = APP / 'Sources/ConfigUI'
        legacy = [p.name for p in config.glob('*.swift') if '.fileImporter(' in p.read_text()]
        self.assertEqual(legacy, [])
        self.assertEqual(sum(p.read_text().count('.clashDocumentImporter(') for p in config.glob('*.swift')), 11)

    def test_app_and_extensions_receive_the_same_signing_group_hint(self):
        targets = yaml.safe_load((APP / 'project.yml').read_text())['targets']
        for name in ['ClashiOS', 'ClashiOSExtension', 'ClashControlsExtension', 'ClashShareExtension']:
            with self.subTest(target=name):
                target = targets[name]
                self.assertEqual(target['info']['properties'].get('ClashAppGroup'), '$(CLASH_APP_GROUP)')
                self.assertEqual(target['entitlements']['properties']['com.apple.security.application-groups'], ['$(CLASH_APP_GROUP)'])

    def test_files_open_as_copies_without_exposing_app_documents(self):
        target = yaml.safe_load((APP / 'project.yml').read_text())['targets']['ClashiOS']
        info = target['info']['properties']
        self.assertFalse(info['LSSupportsOpeningDocumentsInPlace'])
        self.assertFalse(info['UIFileSharingEnabled'])
        self.assertIn('public.yaml', info['CFBundleDocumentTypes'][0]['LSItemContentTypes'])
        self.assertNotIn('INFOPLIST_KEY_UIFileSharingEnabled', target['settings']['configs'].get('Debug', {}))

    def test_share_sheet_accepts_a_file_url_not_only_yaml_uti(self):
        targets = yaml.safe_load((APP / 'project.yml').read_text())['targets']
        rule = targets['ClashShareExtension']['info']['properties']['NSExtension']['NSExtensionAttributes']['NSExtensionActivationRule']
        self.assertIn('public.file-url', rule)
        self.assertIn('public.yaml', rule)


if __name__ == '__main__':
    unittest.main()
