import hashlib
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from package_preview import build


class PackageTests(unittest.TestCase):
    def test_reproducible_and_usable(self):
        with tempfile.TemporaryDirectory() as tmp:
            temp = Path(tmp)
            archive = build(ROOT, temp / 'a')
            second = build(ROOT, temp / 'b')
            self.assertEqual(hashlib.sha256(archive.read_bytes()).hexdigest(), hashlib.sha256(second.read_bytes()).hexdigest())
            with ZipFile(archive) as z:
                self.assertIn('LICENSE', z.namelist())
                self.assertIn('smart_aroll.py', z.namelist())
                self.assertFalse(any(n.startswith(('core/', 'api/', 'ui/')) or n.endswith('.pyc') for n in z.namelist()))
                self.assertIsNone(z.testzip())
                z.extractall(temp / 'extracted')
            result = subprocess.run([sys.executable, str(temp / 'extracted/smart_aroll.py'), 'maw', '--help'], capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn('validate', result.stdout)
