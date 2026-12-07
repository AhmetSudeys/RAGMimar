import { Link, NavLink, Route, Routes } from 'react-router-dom'
import { LogoIsareti } from './components/Logo'
import { DenemeAlani } from './pages/DenemeAlani'
import { GirisSayfasi } from './pages/GirisSayfasi'
import { KatalogYonetimi } from './pages/KatalogYonetimi'
import { KodOnizleme } from './pages/KodOnizleme'
import { ProjeBulunamadi } from './pages/ProjeBulunamadi'
import { SemaEditoru } from './pages/SemaEditoru'
import { YeniProje } from './pages/YeniProje'
import { ParolaDegistir, YoneticiGirisi } from './pages/Yonetici'

// Yollar GELISTIRME.md bölüm 8'deki tabloyla aynıdır.
export function App() {
  return (
    <>
      <header className="ust-cubuk">
        <Link to="/" className="logo" aria-label="RAGMimar giriş ekranı">
          <LogoIsareti />
          RAGMimar
        </Link>
        <nav className="ust-menu" aria-label="Ana menü">
          <NavLink to="/" end>
            Tanıtım
          </NavLink>
          <NavLink to="/admin">Yönetici</NavLink>
          <Link to="/yeni" className="ust-menu-ana">
            Yeni Proje
          </Link>
        </nav>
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
