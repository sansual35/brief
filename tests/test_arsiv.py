import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

CLI = Path(__file__).resolve().parents[1] / 'arsiv.py'


class ArsivTest(unittest.TestCase):
    def test_yerel_arama_turkce_ve_kategori(self):
        with tempfile.TemporaryDirectory() as work:
            root = Path(work)
            for key, area in [('reels', 'reklam'), ('film', 'video')]:
                folder = root / 'vakalar' / key
                folder.mkdir(parents=True)
                (folder / 'vaka.md').write_text(
                    f'# {key}\n\n- Alan: {area}\n- Teslim: video\n- Amaç: satış\n'
                    '- Engel: ürün-belirsiz\n- Özet: Üretim bekler.\n\n## Karar\nÜretim durur.\n', encoding='utf-8')
            result = subprocess.run(
                [sys.executable, '-I', str(CLI), '--arsiv', str(root), 'ara', 'URETIM', '--alan', 'reklam'],
                text=True, capture_output=True, encoding='utf-8')
            self.assertEqual(result.returncode, 0, result.stderr)
            matches = json.loads(result.stdout)
            self.assertEqual([m['id'] for m in matches], ['reels'])
            self.assertEqual(matches[0]['dosya'], 'vakalar/reels/vaka.md')

        self.assertIn('Üretim bekler.', [m.get('ozet') for m in matches])

    def test_benzer_vaka_engeli_teslimden_agir_basacak_sekilde_eslestirir(self):
        with tempfile.TemporaryDirectory() as work:
            root = Path(work)
            for key, area, deliverable, goal, blocker in [
                ('yeni', 'reklam', 'reels', 'satis', 'urun-belirsiz'),
                ('ayni-engel', 'tasarim', 'afis', 'lansman', 'urun-belirsiz'),
                ('ayni-format', 'reklam', 'reels', 'satis', 'onay'),
                ('ilgisiz', 'editorial', 'yazi', 'bilgilendirme', 'telif'),
            ]:
                folder = root / 'vakalar' / key
                folder.mkdir(parents=True)
                (folder / 'vaka.md').write_text(
                    f'# {key}\n\n- Alan: {area}\n- Teslim: {deliverable}\n'
                    f'- Amaç: {goal}\n- Engel: {blocker}\n', encoding='utf-8')
            result = subprocess.run(
                [sys.executable, '-I', str(CLI), '--arsiv', str(root), 'benzer', 'yeni'],
                text=True, capture_output=True, encoding='utf-8')
            self.assertEqual(result.returncode, 0, result.stderr)
            matches = json.loads(result.stdout)
            self.assertEqual([m['id'] for m in matches], ['ayni-engel', 'ayni-format'])
            self.assertEqual(matches[0]['eslesen'], {'engel': ['urun-belirsiz']})
