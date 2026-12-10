"""Build deterministic source-only MAW preview distribution."""
import argparse
import hashlib
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[1]
NAME = 'Smart-A-Roll-5.0.0-beta.1-maw-bridge.zip'
FIXED = ('smart_aroll.py', 'launch.bat', 'launch.sh', 'README.md', 'LICENSE', 'NOTICE.md', 'CHANGELOG.md',
         'docs/README.zh-TW.md', 'docs/ARCHITECTURE.md', 'docs/LEGACY.md', 'docs/RELEASE_NOTES.md',
         'scripts/package_preview.py', 'tests_v5/test_launcher.py', 'tests_v5/test_package.py')


def build(root, dest):
    root, dest = Path(root), Path(dest)
    files = [root / name for name in FIXED]
    files += sorted((root / 'docs/assets').glob('*.svg'))
    files += sorted(p for p in (root / 'integrations/maw-bridge').rglob('*')
                    if p.is_file() and p.suffix in ('.py', '.md', '.json', '.txt') and '__pycache__' not in p.parts)
    if not any(p.name == 'bridge.py' for p in files):
        raise ValueError('Missing MAW bridge')
    dest.mkdir(parents=True, exist_ok=True)
    archive = dest / NAME
    with ZipFile(archive, 'w') as z:
        for p in sorted(files):
            if p.is_symlink() or not p.is_file():
                raise ValueError(f'Missing or unsafe input: {p}')
            info = ZipInfo(p.relative_to(root).as_posix(), (2026, 12, 10, 0, 0, 0))
            info.compress_type = ZIP_DEFLATED
            info.external_attr = 0o100644 << 16
            z.writestr(info, p.read_bytes())
    digest = hashlib.sha256(archive.read_bytes()).hexdigest()
    archive.with_suffix('.zip.sha256').write_text(f'{digest}  {NAME}\n', encoding='ascii')
    return archive


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--dest', type=Path, default=ROOT / 'dist')
    args = parser.parse_args()
    print(build(ROOT, args.dest))
