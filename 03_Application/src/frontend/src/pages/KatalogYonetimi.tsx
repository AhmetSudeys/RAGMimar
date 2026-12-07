import { useCallback, useEffect, useState, type FormEvent } from 'react'
import { istek } from '../api/client'
import { HataListesi } from '../components/HataListesi'
import { DUGUMLER, type DugumId, type KatalogBileseni } from '../types'
import { RAG_ASAMALARI } from '../components/ragAsamalari'
import { useYoneticiHatasi, type Hata } from '../components/yoneticiHatasi'
import { YoneticiCercevesi } from './Yonetici'

// GELISTIRME.md 6.2: düğüm türüne göre attributes alanları.
const OZELLIKLER: Record<DugumId, string[]> = {
  N1: ['formats'],
  N2: ['splitter_kind'],
  N3: ['languages', 'dimension', 'max_token', 'model'],
  N4: ['max_vectors', 'max_dimension'],
  N5: ['retriever_type'],
  N6: ['languages', 'model'],
  N7: ['languages', 'context_window', 'model'],
}
const TAM_SAYILAR = new Set(['dimension', 'max_token', 'max_vectors', 'max_dimension', 'context_window'])
const SECENEKLER: Record<string, string[]> = { formats: ['pdf', 'txt', 'md', 'html', 'docx'], languages: ['tr', 'en', 'multi'] }
const ETIKETLER: Record<string, string> = {
  formats: 'Formatlar',
  languages: 'Diller',
  splitter_kind: 'Bölme yöntemi',
  dimension: 'Vektör boyutu',
  max_token: 'En fazla token',
  model: 'Model',
  max_vectors: 'En fazla vektör',
  max_dimension: 'En fazla boyut',
  retriever_type: 'Retriever türü',
  context_window: 'Bağlam penceresi',
}

interface Form {
  name: string
  node_type: DugumId
  deployment: 'api' | 'yerel'
  langchain_class: string
  pip_package: string
  env_vars: string
  attributes: Record<string, string | string[]>
}

const BOS_FORM: Form = { name: '', node_type: 'N1', deployment: 'yerel', langchain_class: '', pip_package: '', env_vars: '', attributes: {} }

function formdan(b: KatalogBileseni): Form {
  const attributes: Form['attributes'] = {}
  for (const [ad, deger] of Object.entries(b.attributes)) attributes[ad] = Array.isArray(deger) ? (deger as string[]) : String(deger)
  return { ...b, env_vars: b.env_vars.join(', '), attributes }
}

/** Formu API gövdesine çevirir. Sayıya çevrilemeyen değer olduğu gibi gider; doğrulamayı sunucu yapar (FR-18). */
function govde(f: Form): Record<string, unknown> {
  const attributes: Record<string, unknown> = {}
  for (const ad of OZELLIKLER[f.node_type]) {
    const deger = f.attributes[ad] ?? (SECENEKLER[ad] ? [] : '')
    attributes[ad] = TAM_SAYILAR.has(ad) && /^\d+$/.test(String(deger)) ? Number(deger) : deger
  }
  const env_vars = f.env_vars.split(',').map((v) => v.trim()).filter(Boolean)
  return { name: f.name, node_type: f.node_type, deployment: f.deployment, langchain_class: f.langchain_class, pip_package: f.pip_package, env_vars, attributes }
}

function BilesenFormu({ ilk, kimlik, onBitti }: { ilk: Form; kimlik: number | null; onBitti: () => void }) {
  const [f, setF] = useState(ilk)
  const [hata, setHata] = useState<Hata>(null)
  const [mesgul, setMesgul] = useState(false)
  const hataIsle = useYoneticiHatasi(setHata)
  const alanHatasi = (alan: string) =>
    hata?.detaylar
      .filter((d) => d.field === alan)
      .map((d, i) => (
        <p key={i} className="hata-metni kucuk">
          {d.message}
        </p>
      ))
  const ozellik = (ad: string, deger: string | string[]) => setF({ ...f, attributes: { ...f.attributes, [ad]: deger } })

  async function gonder(e: FormEvent) {
    e.preventDefault()
    setMesgul(true)
    setHata(null)
    try {
      await istek(kimlik === null ? '/api/catalog' : `/api/catalog/${kimlik}`, {
        method: kimlik === null ? 'POST' : 'PUT',
        body: govde(f),
        yonetici: true,
      })
      onBitti()
    } catch (h) {
      hataIsle(h)
    } finally {
      setMesgul(false)
    }
  }

  return (
    <form className="form kart" style={{ marginTop: '1rem', maxWidth: 760 }} onSubmit={gonder} noValidate>
      <h2>{kimlik === null ? 'Yeni Bileşen' : 'Bileşeni düzenle'}</h2>
      <label htmlFor="b-ad">Ad</label>
      <input id="b-ad" value={f.name} onChange={(e) => setF({ ...f, name: e.target.value })} />
      {alanHatasi('name')}
      <label htmlFor="b-dugum">Düğüm türü</label>
      <select id="b-dugum" value={f.node_type} onChange={(e) => setF({ ...f, node_type: e.target.value as DugumId, attributes: {} })} disabled={kimlik !== null}>
        {DUGUMLER.map((d) => (
          <option key={d}>{d}</option>
        ))}
      </select>
      {alanHatasi('node_type')}
      {OZELLIKLER[f.node_type].map((ad) => (
        <div key={ad}>
          {SECENEKLER[ad] ? (
            <fieldset>
              <legend>{ETIKETLER[ad]}</legend>
              {SECENEKLER[ad].map((s) => {
                const secili = ((f.attributes[ad] as string[] | undefined) ?? []).includes(s)
                return (
                  <label key={s} className="secenek">
                    <input
                      type="checkbox"
                      checked={secili}
                      onChange={(e) => {
                        const liste = ((f.attributes[ad] as string[] | undefined) ?? []).filter((x) => x !== s)
                        ozellik(ad, e.target.checked ? [...liste, s].sort() : liste)
                      }}
                    />
                    {s}
                  </label>
                )
              })}
            </fieldset>
          ) : ad === 'retriever_type' ? (
            <>
              <label htmlFor={`b-${ad}`}>{ETIKETLER[ad]}</label>
              <select id={`b-${ad}`} value={(f.attributes[ad] as string) ?? ''} onChange={(e) => ozellik(ad, e.target.value)}>
                <option value="">Seçin</option>
                <option>dense</option>
                <option>sparse</option>
                <option>hybrid</option>
              </select>
            </>
          ) : (
            <>
              <label htmlFor={`b-${ad}`}>{ETIKETLER[ad]}</label>
              <input
                id={`b-${ad}`}
                inputMode={TAM_SAYILAR.has(ad) ? 'numeric' : undefined}
                value={(f.attributes[ad] as string) ?? ''}
                onChange={(e) => ozellik(ad, e.target.value)}
              />
            </>
          )}
          {alanHatasi(`attributes.${ad}`)}
        </div>
      ))}
      <label htmlFor="b-dagitim">Dağıtım türü</label>
      <select id="b-dagitim" value={f.deployment} onChange={(e) => setF({ ...f, deployment: e.target.value as Form['deployment'] })}>
        <option>yerel</option>
        <option>api</option>
      </select>
      {alanHatasi('deployment')}
      <label htmlFor="b-sinif">LangChain sınıf yolu</label>
      <input id="b-sinif" value={f.langchain_class} onChange={(e) => setF({ ...f, langchain_class: e.target.value })} />
      {alanHatasi('langchain_class')}
      <label htmlFor="b-pip">Pip paketi (ad==sürüm)</label>
      <input id="b-pip" value={f.pip_package} onChange={(e) => setF({ ...f, pip_package: e.target.value })} />
      {alanHatasi('pip_package')}
      <label htmlFor="b-env">Ortam değişkenleri (virgülle)</label>
      <input id="b-env" value={f.env_vars} onChange={(e) => setF({ ...f, env_vars: e.target.value })} />
      {alanHatasi('env_vars')}
      {hata && <p className="hata-metni">{hata.mesaj}</p>}
      <div className="diyalog-dugmeler">
        <button type="button" className="dugme" onClick={onBitti}>
          Vazgeç
        </button>
        <button type="submit" className="dugme dugme-ana" disabled={mesgul}>
          Kaydet
        </button>
      </div>
    </form>
  )
}

/** /admin/katalog: bileşenler düğüm türüne göre gruplu, pasifler etiketli (FR-17, FR-18, AC-11.1-AC-11.4). */
export function KatalogYonetimi() {
  const [liste, setListe] = useState<KatalogBileseni[]>([])
  const [form, setForm] = useState<{ ilk: Form; kimlik: number | null } | null>(null)
  const [hata, setHata] = useState<Hata>(null)
  const [bilgi, setBilgi] = useState<string | null>(null)
  const hataIsle = useYoneticiHatasi(setHata)

  const yukle = useCallback(() => {
    istek<KatalogBileseni[]>('/api/catalog?include_inactive=true', { yonetici: true }).then(setListe).catch(hataIsle)
    // hataIsle her çizimde yeniden oluşur; liste yalnızca açılışta ve işlemlerden sonra yüklenir.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [])
  useEffect(yukle, [yukle])

  async function sil(b: KatalogBileseni) {
    setHata(null)
    try {
      const yanit = await istek<{ result: string }>(`/api/catalog/${b.id}`, { method: 'DELETE', yonetici: true })
      setBilgi(yanit.result === 'pasif' ? `${b.name}: kullanımda olduğu için pasif yapıldı.` : `${b.name}: silindi.`)
      yukle()
    } catch (h) {
      hataIsle(h)
    }
  }

  return (
    <YoneticiCercevesi baslik="Katalog yönetimi">
      <div className="yonetici-arac">
        <button type="button" className="dugme dugme-ana" onClick={() => setForm({ ilk: BOS_FORM, kimlik: null })}>
          Yeni Bileşen
        </button>
        <span className="soluk kucuk">{liste.length} bileşen, {liste.filter((b) => b.status === 'pasif').length} pasif</span>
      </div>
      {bilgi && (
        <p className="bilgi-kutusu" role="status" style={{ marginTop: '1rem' }}>
          {bilgi}
        </p>
      )}
      {hata && <HataListesi mesaj={hata.mesaj} detaylar={hata.detaylar} />}
      {form && (
        <BilesenFormu
          key={form.kimlik ?? 'yeni'}
          ilk={form.ilk}
          kimlik={form.kimlik}
          onBitti={() => {
            setForm(null)
            yukle()
          }}
        />
      )}
      {DUGUMLER.map((d) => (
        <section key={d} className="kart katalog-bolumu">
          <h2>
            <span className="mono">{d}</span> {RAG_ASAMALARI.find((a) => a.id === d)?.ad}
          </h2>
          <table className="tablo katalog-tablo">
            <thead>
              <tr>
                <th>Ad</th>
                <th>Dağıtım</th>
                <th>Pip paketi</th>
                <th>Durum</th>
                <th />
              </tr>
            </thead>
            <tbody>
              {liste
                .filter((b) => b.node_type === d)
                .map((b) => (
                  <tr key={b.id}>
                    <td>{b.name}</td>
                    <td>
                      <span className={`etiket${b.deployment === 'api' ? ' etiket-api' : ''}`}>{b.deployment}</span>
                    </td>
                    <td className="mono">{b.pip_package}</td>
                    <td>{b.status === 'pasif' ? <span className="rozet rozet-gri">Pasif</span> : 'Aktif'}</td>
                    <td>
                      <button type="button" className="dugme-metin" onClick={() => setForm({ ilk: formdan(b), kimlik: b.id })}>
                        Düzenle
                      </button>{' '}
                      <button type="button" className="dugme-metin" onClick={() => void sil(b)}>
                        Sil
                      </button>
                    </td>
                  </tr>
                ))}
            </tbody>
          </table>
        </section>
      ))}
    </YoneticiCercevesi>
  )
}
