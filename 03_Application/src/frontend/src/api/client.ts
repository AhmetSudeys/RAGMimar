import type { HataDetayi, HataGovdesi } from '../types'

/** SRS 4.3 biçimindeki hata yanıtı. Ağ hatası ve beklenmeyen gövde de bu sınıfa çevrilir. */
export class ApiError extends Error {
  readonly status: number
  readonly errorCode: string
  readonly details: HataDetayi[]

  constructor(status: number, govde: HataGovdesi) {
    super(govde.message)
    this.name = 'ApiError'
    this.status = status
    this.errorCode = govde.error_code
    this.details = govde.details
  }
}

function hataGovdesiMi(deger: unknown): deger is HataGovdesi {
  if (typeof deger !== 'object' || deger === null) return false
  const g = deger as Record<string, unknown>
  return typeof g.error_code === 'string' && typeof g.message === 'string' && Array.isArray(g.details)
}

const JWT_ANAHTARI = 'ragmimar.yoneticiJwt'

/** Yönetici JWT'si oturum boyunca sessionStorage'da tutulur; null verilirse silinir (çıkış, 401). */
export function yoneticiJwtAyarla(jwt: string | null): void {
  if (jwt) sessionStorage.setItem(JWT_ANAHTARI, jwt)
  else sessionStorage.removeItem(JWT_ANAHTARI)
}

export function yoneticiJwt(): string | null {
  return sessionStorage.getItem(JWT_ANAHTARI)
}

interface IstekSecenekleri {
  method?: 'GET' | 'POST' | 'PUT' | 'DELETE'
  body?: unknown
  /** true ise yönetici JWT'si Authorization başlığına eklenir. */
  yonetici?: boolean
}

const AG_HATASI: HataGovdesi = { error_code: 'NETWORK_ERROR', message: 'Sunucuya ulaşılamadı.', details: [] }

async function gonder(yol: string, init: RequestInit): Promise<Response> {
  if (!yol.startsWith('/api/')) throw new Error(`İstek yolu /api/ ile başlamalı: ${yol}`)
  let yanit: Response
  try {
    yanit = await fetch(yol, init)
  } catch {
    throw new ApiError(0, AG_HATASI)
  }
  if (!yanit.ok) {
    const govde: unknown = await yanit.json().catch(() => null)
    if (hataGovdesiMi(govde)) throw new ApiError(yanit.status, govde)
    throw new ApiError(yanit.status, {
      error_code: 'UNEXPECTED_RESPONSE',
      message: 'Sunucudan beklenmeyen bir yanıt geldi.',
      details: [],
    })
  }
  return yanit
}

async function jsonOku<T>(yanit: Response): Promise<T> {
  const metin = await yanit.text()
  return (metin ? JSON.parse(metin) : null) as T
}

/** /api altındaki uç noktalara JSON isteği atar. 2xx dışındaki yanıtlarda ApiError fırlatır. */
export async function istek<T>(yol: string, secenekler: IstekSecenekleri = {}): Promise<T> {
  const basliklar: Record<string, string> = { Accept: 'application/json' }
  if (secenekler.body !== undefined) basliklar['Content-Type'] = 'application/json'
  const jwt = secenekler.yonetici ? yoneticiJwt() : null
  if (jwt) basliklar.Authorization = `Bearer ${jwt}`
  const yanit = await gonder(yol, {
    method: secenekler.method ?? 'GET',
    headers: basliklar,
    body: secenekler.body === undefined ? undefined : JSON.stringify(secenekler.body),
  })
  return jsonOku<T>(yanit)
}

/** Dosyayı multipart/form-data olarak 'file' alanında gönderir (FR-22). */
export async function dosyaGonder<T>(yol: string, dosya: File): Promise<T> {
  const form = new FormData()
  form.append('file', dosya)
  const yanit = await gonder(yol, { method: 'POST', headers: { Accept: 'application/json' }, body: form })
  return jsonOku<T>(yanit)
}

/**
 * Deneme Alanı oturumu açar (FR-25, FR-26): dosyalar "dosyalar" alanında, anahtarlar JSON metni olarak "anahtarlar"
 * alanında gider. Anahtarlar tarayıcıda hiçbir yere kaydedilmez; çağıran taraf form alanlarını hemen temizler.
 */
export async function denemeBaslat<T>(yol: string, dosyalar: File[], anahtarlar: Record<string, string>): Promise<T> {
  const form = new FormData()
  for (const dosya of dosyalar) form.append('dosyalar', dosya)
  form.append('anahtarlar', JSON.stringify(anahtarlar))
  const yanit = await gonder(yol, { method: 'POST', headers: { Accept: 'application/json' }, body: form })
  return jsonOku<T>(yanit)
}

/** Sayfa kapanırken de gidebilsin diye keepalive ile DELETE gönderir; hata yok sayılır. */
export function denemeKapat(yol: string): void {
  void fetch(yol, { method: 'DELETE', keepalive: true }).catch(() => undefined)
}

/** Yanıtı dosya olarak indirir; dosya adı Content-Disposition başlığından alınır (FR-21). */
export async function dosyaIndir(yol: string, yedekAd: string): Promise<void> {
  const yanit = await gonder(yol, { method: 'GET' })
  const ad = /filename="([^"]+)"/.exec(yanit.headers.get('Content-Disposition') ?? '')?.[1] ?? yedekAd
  const url = URL.createObjectURL(await yanit.blob())
  const a = document.createElement('a')
  a.href = url
  a.download = ad
  a.click()
  URL.revokeObjectURL(url)
}

/** Hata mesajı: ApiError ise sunucunun mesajı, değilse genel mesaj. */
export function hataMesaji(hata: unknown): string {
  return hata instanceof Error ? hata.message : 'Beklenmeyen bir hata oluştu.'
}
