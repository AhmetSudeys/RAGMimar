/** İşlem sonucunu gösteren kısa bildirim; ekran okuyucu için role="status". */
export function Bildirim({ mesaj }: { mesaj: string | null }) {
  if (!mesaj) return null
  return (
    <div className="bildirim" role="status">
      {mesaj}
    </div>
  )
}
