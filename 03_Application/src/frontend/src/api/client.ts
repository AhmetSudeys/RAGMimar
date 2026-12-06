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

let yoneticiJwt: string | null = null

/** Yönetici girişinden sonra çağrılır; JWT yalnızca bellekte tutulur. */
export function yoneticiJwtAyarla(jwt: string | null): void {
  yoneticiJwt = jwt
}

interface IstekSecenekleri {
  method?: 'GET' | 'POST' | 'PUT' | 'DELETE'
  body?: unknown
  /** true ise yönetici JWT'si Authorization başlığına eklenir. */
  yonetici?: boolean
}

/** /api altındaki uç noktalara JSON isteği atar. 2xx dışındaki yanıtlarda ApiError fırlatır. */
export async function istek<T>(yol: string, secenekler: IstekSecenekleri = {}): Promise<T> {
  if (!yol.startsWith('/api/')) throw new Error(`İstek yolu /api/ ile başlamalı: ${yol}`)
  const basliklar: Record<string, string> = { Accept: 'application/json' }
  if (secenekler.body !== undefined) basliklar['Content-Type'] = 'application/json'
  if (secenekler.yonetici && yoneticiJwt) basliklar.Authorization = `Bearer ${yoneticiJwt}`

  let yanit: Response
  try {
    yanit = await fetch(yol, {
      method: secenekler.method ?? 'GET',
      headers: basliklar,
      body: secenekler.body === undefined ? undefined : JSON.stringify(secenekler.body),
    })
  } catch {
    throw new ApiError(0, { error_code: 'NETWORK_ERROR', message: 'Sunucuya ulaşılamadı.', details: [] })
  }

  const metin = await yanit.text()
  let govde: unknown = null
  if (metin) {
    try {
      govde = JSON.parse(metin)
    } catch {
      govde = null
    }
  }

  if (!yanit.ok) {
    if (hataGovdesiMi(govde)) throw new ApiError(yanit.status, govde)
    throw new ApiError(yanit.status, {
      error_code: 'UNEXPECTED_RESPONSE',
      message: 'Sunucudan beklenmeyen bir yanıt geldi.',
      details: [],
    })
  }
  return govde as T
}
