import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { istek } from '../api/client'
import { BaglantiPenceresi } from '../components/BaglantiPenceresi'
import { KunyeFormu } from '../components/KunyeFormu'
import type { Kunye, OlusturmaYaniti } from '../types'

const BOS_KUNYE: Kunye = {
  name: '',
  description: '',
  language: 'tr',
  formats: [],
  doc_count: 1000,
  avg_pages: 10,
  privacy: 'düşük',
}

/** /yeni: proje künyesi formu ve proje bağlantısı penceresi (FR-05, AC-01.1-AC-01.3). */
export function YeniProje() {
  const [token, setToken] = useState<string | null>(null)
  const navigate = useNavigate()

  async function olustur(kunye: Kunye) {
    const yanit = await istek<OlusturmaYaniti>('/api/projects', { method: 'POST', body: kunye })
    setToken(yanit.token)
  }

  return (
    <main className="sayfa dar">
      <h1>Yeni Proje</h1>
      <KunyeFormu baslangic={BOS_KUNYE} gonderDugmesi="Projeyi Oluştur" onGonder={olustur} onIptal={() => navigate('/')} />
      <BaglantiPenceresi token={token} onKapat={() => token && navigate(`/p/${token}`)} />
    </main>
  )
}
