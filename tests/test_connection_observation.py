import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'apple/ClashClient/Sources/ConnectionObservationSource.swift'


class ConnectionObservationContract(unittest.TestCase):
    def test_build_keeps_the_installed_bundle_identifier(self):
        project = (ROOT / 'apple/ClashClient/project.yml').read_text()
        self.assertIn('CLASH_BUNDLE_BASE: io.github.hyy807.clash', project)

    def test_control_session_uses_the_core_socket_when_hello_fails(self):
        command = (ROOT / 'apple/ClashClient/Sources/ClashCommandClient.swift').read_text()
        self.assertIn('using the shared core socket', command)
        self.assertIn('coreVersion: "socket"', command)

    def test_connections_do_not_wait_for_an_absent_diagnostics_owner(self):
        text = ' '.join(SOURCE.read_text().split())
        self.assertIn(
            '!requiresRuntimeIdentification || diagnosticOwnerID == nil '
            '|| runtimeConfirmationState == .confirmedOwner',
            text,
        )


if __name__ == '__main__':
    unittest.main()
