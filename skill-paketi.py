"""Brief Çözücü'nün taşınabilir kaynağından Agent Skills ZIP'i üret."""
import argparse
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

ROOT = Path(__file__).resolve().parent
FRONTMATTER = """---
name: brief-cozucu
description: Kreatif brief'i çöz, engelleri ve ilk adımı belirle.
license: MIT
metadata:
  author: Monokl Notları
---
"""
ARCHIVE_MODE = """
## Yerel arşiv modu (isteğe bağlı)

Kullanıcı açıkça eski vakaları aramak isterse ve bir arşiv klasörü verirse,
[arşiv şemasına](references/arsiv-semasi.md) ve bu skill klasöründeki
`scripts/arsiv.py` aracına başvur. Python 3.9+ ile örnek çağrı:
`python3 <skill-kökü>/scripts/arsiv.py --arsiv <izinli-kök> ara <sorgu>`.
Arama yardımcısı salt okunur ve çevrimdışıdır; yalnız izinli arşivi kullan.
`benzer <vaka-kimliği>` veya `benzer --engel ürün-belirsiz --teslim reels`
ortak etiketleri listeler; ikinci yol kart kaydetmeyi gerektirmez.
`dogrula` kart biçimindeki sorunları raporlar. Karşılaştırma
istenirse yalnız seçili vaka kartlarını aç; arşiv yoksa veya Python erişilemiyorsa
bağlantılı Markdown kartlarını kullanıcıdan iste. Kendiliğinden arşive yazma.
Yalnız arama isteyen kullanıcıya brief çözüm raporu çıkarma.
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('cikti', type=Path, help='Yeni ZIP dosyası')
    args = parser.parse_args()
    source = (ROOT / 'BRIEF-COZUCU.md').read_text(encoding='utf-8').rstrip()
    try:
        with ZipFile(args.cikti, 'x', compression=ZIP_DEFLATED) as archive:
            archive.writestr('brief-cozucu/SKILL.md', FRONTMATTER + '\n' + source + '\n' + ARCHIVE_MODE)
            archive.write(ROOT / 'arsiv.py', 'brief-cozucu/scripts/arsiv.py')
            archive.write(ROOT / 'ornek-arsiv/SEMA.md', 'brief-cozucu/references/arsiv-semasi.md')
            archive.write(ROOT / 'references/is-turleri.md', 'brief-cozucu/references/is-turleri.md')
            archive.write(ROOT / 'paket/README.md', 'brief-cozucu/README.md')
            archive.write(ROOT / 'LICENSE', 'brief-cozucu/LICENSE')
            for name in ('vaka.md', 'INDEX.md'):
                archive.write(ROOT / 'ornek-arsiv' / 'sablonlar' / name, f'brief-cozucu/assets/{name}')
    except OSError as exc:
        parser.error(str(exc))
    print(args.cikti.resolve())


if __name__ == '__main__':
    main()
