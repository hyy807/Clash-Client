import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'apple/ClashClient/Sources/ConnectionObservationSource.swift'


class ConnectionObservationContract(unittest.TestCase):
    def test_connections_do_not_wait_for_an_absent_diagnostics_owner(self):
        text = ' '.join(SOURCE.read_text().split())
        self.assertIn(
            '!requiresRuntimeIdentification || diagnosticOwnerID == nil '
            '|| runtimeConfirmationState == .confirmedOwner',
            text,
        )


if __name__ == '__main__':
    unittest.main()
