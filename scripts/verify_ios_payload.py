#!/usr/bin/env python3
"""Verify that an unsigned iPhone build contains the expected re-signable targets."""
import plistlib
import sys
from pathlib import Path


def info(bundle):
    return plistlib.loads((bundle / 'Info.plist').read_bytes())


def check(app):
    host = info(app)
    base = host['CFBundleIdentifier']
    if 'ClashAppGroup' in host:
        raise ValueError(f'Unsigned IPA must not preselect an App Group: {app.name}')
    expected = {
        'com.apple.networkextension.packet-tunnel': base + '.extension',
        'com.apple.share-services': base + '.share',
        'com.apple.widgetkit-extension': base + '.controls',
    }
    seen = set()
    for extension in sorted((app / 'PlugIns').glob('*.appex')):
        plist = info(extension)
        point = plist['NSExtension']['NSExtensionPointIdentifier']
        if point not in expected or point in seen:
            raise ValueError(f'Unexpected or duplicate extension: {point}')
        if plist['CFBundleIdentifier'] != expected[point] or 'ClashAppGroup' in plist:
            raise ValueError(f'Bundle ID or App Group mismatch in {extension.name}')
        executable = extension / plist['CFBundleExecutable']
        if not executable.is_file():
            raise ValueError(f'Missing executable: {executable}')
        seen.add(point)
    if seen != set(expected):
        raise ValueError(f'Missing extensions: {set(expected) - seen}')
    if host.get('LSSupportsOpeningDocumentsInPlace') or host.get('UIFileSharingEnabled'):
        raise ValueError('File Sharing and in-place access should be off')
    if not (app / host['CFBundleExecutable']).is_file():
        raise ValueError('App executable missing')
    print(f'{base}: verified app plus {len(seen)} extensions; App Group left to signing')


if __name__ == '__main__':
    check(Path(sys.argv[1]))
