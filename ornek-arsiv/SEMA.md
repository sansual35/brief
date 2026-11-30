# Vaka arşivi şeması

Gerçek arşivini Git çalışma ağacının dışında tut. Kök altında `INDEX.md`, isteğe bağlı `konular/` ve `vakalar/<benzersiz-kimlik>/vaka.md` bulunur. `ham-brief.md` isteğe bağlı ve değiştirilmeyen özgün girdidir; saklama izni yoksa ekleme. Dosyaları düz Markdown bağlantılarıyla ilişkilendir. Teşhis, kayıt izni değildir.

**Zorunlu kart biçimi:** `vakalar/` içindeki her doğrudan vaka klasöründe, UTF-8 kodlu normal bir `vaka.md` ve ilk satırda boş olmayan `# Başlık`. `dogrula` bunu denetler. Sembolik vaka klasörleri ve sembolik kart dosyaları izlenmez, denetim kapsamı dışındadır.

**İsteğe bağlı alanlar:** İlk `##` başlıktan önce `- Alan:`, `- Teslim:`, `- Amaç:`, `- Engel:` (birden çok değer virgülle), `- Özet:`. Etiketleri yeniden kullan; yeni veya boş değerler biçim hatası değildir. Engel yoksa alanı boş bırak. Örnekler: `reklam`, `video`, `satış`, `ürün-belirsiz`. Yeni kartlarda şu editoryal alanları kullan:

- `- Oluşturulma: YYYY-AA-GG` — kartın yazıldığı tarih.
- `- Güncellenme: YYYY-AA-GG` — kartın son düzenlenme tarihi, onay/güncellik kanıtı değil.
- `- Sonuç durumu: doğrulanmadı` veya `doğrulandı`. Sonuç ve kanıt yoksa `doğrulanmadı` kullan.
- `- Sonuç kanıtı: [kaynak](goreli-yol-veya-URL)` — doğrulandıysa ekle; kartın içindeki sonuç bölümünde neyi, hangi dönem ve kapsamda kanıtladığını yaz. Salt teslim veya onay linki iş sonucunu kanıtlamaz. Tarih ve doğrulama alanları eski kartlar için zorunlu değildir; CLI kanıta gidip içeriği doğrulamaz.

Kartta karar, kritik boşluk, güvenli ilk adım, alınan yanıt, gerçekten uygulanan iş ve sonuç ayrı dursun. Kayıt/güncelleme açıkça istendiğinde ham metni değiştirmeden kartı ve ilgili dizin bağlantılarını elle güncelle. Arama yalnız kartları tarar. `benzer` engel → amaç → teslim → alan önceliğini kullanır; tek başına alan eşleşmez. Etiketler aramaya yardım eder, başarı veya güncellik göstermez.
