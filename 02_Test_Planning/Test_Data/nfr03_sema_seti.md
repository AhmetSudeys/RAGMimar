# NFR-03 şema seti seçim kuralları

Bu belge NFR-03, NFR-04 ve NFR-05 testlerinde kullanılan 30 şemanın nasıl seçileceğini tanımlar. Şemalar dosya olarak saklanmaz. Test, seed kataloğundan bu kurallarla şemaları her çalıştırmada aynı biçimde üretir. İlgili test case'ler: TC-UT-70, TC-UT-71, TC-SEC-06. Aynı set `tools/uretilen_paketleri_yaz.py` ile `05_Dynamic_Testing/uretilen_paketler/` altına yazılır ve gitleaks ile taranır.

## Zorunlu koşullar

SRS NFR-03 şunları ister. Set bu koşulların hepsini sağlamadan test başlamaz, test önce seti denetler:

1. Tam olarak 30 farklı şema vardır. İki şema, 7 düğüm seçimi ve 3 parametresi aynıysa farklı sayılmaz.
2. Her düğüm türündeki her aktif bileşen en az bir şemada yer alır.
3. 3 hazır şablon sette vardır: Türkçe – Tamamen Yerel, İngilizce – Bulut API, Minimum – Hızlı Başlangıç.
4. Her şema kendi künyesiyle birlikte `app/services/rules.py` tarafından GEÇERLİ bulunur. GEÇERLİ olmayan şema sete alınmaz.

## Seçim yöntemi

Sıra her zaman aynıdır. Rastgele değer kullanılmaz.

1. Şema 1, 2 ve 3 hazır şablonlardır. Künyeleri:
   - Türkçe – Tamamen Yerel: dil tr, gizlilik yüksek, formatlar pdf ve docx.
   - İngilizce – Bulut API: dil en, gizlilik düşük, format pdf.
   - Minimum – Hızlı Başlangıç: dil en, gizlilik düşük, formatlar txt ve md.
   - Üçünde de doküman sayısı 1000, ortalama sayfa 10.
2. Şema 4-30 için her düğüm türünün aktif bileşenleri ada göre alfabetik sıralanır. Şema `i` için düğüm `N` bileşeni, o listenin `(i - 4) mod liste_uzunluğu` sıradaki elemanıdır. N6 listesinin sonuna "boş" eklenir, böylece N6'nın boş olduğu şemalar da sete girer ve README'de N5'ten N7'ye doğrudan bağlantı denenir.
3. Künye, şemayı GEÇERLİ yapacak biçimde seçilir:
   - Dil: N3, N6 ve N7 bileşenlerinin dil listelerinin hepsinde ortak olan dil. Önce `en`, sonra `multi`, sonra `tr` denenir.
   - Gizlilik: düşük. Böylece api bileşenleri BR-03 bulgusu üretmez. Yerel bileşenlerin hepsi olan şemalarda gizlilik yüksek seçilir.
   - Formatlar: N1 yükleyicisinin desteklediği formatların tamamı.
   - Doküman sayısı 1000, ortalama sayfa 10. Bu değerlerle V her vektör deposunun 0,80 x max_vectors sınırının altında kalır.
4. Parametreler şemaya göre seçilir:
   - chunk_size, N3'ün max_token değerini aşmayacak biçimde şu listeden sırayla seçilir: 100, 256, 512, 1024, 2048. Aşıyorsa listede aşmayan en büyük değer alınır.
   - chunk_overlap, chunk_size'ın onda biri, aşağı yuvarlanır. Her 7. şemada sınır değer olan chunk_size // 2 kullanılır.
   - top_k şu listeden sırayla seçilir: 1, 5, 10, 50. `top_k x chunk_size > 0,75 x context_window` olursa BR-06 Uyarı çıkar; bu durum GEÇERLİ'yi bozmaz ama set Uyarısız tutulur, bu yüzden koşulu sağlayan en büyük değer alınır.
5. BR-05 uyumsuzluğu çıkarsa, örneğin 3072 boyutlu model ile 2000 sınırlı PGVector, N4 listede bir sonraki bileşenle değiştirilir.
6. Bu adımlardan sonra GEÇERLİ olmayan şema kalırsa test başarısız olur ve hangi şemanın hangi kural yüzünden elendiği yazılır. Seçim kuralı sessizce değiştirilmez.

## Kapsam denetimi

Test başında şu tablo hesaplanır ve test çıktısına yazılır: her aktif bileşen için kaç şemada geçtiği. Sıfır olan bileşen varsa test başarısız olur. Katalog değiştiğinde set kendiliğinden yeniden hesaplanır.

## Kontrol edilenler

Her şema için kod üretilir, geçici klasöre yazılır ve şunlar kontrol edilir:

| Kontrol | Araç | Beklenen |
|---|---|---|
| .py dosyalarının derlenmesi | `python -m py_compile` | 30/30 şemada hata yok |
| Sözdizimi ve tanımsız ad | `ruff check --select E9,F63,F7,F82` | 0 bulgu |
| config.yaml | `yaml.safe_load` | Ayrıştırılır, 7 düğüm ve 3 parametre var |
| requirements.txt | Satır satır `ad==sürüm` düzenli ifadesi | Her satır uyar |
| README.md | mermaid bloklarının sayısı | Tam olarak 1 |
| Gizli değer (NFR-04) | Düzenli ifade taraması ve gitleaks | 0 eşleşme |
| Belirlenimcilik (NFR-05) | Şema 1 için 20 üretim, SHA-256 | Bütün özetler aynı |
