# Proje talimatları

@GELISTIRME.md

## Çalışırken uyulacak kurallar

- Geliştirilen uygulama RAGMimar'dır. Gereksinimler yalnızca `01_Requirements/RAGMimar_Gelistirdigimiz_Uygulama/` altındaki PDF'lerden okunur. `01_Requirements/EmlakAsistan_Isveren_Belgelerimiz/` klasörü başka bir projeye aittir, okunmaz ve değiştirilmez.
- Bir gereksinimi uygularken SRS'teki ilgili FR, NFR veya BR metnini PDF'ten açıp oku. Sayısal sınırları, mesajları ve durum kodlarını birebir uygula.
- SRS'te olmayan özellik ekleme. GELISTIRME.md bölüm 15'teki Deneme Alanı (CR-01) yalnızca kullanıcı açıkça CR-01 görevini verdiğinde ve cr/CR-01 ile başlayan bir dalda uygulanır. Belirsizlik varsa GELISTIRME.md bölüm 9'daki yorum kararlarına bak, orada da yoksa kullanıcıya sor.
- Sana verilen görevin dışındaki klasörlere dokunma. Diğer ekip üyesinin alanındaki dosyalarda değişiklik gerekiyorsa bunu sonunda kullanıcıya söyle.
- İşi küçük ve anlamlı commit'lere böl. Commit mesajları kısa Türkçe cümleler olsun. `main` dalına asla doğrudan commit atma ve push etme. Kullanıcı isterse çalışılan dalı push edebilir, PR açabilir, kontrol edilen PR'ın dalına düzeltme commit'i gönderebilirsin. PR birleştirmeyi yalnızca kullanıcı açıkça isterse yap.
- Her görevin sonunda testleri ve lint'i çalıştır, sonucu dürüstçe bildir. Başarısız testi gizleme, test sonucu uydurma.
- Belgeleri GELISTIRME.md bölüm 13'teki kurallarla yaz.
- Görev bitince kullanıcıya şunları özetle: ne yapıldı, hangi dosyalar değişti, hangi testler çalıştı ve sonuçları, sunumda bu kodu anlatırken bilinmesi gereken 3-5 nokta.
