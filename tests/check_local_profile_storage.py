"""Exercise the actual local storage error translation without device frameworks."""
import subprocess
import sys
import tempfile
from pathlib import Path

root = Path(__file__).resolve().parents[1]
store = (root / 'apple/ClashClient/Sources/ConfigStore/ProfileStore.swift').read_text()
classifier = (root / 'apple/ClashClient/Sources/ConfigStore/ResourceDownloader.swift').read_text()
assert 'message: LocalProfileStorageFailure.message(for: error)' in classifier
with tempfile.TemporaryDirectory() as folder:
    code = Path(folder) / 'main.swift'
    code.write_text(store.split('final class ProfileStore {', 1)[0] + '''
struct ProfileStore {
    enum StoreError: LocalizedError {
        case unreadableStore
        var errorDescription: String? { "existing store untouched" }
    }
}
let denied = NSError(domain: NSCocoaErrorDomain, code: NSFileWriteNoPermissionError)
let missing = NSError(domain: NSCocoaErrorDomain, code: NSFileReadNoSuchFileError)
precondition(LocalProfileStorageFailure.message(for: denied).contains("App Group"))
precondition(LocalProfileStorageFailure.message(for: LocalProfileStorageFailure.sharedContainerUnavailable).contains("iCloud is not required"))
precondition(LocalProfileStorageFailure.message(for: ProfileStore.StoreError.unreadableStore) == "existing store untouched")
precondition(!LocalProfileStorageFailure.message(for: missing).contains("server"))
''')
    subprocess.run([*sys.argv[1:], str(code), '-o', str(code.with_suffix(''))], check=True)
    subprocess.run([str(code.with_suffix(''))], check=True)
print('Local profile storage diagnostics passed')
