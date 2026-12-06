import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { Diyalog } from './Diyalog'

interface Props {
  /** null ise pencere kapalıdır. */
  token: string | null
  onKapat: () => void
}

/** Proje bağlantısı penceresi (FR-05): tam bağlantı, Kopyala ve saklama süresi bilgisi. */
export function BaglantiPenceresi({ token, onKapat }: Props) {
  const [kopyalandi, setKopyalandi] = useState(false)
  const navigate = useNavigate()
  const baglanti = token ? `${window.location.origin}/p/${token}` : ''

  async function kopyala() {
    try {
      await navigator.clipboard.writeText(baglanti)
      setKopyalandi(true)
    } catch {
      setKopyalandi(false)
    }
  }

  return (
    <Diyalog acik={token !== null} baslik="Proje bağlantısı" onKapat={onKapat}>
      <p>Bu bağlantı projenize erişmenin tek yoludur. Kaybederseniz proje kurtarılamaz; güvenli bir yere kaydedin.</p>
      <div className="baglanti-satiri">
        <input readOnly value={baglanti} aria-label="Proje bağlantısı" onFocus={(e) => e.target.select()} />
        <button type="button" className="dugme" onClick={kopyala}>
          Kopyala
        </button>
      </div>
      {kopyalandi && (
        <p className="soluk" role="status">
          Bağlantı panoya kopyalandı.
        </p>
      )}
      <p className="soluk">Son değişiklikten 30 gün sonra silinir</p>
      <div className="diyalog-dugmeler">
        <button type="button" className="dugme dugme-ana" onClick={() => token && navigate(`/p/${token}`)}>
          Şema editörüne geç
        </button>
      </div>
    </Diyalog>
  )
}
