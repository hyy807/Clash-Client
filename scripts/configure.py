#!/usr/bin/env python3
"""Choose your identifier family, then generate the three-platform Xcode project."""
from pathlib import Path
import argparse
import re
import subprocess
import yaml

ROOT=Path(__file__).resolve().parents[1]

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--bundle-base')
    parser.add_argument('--team')
    group = parser.add_mutually_exclusive_group()
    group.add_argument('--app-group', help='Registered App Group shared by all iOS profiles')
    group.add_argument('--unsigned-ios', action='store_true', help='Leave iOS App Group selection to the re-signer')
    parser.add_argument('--without-ios-icloud', action='store_true')
    parser.add_argument('--skip-macos-cli', action='store_true')
    args=parser.parse_args()
    path=ROOT/'apple/ClashClient/project.yml'
    project=yaml.safe_load(path.read_text());base=project['settings']['base']
    old=base['CLASH_BUNDLE_BASE'];new=args.bundle_base or old
    if not re.fullmatch(r'[A-Za-z0-9]+(?:[.-][A-Za-z0-9]+)+',new):raise ValueError('Invalid bundle base')
    if args.team is not None:
        if not re.fullmatch(r'[A-Z0-9]{10}|',args.team):raise ValueError('Invalid team identifier')
        base['CLASH_DEVELOPMENT_TEAM']=args.team
    base['CLASH_BUNDLE_BASE']=new;project['options']['bundleIdPrefix']=new
    if args.app_group is not None:
        if not re.fullmatch(r'group\.[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*', args.app_group):
            parser.error('App Group must be a registered group.* identifier')
        for target in project['targets'].values():
            if target['platform'] == 'iOS':
                target['settings']['base']['CLASH_APP_GROUP'] = args.app_group
    if args.unsigned_ios:
        for target in project['targets'].values():
            if target['platform'] != 'iOS':
                continue
            target.get('info', {}).get('properties', {}).pop('ClashAppGroup', None)
            target.get('entitlements', {}).get('properties', {}).pop('com.apple.security.application-groups', None)
    if args.without_ios_icloud:
        ios = project['targets']['ClashiOS']
        info = ios['info']['properties']
        info['ClashICloudEnabled'] = False
        info.pop('NSUbiquitousContainers', None)
        entitlements = ios['entitlements']['properties']
        for key in list(entitlements):
            if key.startswith(('com.apple.developer.icloud-', 'com.apple.developer.ubiquity-')):
                del entitlements[key]
    elif 'NSUbiquitousContainers' in project['targets']['ClashiOS']['info']['properties']:
        containers = project['targets']['ClashiOS']['info']['properties']['NSUbiquitousContainers']
        if f'iCloud.{old}' in containers:
            containers[f'iCloud.{new}'] = containers.pop(f'iCloud.{old}')
    # Generated identifier files contain constants only, shared by all targets.
    identifiers=['apple/ClashClient/Shared/ClashAppIdentifiers.swift',
                 'apple/ClashClientKit/Sources/ClashClientKit/ClashClientKitIdentifiers.swift']
    for relative in identifiers:
        p=ROOT/relative;p.write_text(p.read_text().replace(old,new))
    path.write_text(yaml.safe_dump(project,sort_keys=False,allow_unicode=True))
    subprocess.run(['xcodegen','generate','--spec',str(path)],cwd=ROOT,check=True)
    if not args.skip_macos_cli:
        from build_cli import build
        build(new)

if __name__=='__main__':main()
