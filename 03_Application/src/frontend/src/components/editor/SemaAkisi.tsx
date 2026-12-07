import { Background, Handle, Position, ReactFlow, type Node, type NodeProps } from '@xyflow/react'
import '@xyflow/react/dist/style.css'
import { useMemo } from 'react'
import type { Bulgu, DugumId, SemaDurumu } from '../../types'
import { KENARLAR, KONUMLAR } from '../akisDuzeni'
import { RAG_ASAMALARI } from '../ragAsamalari'

type Rozet = 'kirmizi' | 'sari' | 'yesil'
type DugumVerisi = {
  kod?: string
  baslik: string
  bilesen: string | null
  opsiyonel: boolean
  rozet: Rozet | null
  secili: boolean
  onSec?: () => void
}
type EditorDugumu = Node<DugumVerisi, 'editor'>

const ROZET_METNI: Record<Rozet, string> = { kirmizi: 'Kritik', sari: 'Uyarı', yesil: 'Uygun' }

/** Y-11: Kritik kırmızı, Uyarı sarı; bulgu yok veya yalnızca Bilgi yeşil. */
function rozetRengi(bulgular: Bulgu[], dugum: DugumId): Rozet {
  const seviyeler = bulgular.filter((b) => b.node === dugum).map((b) => b.severity)
  if (seviyeler.includes('Kritik')) return 'kirmizi'
  if (seviyeler.includes('Uyarı')) return 'sari'
  return 'yesil'
}

function DugumKutusu({ data }: NodeProps<EditorDugumu>) {
  return (
    <>
      <Handle type="target" position={Position.Left} id="sol" />
      <Handle type="target" position={Position.Bottom} id="alt-giris" />
      <Handle type="target" position={Position.Top} id="ust-giris" />
      {data.onSec ? (
        <button type="button" className={`asama editor-dugum${data.secili ? ' asama-secili' : ''}`} onClick={data.onSec}>
          {data.kod && <span className="asama-kod">{data.kod}</span>}
          <span className="asama-ad">{data.baslik}</span>
          <span className={data.bilesen ? 'dugum-bilesen' : 'dugum-bilesen soluk'}>{data.bilesen ?? 'Seçilmedi'}</span>
          <span className="dugum-alt">
            <span className="etiket">{data.opsiyonel ? 'opsiyonel' : 'zorunlu'}</span>
            {data.rozet && <span className={`rozet rozet-${data.rozet}`}>{ROZET_METNI[data.rozet]}</span>}
          </span>
        </button>
      ) : (
        <div className="asama asama-soru">
          <span className="asama-ad">{data.baslik}</span>
        </div>
      )}
      <Handle type="source" position={Position.Right} id="sag" />
      <Handle type="source" position={Position.Bottom} id="alt" />
      <Handle type="source" position={Position.Top} id="ust" />
    </>
  )
}

const DUGUM_TURLERI = { editor: DugumKutusu }

interface Props {
  sema: SemaDurumu
  secili: DugumId | null
  onSec: (id: DugumId) => void
}

/** Şema editöründeki 7 düğüm ve veri akışı (FR-08). Rozet yalnızca seçim yapılmış düğümde görünür. */
export function SemaAkisi({ sema, secili, onSec }: Props) {
  const dugumler = useMemo<EditorDugumu[]>(
    () => [
      ...RAG_ASAMALARI.map((a) => ({
        id: a.id,
        type: 'editor' as const,
        position: KONUMLAR[a.id],
        data: {
          kod: a.id,
          baslik: a.ad,
          bilesen: sema.nodes[a.id]?.name ?? null,
          opsiyonel: a.opsiyonel,
          rozet: sema.nodes[a.id] ? rozetRengi(sema.findings, a.id) : null,
          secili: secili === a.id,
          onSec: () => onSec(a.id),
        },
      })),
      {
        id: 'SORU',
        type: 'editor' as const,
        position: KONUMLAR.SORU,
        data: { baslik: 'Kullanıcının sorusu', bilesen: null, opsiyonel: false, rozet: null, secili: false },
      },
    ],
    [sema, secili, onSec],
  )

  return (
    <div className="akis editor-akis" aria-label="Mimari şema">
      <div className="cerceve-baslik">
        <span>Bir düğüme tıklayarak bileşenini seçin</span>
        <span className="durum-satiri">
          <span className="cizgi cizgi-indeksleme" /> indeksleme
          <span className="cizgi cizgi-sorgulama" /> sorgulama
        </span>
      </div>
      <ReactFlow
        nodes={dugumler}
        edges={KENARLAR}
        nodeTypes={DUGUM_TURLERI}
        fitView
        fitViewOptions={{ padding: 0.08 }}
        nodesDraggable={false}
        nodesConnectable={false}
        elementsSelectable={false}
        panOnDrag={false}
        zoomOnScroll={false}
        zoomOnPinch={false}
        zoomOnDoubleClick={false}
        preventScrolling={false}
      >
        <Background gap={22} size={1} color="#e2ddd2" />
      </ReactFlow>
    </div>
  )
}
