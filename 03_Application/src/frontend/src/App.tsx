import { Link, Route, Routes } from 'react-router-dom'
import { DenemeAlani } from './pages/DenemeAlani'
import { GirisSayfasi } from './pages/GirisSayfasi'
import { ProjeBulunamadi } from './pages/ProjeBulunamadi'
import { KatalogYonetimi } from './pages/KatalogYonetimi'
import { KodOnizleme } from './pages/KodOnizleme'
import { SemaEditoru } from './pages/SemaEditoru'
import { YeniProje } from './pages/YeniProje'
import { ParolaDegistir, YoneticiGirisi } from './pages/Yonetici'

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
        <Route path="/yeni" element={<YeniProje />} />
        <Route path="/p/:token" element={<SemaEditoru />} />
        <Route path="/p/:token/kod" element={<KodOnizleme />} />
        <Route path="/p/:token/deneme" element={<DenemeAlani />} />
        <Route path="/admin" element={<YoneticiGirisi />} />
        <Route path="/admin/katalog" element={<KatalogYonetimi />} />
        <Route path="/admin/parola" element={<ParolaDegistir />} />
        <Route path="*" element={<ProjeBulunamadi />} />
      </Routes>
    </>
  )
}
