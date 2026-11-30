"""Compile and exercise the production activation's pre-fetch store lookup."""
import re
import subprocess
import sys
import tempfile
from pathlib import Path

root = Path(__file__).resolve().parents[1]
source = (root / 'apple/ClashClient/Sources/ConfigStore/ProfileActivationCoordinator.swift').read_text()
body = source.split('    private func activateResolved(\n', 1)[1].split('        let publication = try await buildPublishActivate(', 1)[0]
match = re.search(r'        let \(storedAtStart, identityAtStart\).*?\n        }\n', body, re.S)
if match is None:
    raise ValueError('Production activation lookup not found')
lookup = match[0]
alias = re.search(r'^        let profileStore = self\.profileStore$', body, re.M)
before = alias[0] + '\n' if alias and alias.start() < body.index(lookup) else ''
after = alias[0] + '\n' if alias and not before else ''
with tempfile.TemporaryDirectory() as folder:
    probe = Path(folder) / 'Probe.swift'
    binary = Path(folder) / 'probe'
    probe.write_text('''import Foundation
struct Profile { let id: String }
struct ProfileSourceIdentity { init(_ profile: Profile, workingDirectory: String) {} }
struct ProfileStore {
    static func withWriteLock<T>(_ body: () -> T) -> T { body() }
    func load() -> [Profile] { [Profile(id: "stored")] }
}
struct Coordinator {
    let profileStore = ProfileStore()
    func check(_ given: Profile) -> String? {
        let workingDirectory = "", sidecarPath = "", givenSource = false
''' + before + lookup + after + '''        precondition(profileStore.load().count == 1)
        return identityAtStart == nil ? nil : storedAtStart?.id
    }
}
precondition(Coordinator().check(Profile(id: "stored")) == "stored")
precondition(Coordinator().check(Profile(id: "missing")) == nil)
''')
    subprocess.run([sys.argv[1], '-swift-version', '5', str(probe), '-o', str(binary)], check=True)
    subprocess.run([str(binary)], check=True)
print('Activation lookup passed for stored and missing profiles')
