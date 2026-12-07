import { useCallback, useEffect, useState } from 'react'
import { useNavigate, useParams } from 'react-router-dom'
import { ApiError, dosyaIndir, hataMesaji, istek } from '../api/client'
import { Diyalog } from '../components/Diyalog'
import { BilesenPaneli } from '../components/editor/BilesenPaneli'
import { DenemeDugmesi } from '../components/editor/DenemeDugmesi'
import { BulguListesi, ParametrePaneli, SablonPaneli, SurumPaneli } from '../components/editor/Paneller'
import { SemaAkisi } from '../components/editor/SemaAkisi'
import { HataListesi } from '../components/HataListesi'
import { KunyeFormu } from '../components/KunyeFormu'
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
  async function semaGuncelle(fn: () => Promise<SemaDurumu>) {
    await islem(async () => {
      const yeni = await fn()
      setSema(yeni)
      setProje((p) => p && { ...p, status: yeni.status, remaining_days: yeni.remaining_days })
      await surumleriYukle()
    })
  }

  function kaydet(nodes: Dugumler, params: Parametreler) {
    void semaGuncelle(() => istek<SemaDurumu>(`${yol}/schema`, { method: 'PUT', body: { nodes, params } }))
  }

  if (bulunamadi) return <ProjeBulunamadi />
  if (!proje || !sema) {
    return (
      <main className="sayfa soluk">
        {hata ? <HataListesi mesaj={hata.mesaj} detaylar={hata.detaylar} /> : 'Yükleniyor...'}
      </main>
    )
  }

  const bilesenSec = (dugum: DugumId, id: number | null) =>
    kaydet({ ...secimler(sema), [dugum]: id === null ? null : { component_id: id } }, sema.params)

  function sablonUygula(s: HazirSablon) {
    const uygula = () => void semaGuncelle(() => istek<SemaDurumu>(`${yol}/presets/${s.id}/apply`, { method: 'POST' }))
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
        void semaGuncelle(() => istek<SemaDurumu>(`${yol}/schema/versions/${surum}/restore`, { method: 'POST' })),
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
    } catch (e) {
      if (e instanceof ApiError && e.status === 404) setBulunamadi(true)
      else throw e
    }
  }

  // AC-07.2: TASLAK veya GEÇERSİZ iken kod üretimi engellenir ve nedenleri listelenir.
  const uretimEngelli = sema.status === 'TASLAK' || sema.status === 'GEÇERSİZ'
  const engeller = [
    ...sema.missing.map((d) => `${d}: zorunlu düğüm boş.`),
    ...sema.findings.filter((b) => b.severity === 'Kritik').map((b) => `${b.node} (${b.rule_id}): ${b.message}`),
  ]

  return (
    <main className="sayfa editor">
      <header className="editor-ust">
        <div>
          <h1>{proje.name}</h1>
          <p className="soluk">
            Durum: <span className={`rozet ${DURUM_SINIFI[sema.status]}`}>{sema.status}</span> · Şema sürümü {sema.version} ·
            Kalan saklama süresi: {sema.remaining_days} gün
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
            onClick={() => void islem(() => dosyaIndir(`${yol}/export`, 'sema.json'))}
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

      {mesgul && (
        <p className="soluk" role="status">
          İşlem sürüyor...
        </p>
      )}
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
          <SemaAkisi sema={sema} secili={secili} onSec={setSecili} />
          <section className="kart">
            <h2>Depolama tahmini</h2>
            <p>
              {sema.estimate.text}
              {sema.estimate.computed && (
                <span className="soluk">
                  {' '}
                  (V = {sema.estimate.vector_count?.toLocaleString('tr-TR')}, vektör boyutu {sema.estimate.dimension})
                </span>
              )}
            </p>
          </section>
          <BulguListesi bulgular={sema.findings} />
        </div>
        <div className="editor-sag">
          <DenemeDugmesi token={token} surum={sema.version} durum={sema.status} />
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
          <ParametrePaneli
            key={sema.version}
            params={sema.params}
            mesgul={mesgul}
            onKaydet={(p) => kaydet(secimler(sema), p)}
          />
          <SablonPaneli sablonlar={sablonlar} mesgul={mesgul} onUygula={sablonUygula} />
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
    </main>
  )
}
