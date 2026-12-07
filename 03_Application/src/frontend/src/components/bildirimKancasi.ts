import { useCallback, useEffect, useState } from 'react'

/** Bir işlemin tamamlandığını kısa süre gösteren bildirimin durumu. */
export function useBildirim(): [string | null, (mesaj: string) => void] {
  const [mesaj, setMesaj] = useState<string | null>(null)
  useEffect(() => {
    if (!mesaj) return
    const zamanlayici = window.setTimeout(() => setMesaj(null), 3200)
    return () => window.clearTimeout(zamanlayici)
  }, [mesaj])
  const goster = useCallback((m: string) => setMesaj(m), [])
  return [mesaj, goster]
}
