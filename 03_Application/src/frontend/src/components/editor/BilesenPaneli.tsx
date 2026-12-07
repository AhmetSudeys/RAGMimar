import { useEffect, useRef, useState } from 'react'
import { ApiError, hataMesaji, istek } from '../../api/client'
import type { Alternatifler, DugumId, KatalogBileseni, SemaDurumu } from '../../types'
import { RAG_ASAMALARI } from '../ragAsamalari'

const OZELLIK_ADLARI: Record<string, string> = {
  formats: 'Formatlar',
  splitter_kind: 'Bölme yöntemi',
  languages: 'Diller',
  dimension: 'Vektör boyutu',
  max_token: 'En fazla token',
  model: 'Model',
  max_vectors: 'En fazla vektör',
  max_dimension: 'En fazla boyut',
  retriever_type: 'Getirme türü',
  context_window: 'Bağlam penceresi',
}

function degerYaz(deger: unknown): string {
  if (Array.isArray(deger)) return deger.join(', ')
  if (typeof deger === 'number') return deger.toLocaleString('tr-TR')
  return String(deger)
}

/** Listede bileşen adının altında görünen kısa özet: seçimi etkileyen en önemli özellikler. */
function kisaOzet(b: KatalogBileseni): string {
  const a = b.attributes as Record<string, unknown>
  const parcalar: string[] = []
  if (a.dimension) parcalar.push(`${degerYaz(a.dimension)} boyut`)
  if (a.max_token) parcalar.push(`${degerYaz(a.max_token)} token`)
  if (a.max_vectors) parcalar.push(`${degerYaz(a.max_vectors)} vektöre kadar`)
  if (a.context_window) parcalar.push(`${degerYaz(a.context_window)} bağlam`)
  if (a.formats) parcalar.push(degerYaz(a.formats))
  if (a.retriever_type) parcalar.push(degerYaz(a.retriever_type))
  if (a.languages) parcalar.push(degerYaz(a.languages))
  return parcalar.join(' · ')
}

/** Bileşen özellik kartı: türe özgü özellikler, dağıtım türü ve pip paketi (FR-09). */
function OzellikKarti({ bilesen }: { bilesen: KatalogBileseni }) {
  return (
    <dl className="ozellik-karti">
      {Object.entries(bilesen.attributes).map(([ad, deger]) => (
        <div key={ad}>
          <dt>{OZELLIK_ADLARI[ad] ?? ad}</dt>
          <dd>{degerYaz(deger)}</dd>
        </div>
      ))}
      <div>
        <dt>Dağıtım türü</dt>
        <dd>{bilesen.deployment}</dd>
      </div>
      <div>
        <dt>Pip paketi</dt>
        <dd>{bilesen.pip_package}</dd>
      </div>
    </dl>
  )
}

interface Props {
  token: string
  dugum: DugumId
  sema: SemaDurumu
  mesgul: boolean
  /** null: seçimi kaldır (yalnızca N6). */
  onSec: (dugum: DugumId, bilesenId: number | null) => void
  onKapat: () => void
  /** Proje silinmiş veya süresi dolmuşsa "Proje bulunamadı" sayfasına geçilir (BUG-04). */
  onBulunamadi: () => void
}

/**
 * Düğüme tıklayınca açılan panel: aktif bileşenler, özellik kartı ve uyumlu alternatifler (FR-09, FR-12).
 * Listede bir bileşene tıklamak ayrıntısını satırın hemen altında açar; seçim "Bu bileşeni seç" ile yapılır.
 * Uyumlu alternatifler Kritik bulguyu gidermek için önerildiğinden tıklanınca doğrudan uygulanır ve bu yazılıdır.
 */
export function BilesenPaneli({ token, dugum, sema, mesgul, onSec, onKapat, onBulunamadi }: Props) {
  const asama = RAG_ASAMALARI.find((a) => a.id === dugum)!
  const seciliId = sema.nodes[dugum]?.component_id ?? null
  const [katalog, setKatalog] = useState<KatalogBileseni[] | null>(null)
  const [incelenen, setIncelenen] = useState<number | null>(null)
  const [alternatifler, setAlternatifler] = useState<Alternatifler | null>(null)
  const [araniyor, setAraniyor] = useState(false)
  const [hata, setHata] = useState('')
  const kritikVar = sema.findings.some((b) => b.node === dugum && b.severity === 'Kritik')
  const ayrinti = useRef<HTMLDivElement>(null)

  // Açılan ayrıntı ve "Bu bileşeni seç" düğmesi 1366x768'de de görünür alana kaydırılır (kullanılabilirlik K2, K3).
  useEffect(() => {
    if (incelenen !== null) ayrinti.current?.scrollIntoView({ block: 'nearest', behavior: 'smooth' })
  }, [incelenen])

  useEffect(() => {
    let iptal = false
    istek<KatalogBileseni[]>(`/api/catalog?node=${dugum}`)
      .then((liste) => !iptal && setKatalog(liste))
      .catch((e: unknown) => !iptal && setHata(hataMesaji(e)))
    return () => {
      iptal = true
    }
  }, [dugum])

  async function alternatifleriGetir() {
    setHata('')
    setAraniyor(true)
    try {
      setAlternatifler(await istek<Alternatifler>(`/api/p/${encodeURIComponent(token)}/nodes/${dugum}/alternatives`))
    } catch (e) {
      if (e instanceof ApiError && e.status === 404 && e.message === 'Proje bulunamadı') onBulunamadi()
      else setHata(hataMesaji(e))
    } finally {
      setAraniyor(false)
    }
  }

  const seciliAd = sema.nodes[dugum]?.name ?? null

  return (
    <section className="kart" aria-label={`${dugum} bileşen paneli`}>
      <div className="panel-ust">
        <div>
          <p className="ust-etiket">
            {dugum} · {asama.opsiyonel ? 'opsiyonel' : 'zorunlu'}
          </p>
          <h2>{asama.ad}</h2>
        </div>
        <button type="button" className="dugme-kapat" onClick={onKapat} aria-label="Paneli kapat">
          ×
        </button>
      </div>
      <p className="dugum-aciklama">{asama.amac}</p>

      <div className="secim-ozeti">
        <span>
          Seçili: <strong>{seciliAd ?? 'Seçilmedi'}</strong>
        </span>
        {asama.opsiyonel && seciliId !== null && (
          <button type="button" className="dugme-metin" disabled={mesgul} onClick={() => onSec(dugum, null)}>
            Seçimi kaldır
          </button>
        )}
      </div>
      {!asama.opsiyonel && seciliId !== null && (
        <p className="soluk kucuk" style={{ margin: '-0.4rem 0 0.75rem' }}>
          Zorunlu düğüm: seçim değiştirilebilir ancak boşaltılamaz.
        </p>
      )}
      {sema.nodes[dugum]?.status === 'pasif' && (
        <p className="uyari-metni kucuk">Seçili bileşen pasif. Şemada korunur ama yeniden seçilemez.</p>
      )}

      {kritikVar && (
        <div className="alternatifler">
          <p>Bu düğümde Kritik bulgu var. Uyumlu bileşenleri listeleyip birini seçerek giderebilirsiniz.</p>
          <button type="button" className="dugme" onClick={alternatifleriGetir} disabled={mesgul || araniyor}>
            Uyumlu alternatifler
          </button>
          {araniyor && <span className="soluk kucuk"> Aranıyor...</span>}
          {alternatifler &&
            (alternatifler.alternatives.length === 0 ? (
              <p className="soluk" style={{ marginTop: '0.5rem' }}>
                {alternatifler.message ?? 'Uyumlu bileşen bulunamadı'}
              </p>
            ) : (
              <ul>
                {alternatifler.alternatives.map((b) => (
                  <li key={b.id}>
                    <button
                      type="button"
                      className="alternatif-dugmesi"
                      disabled={mesgul}
                      onClick={() => {
                        setAlternatifler(null)
                        onSec(dugum, b.id)
                      }}
                    >
                      <span>
                        {b.name}
                        <span className="bilesen-ozet" style={{ display: 'block' }}>
                          {kisaOzet(b)} · {b.deployment}
                        </span>
                      </span>
                      <span>Hemen uygula</span>
                    </button>
                  </li>
                ))}
              </ul>
            ))}
        </div>
      )}

      <h3>Katalogdaki bileşenler</h3>
      {katalog === null && !hata && <p className="soluk">Bileşenler yükleniyor...</p>}
      {katalog && (
        <ul className="bilesen-listesi">
          {katalog.map((b) => {
            const acik = b.id === incelenen
            return (
              <li key={b.id}>
                <button
                  type="button"
                  aria-expanded={acik}
                  className={`bilesen-satiri${b.id === seciliId ? ' bilesen-secili' : ''}${acik ? ' bilesen-incelenen' : ''}`}
                  onClick={() => setIncelenen(acik ? null : b.id)}
                >
                  <span className="bilesen-ad">{b.name}</span>
                  <span className={`etiket${b.deployment === 'api' ? ' etiket-api' : ''}`}>{b.deployment}</span>
                  <span className="bilesen-ozet">{kisaOzet(b)}</span>
                </button>
                {acik && (
                  <div className="bilesen-ayrinti" ref={ayrinti}>
                    <OzellikKarti bilesen={b} />
                    <button
                      type="button"
                      className="dugme dugme-ana"
                      disabled={mesgul || b.id === seciliId}
                      onClick={() => onSec(dugum, b.id)}
                    >
                      {b.id === seciliId ? 'Seçili' : mesgul ? 'Kaydediliyor...' : 'Bu bileşeni seç'}
                    </button>
                  </div>
                )}
              </li>
            )
          })}
        </ul>
      )}
      {hata && (
        <p className="hata-metni" role="alert">
          {hata}
        </p>
      )}
    </section>
  )
}
