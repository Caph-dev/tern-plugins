"""Cross-process Meter checks. Run with python -I -B -X utf8 test_guard.py."""
from contextlib import chdir
from datetime import datetime, timezone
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

    def test_display_survives_refresh_and_transient_failure_but_not_signout(self):
        for name, guard, _ in self.meters():
            path = Path(os.environ['TERN_PLUGIN_DATA']) / 'display.json'
            quota = dict(percent='25%', used=.25, tone='muted', resetAt=160000)
            with patch('time.time', return_value=100):
                guard(lambda: dict(quota, account='private@example.org', target='secret', tokens={'total': 10}))
            self.assertEqual(json.loads(path.read_bytes()), quota, name)

            def offline():
                self.assertEqual(json.loads(path.read_bytes()), quota, name)
                return dict(error='timeout')

            with patch('time.time', return_value=120):
                self.assertEqual(guard(offline), {'error': 'timeout'})
                self.assertEqual(json.loads(path.read_bytes()), quota)
                guard(lambda: dict(error='login', signedOut=True), manual=True)
                self.assertFalse(path.exists(), name)

    def test_reset_boundary_bypasses_recent_result(self):
        for name, guard, _ in self.meters():
            path = Path(os.environ['TERN_PLUGIN_DATA']) / 'display.json'
            old = dict(percent='95%', used=.95, tone='error', resetAt=105000)
            new = dict(percent='0%', used=0, tone='muted', resetAt=300000)
            with patch('time.time', return_value=100):
                guard(lambda: old)
            with patch('time.time', return_value=105):
                self.assertEqual(guard(lambda: new), new, name)
                self.assertEqual(json.loads(path.read_bytes()), new)
                if name == 'codex-meter':
                    def reset():
                        self.assertFalse(path.exists())
                        return dict(error='reset not confirmed')
                    guard(reset, redeem=True)
                    self.assertFalse(path.exists())

    def test_omp_missing_usage_is_not_a_logout(self):
        for name, guard, cmd in self.meters():
            if name == 'antigravity-meter':
                continue
            entry = runpy.run_path(cmd[-1])['snapshot' if name == 'codex-meter' else 'main']
            payload = {'reports': [], 'accountsWithoutUsage': [{'provider': 'openai-codex'}, {'provider': 'xai-oauth'}]}
            with patch.dict(entry.__globals__, usage=lambda *_: payload):
                self.assertFalse(guard(entry).get('signedOut'), name)
                payload.clear()
                payload['reports'] = []
                self.assertTrue(guard(entry, manual=True)['signedOut'], name)

    def test_gemini_preview_uses_primary_reset_only(self):
        now = datetime.fromtimestamp(100, timezone.utc)
        primary = dict(id='gemini-5h', window='5h', remaining_fraction=.8,
                       reset_time='1970-01-01T01:00:00Z')
        weekly = dict(id='weekly', window='weekly', remaining_fraction=.5,
                      reset_time='1970-01-02T00:00:00Z')
        payload = {'command': {'data': {'groups': [{'name': 'Gemini Models', 'buckets': [weekly, primary]}]}}}
        for name, guard, cmd in self.meters():
            if name != 'antigravity-meter':
                continue
            snapshot = runpy.run_path(cmd[-1])['snapshot']
            path = Path(os.environ['TERN_PLUGIN_DATA']) / 'display.json'
            def query():
                return snapshot(payload, 'private@example.org', now)
            with patch('time.time', return_value=100):
                guard(query)
                self.assertEqual(json.loads(path.read_bytes())['resetAt'], 3600000)
                del primary['reset_time']
                guard(query, manual=True)
                self.assertFalse(path.exists())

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
