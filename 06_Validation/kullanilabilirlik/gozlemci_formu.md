# Kullanılabilirlik testi gözlemci formu

RAGMimar, NFR-09, TC-US-01

Her katılımcı için bir form doldurulur. Gerçek ad yazılmaz, katılımcı kodu kullanılır (K1, K2, K3...). Sonuçlar ayrıca `sonuclar.yaml` dosyasına girilir ve `py -3.11 tools/xlsx/kullanilabilirlik.py` ile özetlenir.

Katılımcı kodu: ______ Tarih: __________ Gözlemci: __________ Uygulama sürümü: v1.0

Katılımcının RAG veya yapay zeka deneyimi (yok, az, çok): ______

| Görev | Başlangıç saati | Bitiş saati | Süre (dk:sn) | Tamamladı mı (evet/hayır) | Hata sayısı | Tekrar sayısı | Yardım istedi mi (evet/hayır) | Gözlem ve yorum |
|---|---|---|---|---|---|---|---|---|
| G1 | | | | | | | | |
| G2 | | | | | | | | |
| G3 | | | | | | | | |

Tanımlar:

- Hata: Katılımcının amacına götürmeyen bir işlem yapması, örneğin yanlış düğmeye basması veya yanlış düğümü seçmesi.
- Tekrar: Aynı adımı ikinci kez denemesi, örneğin formu yeniden göndermesi.
- Yardım istedi: Gözlemciye arayüzle ilgili soru sorması. Soru sorulsa bile ipucu verilmez.
- Tamamladı: Görev metnindeki "tamamlandı sayılır" koşulu 10 dakika içinde sağlandı.

Görev sonrası sorulara verilen cevaplar:

1. En çok nerede zorlandınız?
2. Beklediğiniz gibi çalışmayan bir şey oldu mu?
3. Uygulamayı bir arkadaşınıza önerir misiniz? Neden?
