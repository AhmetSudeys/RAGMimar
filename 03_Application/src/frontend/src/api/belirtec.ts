/** Yapıştırılan tam bağlantıdan veya yalnızca belirteçten belirteci çıkarır; geçersizse null. */
export function belirteciAyikla(girdi: string): string | null {
  const metin = girdi.trim()
  if (!metin) return null
  const eslesme = metin.match(/\/p\/([A-Za-z0-9_-]+)/)
  if (eslesme) return eslesme[1]
  return /^[A-Za-z0-9_-]+$/.test(metin) ? metin : null
}
