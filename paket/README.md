# Brief Çözücü — Skill paketi

Kurulum için bu `brief-cozucu/` klasörünü bütün içeriğiyle ajanın skill dizinine kopyala. Codex: `~/.agents/skills/` veya proje `.agents/skills/` (`$brief-cozucu`). Claude Code: `~/.claude/skills/` (`/brief-cozucu`). Hermes: etkin profilin `skills/` dizini (`/brief-cozucu`). Kurmadan denemek için bu klasörü aç, ajana “`SKILL.md` dosyasını oku ve şu brief’e uygula” de, altına ham brief’i ekle. İlk teşhis için Python, web veya arşiv gerekmez.

İsteğe bağlı arşiv için Python 3.9+ yeterli. Gerçek arşivini Git dışında tut. Şema `references/arsiv-semasi.md`, boş şablonlar `assets/` altında. Arşiv kökünde `vakalar/<kimlik>/vaka.md` kullan. Örnek komutlar (kökü kendi arşivinle değiştir):

```sh
python3 scripts/arsiv.py --arsiv /yol/arsiv ara "üretim" --alan reklam
python3 scripts/arsiv.py --arsiv /yol/arsiv benzer reels-eksik-urun
python3 scripts/arsiv.py --arsiv /yol/arsiv benzer --engel ürün-belirsiz --teslim reels
python3 scripts/arsiv.py --arsiv /yol/arsiv dogrula
```

Arama, JSON sonuçlarını `stdout`’a; atlanan kart ve kısmi sonuç uyarılarını `stderr`’ye verir. `dogrula`: temiz `0`, bozuk kart `1`, işlem/argüman hatası `2`. Araç salt okunur, sembolik vaka/kart bağlantılarını izlemez. Benzerlik anahtar sözcük ve etiket ortaklığıdır; geçmiş vaka başarısını doğrulamaz. Gerçek brief’i bir bulut modeline göndermeden önce izin durumunu kontrol et.
