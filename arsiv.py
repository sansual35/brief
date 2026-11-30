"""Markdown vaka arşivinde çevrimdışı, salt okunur arama ve doğrulama."""
import argparse
import json
from pathlib import Path
import re
import sys
import unicodedata

FIELDS = {'Alan': 'alan', 'Teslim': 'teslim', 'Amaç': 'amac', 'Engel': 'engel'}
PRIORITY = ('engel', 'amac', 'teslim', 'alan')


def normalize(value):
    value = unicodedata.normalize('NFKD', value.casefold().replace('ı', 'i'))
    return ''.join(ch for ch in value if not unicodedata.combining(ch))


def tags(value):
    return [part.strip() for part in value.split(',') if part.strip()]


def read_case(path, root):
    if not path.is_file():
        raise ValueError('Okunabilir normal bir vaka.md dosyası yok.')
    body = path.read_text(encoding='utf-8')
    lines = body.splitlines()
    if not lines or not lines[0].startswith('# ') or not lines[0][2:].strip():
        raise ValueError('İlk satırda boş olmayan `# Başlık` gerekli.')
    record = {'id': path.parent.name, 'baslik': lines[0][2:].strip(),
              'dosya': path.relative_to(root).as_posix()}
    for line in lines[1:]:
        if line.startswith('## '):
            break
        if not line.startswith('- '):
            continue
        label, separator, value = line[2:].partition(':')
        if separator and label in FIELDS:
            record[FIELDS[label]] = tags(value)
        if separator and label == 'Özet' and value.strip():
            record['ozet'] = value.strip()
    return record, body


def cases(root):
    records, errors = [], []
    cards = root / 'vakalar'
    if cards.is_symlink() or not cards.is_dir():
        raise ValueError('Arşivde gerçek bir vakalar/ klasörü bulunamadı.')
    for folder in sorted(cards.iterdir()):
        if folder.is_symlink() or not folder.is_dir():
            continue
        path = folder / 'vaka.md'
        if path.is_symlink():
            continue
        try:
            records.append(read_case(path, root))
        except UnicodeError:
            errors.append((path.relative_to(root), 'UTF-8 olarak okunamadı.'))
        except OSError as error:
            errors.append((path.relative_to(root), error.strerror or type(error).__name__))
        except ValueError as error:
            errors.append((path.relative_to(root), str(error)))
    return records, errors


def search(records, query, area):
    terms = set(re.findall(r'\w+', normalize(query)))
    if not terms:
        raise ValueError('Aramak için bir sözcük yazın.')
    found = []
    for record, text in records:
        if area and normalize(area) not in {normalize(a) for a in record.get('alan', [])}:
            continue
        text = normalize(text)
        if not all(term in text for term in terms):
            continue
        title = normalize(record['baslik'])
        meta = [record.get('ozet', '')] + [tag for field in PRIORITY for tag in record.get(field, [])]
        meta = [normalize(value) for value in meta]
        order = (-sum(term in title for term in terms),
                 -sum(any(term in value for value in meta) for term in terms))
        found.append((order, record['id'], record))
    return [record for _, _, record in sorted(found)]


def similar(records, case_id, direct):
    catalog = {entry['id']: entry for entry, _ in records}
    if case_id is not None:
        if case_id not in catalog:
            raise ValueError(f'Vaka bulunamadı: {case_id}')
        source = catalog.pop(case_id)
    else:
        source = direct
    wanted = {field: {normalize(value) for value in source.get(field, [])} for field in PRIORITY}
    found = []
    for candidate in catalog.values():
        common = {}
        for field in PRIORITY:
            overlapping = sorted({value for value in candidate.get(field, []) if normalize(value) in wanted[field]})
            if overlapping:
                common[field] = overlapping
        if common.keys() & {'engel', 'amac', 'teslim'}:
            order = tuple(-len({normalize(value) for value in common.get(field, [])}) for field in PRIORITY)
            found.append((order, candidate['id'], {**candidate, 'eslesen': common}))
    return [item for _, _, item in sorted(found)]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--arsiv', type=Path, required=True, help='vakalar/ içeren yerel klasör')
    commands = parser.add_subparsers(dest='komut', required=True)
    query = commands.add_parser('ara', help='Vaka kartlarında sözcük ara')
    query.add_argument('sorgu')
    query.add_argument('--alan')
    related = commands.add_parser('benzer', help='Vaka kimliği veya etiketlerden ortaklık bul')
    related.add_argument('id', nargs='?')
    for field in PRIORITY:
        related.add_argument(f'--{field}', action='append', help='Tekrarlanabilir veya virgüllü etiketler')
    for command in (query, related):
        command.add_argument('--limit', type=int, default=5)
    commands.add_parser('dogrula', help='Arşivdeki kart biçimlerini salt okunur denetle')
    args = parser.parse_args()
    if args.komut != 'dogrula' and args.limit < 1:
        parser.error('--limit en az 1 olmalı.')
    direct = {}
    if args.komut == 'benzer':
        direct = {field: [tag for value in (getattr(args, field) or ()) for tag in tags(value)]
                  for field in PRIORITY}
        if args.id is not None and any(getattr(args, field) is not None for field in PRIORITY):
            parser.error('Vaka kimliği ve etiket seçenekleri birlikte kullanılamaz.')
        if args.id is None and not any(direct.values()):
            parser.error('Vaka kimliği veya en az bir dolu etiket gerekli.')
    try:
        records, errors = cases(args.arsiv)
        if args.komut != 'dogrula' and errors:
            print('Uyarı: Bozuk veya okunamayan kartlar atlandı; sonuçlar kısmi.', file=sys.stderr)
        for path, error in errors:
            print(f'{path.as_posix()!r}: {error}', file=sys.stderr)
        if args.komut == 'dogrula':
            print(f'{len(records)} geçerli kart; {len(errors)} sorunlu kart.')
            return 1 if errors else 0
        matches = (search(records, args.sorgu, args.alan) if args.komut == 'ara'
                   else similar(records, args.id, direct))[:args.limit]
    except (OSError, ValueError) as error:
        parser.error(str(error))
    json.dump(matches, sys.stdout, ensure_ascii=False, indent=2)
    print()
    return 0


if __name__ == '__main__':
    sys.exit(main())
