import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
APP = ROOT / 'apple/ClashClient/Sources'


class LatencyPipelineContract(unittest.TestCase):
    def test_deferred_probes_have_a_finite_retry_window(self):
        source = (APP / 'NodesModel.swift').read_text()
        self.assertNotIn('latencyPolicy.deferredRetryWindowNanoseconds = .max', source)

    def test_url_test_waits_for_the_core_request_window(self):
        source = (APP / 'ClashCommandClient.swift').read_text()
        call = re.search(r'boundedCoreCall\(\s*"urltest"\s*,\s*seconds:\s*(\d+)', source)
        self.assertIsNotNone(call)
        if call is None:
            self.fail('urltest boundedCoreCall not found')
        self.assertGreaterEqual(int(call.group(1)), 16)

    def test_latency_button_can_request_control_session_recovery(self):
        source = (ROOT / 'apple/ClashClientUI/Sources/ClashClientUI/Features/Proxies/ClashProxiesSystemList.swift').read_text()
        self.assertNotIn('canTest: snapshot.proxies.isConnected', source)
        command = (APP / 'ClashCommandClient.swift').read_text()
        self.assertIn('guard wantsConnection || tunnelIsUp else { return }', command)
        nodes = (APP / 'NodesModel.swift').read_text()
        self.assertIn('command.reconnectAfterRuntimeChange()', nodes)
        self.assertIn('publishLatencyControlUnavailable', nodes)
        self.assertIn('using the shared core socket', command)
        self.assertIn('coreVersion: "socket"', command)

    def test_cancellation_flushes_pending_results_before_advancing_run_id(self):
        source = (APP / 'NodesModel.swift').read_text()
        body = source.split('    private func cancelLatencyTests(\n', 1)[1]
        flush = body.index('flushLatencyEvents()')
        advance = body.index('latencyRunID &+= 1')
        self.assertLess(flush, advance)


if __name__ == '__main__':
    unittest.main()
