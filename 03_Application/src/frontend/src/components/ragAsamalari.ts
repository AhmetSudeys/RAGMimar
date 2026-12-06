import type { DugumId } from '../types'

export interface RagAsamasi {
  id: DugumId
  ad: string
  opsiyonel: boolean
  amac: string
  girdi: string
  cikti: string
}

// Giriş ekranındaki açıklama paneli (FR-07, AC-13.1). Adlar SRS 2.7 ile aynıdır.
export const RAG_ASAMALARI: RagAsamasi[] = [
  {
    id: 'N1',
    ad: 'Doküman Yükleyici',
    opsiyonel: false,
    amac: 'Kurumunuzdaki PDF, Word, HTML veya metin dosyalarını açar ve içlerindeki yazıyı okur. Sistemin bildiği her şey bu dokümanlardan gelir.',
    girdi: 'Bir klasördeki doküman dosyaları.',
    cikti: 'Her dosyanın düz metni ve dosya adı gibi kaynak bilgisi.',
  },
  {
    id: 'N2',
    ad: 'Parçalayıcı',
    opsiyonel: false,
    amac: 'Uzun metni, birkaç paragraf uzunluğunda küçük parçalara böler. Soru geldiğinde bütün doküman yerine yalnızca ilgili parçalar kullanılır. Parçaların bir kısmı üst üste biner, böylece bir cümle iki parçanın arasında kaybolmaz.',
    girdi: 'Doküman Yükleyiciden gelen düz metin.',
    cikti: 'Belirli uzunlukta metin parçaları.',
  },
  {
    id: 'N3',
    ad: 'Embedding Modeli',
    opsiyonel: false,
    amac: 'Her metin parçasını, anlamını temsil eden bir sayı dizisine, yani vektöre çevirir. Anlamca yakın metinlerin vektörleri de birbirine yakın olur. Aynı model kullanıcının sorusunu da vektöre çevirir.',
    girdi: 'Metin parçaları veya kullanıcının sorusu.',
    cikti: 'Her metin için bir vektör.',
  },
  {
    id: 'N4',
    ad: 'Vektör Deposu',
    opsiyonel: false,
    amac: 'Parçaların vektörlerini, parçaların kendisiyle birlikte saklayan özel bir veritabanıdır. Bir soru vektörü geldiğinde ona en yakın vektörleri hızlıca bulur. Kaç parça saklanabileceği ve vektör boyutu seçilen depoya göre sınırlıdır.',
    girdi: 'İndekslemede parça vektörleri, sorgulamada soru vektörü.',
    cikti: 'Soruya anlamca en yakın parçalar.',
  },
  {
    id: 'N5',
    ad: 'Retriever',
    opsiyonel: false,
    amac: 'Soru için hangi parçaların getirileceğine karar verir. Anlam benzerliğine, kelime eşleşmesine veya ikisine birlikte bakabilir. Kaç parça getirileceği top_k ayarıyla belirlenir.',
    girdi: 'Kullanıcının sorusu ve Vektör Deposu.',
    cikti: 'Soruyla en ilgili top_k sayıda parça.',
  },
  {
    id: 'N6',
    ad: 'Reranker',
    opsiyonel: true,
    amac: 'Getirilen parçaları soruyla tek tek karşılaştırıp yeniden sıralar ve en ilgili olanları öne alır. Kullanılması zorunlu değildir, ama cevabın doğruluğunu artırabilir.',
    girdi: 'Retrieverın getirdiği parçalar ve soru.',
    cikti: 'İlgiye göre yeniden sıralanmış parçalar.',
  },
  {
    id: 'N7',
    ad: 'Üretici LLM',
    opsiyonel: false,
    amac: 'Büyük dil modelidir. Soruyu ve getirilen parçaları birlikte okur ve bu parçalara dayanarak kullanıcıya doğal dilde bir cevap yazar. Böylece cevap modelin genel bilgisinden değil, sizin dokümanlarınızdan gelir.',
    girdi: 'Kullanıcının sorusu ve seçilen parçalar.',
    cikti: 'Dokümanlara dayanan cevap metni.',
  },
]
