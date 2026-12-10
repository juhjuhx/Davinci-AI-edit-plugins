#!/usr/bin/env python3
"""Smart A-Roll: one entry point, MAW first, legacy explicitly selected."""
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
BRIDGE = ROOT / 'integrations/maw-bridge/skills/smart-aroll-maw/scripts/bridge.py'
LEGACY = ROOT / 'api/app.py'
VERSION = '5.0.0-beta.1'
HELP = '''Smart A-Roll 5.0.0-beta.1
  python smart_aroll.py doctor                 Show local prerequisites
  python smart_aroll.py maw download           Fetch pinned upstream asset
  python smart_aroll.py maw install --maw PATH Install Resolve script
  python smart_aroll.py maw launch              Open configured MAW Launcher
  python smart_aroll.py maw new MEDIA [--maw PATH]  Create job
  python smart_aroll.py maw validate JOB OTIO SRT  Validate reviewed cut
  python smart_aroll.py maw --help              All bridge commands
  python smart_aroll.py legacy [ARGS]           Explicit v4 compatibility mode
  python smart_aroll.py --version
'''


def home():
    return Path(os.environ.get('SMART_AROLL_HOME', str(Path.home() / '.smart-aroll-maw')))


def configured_maw():
    try:
        path = Path(json.loads((home() / 'config.json').read_text(encoding='utf-8'))['maw'])
        if not path.exists():
            raise ValueError('MAW path does not exist')
        return path.resolve()
    except (OSError, KeyError, TypeError, ValueError) as exc:
        raise ValueError('Configure MAW using: python smart_aroll.py maw install --maw PATH') from exc


def doctor():
    try:
        maw = str(configured_maw())
    except ValueError:
        maw = None
    return {'version': VERSION, 'python': sys.version.split()[0], 'bridge_present': BRIDGE.is_file(),
            'maw_configured': maw is not None, 'maw_path': maw, 'ffmpeg': shutil.which('ffmpeg'),
            'uv': shutil.which('uv'), 'legacy_source_present': LEGACY.is_file(),
            'real_resolve_verified': False}


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    if not args or args[0] in ('-h', '--help'):
        print(HELP)
        return 0
    if args == ['--version']:
        print(VERSION)
        return 0
    if args == ['doctor']:
        print(json.dumps(doctor(), ensure_ascii=False, indent=2))
        return 0
    if args[0] == 'maw':
        if not BRIDGE.is_file():
            raise ValueError('MAW bridge missing: extract the complete distribution')
        if args[1:] == ['launch']:
            exe = configured_maw()
            command = ['open', str(exe)] if sys.platform == 'darwin' and exe.suffix == '.app' else [str(exe)]
            return subprocess.call(command, cwd=exe.parent)
        return subprocess.call([sys.executable, str(BRIDGE), *(args[1:] or ['--help'])], cwd=ROOT)
    if args[0] == 'legacy':
        if not LEGACY.is_file():
            raise ValueError('Legacy engine is only available in the full repository source')
        return subprocess.call([sys.executable, str(LEGACY), *args[1:]], cwd=ROOT)
    raise ValueError('Unknown command; use --help')


if __name__ == '__main__':
    try:
        sys.exit(main())
    except (ValueError, OSError) as exc:
        print(f'ERROR: {exc}', file=sys.stderr)
        sys.exit(1)
