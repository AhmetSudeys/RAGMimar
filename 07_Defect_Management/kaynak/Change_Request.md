# Değişiklik Talebi

<table class="kunye">
<tr><td>Ders</td><td>Yazılım Doğrulama ve Geçerleme</td></tr>
<tr><td>Proje</td><td>RAGMimar</td></tr>
<tr><td>Hazırlayanlar</td><td>Ahmet Sudeys Soylu, Hakan İslam Özdoğan</td></tr>
<tr><td>Sürüm</td><td>v1.1</td></tr>
<tr><td>Tarih</td><td>8 Aralık 2026</td></tr>
</table>

## 1. Özet

| Alan | Değer |
|---|---|
| CR ID | CR-01 |
| Başlık | Deneme Alanı |
| GitHub kaydı | #29 (change-request) |
| Talep eden | Geliştirici ve QA ekibi: Ahmet Sudeys Soylu, Hakan İslam Özdoğan |
| Onaylayan | İşveren: Malik Enes Alpaslan, Yiğit Kaplan |
| Talep ve onay tarihi | 7 Aralık 2026, onay 16:58 |
| Hedef sürüm | v1.1 |
| Durum | Uygulandı ve test edildi; v1.1'de yayımlandı |

## 2. Talep

Kullanıcı geçerli bir şemayı uygulama içinde deneyebilsin. En fazla 5 doküman, toplamda 10 MB yükler, kendi API anahtarını girer ve "Sistemi Kur"a basar. RAG arka planda kurulur, kullanıcı sohbet ekranında dokümanlarına soru sorar. Cevapla birlikte hangi doküman parçasının kullanıldığı görünür.

## 3. Gerekçe

v1.0'da kullanıcı tasarladığı mimarinin gerçekten çalıştığını görmek için üretilen ZIP'i indirip kendi bilgisayarında kurmak zorundadır. Deneme Alanı, tasarımın ZIP indirmeden ve kurulum yapmadan doğrulanmasını sağlar. Uygulamanın kendi anahtarı hiç kullanılmaz; maliyet kullanıcının kendi anahtarına yansır.

## 4. SRS'te etkilenen ifadeler ve önerilen yeni metin

| SRS bölümü | Mevcut ifade | Önerilen değişiklik |
|---|---|---|
| 2.1 Ürün perspektifi | "Sistem dış bir LLM veya embedding servisine bağlanmaz; üretilen kodun bu servislere bağlanması kullanıcının kendi ortamında gerçekleşir." | "Sistem, Deneme Alanı dışında dış bir LLM veya embedding servisine bağlanmaz. Deneme Alanı'nda yalnızca kullanıcının oturum süresince girdiği anahtarlarla API tabanlı servislere bağlanılır (FR-24-FR-28)." |
| 2.8 Kapsam dışı | "Kullanıcının kendi dokümanlarını sisteme yüklemesi ve indekslemesi." | Madde kaldırılır. Yerine: "Deneme Alanı dışında dokümanların kalıcı olarak saklanması; yerel model içeren şemaların uygulama içinde çalıştırılması." |

Eklenen gereksinimler:

| ID | Gereksinim |
|---|---|
| FR-24 | Deneme Alanı erişimi: Proje GEÇERLİ veya KOD_ÜRETİLDİ durumundaysa ve şema BR-14'ü sağlıyorsa şema editöründe "Deneme Alanı" düğmesi etkin olur. Sağlamıyorsa düğme devre dışıdır ve nedeni gösterilir. |
| FR-25 | Doküman yükleme: Kullanıcı pdf, txt, md, html ve docx biçiminde en fazla 5 dosya, toplam en fazla 10.485.760 bayt yükleyebilir. Seçili yükleyicinin (N1) desteklemediği biçimdeki dosya reddedilir. Sınır aşımında hiçbir dosya işlenmez ve neden gösterilir. |
| FR-26 | API anahtarı girişi: Ekranda, seçili bileşenlerin katalogdaki env_vars listelerinin birleşimi kadar gizli metin alanı çıkar. Hepsi doldurulmadan kurulum başlamaz. |
| FR-27 | Sistemi kurma: "Sistemi Kur" düğmesiyle dokümanlar şemadaki yükleyiciyle okunur, şemadaki chunk_size ve chunk_overlap ile parçalanır, seçili embedding modeliyle vektöre çevrilir ve indekslenir. Ekranda adım adım ilerleme görünür: dosyalar okunuyor, parçalanıyor, vektöre çevriliyor, hazır. Sağlayıcı anahtarı reddederse "API anahtarı geçersiz veya yetkisiz" mesajı gösterilir ve oturum kapanır. |
| FR-28 | Sohbet: Kurulum bitince sohbet ekranı açılır. Kullanıcı 1-1000 karakterlik soru sorar. Sistem şemadaki retriever ile top_k parça getirir, reranker seçiliyse yeniden sıralar, seçili LLM ile cevap üretir. Cevabın altında kullanılan parçalar dosya adı ve kısa alıntıyla gösterilir. |
| BR-14 | Deneme uygunluğu: N3 ve N7'nin dağıtımı api olmalıdır. N6 boş ya da dağıtımı api olmalıdır. N4 yerel bir depo ise deneme sırasında bellek içi FAISS ile çalıştırılır ve ekranda bu belirtilir. N4'ün dağıtımı api ise deneme desteklenmez. |
| BR-15 | Oturum ömrü ve sınırlar: Deneme oturumu 30 dakika işlem yapılmazsa veya "Kapat" ile kapatılırsa anahtarlar, dosyalar ve indeks bellekten silinir. Sunucuda aynı anda en fazla 3 deneme oturumu açık olabilir; aşılırsa "Deneme alanı şu anda dolu, birkaç dakika sonra tekrar deneyin" mesajıyla HTTP 503 döner. Her projede aynı anda en fazla 1 oturum olur. |
| NFR-13 | Anahtar gizliliği: Kullanıcının girdiği API anahtarları yalnızca oturum süresince sunucu belleğinde tutulur. Veritabanında, log dosyalarında, diskte ve hiçbir API yanıtında bulunmaz. Ölçüm: bilinen bir deneme anahtarıyla oturum açılıp kapatıldıktan sonra veritabanı, loglar ve konteyner dosya sistemi bu değer için taranır, 0 eşleşme beklenir. |

Yorum kararı: FR-26'daki anahtar listesi yalnızca N3, N6 ve N7'nin değişkenlerinden oluşur, çünkü yerel N4 denemede bellek içi FAISS'e döner (GELISTIRME.md Y-28).

## 5. Etkilenen modüller

| Modül | Değişiklik | Sorumlu |
|---|---|---|
| M3 Mimari Şema Editörü | Şema editörüne "Deneme Alanı" düğmesi, yeni deneme ekranı ve sohbet | Hakan (P20b) |
| M4 Uyumluluk Doğrulayıcı | Değişmedi; deneme açılırken FR-11 doğrulaması yeniden çalışır | |
| M6 Bileşen Kataloğu | Değişmedi; deneme hattı sınıf yolu, model ve env_vars bilgisini katalogdan okur | |
| Yeni: Deneme Alanı | `app/services/deneme/` (oturumlar, uygunluk, saglayicilar, hat) ve `app/routers/deneme.py` | Ahmet (P20a) |
| Çalıştırma | Backend imajına API tabanlı sağlayıcı paketleri eklendi (torch yok), api tek Uvicorn işçisi; nginx `client_max_body_size` 12m | Ahmet, Hakan |

## 6. Etkilenen ve eklenen testler

| Test | Gereksinim | Seviye |
|---|---|---|
| TC-UT-94 | BR-14, FR-24 | Birim, karar tablosu |
| TC-UT-95 | FR-25 | Birim, BVA |
| TC-UT-96 | BR-15 | Birim, BVA |
| TC-UT-97 | FR-27, FR-28, BR-14 | Birim, EP |
| TC-UT-98 | FR-28, FR-25 | Birim, BVA |
| TC-IT-31 | FR-24-FR-28 | Entegrasyon, uçtan uca oturum |
| TC-IT-32 | FR-24 | Entegrasyon |
| TC-IT-33 | BR-14, FR-24 | Entegrasyon |
| TC-IT-34 | FR-25, FR-26 | Entegrasyon |
| TC-IT-35 | FR-27, NFR-13 | Entegrasyon |
| TC-IT-36 | BR-15 | Entegrasyon |
| TC-SEC-10 | NFR-13 | Güvenlik |
| TC-ST-23 | FR-24-FR-28, BR-15, NFR-13 | Sistem, Playwright, uçtan uca arayüz |
| TC-ST-24 | FR-24, BR-14 | Sistem, Playwright, uygun olmayan şema |

Bütün testler `DENEME_SAGLAYICI=sahte` ile çalışır; gerçek sağlayıcıya istek gitmez. test_cases.yaml, gereksinimler.yaml, Test_Cases.xlsx ve Traceability_Matrix.xlsx güncellendi.

## 7. Risk ve önlemler

| Risk | Olasılık | Etki | Önlem |
|---|---|---|---|
| API anahtarının sızması | 2 | 5 | Anahtar yalnızca oturum süresince bellekte; veritabanına, loga, diske ve yanıta yazılmaz. İstek gövdesi loglanmaz, sağlayıcı hata metinleri iletilmez. TC-SEC-10 ile ölçülür. |
| Sunucu belleğinin dolması | 3 | 3 | En fazla 3 oturum, proje başına 1, 5 dosya ve 10 MB sınırı, 30 dakika boşta kalınca silme. Torch ve yerel model backend imajına girmez. |
| Sağlayıcı hatası veya yavaşlığı | 3 | 2 | Anahtar reddi "API anahtarı geçersiz veya yetkisiz" ile, diğer hatalar 502 ile gösterilir; oturum yeniden kurulabilir. |
| Mevcut davranışın bozulması | 2 | 4 | Yeni kod ayrı modülde; mevcut uç noktalar değişmedi. Regresyon testleri aşağıda. |
| Takvim | 3 | 3 | Backend ve arayüz paralel yazılır; sözleşme GELISTIRME.md 15.3'te sabitlendi. |

## 8. Onay

İşveren 7 Aralık 2026 16:58'de "CR-01 onaylandı." yanıtını verdi.

- Talep mesajı: `07_Defect_Management/kanit/CR-01_talep_mesaji.png`
- Talebin devamı ve onay yanıtı: `07_Defect_Management/kanit/CR-01_onay.png`

<p class="ekran"><img src="../kanit/CR-01_talep_mesaji.png"></p>
<p class="sekil">Şekil 1. Değişiklik talebinin işverene gönderilmesi.</p>

<p class="ekran"><img src="../kanit/CR-01_onay.png"></p>
<p class="sekil">Şekil 2. Talebin devamı ve işverenin onay yanıtı.</p>

## 9. Uygulama özeti ve commit'ler

**Backend (P20a, dal `cr/CR-01-deneme-backend`):**

- Deneme oturumları bellekte tutulur; dakikada bir temizlik, 3 oturum ve proje başına 1 oturum sınırı (BR-15).
- Uygunluk (BR-14, FR-24) ve gerekli anahtar adları (FR-26).
- Deneme hattı: dosyalar bellekten okunur, tiktoken ile parçalanır, bellek içi FAISS, benzerlik, MMR, BM25 veya hybrid retriever, Cohere reranker, OpenAI veya Anthropic LLM (FR-25, FR-27, FR-28).
- Testler için sahte sağlayıcı.
- Uç noktalar ve hata kodları: GELISTIRME.md 6.4 ve 15.3.
- PR #30. Commit'ler:
  - 56aaf75: API tabanlı sağlayıcı paketleri, tek işçi gerekçesi.
  - 4fab113: oturumlar, uygunluk, sağlayıcılar ve RAG hattı.
  - a24a912: uç noktalar ve dakikalık temizlik.
  - 3c4c48e: birim, entegrasyon ve NFR-13 güvenlik testleri.
  - 25ae872: test listesi ve RTM.
  - e3f00d9: değişiklik talebi belgesi ve kılavuz.

**Arayüz (P20b, dal `cr/CR-01-deneme-arayuz`):**

- Şema editöründe "Deneme Alanı" düğmesi. Uygunluk sonucuna göre etkin veya devre dışı; devre dışıysa nedenler, yerel N4'te FAISS bilgisi görünür (FR-24).
- `/p/:token/deneme` sayfası:
  - Dokümanları Yükle: sürükle bırak ya da seçim; biçim, sayı ve boyut ekranda hemen kontrol edilir (FR-25).
  - API Anahtarları: uygunluk yanıtındaki her ad için gizli alan, göster ve gizle düğmesi; anahtar tarayıcıda saklanmaz, gönderilince form temizlenir (FR-26, NFR-13).
  - Sistemi Kur ve adım adım ilerleme; hata ve 503 mesajı, başa dönme (FR-27).
  - Sohbet: 1-1000 karakter sayacı, açılır kapanır "Kaynaklar"; Kapat ve sayfadan çıkışta oturum kapanır; 404'te "Oturum sona erdi, yeniden kurun" (FR-28, BR-15).
  - Cevaplar ve alıntılar metin olarak gösterilir, HTML işlenmez (NFR-07).
- nginx `client_max_body_size` 12m. Compose'a yerel testler için `DENEME_SAGLAYICI` geçişi eklendi; varsayılan gerçek sağlayıcı.
- Playwright testleri: `tests/system/ui/test_deneme_ui.py`. Sahte sağlayıcıyla uçtan uca deneme ve uygun olmayan şemada devre dışı düğme; ekran görüntüleri `05_Dynamic_Testing/kanit/ui/deneme/`. Test case'ler TC-ST-23 ve TC-ST-24.
- PR #31. Commit'ler:
  - 02bb939: tipler ve istek yardımcıları.
  - 6a495bc: editördeki Deneme Alanı düğmesi.
  - 74cf6c7: Deneme Alanı sayfası.
  - cfd3f5e: nginx 12m ve compose geçişi.
  - 226c0ff: Playwright testleri ve ekran görüntüleri.
  - de8d0d5: bu bölümün özeti.

## 10. Regresyon için seçilen mevcut testler

| Test | Gerekçe |
|---|---|
| TC-IT-03 | `/api/p/{belirteç}` altına yeni uç noktalar eklendi; bozuk belirteçte aynı 404 davranışı korunmalı. |
| TC-IT-05 | Şema editörü (P20b) değişiyor; bileşen seçimi ve sürüm oluşturma bozulmamalı. |
| TC-IT-07 | Deneme açılırken doğrulama yeniden çalışır; bulgu ve durum hesabı aynı kalmalı. |
| TC-IT-17 | Kod üretimi ve 409 davranışı yeni hata kodlarından etkilenmemeli. |
| TC-IT-29 | Hata gövdesi biçimi yeni 409, 502 ve 503 kodlarıyla da korunmalı. |
| TC-UT-54 | Erişim logunda belirteç maskeleme yeni yollarda da çalışmalı. |
| TC-SEC-02 | Belirteç veritabanında ve logda bulunmamalı; yeni uç noktalar logları etkilemesin. |
| TC-ST-13, TC-ST-14 | Arayüzde şema editörü ve akış diyagramı tıklamaları (BUG-01) bozulmamalı. |

Bu testlerin v1.0 ve v1.1 sonuçları Regression_Test_Report'ta, gerekçeleriyle birlikte genişletilmiş seçim olarak yer alıyor. Hepsi iki sürümde de Pass.

## 11. Sonuç ve sürüm

| Alan | Değer |
|---|---|
| Uygulama | PR #30 backend, PR #31 arayüz; arayüz daha sonra PR #41 ile yeni tasarıma geçirildi |
| Testler | 14 yeni test case: TC-UT-94 ile TC-UT-98, TC-IT-31 ile TC-IT-36, TC-ST-23, TC-ST-24, TC-SEC-10. v1.1'de hepsi Pass |
| Regresyon | Seçilen mevcut testlerin hepsi v1.0 ve v1.1'de Pass; ayrıntı Regression_Test_Report |
| Bulunan hata | BUG-09: yeni başlatılan sunucuda ilk Deneme Alanı kurulumunun tiktoken indirmesini beklemesi. PR #54 ile düzeltildi, TC-ST-23 ile retest Pass |
| Belge güncellemeleri | Önerilen gereksinim metni bu belgenin 4. bölümünde. gereksinimler.yaml, test_cases.yaml, Test_Cases.xlsx ve Traceability_Matrix.xlsx bu metne göre güncellendi. FR-24 ile FR-28, BR-14, BR-15 ve NFR-13 RTM'de testlerle eşleniyor |
| Sürüm | v1.1 etiketi ve GitHub Release: https://github.com/AhmetSudeys/RAGMimar/releases/tag/v1.1 |
| GitHub kaydı | #29, kapatıldı |

