import { useState, type FormEvent, type ReactNode } from 'react'
import { Link, Navigate, useNavigate } from 'react-router-dom'
import { hataMesaji, istek, yoneticiJwt, yoneticiJwtAyarla } from '../api/client'
import { HataListesi } from '../components/HataListesi'
import { useYoneticiHatasi, type Hata } from '../components/yoneticiHatasi'

/** Oturum açık değilse girişe yönlendirir; üstte yönetici menüsü ve çıkış düğmesi. */
export function YoneticiCercevesi({ baslik, children }: { baslik: string; children: ReactNode }) {
  const navigate = useNavigate()
  if (!yoneticiJwt()) return <Navigate to="/admin" replace />
  return (
    <main className="sayfa genis">
      <div className="editor-ust">
        <div>
          <p className="ust-etiket">Yönetici</p>
          <h1>{baslik}</h1>
        </div>
        <div className="editor-dugmeler">
          <Link className="dugme" to="/admin/katalog">
            Katalog
          </Link>
          <Link className="dugme" to="/admin/parola">
            Parola değiştir
          </Link>
          <button
            type="button"
            className="dugme"
            onClick={() => {
              yoneticiJwtAyarla(null)
              navigate('/admin')
            }}
          >
            Çıkış
          </button>
        </div>
      </div>
      {children}
    </main>
  )
}

/** /admin: yönetici girişi (FR-01, FR-02, AC-12.1, AC-12.2). 401 ve 423 mesajları sunucudan gelir. */
export function YoneticiGirisi() {
  const navigate = useNavigate()
  const [email, setEmail] = useState('')
  const [parola, setParola] = useState('')
  const [hata, setHata] = useState<Hata>(null)
  const [mesgul, setMesgul] = useState(false)

  if (yoneticiJwt()) return <Navigate to="/admin/katalog" replace />

  async function gonder(e: FormEvent) {
    e.preventDefault()
    setMesgul(true)
    setHata(null)
    try {
      const yanit = await istek<{ access_token: string }>('/api/admin/login', {
        method: 'POST',
        body: { email, password: parola },
      })
      yoneticiJwtAyarla(yanit.access_token)
      navigate('/admin/katalog')
    } catch (h) {
      // 423'te mesaj kalan dakikayı içerir; ayrıntı listesi tekrar olmasın diye gösterilmez.
      setHata({ mesaj: hataMesaji(h), detaylar: [] })
    } finally {
      setMesgul(false)
      setParola('')
    }
  }

  return (
    <main className="sayfa">
      <div className="kart giris-karti">
      <p className="ust-etiket">Katalog yönetimi</p>
      <h1>Yönetici girişi</h1>
      <form className="form" onSubmit={gonder}>
        <label htmlFor="email">E-posta</label>
        <input id="email" type="email" autoComplete="username" value={email} onChange={(e) => setEmail(e.target.value)} required />
        <label htmlFor="parola">Parola</label>
        <input
          id="parola"
          type="password"
          autoComplete="current-password"
          value={parola}
          onChange={(e) => setParola(e.target.value)}
          required
        />
        {hata && <HataListesi mesaj={hata.mesaj} detaylar={hata.detaylar} />}
        <button type="submit" className="dugme dugme-ana" disabled={mesgul}>
          {mesgul ? 'Giriş yapılıyor...' : 'Giriş Yap'}
        </button>
      </form>
      </div>
    </main>
  )
}

/** /admin/parola: parola değiştirme (FR-03, AC-12.3). İhlal edilen bütün kurallar listelenir. */
export function ParolaDegistir() {
  const [mevcut, setMevcut] = useState('')
  const [yeni, setYeni] = useState('')
  const [hata, setHata] = useState<Hata>(null)
  const [basari, setBasari] = useState(false)
  const [mesgul, setMesgul] = useState(false)
  const hataIsle = useYoneticiHatasi(setHata)

  async function gonder(e: FormEvent) {
    e.preventDefault()
    setMesgul(true)
    setHata(null)
    setBasari(false)
    try {
      await istek('/api/admin/password', {
        method: 'PUT',
        body: { current_password: mevcut, new_password: yeni },
        yonetici: true,
      })
      setBasari(true)
      setMevcut('')
      setYeni('')
    } catch (h) {
      hataIsle(h)
    } finally {
      setMesgul(false)
    }
  }

  return (
    <YoneticiCercevesi baslik="Parola değiştirme">
      <form className="form kart dar" style={{ marginTop: '1.25rem' }} onSubmit={gonder}>
        <label htmlFor="mevcut">Mevcut parola</label>
        <input id="mevcut" type="password" autoComplete="current-password" value={mevcut} onChange={(e) => setMevcut(e.target.value)} />
        <label htmlFor="yeni">Yeni parola</label>
        <input id="yeni" type="password" autoComplete="new-password" value={yeni} onChange={(e) => setYeni(e.target.value)} />
        <p className="soluk kucuk">8-64 karakter, en az bir büyük harf, bir küçük harf ve bir rakam.</p>
        {hata && <HataListesi mesaj={hata.mesaj} detaylar={hata.detaylar} />}
        {basari && <p role="status">Parola değiştirildi.</p>}
        <button type="submit" className="dugme dugme-ana" disabled={mesgul}>
          Parolayı Değiştir
        </button>
      </form>
    </YoneticiCercevesi>
  )
}
