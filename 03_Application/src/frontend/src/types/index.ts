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
  remaining_days: number
  retention_info: string
  created_at: string
  last_modified_at: string
}

/** POST /api/projects ve /api/projects/import yanıtı. Belirteç yalnızca burada görünür. */
export interface OlusturmaYaniti {
  token: string
  path: string
  project: Proje
}

/** Kayıt için gönderilen seçim; seçilmemiş düğüm null olur. */
export type Dugumler = Record<DugumId, { component_id: number } | null>

export interface SeciliBilesen {
  component_id: number
  name: string
  deployment: Dagitim
  status: 'aktif' | 'pasif'
}

export interface Parametreler {
  chunk_size: number
  chunk_overlap: number
  top_k: number
}

export interface Bulgu {
  rule_id: string
  severity: BulguSeviyesi
  node: DugumId
  message: string
  measured: string
  allowed: string
}

/** FR-20 depolama tahmini. */
export interface Tahmin {
  computed: boolean
  vector_count: number | null
  dimension: number | null
  size_bytes: number | null
  size_gb: string | null
  text: string
}

/** GET/PUT /schema, şablon uygulama ve geri yükleme yanıtı. */
export interface SemaDurumu {
  version: number
  source: SurumKaynagi
  created_at: string
  nodes: Record<DugumId, SeciliBilesen | null>
  params: Parametreler
  status: ProjeDurumu
  missing: DugumId[]
  findings: Bulgu[]
  estimate: Tahmin
  remaining_days: number
}

export interface SurumOzeti {
  version: number
  source: SurumKaynagi
  created_at: string
}

/** GET /schema/versions/{v}: seçilen sürümün düğüm seçimleri ve parametreleri (UC-05 adım 2). */
export interface SurumIcerigi extends SurumOzeti {
  nodes: Record<DugumId, { component_id: number; name: string; status: string } | null>
  params: Parametreler
}

export interface Alternatifler {
  node: DugumId
  has_critical: boolean
  alternatives: KatalogBileseni[]
  message: string | null
}

export interface HazirSablon {
  id: number
  name: string
  description: string
  nodes: Record<DugumId, { component_id: number; name: string | null } | null>
  params: Parametreler
  available: boolean
  unavailable_nodes: DugumId[]
  status_text: string | null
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
  component_id?: number
  line?: number
  column?: number
}

export interface HataGovdesi {
  error_code: string
  message: string
  details: HataDetayi[]
}

/** GET /api/p/{belirteç}/files ve POST generate yanıtı (FR-14, FR-15, Y-27). */
export interface KodDosyalari {
  generated: boolean
  version: number | null
  current: boolean
  status: ProjeDurumu
  files: string[]
}

/** CR-01 Deneme Alanı (GELISTIRME.md 15.3). */
export interface DenemeUygunluk {
  uygun: boolean
  nedenler: string[]
  bilgiler: string[]
  gerekli_anahtarlar: string[]
  /** OpenRouter seçeneğinde istenecek anahtarlar; seçenek yoksa boş. */
  openrouter_anahtarlari: string[]
}

export type DenemeDurumu = 'HAZIRLANIYOR' | 'HAZIR' | 'HATA'

export interface DenemeOturumu {
  oturum: string
  durum: DenemeDurumu
  adim: string | null
  hata: string | null
  bilgiler: string[]
  parca_sayisi: number
}

export interface DenemeKaynak {
  dosya: string
  alinti: string
}

export interface DenemeCevap {
  cevap: string
  kaynaklar: DenemeKaynak[]
}
