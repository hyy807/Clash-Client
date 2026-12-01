import shutil
import subprocess
import sys
import tempfile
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

    def test_unsigned_export_leaves_app_groups_to_the_signer(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            for relative in (
                'scripts/configure.py', 'apple/ClashClient/project.yml',
                'apple/ClashClient/Shared/ClashAppIdentifiers.swift',
                'apple/ClashClientKit/Sources/ClashClientKit/ClashClientKitIdentifiers.swift',
            ):
                (root / relative).parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(ROOT / relative, root / relative)
            subprocess.run([sys.executable, '-c',
                'import sys, runpy, subprocess; subprocess.run = lambda *a, **kw: None; '
                'sys.argv = ["scripts/configure.py", "--unsigned-ios", "--without-ios-icloud", "--skip-macos-cli"]; '
                'runpy.run_path(sys.argv[0], run_name="__main__")'], cwd=root, check=True, capture_output=True, text=True)
            targets = yaml.safe_load((root / 'apple/ClashClient/project.yml').read_text())['targets']
            for name in ('ClashiOS', 'ClashiOSExtension', 'ClashShareExtension', 'ClashControlsExtension'):
                self.assertNotIn('ClashAppGroup', targets[name]['info']['properties'])
                self.assertNotIn('com.apple.security.application-groups', targets[name]['entitlements']['properties'])
            self.assertIn('packet-tunnel-provider', targets['ClashiOSExtension']['entitlements']['properties']['com.apple.developer.networking.networkextension'])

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
