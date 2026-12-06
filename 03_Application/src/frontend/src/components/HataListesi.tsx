import type { HataDetayi } from '../types'

/** API hata mesajı ve alan/düğüm bazındaki ayrıntıları (SRS 4.3). */
export function HataListesi({ mesaj, detaylar }: { mesaj: string; detaylar: HataDetayi[] }) {
  return (
    <div className="hata-kutusu" role="alert">
      <p className="hata-metni">{mesaj}</p>
      {detaylar.length > 0 && (
        <ul>
          {detaylar.map((d, i) => (
            <li key={i}>
              {(d.field || d.node) && <strong>{d.field ?? d.node}: </strong>}
              {d.message}
            </li>
          ))}
        </ul>
      )}
    </div>
  )
}
