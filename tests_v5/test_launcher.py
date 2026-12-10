import os
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import smart_aroll


class LauncherTests(unittest.TestCase):
    def test_default_is_help(self):
        result = subprocess.run([sys.executable, str(ROOT / 'smart_aroll.py')], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0)
        self.assertIn('maw', result.stdout)

    def test_passthrough(self):
        with patch('smart_aroll.subprocess.call', return_value=7) as call:
            self.assertEqual(smart_aroll.main(['maw', 'new', 'a b.mp4']), 7)
            self.assertEqual(call.call_args.args[0][-3:], [str(smart_aroll.BRIDGE), 'new', 'a b.mp4'])

    def test_doctor_without_external_programs(self):
        with tempfile.TemporaryDirectory() as temp, patch.dict(os.environ, {'SMART_AROLL_HOME': temp}):
            self.assertFalse(smart_aroll.doctor()['maw_configured'])

    def test_legacy_is_explicit(self):
        with patch('smart_aroll.subprocess.call', return_value=3) as call, patch('smart_aroll.LEGACY', ROOT / 'smart_aroll.py'):
            self.assertEqual(smart_aroll.main(['legacy', '--help']), 3)
            self.assertEqual(call.call_args.args[0][-1], '--help')

    def test_launch_config(self):
        with tempfile.TemporaryDirectory() as temp, patch.dict(os.environ, {'SMART_AROLL_HOME': temp}):
            with self.assertRaises(ValueError):
                smart_aroll.configured_maw()
            exe = Path(temp) / 'MAW'; exe.touch()
            (Path(temp) / 'config.json').write_text(json.dumps({'maw': str(exe)}), encoding='utf-8')
            self.assertTrue(smart_aroll.configured_maw().samefile(exe))
