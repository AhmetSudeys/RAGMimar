import { useState, type FormEvent } from 'react'
import { ApiError, hataMesaji, istek } from '../../api/client'
import { DUGUMLER, type Bulgu, type HazirSablon, type Parametreler, type SurumIcerigi, type SurumOzeti } from '../../types'

type ParametreHatalari = Partial<Record<keyof Parametreler, string>>

/** BR-04 ve BR-06 aralıkları; son söz API'dedir. */
function parametreleriDogrula(p: Parametreler): ParametreHatalari {
  const h: ParametreHatalari = {}
  const tam = (x: number, alt: number, ust: number) => Number.isInteger(x) && x >= alt && x <= ust
  if (!tam(p.chunk_size, 100, 2048)) h.chunk_size = 'chunk_size 100 ile 2048 arasında bir tam sayı olmalıdır.'
  const ustSinir = tam(p.chunk_size, 100, 2048) ? Math.floor(p.chunk_size / 2) : null
  if (!tam(p.chunk_overlap, 0, ustSinir ?? Number.MAX_SAFE_INTEGER))
    h.chunk_overlap = `chunk_overlap 0 ile ${ustSinir ?? 'chunk_size değerinin yarısı'} arasında bir tam sayı olmalıdır.`
  if (!tam(p.top_k, 1, 50)) h.top_k = 'top_k 1 ile 50 arasında bir tam sayı olmalıdır.'
  return h
}

const IPUCLARI: Record<keyof Parametreler, string> = {
  chunk_size: '100-2048',
  chunk_overlap: '0 - chunk_size / 2',
  top_k: '1-50',
}

/** Parametre paneli (FR-10, AC-04.2): geçersiz değer kaydedilmez, hata alanın altında görünür. */
export function ParametrePaneli({
  params,
  mesgul,
  onKaydet,
}: {
  params: Parametreler
  mesgul: boolean
  onKaydet: (p: Parametreler) => void
}) {
  const [p, setP] = useState<Parametreler>(params)
  const [hatalar, setHatalar] = useState<ParametreHatalari>({})

  function gonder(e: FormEvent) {
    e.preventDefault()
    const h = parametreleriDogrula(p)
    setHatalar(h)
    if (Object.keys(h).length === 0) onKaydet(p)
  }

  const alan = (ad: keyof Parametreler) => (
    <div>
      <label htmlFor={ad} className="mono">
        {ad}
      </label>
      <input
        id={ad}
        type="number"
        value={Number.isNaN(p[ad]) ? '' : p[ad]}
        onChange={(e) => {
          setP({ ...p, [ad]: e.target.valueAsNumber })
          setHatalar({ ...hatalar, [ad]: undefined })
        }}
        aria-invalid={Boolean(hatalar[ad])}
        aria-describedby={hatalar[ad] ? `${ad}-hata` : undefined}
      />
      <span className="alan-ipucu">{IPUCLARI[ad]}</span>
      {hatalar[ad] && (
        <p id={`${ad}-hata`} className="hata-metni" role="alert">
          {hatalar[ad]}
        </p>
      )}
    </div>
  )

  return (
    <section className="kart">
      <h2>Parametreler</h2>
      <p className="kart-alt-baslik">Parça uzunluğu ve örtüşme token cinsindendir; top_k her soruda getirilen parça sayısıdır.</p>
      <form className="form" onSubmit={gonder} noValidate>
        <div className="uc-sutun">
          {alan('chunk_size')}
          {alan('chunk_overlap')}
          {alan('top_k')}
        </div>
        <div className="panel-alti">
          <span />
          <button type="submit" className="dugme" disabled={mesgul}>
            Parametreleri kaydet
          </button>
        </div>
      </form>
    </section>
  )
}

const SEVIYE_SINIFI = { Kritik: 'rozet-kirmizi', Uyarı: 'rozet-sari', Bilgi: 'rozet-mavi' } as const

/** Bulgu listesi (FR-11): kural ID, seviye, düğüm, açıklama, ölçülen ve izin verilen değer. */
export function BulguListesi({ bulgular }: { bulgular: Bulgu[] }) {
  return (
    <section className="kart">
      <div className="kart-ust">
        <h2>Bulgular</h2>
        <span className="soluk kucuk">{bulgular.length} kayıt</span>
      </div>
      {bulgular.length === 0 ? (
        <p className="soluk">Bulgu yok.</p>
      ) : (
        <table className="tablo">
          <thead>
            <tr>
              <th>Kural</th>
              <th>Seviye</th>
              <th>Düğüm</th>
              <th>Açıklama</th>
              <th>Ölçülen</th>
              <th>İzin verilen</th>
            </tr>
          </thead>
          <tbody>
            {bulgular.map((b, i) => (
              <tr key={i}>
                <td className="kimlik">{b.rule_id}</td>
                <td>
                  <span className={`rozet ${SEVIYE_SINIFI[b.severity]}`}>{b.severity}</span>
                </td>
                <td className="kimlik">{b.node}</td>
                <td>{b.message}</td>
                <td className="mono">{b.measured}</td>
                <td className="mono">{b.allowed}</td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </section>
  )
}

/** Hazır şablonlar (FR-19): pasif bileşenli şablon "Kullanılamaz" ve uygulanamaz. */
export function SablonPaneli({
  sablonlar,
  mesgul,
  onUygula,
  oneCikan = false,
}: {
  sablonlar: HazirSablon[]
  mesgul: boolean
  onUygula: (s: HazirSablon) => void
  /** Şema boşken şablonlar başlangıç seçeneği olarak öne çıkarılır. */
  oneCikan?: boolean
}) {
  return (
    <section className={`kart${oneCikan ? ' sablon-one-cikan' : ''}`}>
      <h2>Hazır şablonlar</h2>
      {oneCikan && (
        <p className="kart-alt-baslik">
          Şemanız henüz boş. Bir şablonla başlayabilir ya da şemadaki düğümlere tıklayarak bileşenleri tek tek seçebilirsiniz.
        </p>
      )}
      <ul className="liste">
        {sablonlar.map((s) => (
          <li key={s.id} className="sablon">
            <div>
              <strong>{s.name}</strong>
              {!s.available && <span className="rozet rozet-gri">{s.status_text ?? 'Kullanılamaz'}</span>}
              <p className="soluk kucuk">{s.description}</p>
            </div>
            <button type="button" className="dugme" disabled={mesgul || !s.available} onClick={() => onUygula(s)}>
              Uygula
            </button>
          </li>
        ))}
      </ul>
    </section>
  )
}

const tarihYaz = (iso: string) =>
  new Date(iso).toLocaleString('tr-TR', { day: '2-digit', month: '2-digit', year: 'numeric', hour: '2-digit', minute: '2-digit' })

/** Kaynak değeri SRS 3.5'teki gibi saklanır; proje oluşturulurken açılan ilk boş sürüm ayrıca belirtilir. */
const kaynakYaz = (s: SurumOzeti) => (s.version === 1 && s.source === 'manuel' ? 'ilk sürüm' : s.source)

/** Sürüm Geçmişi (FR-13, UC-05): numara, tarih, kaynak; seçilen sürümün içeriği gösterilir, onayla geri yüklenir. */
export function SurumPaneli({
  token,
  surumler,
  guncel,
  mesgul,
  onGeriYukle,
  onBulunamadi,
}: {
  token: string
  surumler: SurumOzeti[]
  guncel: number
  mesgul: boolean
  onGeriYukle: (surum: number) => void
  onBulunamadi: () => void
}) {
  const [incelenen, setIncelenen] = useState<SurumIcerigi | null>(null)
  const [hata, setHata] = useState('')

  async function incele(surum: number) {
    setHata('')
    try {
      setIncelenen(await istek<SurumIcerigi>(`/api/p/${encodeURIComponent(token)}/schema/versions/${surum}`))
    } catch (e) {
      if (e instanceof ApiError && e.status === 404 && e.message === 'Proje bulunamadı') onBulunamadi()
      else setHata(hataMesaji(e))
    }
  }

  return (
    <section className="kart">
      <h2>Sürüm Geçmişi</h2>
      <table className="tablo">
        <thead>
          <tr>
            <th>Sürüm</th>
            <th>Tarih</th>
            <th>Kaynak</th>
            <th />
          </tr>
        </thead>
        <tbody>
          {[...surumler].reverse().map((s) => (
            <tr key={s.version}>
              <td>
                <button type="button" className="dugme-metin" onClick={() => void incele(s.version)}
                  aria-pressed={incelenen?.version === s.version} aria-label={`Sürüm ${s.version} içeriğini göster`}>
                  {s.version}
                </button>
              </td>
              <td className="mono">{tarihYaz(s.created_at)}</td>
              <td>{kaynakYaz(s)}</td>
              <td>
                {s.version === guncel ? (
                  <span className="soluk kucuk">güncel</span>
                ) : (
                  <button type="button" className="dugme-metin" disabled={mesgul} onClick={() => onGeriYukle(s.version)}>
                    Geri Yükle
                  </button>
                )}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
      {hata && <p className="hata-metni">{hata}</p>}
      {incelenen && (
        <div className="surum-icerigi" aria-live="polite">
          <h3>Sürüm {incelenen.version} içeriği</h3>
          <ul className="kucuk">
            {DUGUMLER.map((d) => (
              <li key={d}>
                <span className="mono">{d}</span> {incelenen.nodes[d]?.name ?? 'Seçilmedi'}
                {incelenen.nodes[d]?.status === 'pasif' && ' (pasif)'}
              </li>
            ))}
            <li>
              chunk_size {incelenen.params.chunk_size}, chunk_overlap {incelenen.params.chunk_overlap}, top_k{' '}
              {incelenen.params.top_k}
            </li>
          </ul>
          {incelenen.version !== guncel && (
            <button type="button" className="dugme" disabled={mesgul} onClick={() => onGeriYukle(incelenen.version)}>
              Geri Yükle
            </button>
          )}
        </div>
      )}
    </section>
  )
}
