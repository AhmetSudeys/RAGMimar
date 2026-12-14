import { useCallback, useEffect, useRef, useState, type DragEvent, type FormEvent } from 'react'
import { Link, useNavigate, useParams } from 'react-router-dom'
import { ApiError, denemeBaslat, denemeKapat, hataMesaji, istek } from '../api/client'
import { HataListesi } from '../components/HataListesi'
import type { DenemeCevap, DenemeOturumu, DenemeUygunluk, HataDetayi } from '../types'
import { ProjeBulunamadi } from './ProjeBulunamadi'

// FR-25 ve GELISTIRME.md 15.3; son kontrol API'dedir.
const EN_FAZLA_DOSYA = 5
const EN_FAZLA_BAYT = 10_485_760
const UZANTILAR = ['.pdf', '.txt', '.md', '.html', '.docx']
const ADIMLAR = ['dosyalar okunuyor', 'parçalanıyor', 'vektöre çevriliyor', 'hazır']
const DOLU_MESAJI = 'Deneme alanı şu anda dolu, birkaç dakika sonra tekrar deneyin'
const OTURUM_BITTI = 'Oturum sona erdi, yeniden kurun'
const SORU_EN_FAZLA = 1000

type Hata = { mesaj: string; detaylar: HataDetayi[] }
type Mesaj = { soru: string; cevap?: DenemeCevap; hata?: string }

function boyutYaz(bayt: number): string {
  return bayt < 1024 * 1024 ? `${Math.ceil(bayt / 1024)} KB` : `${(bayt / 1024 / 1024).toFixed(1).replace('.', ',')} MB`
}

/** İstemcideki ilk kontrol: biçim, dosya sayısı ve toplam boyut. */
function dosyaHatalari(dosyalar: File[]): string[] {
  const hatalar: string[] = []
  if (dosyalar.length > EN_FAZLA_DOSYA) hatalar.push(`En fazla ${EN_FAZLA_DOSYA} dosya yüklenebilir.`)
  if (dosyalar.reduce((t, d) => t + d.size, 0) > EN_FAZLA_BAYT)
    hatalar.push('Dosyaların toplam boyutu en fazla 10 MB (10.485.760 bayt) olabilir.')
  for (const d of dosyalar) {
    if (!UZANTILAR.some((u) => d.name.toLowerCase().endsWith(u)))
      hatalar.push(`'${d.name}' desteklenmeyen bir biçimde. İzin verilenler: pdf, txt, md, html, docx.`)
  }
  return hatalar
}

/** /p/:token/deneme: Dokümanları Yükle, API Anahtarları, Sistemi Kur ve sohbet (FR-25-FR-28, BR-15). */
export function DenemeAlani() {
  const { token = '' } = useParams()
  const navigate = useNavigate()
  const yol = `/api/p/${encodeURIComponent(token)}/deneme`
  const [uygunluk, setUygunluk] = useState<DenemeUygunluk | null>(null)
  const [bulunamadi, setBulunamadi] = useState(false)
  const [dosyalar, setDosyalar] = useState<File[]>([])
  const [anahtarlar, setAnahtarlar] = useState<Record<string, string>>({})
  const [goster, setGoster] = useState<Record<string, boolean>>({})
  const [openrouter, setOpenrouter] = useState(false)
  const [oturum, setOturum] = useState<DenemeOturumu | null>(null)
  const [hata, setHata] = useState<Hata | null>(null)
  const [mesgul, setMesgul] = useState(false)
  const [mesajlar, setMesajlar] = useState<Mesaj[]>([])
  const [soru, setSoru] = useState('')
  const [suruklen, setSuruklen] = useState(false)
  const oturumRef = useRef<string | null>(null)

  useEffect(() => {
    istek<DenemeUygunluk>(`${yol}/uygunluk`)
      .then(setUygunluk)
      .catch((e: unknown) => {
        if (e instanceof ApiError && e.status === 404) setBulunamadi(true)
        else setHata({ mesaj: hataMesaji(e), detaylar: [] })
      })
  }, [yol])

  // Sayfadan çıkılırken (yönlendirme veya sekme kapanması) oturum kapatılır.
  useEffect(() => {
    const kapat = () => {
      if (oturumRef.current) denemeKapat(`${yol}/${oturumRef.current}`)
    }
    window.addEventListener('pagehide', kapat)
    return () => {
      window.removeEventListener('pagehide', kapat)
      kapat()
    }
  }, [yol])

  const oturumBitti = useCallback(() => {
    oturumRef.current = null
    setOturum(null)
    setHata({ mesaj: OTURUM_BITTI, detaylar: [] })
  }, [])

  // Kurulum sürerken durum saniyede bir sorulur.
  useEffect(() => {
    if (!oturum || oturum.durum !== 'HAZIRLANIYOR') return
    const zamanlayici = window.setInterval(() => {
      istek<DenemeOturumu>(`${yol}/${oturum.oturum}`)
        .then(setOturum)
        .catch((e: unknown) => (e instanceof ApiError && e.status === 404 ? oturumBitti() : undefined))
    }, 1000)
    return () => window.clearInterval(zamanlayici)
  }, [oturum, yol, oturumBitti])

  if (bulunamadi) return <ProjeBulunamadi />

  const istemciHatalari = dosyaHatalari(dosyalar)
  const istenenAnahtarlar = (openrouter ? uygunluk?.openrouter_anahtarlari : uygunluk?.gerekli_anahtarlar) ?? []
  const eksikAnahtar = istenenAnahtarlar.some((a) => !anahtarlar[a]?.trim())
  const kurulabilir = !!uygunluk?.uygun && dosyalar.length > 0 && istemciHatalari.length === 0 && !eksikAnahtar

  function dosyaEkle(yeni: FileList | null) {
    if (!yeni) return
    // FileList canlıdır; input sıfırlanınca boşalır. Bu yüzden state güncellenmeden önce diziye kopyalanır.
    const eklenen = Array.from(yeni)
    setDosyalar((eski) => [...eski, ...eklenen])
  }

  function birak(e: DragEvent<HTMLDivElement>) {
    e.preventDefault()
    setSuruklen(false)
    dosyaEkle(e.dataTransfer.files)
  }

  async function sistemiKur(e: FormEvent) {
    e.preventDefault()
    setHata(null)
    setMesgul(true)
    const gonderilecek = Object.fromEntries(istenenAnahtarlar.map((ad) => [ad, anahtarlar[ad] ?? '']))
    setAnahtarlar({}) // anahtarlar formda tutulmaz
    try {
      const acilan = await denemeBaslat<DenemeOturumu>(yol, dosyalar, gonderilecek)
      oturumRef.current = acilan.oturum
      setOturum(acilan)
      setMesajlar([])
    } catch (h) {
      const dolu = h instanceof ApiError && h.status === 503
      setHata({ mesaj: dolu ? DOLU_MESAJI : hataMesaji(h), detaylar: h instanceof ApiError && !dolu ? h.details : [] })
    } finally {
      setMesgul(false)
    }
  }

  function basaDon() {
    if (oturumRef.current) denemeKapat(`${yol}/${oturumRef.current}`)
    oturumRef.current = null
    setOturum(null)
    setHata(null)
  }

  async function sor(e: FormEvent) {
    e.preventDefault()
    if (!oturum) return
    const metin = soru.trim()
    setSoru('')
    setMesajlar((m) => [...m, { soru: metin }])
    setMesgul(true)
    try {
      const cevap = await istek<DenemeCevap>(`${yol}/${oturum.oturum}/soru`, { method: 'POST', body: { soru: metin } })
      setMesajlar((m) => m.map((x, i) => (i === m.length - 1 ? { ...x, cevap } : x)))
    } catch (h) {
      if (h instanceof ApiError && h.status === 404) oturumBitti()
      else setMesajlar((m) => m.map((x, i) => (i === m.length - 1 ? { ...x, hata: hataMesaji(h) } : x)))
    } finally {
      setMesgul(false)
    }
  }

  function kapat() {
    if (oturumRef.current) denemeKapat(`${yol}/${oturumRef.current}`)
    oturumRef.current = null
    navigate(`/p/${token}`)
  }

  const asama = !oturum ? 'hazirlik' : oturum.durum === 'HAZIR' ? 'sohbet' : oturum.durum === 'HATA' ? 'hata' : 'kurulum'
  const adimSirasi = oturum?.adim ? ADIMLAR.indexOf(oturum.adim) : -1

  const yanNot = (
    <aside className="kart yan-not">
      <h2>Nasıl çalışır?</h2>
      <dl>
        <dt>Şemanızla aynı ayarlar</dt>
        <dd>Dokümanlar şemadaki yükleyiciyle okunur, chunk_size ve chunk_overlap ile parçalanır, seçtiğiniz embedding
          modeliyle indekslenir.</dd>
        <dt>Anahtarlarınız</dt>
        <dd>Yalnızca bu oturum boyunca sunucu belleğinde tutulur. Veritabanına, loglara ve diske yazılmaz.</dd>
        <dt>Oturum süresi</dt>
        <dd>30 dakika işlem yapılmazsa ya da Kapat'a basarsanız dosyalar, anahtarlar ve indeks silinir.</dd>
      </dl>
    </aside>
  )

  return (
    <main className="sayfa deneme">
      {(mesgul || asama === 'kurulum') && <div className="ilerleme-cizgisi" aria-hidden="true" />}
      <header className="editor-ust">
        <div>
          <p className="ust-etiket">
            <Link to={`/p/${token}`}>Şema editörüne dön</Link>
          </p>
          <h1>Deneme Alanı</h1>
          {uygunluk?.bilgiler.map((b) => (
            <p key={b} className="meta-satiri">
              {b}
            </p>
          ))}
        </div>
        {oturum && (
          <button type="button" className="dugme dugme-tehlike" onClick={kapat}>
            Kapat
          </button>
        )}
      </header>

      {hata && <HataListesi mesaj={hata.mesaj} detaylar={hata.detaylar} />}
      {uygunluk && !uygunluk.uygun && (
        <div className="engeller">
          <strong>Bu şema deneme alanında çalıştırılamaz:</strong>
          <ul>
            {uygunluk.nedenler.map((n) => (
              <li key={n}>{n}</li>
            ))}
          </ul>
        </div>
      )}

      {asama === 'hazirlik' && uygunluk?.uygun && (
        <div className="deneme-izgara">
          <form onSubmit={sistemiKur} className="deneme-form">
            <section className="kart">
              <div className="adim-baslik">
                <span className="adim-no">01</span>
                <h2>Dokümanları Yükle</h2>
              </div>
              <div
                className={`birakma-alani${suruklen ? ' birakma-aktif' : ''}`}
                onDragOver={(e) => {
                  e.preventDefault()
                  setSuruklen(true)
                }}
                onDragLeave={() => setSuruklen(false)}
                onDrop={birak}
              >
                <p>Dosyaları buraya bırakın ya da seçin: pdf, txt, md, html, docx; en fazla 5 dosya, toplam 10 MB.</p>
                <label className="dugme">
                  Dosya seç
                  <input
                    className="gorunmez"
                    type="file"
                    multiple
                    accept={UZANTILAR.join(',')}
                    aria-label="Dosya seç"
                    onChange={(e) => {
                      dosyaEkle(e.target.files)
                      e.target.value = ''
                    }}
                  />
                </label>
              </div>
              {dosyalar.length > 0 && (
                <ul className="dosya-listesi">
                  {dosyalar.map((d, i) => (
                    <li key={`${d.name}-${i}`}>
                      {d.name} <span className="soluk kucuk">{boyutYaz(d.size)}</span>
                      <button
                        type="button"
                        className="dugme-metin"
                        aria-label={`${d.name} dosyasını kaldır`}
                        onClick={() => setDosyalar((eski) => eski.filter((_, j) => j !== i))}
                      >
                        Kaldır
                      </button>
                    </li>
                  ))}
                </ul>
              )}
              {istemciHatalari.map((h) => (
                <p key={h} className="hata-metni">
                  {h}
                </p>
              ))}
            </section>

            <section className="kart">
              <div className="adim-baslik">
                <span className="adim-no">02</span>
                <h2>API Anahtarları</h2>
              </div>
              {uygunluk.openrouter_anahtarlari.length > 0 && (
                <label className="secenek">
                  <input type="checkbox" checked={openrouter} onChange={(e) => setOpenrouter(e.target.checked)} /> Tek
                  bir OpenRouter anahtarı kullan
                  <span className="soluk kucuk"> (diğer model anahtarları gerekmez)</span>
                </label>
              )}
              {istenenAnahtarlar.map((ad) => (
                <div key={ad} className="alan">
                  <label htmlFor={`anahtar-${ad}`}>{ad}</label>
                  <div className="baglanti-satiri">
                    <input
                      id={`anahtar-${ad}`}
                      type={goster[ad] ? 'text' : 'password'}
                      autoComplete="off"
                      value={anahtarlar[ad] ?? ''}
                      onChange={(e) => setAnahtarlar((a) => ({ ...a, [ad]: e.target.value }))}
                    />
                    <button
                      type="button"
                      className="dugme"
                      onClick={() => setGoster((g) => ({ ...g, [ad]: !g[ad] }))}
                      aria-label={`${ad} ${goster[ad] ? 'gizle' : 'göster'}`}
                    >
                      {goster[ad] ? 'Gizle' : 'Göster'}
                    </button>
                  </div>
                </div>
              ))}
              <p className="soluk kucuk" style={{ marginTop: '0.6rem' }}>
                Anahtarınız yalnızca bu oturum süresince sunucu belleğinde tutulur, kaydedilmez ve 30 dakika işlem
                yapılmazsa silinir.
              </p>
            </section>

            <section className="kart">
              <div className="adim-baslik">
                <span className="adim-no">03</span>
                <h2>Kurulum</h2>
              </div>
              <div className="panel-alti" style={{ marginTop: 0 }}>
                <span className="soluk kucuk">
                  {kurulabilir ? 'Hazır: sistemi kurabilirsiniz.' : 'Kurulum için en az bir dosya ve bütün anahtarlar gerekir.'}
                </span>
                <button type="submit" className="dugme dugme-ana" disabled={!kurulabilir || mesgul}>
                  Sistemi Kur
                </button>
              </div>
            </section>
          </form>
          {yanNot}
        </div>
      )}

      {asama === 'kurulum' && (
        <div className="deneme-izgara">
          <section className="kart" aria-live="polite">
            <h2>Sistem kuruluyor</h2>
            <ol className="adimlar">
              {ADIMLAR.map((a, i) => (
                <li key={a} className={i < adimSirasi ? 'adim-bitti' : i === adimSirasi ? 'adim-simdi' : 'adim-bekliyor'}>
                  {a}
                </li>
              ))}
            </ol>
          </section>
          {yanNot}
        </div>
      )}

      {asama === 'hata' && oturum && (
        <section className="kart" role="alert" style={{ marginTop: '1.25rem', maxWidth: 760 }}>
          <h2>Kurulum tamamlanamadı</h2>
          <p className="hata-metni">{oturum.hata}</p>
          <button type="button" className="dugme" style={{ marginTop: '0.8rem' }} onClick={basaDon}>
            Başa dön
          </button>
        </section>
      )}

      {asama === 'sohbet' && oturum && (
        <div className="deneme-izgara">
          <section className="kart sohbet">
            <div className="kart-ust">
              <h2>Sohbet</h2>
              <span className="soluk kucuk">{oturum.parca_sayisi} parça indekslendi.</span>
            </div>
            {mesajlar.length === 0 && (
              <p className="soluk" style={{ margin: '1rem 0' }}>
                Dokümanlarınızla ilgili bir soru yazın. Cevabın altında kullanılan parçalar dosya adıyla gösterilir.
              </p>
            )}
            <ul className="mesajlar">
              {mesajlar.map((m, i) => (
                <li key={i}>
                  <p className="mesaj-soru">{m.soru}</p>
                  {m.cevap && (
                    <div className="mesaj-cevap">
                      <p>{m.cevap.cevap}</p>
                      {m.cevap.kaynaklar.length > 0 && (
                        <details>
                          <summary>Kaynaklar ({m.cevap.kaynaklar.length})</summary>
                          <ul>
                            {m.cevap.kaynaklar.map((k, j) => (
                              <li key={j}>
                                <strong>{k.dosya}</strong>: {k.alinti}
                              </li>
                            ))}
                          </ul>
                        </details>
                      )}
                    </div>
                  )}
                  {m.hata && <p className="hata-metni">{m.hata}</p>}
                  {!m.cevap && !m.hata && <p className="soluk">Cevap bekleniyor...</p>}
                </li>
              ))}
            </ul>
            <form onSubmit={sor} className="soru-formu">
              <textarea
                aria-label="Soru"
                maxLength={SORU_EN_FAZLA}
                value={soru}
                onChange={(e) => setSoru(e.target.value)}
                rows={3}
              />
              <div className="soru-alti">
                <span className="mono">
                  {soru.length} / {SORU_EN_FAZLA}
                </span>
                <button type="submit" className="dugme dugme-ana" disabled={mesgul || soru.trim().length === 0}>
                  Sor
                </button>
              </div>
            </form>
          </section>
          {yanNot}
        </div>
      )}
    </main>
  )
}
