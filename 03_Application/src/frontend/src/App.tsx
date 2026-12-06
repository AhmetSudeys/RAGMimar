import { Link, Route, Routes } from 'react-router-dom'
import { GirisSayfasi } from './pages/GirisSayfasi'
import { ProjeBulunamadi } from './pages/ProjeBulunamadi'
import { ProjeSayfasi } from './pages/ProjeSayfasi'
import { YerTutucu } from './pages/YerTutucu'

// Yollar GELISTIRME.md bölüm 8'deki tabloyla aynıdır.
export function App() {
  return (
    <>
      <header className="ust-cubuk">
        <Link to="/" className="logo">
          RAGMimar
        </Link>
      </header>
      <Routes>
        <Route path="/" element={<GirisSayfasi />} />
        <Route path="/yeni" element={<YerTutucu baslik="Yeni Proje" aciklama="Proje künyesi formu sonraki adımda eklenecek." />} />
        <Route path="/p/:token" element={<ProjeSayfasi baslik="Şema editörü" aciklama="Şema editörü sonraki adımda eklenecek." />} />
        <Route
          path="/p/:token/kod"
          element={<ProjeSayfasi baslik="Kod önizleme" aciklama="Kod önizleme ve indirme sonraki adımda eklenecek." />}
        />
        <Route path="/admin" element={<YerTutucu baslik="Yönetici girişi" aciklama="Yönetici girişi sonraki adımda eklenecek." />} />
        <Route
          path="/admin/katalog"
          element={<YerTutucu baslik="Katalog yönetimi" aciklama="Katalog yönetimi sonraki adımda eklenecek." />}
        />
        <Route
          path="/admin/parola"
          element={<YerTutucu baslik="Parola değiştirme" aciklama="Parola değiştirme sonraki adımda eklenecek." />}
        />
        <Route path="*" element={<ProjeBulunamadi />} />
      </Routes>
    </>
  )
}
