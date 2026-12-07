import { Highlight, themes } from 'prism-react-renderer'
import { useCallback, useEffect, useState } from 'react'
import { Link, useLocation, useParams } from 'react-router-dom'
import { ApiError, dosyaIndir, hataMesaji, istek } from '../api/client'
import { Bildirim } from '../components/Bildirim'
import { useBildirim } from '../components/bildirimKancasi'
import { HataListesi } from '../components/HataListesi'
import { Markdown } from '../components/Markdown'
import type { HataDetayi, KodDosyalari } from '../types'
import { ProjeBulunamadi } from './ProjeBulunamadi'

type Hata = { mesaj: string; detaylar: HataDetayi[] }

function dil(yol: string): string {
  if (yol.endsWith('.py')) return 'python'
  if (yol.endsWith('.yaml')) return 'yaml'
  if (yol.endsWith('.md')) return 'markdown'
  return 'bash'
}

function DosyaIcerigi({ yol, icerik }: { yol: string; icerik: string }) {
  if (yol === 'README.md') return <Markdown metin={icerik} />
  return (
    <Highlight theme={themes.github} code={icerik.replace(/\n$/, '')} language={dil(yol)}>
      {({ className, style, tokens, getLineProps, getTokenProps }) => (
        <pre className={`kod-blogu ${className}`} style={style}>
          {tokens.map((satir, i) => (
            <div key={i} {...getLineProps({ line: satir })}>
              {satir.map((token, j) => (
                <span key={j} {...getTokenProps({ token })} />
              ))}
            </div>
          ))}
        </pre>
      )}
    </Highlight>
  )
}

/** /p/:token/kod: kod üretimi, dosya ağacı, önizleme ve ZIP indirme (FR-14, FR-15, FR-16). */
export function KodOnizleme() {
  const { token = '' } = useParams()
  const konum = useLocation()
  const taban = `/api/p/${encodeURIComponent(token)}`
  const [kod, setKod] = useState<KodDosyalari | null>(null)
  const [secili, setSecili] = useState('README.md')
  const [icerik, setIcerik] = useState<{ yol: string; metin: string } | null>(null)
  const [hata, setHata] = useState<Hata | null>(null)
  const [bulunamadi, setBulunamadi] = useState(false)
  const [mesgul, setMesgul] = useState(false)
  const [bildirim, bildir] = useBildirim()

  const hataIsle = useCallback((h: unknown) => {
    if (h instanceof ApiError && h.status === 404) setBulunamadi(true)
    else setHata({ mesaj: hataMesaji(h), detaylar: h instanceof ApiError ? h.details : [] })
  }, [])

  const uret = useCallback(async () => {
    setMesgul(true)
    setHata(null)
    try {
      setKod(await istek<KodDosyalari>(`${taban}/generate`, { method: 'POST' }))
    } catch (h) {
      hataIsle(h)
    } finally {
      setMesgul(false)
    }
  }, [taban, hataIsle])

  // Şema editöründeki "Kod Üret" düğmesiyle gelindiyse üretim hemen başlar. İstek gönderilince yönlendirme
  // durumu silinir; sayfa yenilenince kod yeniden üretilmez, yalnızca mevcut üretim gösterilir (BUG-03).
  const uretIstendi = (konum.state as { uret?: boolean } | null)?.uret === true
  useEffect(() => {
    if (uretIstendi) {
      // React Router durumu history.state.usr içinde tutar; yeniden çizim tetiklemeden silinir.
      window.history.replaceState({ ...window.history.state, usr: null }, '')
    }
    const ilk = uretIstendi ? istek<KodDosyalari>(`${taban}/generate`, { method: 'POST' }) : istek<KodDosyalari>(`${taban}/files`)
    ilk.then(setKod).catch(hataIsle)
  }, [taban, uretIstendi, hataIsle])

  useEffect(() => {
    if (!kod?.generated) return
    istek<{ content: string }>(`${taban}/files/${secili}`)
      .then((d) => setIcerik({ yol: secili, metin: d.content }))
      .catch(hataIsle)
  }, [kod, secili, taban, hataIsle])

  if (bulunamadi) return <ProjeBulunamadi />

  async function indir() {
    setMesgul(true)
    try {
      await dosyaIndir(`${taban}/download`, 'proje.zip')
      bildir('ZIP dosyası indirildi.')
    } catch (h) {
      hataIsle(h)
    } finally {
      setMesgul(false)
    }
  }

  return (
    <main className="sayfa genis">
      {mesgul && <div className="ilerleme-cizgisi" aria-hidden="true" />}
      <div className="editor-ust">
        <div>
          <p className="ust-etiket">Kod paketi</p>
          <h1>Kod önizleme{kod?.version ? ` (şema sürümü ${kod.version})` : ''}</h1>
          {kod?.generated && (
            <p className="meta-satiri">
              <span>
                <span className="mono">{kod.files.length}</span> dosya
              </span>
              <span>LangChain, Docker ile çalışır</span>
            </p>
          )}
        </div>
        <div className="editor-dugmeler">
          <Link className="dugme" to={`/p/${token}`}>
            Şema editörüne dön
          </Link>
          {(!kod?.generated || !kod.current) && (
            <button type="button" className="dugme dugme-ana" onClick={() => void uret()} disabled={mesgul}>
              Kod Üret
            </button>
          )}
          {kod?.generated && (
            <button type="button" className="dugme dugme-ana" onClick={() => void indir()} disabled={mesgul}>
              ZIP İndir
            </button>
          )}
        </div>
      </div>
      {(mesgul || (!kod && !hata)) && <p className="soluk">İşlem sürüyor...</p>}
      {hata && <HataListesi mesaj={hata.mesaj} detaylar={hata.detaylar} />}
      {kod?.generated && !kod.current && (
        <p className="engeller" role="status">
          Kod güncel değil, yeniden üretin
        </p>
      )}
      {kod && !kod.generated && !mesgul && !hata && <p className="soluk">Bu proje için henüz kod üretilmedi.</p>}
      {kod?.generated && kod.current && (
        <p className="bilgi-kutusu" style={{ marginTop: '1rem' }}>
          Sonraki adım: ZIP'i bir klasöre açın ve README'deki adımları izleyin. Kısaca: <code>.env.example</code>
          dosyasını <code>.env</code> olarak kopyalayıp anahtarları girin, <code>docker build</code> ile imajı oluşturun,
          önce dokümanları indeksleyin, sonra soru sorun.
        </p>
      )}
      {kod?.generated && (
        <div className="kod-govde">
          <nav className="panel dosya-agaci" aria-label="Dosyalar">
            <p className="dosya-agaci-baslik">Dosyalar</p>
            <ul>
              {kod.files.map((yol, i) => (
                <li key={yol}>
                  {yol.includes('/') && !kod.files[i - 1]?.includes('/') && (
                    <span className="klasor">{yol.split('/')[0]}/</span>
                  )}
                  <button
                    type="button"
                    className={yol === secili ? 'dugme-metin secili-dosya' : 'dugme-metin'}
                    style={{ paddingLeft: yol.includes('/') ? '1.4rem' : undefined }}
                    aria-current={yol === secili ? 'true' : undefined}
                    onClick={() => setSecili(yol)}
                  >
                    {yol.split('/').pop()}
                  </button>
                </li>
              ))}
            </ul>
          </nav>
          <section className="panel dosya-icerigi">
            <h2 className="dosya-yolu">{secili}</h2>
            <div className="dosya-govdesi">
              {icerik?.yol !== secili ? (
                <p className="soluk">Yükleniyor...</p>
              ) : (
                <DosyaIcerigi yol={secili} icerik={icerik.metin} />
              )}
            </div>
          </section>
        </div>
      )}
      <Bildirim mesaj={bildirim} />
    </main>
  )
}
