import { useEffect, useState } from 'react'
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

/** Düğüme tıklayınca açılan panel: aktif bileşenler, özellik kartı ve uyumlu alternatifler (FR-09, FR-12). */
export function BilesenPaneli({ token, dugum, sema, mesgul, onSec, onKapat, onBulunamadi }: Props) {
  const asama = RAG_ASAMALARI.find((a) => a.id === dugum)!
  const seciliId = sema.nodes[dugum]?.component_id ?? null
  const [katalog, setKatalog] = useState<KatalogBileseni[] | null>(null)
  const [incelenen, setIncelenen] = useState<number | null>(seciliId)
  const [alternatifler, setAlternatifler] = useState<Alternatifler | null>(null)
  const [hata, setHata] = useState('')
  const kritikVar = sema.findings.some((b) => b.node === dugum && b.severity === 'Kritik')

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
    try {
      setAlternatifler(await istek<Alternatifler>(`/api/p/${encodeURIComponent(token)}/nodes/${dugum}/alternatives`))
    } catch (e) {
      if (e instanceof ApiError && e.status === 404 && e.message === 'Proje bulunamadı') onBulunamadi()
      else setHata(hataMesaji(e))
    }
  }

  const incelenenBilesen = katalog?.find((b) => b.id === incelenen) ?? null

  return (
    <section className="kart" aria-label={`${dugum} bileşen paneli`}>
      <div className="panel-ust">
        <h2>
          {dugum} {asama.ad}
        </h2>
        <button type="button" className="dugme-metin" onClick={onKapat} aria-label="Paneli kapat">
          ×
        </button>
      </div>
      <p className="soluk kucuk">
        {asama.opsiyonel ? 'Opsiyonel düğüm.' : 'Zorunlu düğüm: seçim değiştirilebilir ancak boşaltılamaz.'}
      </p>
      {sema.nodes[dugum]?.status === 'pasif' && (
        <p className="uyari-metni">Seçili bileşen pasif. Şemada korunur ama yeniden seçilemez.</p>
      )}

      {kritikVar && (
        <div className="alternatifler">
          <button type="button" className="dugme" onClick={alternatifleriGetir} disabled={mesgul}>
            Uyumlu alternatifler
          </button>
          {alternatifler &&
            (alternatifler.alternatives.length === 0 ? (
              <p className="soluk">{alternatifler.message ?? 'Uyumlu bileşen bulunamadı'}</p>
            ) : (
              <ul className="liste">
                {alternatifler.alternatives.map((b) => (
                  <li key={b.id}>
                    <button
                      type="button"
                      className="dugme-metin"
                      disabled={mesgul}
                      onClick={() => {
                        setAlternatifler(null)
                        onSec(dugum, b.id)
                      }}
                    >
                      {b.name}
                    </button>
                  </li>
                ))}
              </ul>
            ))}
        </div>
      )}

      {katalog === null && !hata && <p className="soluk">Bileşenler yükleniyor...</p>}
      {katalog && (
        <ul className="bilesen-listesi">
          {katalog.map((b) => (
            <li key={b.id}>
              <button
                type="button"
                className={`bilesen-satiri${b.id === seciliId ? ' bilesen-secili' : ''}${b.id === incelenen ? ' bilesen-incelenen' : ''}`}
                onClick={() => setIncelenen(b.id)}
              >
                {b.name}
                <span className="soluk kucuk"> {b.deployment}</span>
              </button>
            </li>
          ))}
        </ul>
      )}

      {incelenenBilesen && (
        <>
          <OzellikKarti bilesen={incelenenBilesen} />
          <button
            type="button"
            className="dugme dugme-ana"
            disabled={mesgul || incelenenBilesen.id === seciliId}
            onClick={() => onSec(dugum, incelenenBilesen.id)}
          >
            {incelenenBilesen.id === seciliId ? 'Seçili' : 'Bu bileşeni seç'}
          </button>
        </>
      )}
      {asama.opsiyonel && seciliId !== null && (
        <button type="button" className="dugme" disabled={mesgul} onClick={() => onSec(dugum, null)}>
          Seçimi kaldır
        </button>
      )}
      {hata && (
        <p className="hata-metni" role="alert">
          {hata}
        </p>
      )}
    </section>
  )
}
