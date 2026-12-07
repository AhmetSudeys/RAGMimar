import { Link } from 'react-router-dom'

/** Bilinmeyen yol ve 404 dönen proje bağlantısı. Hiçbir proje verisi göstermez (FR-06, NFR-12). */
export function ProjeBulunamadi() {
  return (
    <main className="sayfa ortali">
      <p className="buyuk-kod">404</p>
      <h1>Proje bulunamadı</h1>
      <p className="soluk">Bağlantı hatalı olabilir ya da proje son değişiklikten 30 gün sonra silinmiş olabilir.</p>
      <Link to="/" className="dugme dugme-ana">
        Giriş ekranına dön
      </Link>
    </main>
  )
}
