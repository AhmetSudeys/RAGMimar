import type { DugumId } from '../types'
import { RAG_ASAMALARI } from './ragAsamalari'

interface Props {
  secili: DugumId | null
  onKapat: () => void
}

/** Seçilen aşamanın amacını, girdisini ve çıktısını gösteren panel (FR-07, AC-13.1). */
export function AsamaPaneli({ secili, onKapat }: Props) {
  const asama = RAG_ASAMALARI.find((a) => a.id === secili)
  if (!asama) {
    return (
      <aside className="panel panel-bos" aria-live="polite">
        <p className="ust-etiket">Aşama açıklaması</p>
        <p>Bir aşamaya tıklayın; ne işe yaradığı, neyi alıp neyi ürettiği burada görünür.</p>
      </aside>
    )
  }
  return (
    <aside className="panel" aria-live="polite" aria-labelledby="panel-baslik">
      <div className="panel-ust">
        <div>
          <p className="ust-etiket">{asama.id}</p>
          <h2 id="panel-baslik">
            {asama.ad}
            {asama.opsiyonel && (
              <>
                {' '}
                <span className="etiket">opsiyonel</span>
              </>
            )}
          </h2>
        </div>
        <button type="button" className="dugme-kapat" onClick={onKapat} aria-label="Paneli kapat">
          ×
        </button>
      </div>
      <h3>Amacı</h3>
      <p>{asama.amac}</p>
      <h3>Girdisi</h3>
      <p>{asama.girdi}</p>
      <h3>Çıktısı</h3>
      <p>{asama.cikti}</p>
    </aside>
  )
}
