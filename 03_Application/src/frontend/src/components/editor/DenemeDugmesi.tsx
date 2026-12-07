import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { hataMesaji, istek } from '../../api/client'
import type { DenemeUygunluk } from '../../types'

interface Props {
  token: string
  /** Şema veya durum değişince uygunluk yeniden sorulur. */
  surum: number
  durum: string
}

/** FR-24: "Deneme Alanı" düğmesi uygunluğa göre etkin; değilse nedenler, yerel N4'te FAISS bilgisi görünür. */
export function DenemeDugmesi({ token, surum, durum }: Props) {
  const navigate = useNavigate()
  const [uygunluk, setUygunluk] = useState<DenemeUygunluk | null>(null)
  const [hata, setHata] = useState('')

  useEffect(() => {
    let iptal = false
    istek<DenemeUygunluk>(`/api/p/${encodeURIComponent(token)}/deneme/uygunluk`)
      .then((u) => !iptal && setUygunluk(u))
      .catch((e: unknown) => !iptal && setHata(hataMesaji(e)))
    return () => {
      iptal = true
    }
  }, [token, surum, durum])

  return (
    <section className="kart deneme-kart" aria-label="Deneme Alanı">
      <p className="deneme-baslik">Şemayı kendi dokümanlarınızla deneyin</p>
      <p>Dokümanlarınızı yükleyip kendi API anahtarlarınızla bu mimariyi uygulamanın içinde çalıştırın.</p>
      <button
        type="button"
        className="dugme dugme-ana"
        disabled={!uygunluk?.uygun}
        onClick={() => navigate(`/p/${token}/deneme`)}
      >
        Deneme Alanı
      </button>
      {hata && <p className="hata-metni">{hata}</p>}
      {uygunluk && !uygunluk.uygun && (
        <ul className="kucuk deneme-nedenler">
          {uygunluk.nedenler.map((n) => (
            <li key={n}>{n}</li>
          ))}
        </ul>
      )}
      {uygunluk?.uygun &&
        uygunluk.bilgiler.map((b) => (
          <p key={b} className="soluk kucuk">
            {b}
          </p>
        ))}
    </section>
  )
}
