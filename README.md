# Brief Çözücü

Ham brief’i, üretime başlama kararı ve uygulanabilir bir ilk adıma çevirir. Arşiv ve web zorunlu değildir. Kurulum istemiyorsan [BRIEF-COZUCU.md](BRIEF-COZUCU.md) içeriğini sohbete yapıştır ve altına ham brief’i ekle. Gizli brief’i bulut sağlayıcısına göndermeden önce kurum iznini kontrol et veya anonimleştir.

## Ajana kur

[Hazır Brief Çözücü skill paketini indir](https://github.com/sansual35/brief/raw/refs/heads/main/indirmeler/brief-cozucu-skill.zip). ZIP’i aç ve `brief-cozucu/` klasörünü bütün içeriğiyle taşı:

- [Codex](https://learn.chatgpt.com/docs/build-skills): `~/.agents/skills/` veya proje `.agents/skills/`. `$brief-cozucu` ile seç. Kurmadan denemek için ZIP’ten çıkan klasörü Codex’te aç ve “`SKILL.md` dosyasını oku, şu ham brief’e uygula” de.
- [Claude Code](https://code.claude.com/docs/en/skills): `~/.claude/skills/` veya proje `.claude/skills/`; `/brief-cozucu`.
- [Hermes Agent](https://hermes-agent.nousresearch.com/docs/user-guide/features/skills): etkin profilin `skills/` klasörü; `hermes skills list` ile kontrol et ve yeni oturumda `/brief-cozucu` ile çağır.

Kaynak kopyada `python3 skill-paketi.py brief-cozucu-skill.zip` paketi üretir; mevcut ZIP’in üstüne yazmaz. Kılavuz yolları hedef ajanların belgelerine dayanır; hepsinde canlı model koşumu yapıldığı anlamına gelmez.

## İsteğe bağlı arşiv

Python 3.9+ dışında bağımlılık yok. Kendi arşivini Git dizini dışında aç; `INDEX.md` ve `vakalar/<kimlik>/vaka.md` kullan. [Şemaya](ornek-arsiv/SEMA.md), boş [kart](ornek-arsiv/sablonlar/vaka.md) ve [indeks](ornek-arsiv/sablonlar/INDEX.md) şablonlarına, [kurmaca örneklere](ornek-arsiv/INDEX.md) bak. Arşiv aracı kart oluşturmaz veya güncellemez.

```sh
python3 arsiv.py --arsiv ornek-arsiv ara "üretim" --alan reklam --limit 5
python3 arsiv.py --arsiv ornek-arsiv benzer reels-eksik-urun
python3 arsiv.py --arsiv ornek-arsiv benzer --engel ürün-belirsiz --teslim reels
python3 arsiv.py --arsiv ornek-arsiv dogrula
```

ZIP’li sürümde araç `scripts/arsiv.py` konumunda. `ara` kart metninde tüm sorgu sözcüklerini alt dize olarak arar, Türkçe büyük/küçük harf ve aksan farkını düşürür. Önce başlıkta, sonra etiket/özette bulunan farklı sorgu sözcüğü sayısına göre sıralar, eşitlikte vaka kimliğini kullanır. Limit sıralamadan sonra uygulanır. `benzer` tam normalize etiket eşleşmelerini **engel → amaç → teslim → alan** sırasıyla ağırlıklandırır. Tek başına alan yetmez. Kimlik ile etiket seçenekleri aynı çağrıda kullanılamaz; etiket seçenekleri tekrarlanabilir veya virgülle ayrılabilir.

- `ara` / `benzer`: sonuçlar `stdout`’da JSON, eşleşme yoksa `[]`. Bozuk veya okunamayan kartlar atlanır; `stderr` hangi kartların atlandığını ve sonucun kısmi olduğunu söyler. Geçerli işlem `0` döner.
- `dogrula`: normal UTF-8 `vaka.md` ve ilk satırdaki boş olmayan `# Başlık` biçimini denetler. Temiz arşiv `0`, sorunlu kart varsa `1`, geçersiz kök/argüman gibi işlem hatası `2`. Dosya bazında sorunlar `stderr`’dedir. Boş ve bilinmeyen isteğe bağlı etiketler hata değildir. Sembolik vaka klasörü/kart dosyası izlenmez; `vakalar/` sembolik bağlantı olamaz.
- Arama çevrimdışı, düz metin ve etiket temelli; eş anlamlı çıkarmaz, ham brief’i taramaz, kanıt linkinin doğruluğunu veya eski sonucun güncelliğini onaylamaz. Seçili vakaların yorumlanması ayrı bir model çalışmasıdır.

## Doğrulama

`python3 -m unittest discover -s tests -v` ile arşiv ve paket testlerini çalıştırabilirsin. Kurmaca değerlendirme dosyasındaki 12 senaryodan 4’ü gerçek modelde dosyadan çalıştırıldı; bu, Codex’te yerleşik skill çağrısının veya tüm senaryoların doğrulandığı anlamına gelmez.

[İş türü kontrol noktaları](references/is-turleri.md) · [McCormack kaynak notu](docs/yontem-mccormack.md) · [Kurmaca değerlendirme senaryoları](tests/SENARYOLAR.md) · [MIT Lisansı](LICENSE)
