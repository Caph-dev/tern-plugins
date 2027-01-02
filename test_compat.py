import json
import os
from pathlib import Path
import runpy
import shutil
import subprocess
import sys
import tempfile

root = Path(__file__).resolve().parent
script = root / 'tern-plugin-updater/updater.py'
u = runpy.run_path(str(script))
with tempfile.TemporaryDirectory() as tmp:
    data = Path(tmp)
    os.environ.update(TERN_PLUGIN_DATA=tmp, LOCALAPPDATA=tmp, HOME=tmp, USERPROFILE=tmp)
    args = [sys.executable, '-I', '-B', '-X', 'utf8', str(script), 'disable']
    with (data / 'updater.lock').open('a+b') as lock:
        if os.name == 'nt':
            import msvcrt
            msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            import fcntl
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        assert json.loads(subprocess.check_output(args))['locked']
    assert json.loads(subprocess.check_output(args))['auto'] is False
    for key in u['PLUGINS']:
        repo = root / key
        copy = shutil.copytree(repo, data / key, ignore=shutil.ignore_patterns('.git'))
        expected = u['files'](repo, 'HEAD')
        assert u['local_files'](copy, key) == expected, key
        with (copy / 'window.luau').open('ab') as f:
            f.write(b'-- custom')
        assert u['local_files'](copy, key) != expected
        if not key.endswith('-meter'):
            continue
        if key == 'antigravity-meter':
            name, path = 'AGY', 'agy/bin/agy.exe' if os.name == 'nt' else '.local/bin/agy'
        else:
            name, path = 'OMP', 'Tern/omp/bin/omp.exe' if os.name == 'nt' else 'Library/Application Support/Tern/omp/bin/omp'
        exe = data / path
        assert runpy.run_path(str(repo / 'meter.py'))[name] == name.lower()
        exe.parent.mkdir(parents=True, exist_ok=True)
        exe.touch()
        assert Path(runpy.run_path(str(repo / 'meter.py'))[name]) == exe
        exe.unlink()

    grok = runpy.run_path(str(root / 'grok-build-meter/meter.py'))
    position = grok['account_position']
    user = {'email': 'me@example.org', 'credentialId': 37}
    assert position('1. other@example.org\n2. ME@example.org', user) == '2'
    assert position('1. me@example.org\n2. me@example.org', user) is None
    assert position('1. other@example.org', user) is None
    assert position('3. account-42', {'accountId': 'account-42'}) == '3'

    # No OMP executable: an unavailable plan must not hide or change the quota.
    os.environ['PATH'] = str(data)
    now = 1800000000000
    window = dict(id='1w', durationMs=604800000, resetsAt=now + 3600000)
    pool = dict(id='xai-oauth:credits:1w', window=window, amount={'usedFraction': 0.3})
    bot = dict(id='xai-oauth:product:grokbot:1w', window=window, amount={'usedFraction': 0.1})
    report = dict(provider='xai-oauth', limits=[bot, pool], fetchedAt=now, metadata=user)
    payload = {'reports': [report]}
    result = grok['snapshot'](payload, now, 'xai-oauth')
    assert result['plan'] == '' and result['summary'] == '30%  1h0m'
    assert result['products'] == [{'name': 'Grok Bot', 'percent': '10%'}]
    user['planType'] = 'SuperGrok Plus'
    assert grok['snapshot'](payload, now, 'xai-oauth')['plan'] == 'SuperGrok Plus'
