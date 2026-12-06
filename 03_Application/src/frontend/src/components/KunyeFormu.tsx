import { useState, type FormEvent } from 'react'
import { ApiError, hataMesaji } from '../api/client'
import type { Dil, Format, Gizlilik, Kunye } from '../types'

const DILLER: [Dil, string][] = [
  ['tr', 'Türkçe'],
  ['en', 'İngilizce'],
  ['multi', 'Çok dilli'],
]
const FORMATLAR: Format[] = ['pdf', 'txt', 'md', 'html', 'docx']
const GIZLILIK: Gizlilik[] = ['düşük', 'orta', 'yüksek']

type Hatalar = Partial<Record<keyof Kunye, string>>

function tamSayiAraliginda(deger: number, alt: number, ust: number): boolean {
  return Number.isInteger(deger) && deger >= alt && deger <= ust
}

/** FR-05 sınırları. Son söz API'dedir; bu kontrol yalnızca gereksiz isteği önler. */
function dogrula(k: Kunye): Hatalar {
  const h: Hatalar = {}
  const ad = k.name.trim() ? k.name.length : 0
  if (ad < 3 || ad > 80) h.name = 'Proje adı en az 3, en fazla 80 karakter olmalıdır.'
  const aciklama = k.description.trim() ? k.description.length : 0
  if (aciklama < 50 || aciklama > 2000) h.description = 'Açıklama en az 50, en fazla 2000 karakter olmalıdır.'
  if (k.formats.length === 0) h.formats = 'En az bir doküman formatı seçilmelidir.'
  if (!tamSayiAraliginda(k.doc_count, 1, 1_000_000))
    h.doc_count = 'Tahmini doküman sayısı 1 ile 1.000.000 arasında bir tam sayı olmalıdır.'
  if (!tamSayiAraliginda(k.avg_pages, 1, 500)) h.avg_pages = 'Ortalama sayfa sayısı 1 ile 500 arasında bir tam sayı olmalıdır.'
  return h
}

interface Props {
  baslangic: Kunye
  gonderDugmesi: string
  onGonder: (kunye: Kunye) => Promise<void>
  onIptal: () => void
}

/** Proje künyesi formu: oluşturma (FR-05) ve güncelleme (FR-06) aynı formu kullanır. */
export function KunyeFormu({ baslangic, gonderDugmesi, onGonder, onIptal }: Props) {
  const [k, setK] = useState<Kunye>(baslangic)
  const [hatalar, setHatalar] = useState<Hatalar>({})
  const [genelHata, setGenelHata] = useState('')
  const [gonderiliyor, setGonderiliyor] = useState(false)

  function degistir<A extends keyof Kunye>(alan: A, deger: Kunye[A]) {
    setK((onceki) => ({ ...onceki, [alan]: deger }))
    setHatalar((onceki) => ({ ...onceki, [alan]: undefined }))
  }

  function formatDegistir(f: Format, secili: boolean) {
    degistir('formats', secili ? [...k.formats, f] : k.formats.filter((x) => x !== f))
  }

  async function gonder(e: FormEvent) {
    e.preventDefault()
    setGenelHata('')
    const istemciHatalari = dogrula(k)
    setHatalar(istemciHatalari)
    if (Object.keys(istemciHatalari).length > 0) return
    setGonderiliyor(true)
    try {
      await onGonder(k)
    } catch (hata) {
      if (hata instanceof ApiError && hata.status === 422) {
        const alanHatalari: Hatalar = {}
        for (const d of hata.details) if (d.field) alanHatalari[d.field as keyof Kunye] = d.message
        setHatalar(alanHatalari)
        if (Object.keys(alanHatalari).length === 0) setGenelHata(hata.message)
      } else {
        setGenelHata(hataMesaji(hata))
      }
    } finally {
      setGonderiliyor(false)
    }
  }

  const alanHatasi = (alan: keyof Kunye) =>
    hatalar[alan] && (
      <p id={`${alan}-hata`} className="hata-metni" role="alert">
        {hatalar[alan]}
      </p>
    )
  const aria = (alan: keyof Kunye) => ({
    'aria-invalid': Boolean(hatalar[alan]),
    'aria-describedby': hatalar[alan] ? `${alan}-hata` : undefined,
  })

  return (
    <form className="form" onSubmit={gonder} noValidate>
      <label htmlFor="name">Proje adı</label>
      <input id="name" value={k.name} onChange={(e) => degistir('name', e.target.value)} {...aria('name')} />
      {alanHatasi('name')}

      <label htmlFor="description">Açıklama</label>
      <textarea
        id="description"
        rows={4}
        value={k.description}
        onChange={(e) => degistir('description', e.target.value)}
        {...aria('description')}
      />
      <span className="soluk kucuk">{k.description.length} / 2000 karakter (en az 50)</span>
      {alanHatasi('description')}

      <label htmlFor="language">İçerik dili</label>
      <select id="language" value={k.language} onChange={(e) => degistir('language', e.target.value as Dil)}>
        {DILLER.map(([deger, ad]) => (
          <option key={deger} value={deger}>
            {ad}
          </option>
        ))}
      </select>

      <fieldset {...aria('formats')}>
        <legend>Doküman formatları</legend>
        {FORMATLAR.map((f) => (
          <label key={f} className="secenek">
            <input type="checkbox" checked={k.formats.includes(f)} onChange={(e) => formatDegistir(f, e.target.checked)} />{' '}
            {f}
          </label>
        ))}
      </fieldset>
      {alanHatasi('formats')}

      <div className="iki-sutun">
        <div>
          <label htmlFor="doc_count">Tahmini doküman sayısı</label>
          <input
            id="doc_count"
            type="number"
            min={1}
            max={1000000}
            value={Number.isNaN(k.doc_count) ? '' : k.doc_count}
            onChange={(e) => degistir('doc_count', e.target.valueAsNumber)}
            {...aria('doc_count')}
          />
          {alanHatasi('doc_count')}
        </div>
        <div>
          <label htmlFor="avg_pages">Ortalama sayfa sayısı</label>
          <input
            id="avg_pages"
            type="number"
            min={1}
            max={500}
            value={Number.isNaN(k.avg_pages) ? '' : k.avg_pages}
            onChange={(e) => degistir('avg_pages', e.target.valueAsNumber)}
            {...aria('avg_pages')}
          />
          {alanHatasi('avg_pages')}
        </div>
      </div>

      <label htmlFor="privacy">Gizlilik seviyesi</label>
      <select id="privacy" value={k.privacy} onChange={(e) => degistir('privacy', e.target.value as Gizlilik)}>
        {GIZLILIK.map((g) => (
          <option key={g} value={g}>
            {g}
          </option>
        ))}
      </select>

      {genelHata && (
        <p className="hata-metni" role="alert">
          {genelHata}
        </p>
      )}
      <div className="diyalog-dugmeler">
        <button type="button" className="dugme" onClick={onIptal} disabled={gonderiliyor}>
          İptal
        </button>
        <button type="submit" className="dugme dugme-ana" disabled={gonderiliyor}>
          {gonderiliyor ? 'Kaydediliyor...' : gonderDugmesi}
        </button>
      </div>
    </form>
  )
}
