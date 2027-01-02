"""Cross-process Meter checks. Run with python -I -B -X utf8 test_guard.py."""
from contextlib import chdir
import json
import os
from pathlib import Path
import runpy
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch


class MeterGuardTests(unittest.TestCase):
    def setUp(self):
        tmp = self.enterContext(tempfile.TemporaryDirectory())
        self.enterContext(chdir(tmp))
        self.enterContext(patch.dict(os.environ, HOME=tmp, USERPROFILE=tmp, LOCALAPPDATA=tmp, PATH=tmp))

    def meters(self):
        for name in ('codex-meter', 'antigravity-meter', 'grok-build-meter'):
            repo = Path(__file__).with_name(name)
            os.environ['TERN_PLUGIN_DATA'] = str(Path(os.environ['HOME']) / name)
            guard = runpy.run_path(str(repo / 'guard.py'))['guarded']
            cmd = [sys.executable, '-I', '-B', '-X', 'utf8', str(repo / 'meter.py')]
            yield name, guard, cmd

    def test_concurrent_poll_and_manual_refresh_do_not_launch_another_query(self):
        for name, guard, cmd in self.meters():
            def invoke(*args):
                return json.loads(subprocess.check_output([*cmd, *args], timeout=5))

            def query():
                self.assertTrue(invoke()['pending'])
                self.assertTrue(invoke('refresh')['pending'])
                if name == 'codex-meter':
                    rejected = invoke('redeem', 'invalid')
                    self.assertIn('未执行重置', rejected['error'])
                    self.assertNotIn('pending', rejected)
                return dict(summary='25%', account='private@example.org', target='private-credit')

            self.assertEqual(guard(query)['account'], 'private@example.org')
            result = invoke()
            self.assertEqual(result['summary'], '25%')
            self.assertNotIn('target', result)
            self.assertNotIn(b'private', (Path(os.environ['TERN_PLUGIN_DATA']) / 'refresh.lock').read_bytes())
            self.assertEqual(guard(lambda: dict(summary='40%'), manual=True)['summary'], '40%')
            self.assertEqual(invoke()['summary'], '40%')
            if name == 'codex-meter':
                self.assertEqual(guard(lambda: dict(notice='ok'), redeem=True), {'notice': 'ok'})
                self.assertEqual(guard(lambda: dict(summary='0%'))['summary'], '0%')

    def test_expiry_and_interrupted_writer(self):
        for _, guard, _cmd in self.meters():
            with patch('time.time', return_value=100):
                guard(lambda: dict(summary='25%'))
            with patch('time.time', return_value=115):
                self.assertEqual(guard(lambda: dict(summary='50%'))['summary'], '50%')
            with patch('time.time', return_value=99):
                self.assertEqual(guard(lambda: dict(summary='75%'))['summary'], '75%')
            (Path(os.environ['TERN_PLUGIN_DATA']) / 'refresh.lock').write_bytes(b'{')
            self.assertEqual(guard(lambda: dict(summary='100%'))['summary'], '100%')


if __name__ == '__main__':
    unittest.main()
