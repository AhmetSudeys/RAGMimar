import { useCallback, useEffect, useRef, useState } from 'react'
import { useNavigate, useParams } from 'react-router-dom'
import { ApiError, dosyaIndir, hataMesaji, istek } from '../api/client'
import { Bildirim } from '../components/Bildirim'
import { useBildirim } from '../components/bildirimKancasi'
import { Diyalog } from '../components/Diyalog'
import { BilesenPaneli } from '../components/editor/BilesenPaneli'
import { DenemeDugmesi } from '../components/editor/DenemeDugmesi'
import { BulguListesi, ParametrePaneli, SablonPaneli, SurumPaneli } from '../components/editor/Paneller'
import { SemaAkisi } from '../components/editor/SemaAkisi'
import { HataListesi } from '../components/HataListesi'
import { KunyeFormu } from '../components/KunyeFormu'
import { RAG_ASAMALARI } from '../components/ragAsamalari'
import {
  DUGUMLER,
  type DugumId,
  type Dugumler,
  type HataDetayi,
  type HazirSablon,
  type Kunye,
  type Parametreler,
  type Proje,
  type SemaDurumu,
  type SurumOzeti,
} from '../types'
import { ProjeBulunamadi } from './ProjeBulunamadi'

interface Onay {
  baslik: string
  metin: string
  dugme: string
  eylem: () => void
}

const DURUM_SINIFI: Record<string, string> = {
  TASLAK: 'rozet-gri',
  GEÇERSİZ: 'rozet-kirmizi',
  GEÇERLİ: 'rozet-yesil',
  KOD_ÜRETİLDİ: 'rozet-mavi',
}

/** Kayıt gövdesindeki seçimler: {"N1": {"component_id": 3}, ..., "N6": null}. */
function secimler(sema: SemaDurumu): Dugumler {
  return Object.fromEntries(
    DUGUMLER.map((d) => [d, sema.nodes[d] ? { component_id: sema.nodes[d].component_id } : null]),
  ) as Dugumler
}

/** /p/:token şema editörü (FR-06, FR-08-FR-13, FR-19-FR-21, FR-23). */
export function SemaEditoru() {
  const { token = '' } = useParams()
  const navigate = useNavigate()
  const yol = `/api/p/${encodeURIComponent(token)}`

  const [proje, setProje] = useState<Proje | null>(null)
  const [sema, setSema] = useState<SemaDurumu | null>(null)
  const [sablonlar, setSablonlar] = useState<HazirSablon[]>([])
  const [surumler, setSurumler] = useState<SurumOzeti[]>([])
  const [bulunamadi, setBulunamadi] = useState(false)
  const [secili, setSecili] = useState<DugumId | null>(null)
  const [mesgul, setMesgul] = useState(false)
  const [hata, setHata] = useState<{ mesaj: string; detaylar: HataDetayi[] } | null>(null)
  const [onay, setOnay] = useState<Onay | null>(null)
  const [kunyeAcik, setKunyeAcik] = useState(false)
  const [bildirim, bildir] = useBildirim()
  const sagSutun = useRef<HTMLDivElement>(null)

  /** Her isteği sarar: işlem sürerken düğmeler kapanır, 404 "Proje bulunamadı" sayfasına götürür. */
  const islem = useCallback(async <T,>(fn: () => Promise<T>): Promise<T | undefined> => {
    setMesgul(true)
    setHata(null)
    try {
      return await fn()
    } catch (e) {
      if (e instanceof ApiError && e.status === 404) setBulunamadi(true)
      else setHata({ mesaj: hataMesaji(e), detaylar: e instanceof ApiError ? e.details : [] })
      return undefined
    } finally {
      setMesgul(false)
    }
  }, [])

  const surumleriYukle = useCallback(async () => {
    const yanit = await istek<{ current: number; versions: SurumOzeti[] }>(`${yol}/schema/versions`)
    setSurumler(yanit.versions)
  }, [yol])

  useEffect(() => {
    let iptal = false
    Promise.all([
      istek<Proje>(yol),
      istek<SemaDurumu>(`${yol}/schema`),
      istek<HazirSablon[]>('/api/presets'),
      istek<{ versions: SurumOzeti[] }>(`${yol}/schema/versions`),
    ])
      .then(([p, s, sab, sur]) => {
        if (iptal) return
        setProje(p)
        setSema(s)
        setSablonlar(sab)
        setSurumler(sur.versions)
      })
      .catch((e: unknown) => {
        if (iptal) return
        if (e instanceof ApiError && e.status === 404) setBulunamadi(true)
        else setHata({ mesaj: hataMesaji(e), detaylar: e instanceof ApiError ? e.details : [] })
      })
    return () => {
      iptal = true
    }
  }, [yol])

  /** Şemayı değiştiren her işlemden sonra durum, kalan gün ve sürüm listesi yenilenir. */
  async function semaGuncelle(fn: () => Promise<SemaDurumu>, basariMesaji?: string) {
    await islem(async () => {
      const yeni = await fn()
      setSema(yeni)
      setProje((p) => p && { ...p, status: yeni.status, remaining_days: yeni.remaining_days })
      await surumleriYukle()
      if (basariMesaji) bildir(basariMesaji)
    })
  }

  function kaydet(nodes: Dugumler, params: Parametreler, basariMesaji?: string) {
    void semaGuncelle(() => istek<SemaDurumu>(`${yol}/schema`, { method: 'PUT', body: { nodes, params } }), basariMesaji)
  }

  /** Proje bağlantısı editörün adresidir; oluşturma penceresi kapandıktan sonra da kopyalanabilir. */
  async function baglantiyiKopyala() {
    try {
      await navigator.clipboard.writeText(`${window.location.origin}/p/${token}`)
      bildir('Proje bağlantısı panoya kopyalandı.')
    } catch {
      bildir('Bağlantı kopyalanamadı; adres çubuğundaki adresi kullanabilirsiniz.')
    }
  }

  /** Düğüm seçilince bileşen paneli sağ sütunun en üstünde açılır ve sütun başa kaydırılır. */
  function dugumSec(id: DugumId) {
    setSecili(id)
    sagSutun.current?.scrollTo({ top: 0, behavior: 'smooth' })
  }

  if (bulunamadi) return <ProjeBulunamadi />
  if (!proje || !sema) {
    return (
      <main className="sayfa soluk">
        {hata ? <HataListesi mesaj={hata.mesaj} detaylar={hata.detaylar} /> : 'Yükleniyor...'}
      </main>
    )
  }

  const bilesenSec = (dugum: DugumId, id: number | null) => {
    const ad = RAG_ASAMALARI.find((a) => a.id === dugum)?.ad ?? dugum
    kaydet(
      { ...secimler(sema), [dugum]: id === null ? null : { component_id: id } },
      sema.params,
      id === null ? `${dugum} ${ad}: seçim kaldırıldı.` : `${dugum} ${ad} güncellendi.`,
    )
  }

  function sablonUygula(s: HazirSablon) {
    const uygula = () =>
      void semaGuncelle(
        () => istek<SemaDurumu>(`${yol}/presets/${s.id}/apply`, { method: 'POST' }),
        `"${s.name}" şablonu uygulandı.`,
      )
    // Y-21: şemada en az bir seçim varsa onay istenir; Vazgeç'te istek gönderilmez.
    if (DUGUMLER.some((d) => sema!.nodes[d])) {
      setOnay({
        baslik: 'Şablonu uygula',
        metin: `"${s.name}" şablonu bütün düğümleri ve parametreleri değiştirecek. Mevcut şema sürüm geçmişinde kalır.`,
        dugme: 'Uygula',
        eylem: uygula,
      })
    } else uygula()
  }

  function geriYukle(surum: number) {
    setOnay({
      baslik: 'Sürümü geri yükle',
      metin: `Sürüm ${surum} içeriğiyle yeni bir sürüm oluşturulacak. Geçmiş silinmez.`,
      dugme: 'Geri Yükle',
      eylem: () =>
        void semaGuncelle(
          () => istek<SemaDurumu>(`${yol}/schema/versions/${surum}/restore`, { method: 'POST' }),
          `Sürüm ${surum} geri yüklendi.`,
        ),
    })
  }

  function projeyiSil() {
    setOnay({
      baslik: 'Projeyi Sil',
      metin: 'Proje bütün sürümleriyle kalıcı olarak silinecek. Bu işlem geri alınamaz.',
      dugme: 'Projeyi Sil',
      eylem: () =>
        void islem(async () => {
          await istek<null>(yol, { method: 'DELETE' })
          setBulunamadi(true)
        }),
    })
  }

  async function kunyeKaydet(k: Kunye) {
    // Hata KunyeFormu'na ulaşsın diye islem ile sarılmaz; 404 ayrıca yakalanır.
    try {
      const yeni = await istek<Proje>(yol, { method: 'PUT', body: k })
      setProje(yeni)
      setKunyeAcik(false)
      setSema(await istek<SemaDurumu>(`${yol}/schema`))
      bildir('Künye kaydedildi.')
    } catch (e) {
      if (e instanceof ApiError && e.status === 404) setBulunamadi(true)
      else throw e
    }
  }

  // Hiç seçim yapılmamışsa hazır şablonlar sağ sütunun en üstünde gösterilir.
  const bosSema = DUGUMLER.every((d) => !sema.nodes[d])

  // AC-07.2: TASLAK veya GEÇERSİZ iken kod üretimi engellenir ve nedenleri listelenir.
  const uretimEngelli = sema.status === 'TASLAK' || sema.status === 'GEÇERSİZ'
  const engeller = [
    ...(sema.missing.length ? [`Zorunlu düğüm boş: ${sema.missing.join(', ')}.`] : []),
    ...sema.findings.filter((b) => b.severity === 'Kritik').map((b) => `${b.node} (${b.rule_id}): ${b.message}`),
  ]

  return (
    <main className="sayfa editor">
      {mesgul && <div className="ilerleme-cizgisi" aria-hidden="true" />}
      <header className="editor-ust">
        <div>
          <p className="ust-etiket">Şema editörü</p>
          <h1>{proje.name}</h1>
          <p className="meta-satiri">
            <span>
              Durum: <span className={`rozet ${DURUM_SINIFI[sema.status]}`}>{sema.status}</span>
            </span>
            <span>
              Şema sürümü <span className="mono">{sema.version}</span>
            </span>
            <span>
              Kalan saklama süresi: <span className="mono">{sema.remaining_days}</span> gün
            </span>
            <button type="button" className="dugme-metin" onClick={() => void baglantiyiKopyala()}>
              Proje bağlantısını kopyala
            </button>
            {mesgul && (
              <span className="durum-satiri" role="status">
                İşlem sürüyor...
              </span>
            )}
          </p>
        </div>
        <div className="editor-dugmeler">
          <button type="button" className="dugme" onClick={() => setKunyeAcik(true)} disabled={mesgul}>
            Künyeyi Düzenle
          </button>
          <button
            type="button"
            className="dugme"
            disabled={mesgul}
            onClick={() =>
              void islem(async () => {
                await dosyaIndir(`${yol}/export`, 'sema.json')
                bildir('Şema dosyası indirildi.')
              })
            }
          >
            JSON Dışa Aktar
          </button>
          <button type="button" className="dugme dugme-tehlike" onClick={projeyiSil} disabled={mesgul}>
            Projeyi Sil
          </button>
          <button
            type="button"
            className="dugme dugme-ana"
            disabled={mesgul || uretimEngelli}
            onClick={() => navigate(`/p/${token}/kod`, { state: { uret: true } })}
          >
            Kod Üret
          </button>
        </div>
      </header>

      {hata && <HataListesi mesaj={hata.mesaj} detaylar={hata.detaylar} />}
      {uretimEngelli && (
        <div className="engeller">
          <strong>Kod üretimi için şunlar düzeltilmeli:</strong>
          <ul>
            {engeller.map((e) => (
              <li key={e}>{e}</li>
            ))}
          </ul>
        </div>
      )}

      <div className="editor-govde">
        <div className="editor-sol">
          <SemaAkisi sema={sema} secili={secili} onSec={dugumSec} />
          <section className="kart">
            <div className="kart-ust">
              <h2>Depolama tahmini</h2>
              <span className="soluk kucuk">BR-12</span>
            </div>
            <div className="tahmin">
              <p className={sema.estimate.computed ? 'tahmin-deger' : 'soluk'}>{sema.estimate.text}</p>
              {sema.estimate.computed && (
                <p className="tahmin-ayrinti">
                  <span>
                    Vektör sayısı V = <span className="mono">{sema.estimate.vector_count?.toLocaleString('tr-TR')}</span>
                  </span>
                  <span>
                    Vektör boyutu <span className="mono">{sema.estimate.dimension?.toLocaleString('tr-TR')}</span>
                  </span>
                </p>
              )}
            </div>
          </section>
          <BulguListesi bulgular={sema.findings} />
        </div>
        <div className="editor-sag" ref={sagSutun}>
          {secili && (
            <BilesenPaneli
              key={`${secili}-${sema.version}`}
              token={token}
              dugum={secili}
              sema={sema}
              mesgul={mesgul}
              onSec={bilesenSec}
              onKapat={() => setSecili(null)}
              onBulunamadi={() => setBulunamadi(true)}
            />
          )}
          {bosSema && <SablonPaneli sablonlar={sablonlar} mesgul={mesgul} onUygula={sablonUygula} oneCikan />}
          <DenemeDugmesi token={token} surum={sema.version} durum={sema.status} />
          <ParametrePaneli
            key={sema.version}
            params={sema.params}
            mesgul={mesgul}
            onKaydet={(p) => kaydet(secimler(sema), p, 'Parametreler kaydedildi.')}
          />
          {!bosSema && <SablonPaneli sablonlar={sablonlar} mesgul={mesgul} onUygula={sablonUygula} />}
          <SurumPaneli
            token={token}
            surumler={surumler}
            guncel={sema.version}
            mesgul={mesgul}
            onGeriYukle={geriYukle}
            onBulunamadi={() => setBulunamadi(true)}
          />
        </div>
      </div>

      <Diyalog acik={onay !== null} baslik={onay?.baslik ?? ''} onKapat={() => setOnay(null)}>
        <p>{onay?.metin}</p>
        <div className="diyalog-dugmeler">
          <button type="button" className="dugme" onClick={() => setOnay(null)}>
            Vazgeç
          </button>
          <button
            type="button"
            className="dugme dugme-ana"
            onClick={() => {
              onay?.eylem()
              setOnay(null)
            }}
          >
            {onay?.dugme}
          </button>
        </div>
      </Diyalog>

      <Diyalog acik={kunyeAcik} baslik="Proje künyesi" onKapat={() => setKunyeAcik(false)}>
        {kunyeAcik && (
          <KunyeFormu baslangic={proje} gonderDugmesi="Kaydet" onGonder={kunyeKaydet} onIptal={() => setKunyeAcik(false)} />
        )}
      </Diyalog>
      <Bildirim mesaj={bildirim} />
    </main>
  )
}
