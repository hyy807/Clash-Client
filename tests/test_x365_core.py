import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class X365CorePinTest(unittest.TestCase):
    def test_kernel_pin_is_the_x365_core_fork(self):
        lock = json.loads((ROOT / 'Dependencies.lock.json').read_text())
        kernel = lock['kernel']
        self.assertEqual(kernel['repository'], 'https://github.com/hyy807/Clash.git')
        self.assertEqual(kernel['revision'], '23f6af307d3f7d6136694701bd7eecc8e4bc5249')

    def test_ci_runs_the_core_x365_framing_tests(self):
        workflow = (ROOT / '.github/workflows/ios.yml').read_text()
        self.assertIn('go test ./transport/vless ./common/convert -run X365', workflow)


if __name__ == '__main__':
    unittest.main()
