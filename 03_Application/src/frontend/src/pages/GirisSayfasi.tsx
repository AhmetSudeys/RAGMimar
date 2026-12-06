import { useCallback, useState, type FormEvent } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { belirteciAyikla } from '../api/belirtec'
import { AsamaPaneli } from '../components/AsamaPaneli'
import { Diyalog } from '../components/Diyalog'
import { RagAkisi } from '../components/RagAkisi'
import type { DugumId } from '../types'

/** Giriş ve RAG tanıtım ekranı (FR-07, US-13). */
export function GirisSayfasi() {
  const [secili, setSecili] = useState<DugumId | null>(null)
  const [diyalog, setDiyalog] = useState<'ice-aktar' | 'baglanti' | null>(null)
  const [baglanti, setBaglanti] = useState('')
  const [baglantiHatasi, setBaglantiHatasi] = useState('')
  const navigate = useNavigate()

  const sec = useCallback((id: DugumId) => setSecili(id), [])

  function baglantiylaDevam(e: FormEvent) {
    e.preventDefault()
    const belirtec = belirteciAyikla(baglanti)
    if (!belirtec) {
      setBaglantiHatasi('Geçerli bir proje bağlantısı yapıştırın.')
      return
    }
    navigate(`/p/${belirtec}`)
  }

  function diyaloguKapat() {
    setDiyalog(null)
    setBaglanti('')
    setBaglantiHatasi('')
  }

  return (
    <main className="sayfa giris">
      <section className="giris-ust">
        <div>
          <h1>RAG mimarinizi tasarlayın, kodunu indirin</h1>
          <p className="giris-metin">
            RAG, bir dil modelinin sorulara kendi dokümanlarınıza dayanarak cevap vermesini sağlayan yöntemdir. Aşağıdaki
            şema bir RAG sisteminin 7 aşamasını gösterir. Bir aşamaya tıklayarak ne yaptığını görebilirsiniz.
          </p>
        </div>
        <nav className="secenekler" aria-label="Başlangıç seçenekleri">
          <Link to="/yeni" className="dugme dugme-ana">
            Yeni Proje
          </Link>
          <button type="button" className="dugme" onClick={() => setDiyalog('ice-aktar')}>
            JSON İçe Aktar
          </button>
          <button type="button" className="dugme" onClick={() => setDiyalog('baglanti')}>
            Proje Bağlantısıyla Devam Et
          </button>
        </nav>
      </section>

      <section className="giris-govde">
        <RagAkisi secili={secili} onSec={sec} />
        <AsamaPaneli secili={secili} onKapat={() => setSecili(null)} />
      </section>

      <Diyalog acik={diyalog === 'ice-aktar'} baslik="JSON İçe Aktar" onKapat={diyaloguKapat}>
        <p>Daha önce dışa aktardığınız şema dosyasından yeni proje oluşturma bir sonraki sürümde eklenecek.</p>
        <div className="diyalog-dugmeler">
          <button type="button" className="dugme" onClick={diyaloguKapat}>
            Vazgeç
          </button>
        </div>
      </Diyalog>

      <Diyalog acik={diyalog === 'baglanti'} baslik="Proje Bağlantısıyla Devam Et" onKapat={diyaloguKapat}>
        <form onSubmit={baglantiylaDevam}>
          <label htmlFor="baglanti">Proje bağlantısı</label>
          <input
            id="baglanti"
            type="text"
            autoComplete="off"
            value={baglanti}
            onChange={(e) => {
              setBaglanti(e.target.value)
              setBaglantiHatasi('')
            }}
            aria-invalid={baglantiHatasi !== ''}
            aria-describedby={baglantiHatasi ? 'baglanti-hata' : undefined}
          />
          {baglantiHatasi && (
            <p id="baglanti-hata" className="hata-metni" role="alert">
              {baglantiHatasi}
            </p>
          )}
          <div className="diyalog-dugmeler">
            <button type="button" className="dugme" onClick={diyaloguKapat}>
              Vazgeç
            </button>
            <button type="submit" className="dugme dugme-ana">
              Devam
            </button>
          </div>
        </form>
      </Diyalog>
    </main>
  )
}
