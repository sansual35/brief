import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]


class SkillPaketiTest(unittest.TestCase):
    def test_paket_kurulur_ve_cekirdek_talimati_aynen_tasir(self):
        with tempfile.TemporaryDirectory() as folder:
            archive = Path(folder) / 'skill.zip'
            result = subprocess.run([sys.executable, str(ROOT / 'skill-paketi.py'), str(archive)],
                                    capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            with ZipFile(archive) as bundle:
                self.assertEqual(set(bundle.namelist()), {
                    'brief-cozucu/SKILL.md', 'brief-cozucu/scripts/arsiv.py',
                    'brief-cozucu/references/arsiv-semasi.md', 'brief-cozucu/references/is-turleri.md',
                    'brief-cozucu/README.md', 'brief-cozucu/assets/vaka.md', 'brief-cozucu/assets/INDEX.md',
                    'brief-cozucu/LICENSE',
                })
                skill = bundle.read('brief-cozucu/SKILL.md').decode('utf-8')
                self.assertTrue(skill.startswith('---\nname: brief-cozucu\ndescription: '))
                self.assertIn((ROOT / 'BRIEF-COZUCU.md').read_text(encoding='utf-8').strip(), skill)
                self.assertEqual(bundle.read('brief-cozucu/scripts/arsiv.py'), (ROOT / 'arsiv.py').read_bytes())
