import mermaid from 'mermaid'
import { useEffect, useId, useState, type ReactNode } from 'react'

// strict: mermaid etiketlerdeki HTML'i temizler ve tıklama olaylarını kapatır (NFR-07).
mermaid.initialize({ startOnLoad: false, securityLevel: 'strict', flowchart: { htmlLabels: false } })

function Mermaid({ kod }: { kod: string }) {
  const kimlik = useId().replace(/:/g, '')
  const [svg, setSvg] = useState<string | null>(null)
  const [hata, setHata] = useState(false)

  useEffect(() => {
    let iptal = false
    mermaid
      .render(`mermaid-${kimlik}`, kod)
      .then((sonuc) => !iptal && setSvg(sonuc.svg))
      .catch(() => !iptal && setHata(true))
    return () => {
      iptal = true
    }
  }, [kod, kimlik])

  if (hata) return <pre className="kod-blogu">{kod}</pre>
  if (svg === null) return <p className="soluk">Diyagram çiziliyor...</p>
  // SVG, securityLevel strict ile DOMPurify'dan geçmiş mermaid çıktısıdır.
  return <div className="mermaid-diyagram" dangerouslySetInnerHTML={{ __html: svg }} />
}

/** `kod` ve **kalın** dışındaki satır içi biçimler düz metin kalır. Metin React ile yazılır, HTML basılmaz. */
function satirIci(metin: string): ReactNode[] {
  return metin.split(/(`[^`]+`|\*\*[^*]+\*\*)/).map((parca, i) => {
    if (parca.startsWith('`') && parca.endsWith('`') && parca.length > 1) return <code key={i}>{parca.slice(1, -1)}</code>
    if (parca.startsWith('**') && parca.endsWith('**') && parca.length > 3) return <strong key={i}>{parca.slice(2, -2)}</strong>
    return parca
  })
}

function hucreler(satir: string): string[] {
  return satir.trim().replace(/^\||\|$/g, '').split('|').map((h) => h.trim())
}

/**
 * Üretilen README.md'nin kullandığı küçük Markdown alt kümesi: başlık, paragraf, liste, tablo, kod bloğu ve
 * mermaid. Kütüphane yerine elle işlenir; böylece içerik hiçbir zaman HTML olarak yorumlanmaz.
 */
export function Markdown({ metin }: { metin: string }) {
  const satirlar = metin.split('\n')
  const ogeler: ReactNode[] = []
  let i = 0
  while (i < satirlar.length) {
    const satir = satirlar[i]
    const anahtar = ogeler.length
    if (satir.startsWith('```')) {
      const dil = satir.slice(3).trim()
      const govde: string[] = []
      for (i++; i < satirlar.length && !satirlar[i].startsWith('```'); i++) govde.push(satirlar[i])
      i++
      const kod = govde.join('\n')
      ogeler.push(dil === 'mermaid' ? <Mermaid key={anahtar} kod={kod} /> : <pre key={anahtar} className="kod-blogu">{kod}</pre>)
      continue
    }
    const baslik = /^(#{1,3}) (.*)$/.exec(satir)
    if (baslik) {
      const Etiket = `h${baslik[1].length + 1}` as 'h2' | 'h3' | 'h4'
      ogeler.push(<Etiket key={anahtar}>{satirIci(baslik[2])}</Etiket>)
      i++
      continue
    }
    if (satir.startsWith('|')) {
      const tablo: string[] = []
      for (; i < satirlar.length && satirlar[i].startsWith('|'); i++) tablo.push(satirlar[i])
      const [ust, , ...govde] = tablo
      ogeler.push(
        <table key={anahtar} className="tablo">
          <thead>
            <tr>{hucreler(ust).map((h, j) => <th key={j}>{satirIci(h)}</th>)}</tr>
          </thead>
          <tbody>
            {govde.map((s, k) => (
              <tr key={k}>{hucreler(s).map((h, j) => <td key={j}>{satirIci(h)}</td>)}</tr>
            ))}
          </tbody>
        </table>,
      )
      continue
    }
    if (satir.startsWith('- ')) {
      const maddeler: string[] = []
      for (; i < satirlar.length && satirlar[i].startsWith('- '); i++) maddeler.push(satirlar[i].slice(2))
      ogeler.push(<ul key={anahtar}>{maddeler.map((m, j) => <li key={j}>{satirIci(m)}</li>)}</ul>)
      continue
    }
    if (satir.trim()) ogeler.push(<p key={anahtar}>{satirIci(satir)}</p>)
    i++
  }
  return <div className="markdown">{ogeler}</div>
}
