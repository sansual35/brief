import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

CLI = Path(__file__).resolve().parents[1] / 'arsiv.py'


class ArsivGelistirmeTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.work = Path(temp.name)
        self.root = self.work / 'arsiv'
        (self.root / 'vakalar').mkdir(parents=True)

    def card(self, ident, text):
        path = self.root / 'vakalar' / ident / 'vaka.md'
        path.parent.mkdir()
        path.write_text(text, encoding='utf-8')
        return path

    def cli(self, *args, root=None):
        return subprocess.run([sys.executable, '-I', str(CLI), '--arsiv', str(root or self.root), *args],
                              capture_output=True, text=True, encoding='utf-8', timeout=8)

    def matches(self, result):
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)

    def test_sonuc_yoksa_bos_json(self):
        self.card('bir', '# Tasarım\n- Alan: tasarım\n')
        self.assertEqual(self.matches(self.cli('ara', 'TASARIM', '--alan', 'video')), [])
        self.assertEqual(self.matches(self.cli('ara', 'olmayan')), [])

    def test_siralama_limiti_baslik_etiket_ozet_govde(self):
        self.card('aa-govde', '# Başka\n\n## Karar\nÇekim planı\n')
        self.card('bb-ozet', '# Başka\n- Özet: Çekim planı\n')
        self.card('cc-etiket', '# Başka\n- Engel: çekim\n')
        self.card('yy-baslik', '# ÇEKİM\n')
        self.card('zz-baslik', '# çekim\n')
        first = self.matches(self.cli('ara', 'CEKIM', '--limit', '1'))
        self.assertEqual([m['id'] for m in first], ['yy-baslik'])
        full = self.matches(self.cli('ara', 'CEKIM', '--limit', '10'))
        self.assertEqual([m['id'] for m in full], ['yy-baslik', 'zz-baslik', 'bb-ozet', 'cc-etiket', 'aa-govde'])

    def test_kaydedilmemis_etiketler_ve_tek_alan(self):
        self.card('ayni-engel', '# Afiş\n- Engel: ürün-belirsiz\n- Alan: tasarım\n')
        self.card('ayni-teslim', '# Reels\n- Teslim: reels\n- Alan: reklam\n')
        self.card('yalniz-alan', '# Reklam\n- Alan: reklam\n')
        results = self.matches(self.cli('benzer', '--engel', 'URUN-BELIRSIZ', '--teslim', 'reels', '--alan', 'reklam'))
        self.assertEqual([m['id'] for m in results], ['ayni-engel', 'ayni-teslim'])
        self.assertEqual(results[0]['eslesen'], {'engel': ['ürün-belirsiz']})
        self.assertEqual(results[1]['eslesen'], {'teslim': ['reels'], 'alan': ['reklam']})
        self.assertEqual(self.matches(self.cli('benzer', '--alan', 'reklam')), [])

    def test_bozuk_kart_limit_ardinda_da_uyarilir_ve_json_korunur(self):
        self.card('a-gecerli', '# Üretim\n- Engel: ürün-belirsiz\n')
        self.card('y-baslik-yok', 'Üretim\n')
        self.card('z-utf8', '# Geçici\n').write_bytes(b'\xff')
        for args in [('ara', 'uretim', '--limit', '1'), ('benzer', '--engel', 'ürün-belirsiz', '--limit', '1')]:
            with self.subTest(args=args):
                result = self.cli(*args)
                self.assertEqual([m['id'] for m in self.matches(result)], ['a-gecerli'])
                self.assertIn('kısmi', result.stderr)
                self.assertIn('y-baslik-yok/vaka.md', result.stderr)
                self.assertIn('z-utf8/vaka.md', result.stderr)

    def test_dogrula_eksik_istege_bagli_alanlari_hata_saymaz(self):
        self.card('eski', '# Eski vaka\n- Alan: bilinmeyen\n- Engel: \n')
        self.assertEqual(self.cli('dogrula').returncode, 0)
        self.card('bos-baslik', '#  \n')
        result = self.cli('dogrula')
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('bos-baslik/vaka.md', result.stderr)

    def test_islem_hatalari(self):
        self.card('var', '# Örnek\n')
        cases = [(('ara', 'örnek', '--limit', '0'), None, '--limit'),
                 (('ara', '...'), None, 'sözcük'),
                 (('dogrula',), self.work / 'yok', 'vakalar/'),
                 (('benzer', 'yok'), None, 'Vaka bulunamadı'),
                 (('benzer', 'var', '--engel', 'onay'), None, 'birlikte'),
                 (('benzer',), None, 'etiket')]
        for args, root, message in cases:
            with self.subTest(args=args):
                result = self.cli(*args, root=root)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn(message, result.stderr)
                self.assertEqual(result.stdout, '')

    def test_sembolik_baglantilardan_dis_veri_okunmaz(self):
        outside = self.work / 'dis'
        outside.mkdir()
        (outside / 'vaka.md').write_text('# DISVERI\n')
        local = self.root / 'vakalar' / 'dosya-linki'
        local.mkdir()
        try:
            (local / 'vaka.md').symlink_to(outside / 'vaka.md')
            (self.root / 'vakalar' / 'dizin-linki').symlink_to(outside, target_is_directory=True)
            alias = self.work / 'yanlis-arsiv'
            alias.mkdir()
            (alias / 'vakalar').symlink_to(outside, target_is_directory=True)
        except (OSError, NotImplementedError) as exc:
            self.skipTest(f'Sembolik bağlantı oluşturulamadı: {exc}')
        self.assertEqual(self.matches(self.cli('ara', 'DISVERI')), [])
        self.assertEqual(self.cli('dogrula').returncode, 0)
        self.assertNotEqual(self.cli('ara', 'DISVERI', root=alias).returncode, 0)

    def test_komutlar_arsivi_degistirmez(self):
        self.card('ornek', '# Ürün\n- Engel: ürün-belirsiz\n')
        (self.root / 'vakalar' / 'ornek' / 'ham-brief.md').write_text('SADECEHAM', encoding='utf-8')
        def snapshot():
            return {p.relative_to(self.root): (p.read_bytes(), p.stat().st_mtime_ns) if p.is_file() else None
                    for p in self.root.rglob('*')}
        before = snapshot()
        self.assertEqual(self.matches(self.cli('ara', 'SADECEHAM')), [])
        self.assertEqual(len(self.matches(self.cli('benzer', '--engel', 'ürün-belirsiz'))), 1)
        self.assertEqual(self.cli('dogrula').returncode, 0)
        self.assertEqual(snapshot(), before)
