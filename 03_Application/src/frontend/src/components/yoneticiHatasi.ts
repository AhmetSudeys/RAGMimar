import { useNavigate } from 'react-router-dom'
import { ApiError, hataMesaji, yoneticiJwtAyarla } from '../api/client'
import type { HataDetayi } from '../types'

export type Hata = { mesaj: string; detaylar: HataDetayi[] } | null

export function hataNesnesi(h: unknown): Hata {
  return { mesaj: hataMesaji(h), detaylar: h instanceof ApiError ? h.details : [] }
}

/** 401 gelirse JWT silinir ve giriş ekranına dönülür (FR-04). */
export function useYoneticiHatasi(setHata: (h: Hata) => void): (h: unknown) => void {
  const navigate = useNavigate()
  return (h: unknown) => {
    if (h instanceof ApiError && h.status === 401) {
      yoneticiJwtAyarla(null)
      navigate('/admin', { replace: true })
    } else setHata(hataNesnesi(h))
  }
}
