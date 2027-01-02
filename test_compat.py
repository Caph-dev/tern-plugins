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
