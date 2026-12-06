import { useEffect, useState } from 'react'
import { useParams } from 'react-router-dom'
import { ApiError, istek } from '../api/client'
import type { Proje } from '../types'
import { ProjeBulunamadi } from './ProjeBulunamadi'
import { YerTutucu } from './YerTutucu'

type Durum = { tur: 'yukleniyor' } | { tur: 'bulunamadi' } | { tur: 'hazir' } | { tur: 'hata'; mesaj: string }

interface Props {
  baslik: string
  aciklama: string
}

/** /p/:token altındaki ekranlar: proje 404 dönerse "Proje bulunamadı" gösterilir, veri gösterilmez. */
export function ProjeSayfasi({ baslik, aciklama }: Props) {
  const { token = '' } = useParams()
  const [durum, setDurum] = useState<Durum>({ tur: 'yukleniyor' })

  useEffect(() => {
    let iptal = false
    istek<Proje>(`/api/p/${encodeURIComponent(token)}`)
      .then(() => !iptal && setDurum({ tur: 'hazir' }))
      .catch((hata: unknown) => {
        if (iptal) return
        if (hata instanceof ApiError && hata.status === 404) setDurum({ tur: 'bulunamadi' })
        else setDurum({ tur: 'hata', mesaj: hata instanceof Error ? hata.message : 'Beklenmeyen hata.' })
      })
    return () => {
      iptal = true
    }
  }, [token])

  if (durum.tur === 'yukleniyor') return <main className="sayfa soluk">Yükleniyor...</main>
  if (durum.tur === 'bulunamadi') return <ProjeBulunamadi />
  if (durum.tur === 'hata') {
    return (
      <main className="sayfa">
        <h1>{baslik}</h1>
        <p className="hata-metni" role="alert">
          {durum.mesaj}
        </p>
      </main>
    )
  }
  return <YerTutucu baslik={baslik} aciklama={aciklama} />
}
