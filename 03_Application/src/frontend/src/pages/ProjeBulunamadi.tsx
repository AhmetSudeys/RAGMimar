import { Link } from 'react-router-dom'

/** Bilinmeyen yol ve 404 dönen proje bağlantısı. Hiçbir proje verisi göstermez (FR-06, NFR-12). */
export function ProjeBulunamadi() {
  return (
    <main className="sayfa ortali">
      <h1>Proje bulunamadı</h1>
      <p className="soluk">Bağlantı hatalı olabilir ya da proje son değişiklikten 30 gün sonra silinmiş olabilir.</p>
      <Link to="/" className="dugme">
        Giriş ekranına dön
      </Link>
    </main>
  )
}
