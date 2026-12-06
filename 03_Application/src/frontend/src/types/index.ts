// Backend veri yapılarına karşılık gelen tipler (SRS 3.5, GELISTIRME.md bölüm 6).

export const DUGUMLER = ['N1', 'N2', 'N3', 'N4', 'N5', 'N6', 'N7'] as const
export type DugumId = (typeof DUGUMLER)[number]

export type Dil = 'tr' | 'en' | 'multi' // Y-04: "çok dilli" = multi
export type Format = 'pdf' | 'txt' | 'md' | 'html' | 'docx'
export type Gizlilik = 'düşük' | 'orta' | 'yüksek'
export type ProjeDurumu = 'TASLAK' | 'GEÇERSİZ' | 'GEÇERLİ' | 'KOD_ÜRETİLDİ'
export type Dagitim = 'api' | 'yerel'
export type BulguSeviyesi = 'Kritik' | 'Uyarı' | 'Bilgi'
export type SurumKaynagi = 'manuel' | 'şablon' | 'içe aktarma' | 'geri yükleme'

/** Proje künyesi (FR-05). */
export interface Kunye {
  name: string
  description: string
  language: Dil
  formats: Format[]
  doc_count: number
  avg_pages: number
  privacy: Gizlilik
}

export interface Proje extends Kunye {
  status: ProjeDurumu
  created_at: string
  last_modified_at: string
}

/** Seçilmemiş düğüm null olur. */
export type Dugumler = Record<DugumId, { component_id: number } | null>

export interface Parametreler {
  chunk_size: number
  chunk_overlap: number
  top_k: number
}

export interface Sema {
  version_no: number
  nodes: Dugumler
  params: Parametreler
  source: SurumKaynagi
  created_at: string
}

export interface Bulgu {
  rule_id: string
  severity: BulguSeviyesi
  node: DugumId | null
  message: string
  measured: string | null
  allowed: string | null
}

export interface KatalogBileseni {
  id: number
  name: string
  node_type: DugumId
  attributes: Record<string, unknown>
  deployment: Dagitim
  langchain_class: string
  pip_package: string
  env_vars: string[]
  status: 'aktif' | 'pasif'
}

/** Standart hata gövdesi (SRS 4.3, NFR-08). */
export interface HataDetayi {
  field?: string
  node?: string
  rule?: string
  allowed?: string
  message?: string
}

export interface HataGovdesi {
  error_code: string
  message: string
  details: HataDetayi[]
}
