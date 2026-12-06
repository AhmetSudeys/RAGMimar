interface Props {
  baslik: string
  aciklama: string
}

/** Sonraki adımlarda doldurulacak ekranlar için geçici sayfa. */
export function YerTutucu({ baslik, aciklama }: Props) {
  return (
    <main className="sayfa">
      <h1>{baslik}</h1>
      <p className="soluk">{aciklama}</p>
    </main>
  )
}
