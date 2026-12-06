import { useCallback, useState, type FormEvent } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { belirteciAyikla } from '../api/belirtec'
import { ApiError, dosyaGonder, hataMesaji } from '../api/client'
import { AsamaPaneli } from '../components/AsamaPaneli'
import { BaglantiPenceresi } from '../components/BaglantiPenceresi'
import { Diyalog } from '../components/Diyalog'
import { HataListesi } from '../components/HataListesi'
import { RagAkisi } from '../components/RagAkisi'
import type { DugumId, HataDetayi, OlusturmaYaniti } from '../types'

/** Giriş ve RAG tanıtım ekranı (FR-07, US-13). */
export function GirisSayfasi() {
  const [secili, setSecili] = useState<DugumId | null>(null)
  const [diyalog, setDiyalog] = useState<'ice-aktar' | 'baglanti' | null>(null)
  const [baglanti, setBaglanti] = useState('')
  const [baglantiHatasi, setBaglantiHatasi] = useState('')
  const [dosya, setDosya] = useState<File | null>(null)
  const [iceAktarHatasi, setIceAktarHatasi] = useState<{ mesaj: string; detaylar: HataDetayi[] } | null>(null)
  const [yukleniyor, setYukleniyor] = useState(false)
  const [yeniToken, setYeniToken] = useState<string | null>(null)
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

  /** FR-22: dosya yüklenir; hatalar alan ve düğüm bazında listelenir, başarıda bağlantı penceresi açılır. */
  async function iceAktar(e: FormEvent) {
    e.preventDefault()
    if (!dosya) {
      setIceAktarHatasi({ mesaj: 'Bir JSON dosyası seçin.', detaylar: [] })
      return
    }
    setYukleniyor(true)
    setIceAktarHatasi(null)
    try {
      const yanit = await dosyaGonder<OlusturmaYaniti>('/api/projects/import', dosya)
      setDiyalog(null)
      setYeniToken(yanit.token)
    } catch (hata) {
      setIceAktarHatasi({ mesaj: hataMesaji(hata), detaylar: hata instanceof ApiError ? hata.details : [] })
    } finally {
      setYukleniyor(false)
    }
  }

  function diyaloguKapat() {
    setDiyalog(null)
    setBaglanti('')
    setBaglantiHatasi('')
    setDosya(null)
    setIceAktarHatasi(null)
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
        <form onSubmit={iceAktar}>
          <p>Daha önce dışa aktardığınız şema dosyasından yeni bir proje oluşturulur (en fazla 1 MiB).</p>
          <label htmlFor="ice-aktar-dosya">Şema dosyası</label>
          <input
            id="ice-aktar-dosya"
            type="file"
            accept=".json,application/json"
            onChange={(e) => {
              setDosya(e.target.files?.[0] ?? null)
              setIceAktarHatasi(null)
            }}
          />
          {iceAktarHatasi && <HataListesi mesaj={iceAktarHatasi.mesaj} detaylar={iceAktarHatasi.detaylar} />}
          <div className="diyalog-dugmeler">
            <button type="button" className="dugme" onClick={diyaloguKapat} disabled={yukleniyor}>
              Vazgeç
            </button>
            <button type="submit" className="dugme dugme-ana" disabled={yukleniyor}>
              {yukleniyor ? 'Yükleniyor...' : 'İçe Aktar'}
            </button>
          </div>
        </form>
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
      <BaglantiPenceresi token={yeniToken} onKapat={() => yeniToken && navigate(`/p/${yeniToken}`)} />
    </main>
  )
}
