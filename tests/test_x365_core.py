import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class X365CorePinTest(unittest.TestCase):
    def test_kernel_pin_is_the_x365_core_fork(self):
        lock = json.loads((ROOT / 'Dependencies.lock.json').read_text())
        kernel = lock['kernel']
        self.assertEqual(kernel['repository'], 'https://github.com/hyy807/Clash.git')
        self.assertEqual(kernel['revision'], '81c8757a3772990bdab8ad77892f947a4460f0a0')

    def test_ci_runs_the_core_protocol_tests(self):
        workflow = (ROOT / '.github/workflows/ios.yml').read_text()
        self.assertIn('./transport/onesocks', workflow)
        self.assertIn('./transport/xstream', workflow)
        self.assertIn('./transport/lightxtreme', workflow)
        self.assertIn('X365|OneSocks|XStream|LightXtreme|FastUP', workflow)


if __name__ == '__main__':
    unittest.main()
