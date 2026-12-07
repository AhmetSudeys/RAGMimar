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
    <main className="sayfa">
      <div className="sayfa-basi">
        <p className="ust-etiket">Proje künyesi</p>
        <h1>Yeni Proje</h1>
        <p>Dokümanlarınızı ve ihtiyaçlarınızı tanımlayın. Bu bilgiler bileşen uyumluluğunu ve depolama tahminini belirler.</p>
      </div>
      <div className="iki-kolon">
        <section className="kart">
          <KunyeFormu baslangic={BOS_KUNYE} gonderDugmesi="Projeyi Oluştur" onGonder={olustur} onIptal={() => navigate('/')} />
        </section>
        <aside className="kart yan-not">
          <h2>Künye neyi etkiler?</h2>
          <dl>
            <dt>İçerik dili</dt>
            <dd>Embedding modeli, reranker ve üretici modelin bu dili desteklemesi gerekir.</dd>
            <dt>Doküman formatları</dt>
            <dd>Seçilen yükleyici bu formatların hepsini okuyabilmelidir.</dd>
            <dt>Doküman ve sayfa sayısı</dt>
            <dd>Vektör sayısını ve tahmini indeks boyutunu belirler; vektör deposunun sınırı buna göre kontrol edilir.</dd>
            <dt>Gizlilik seviyesi</dt>
            <dd>Yüksek gizlilikte dokümanlarınızı dış bir API'ye gönderen bileşenler uyumsuz sayılır.</dd>
          </dl>
        </aside>
      </div>
      <BaglantiPenceresi token={token} onKapat={() => token && navigate(`/p/${token}`)} />
    </main>
  )
}
