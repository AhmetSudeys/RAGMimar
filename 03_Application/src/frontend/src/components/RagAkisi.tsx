import { Background, Handle, MarkerType, Position, ReactFlow, type Edge, type Node, type NodeProps } from '@xyflow/react'
import '@xyflow/react/dist/style.css'
import { useMemo } from 'react'
import type { DugumId } from '../types'
import { RAG_ASAMALARI } from './ragAsamalari'

type AsamaVerisi = { etiket: string; altEtiket?: string; secili: boolean; tiklanabilir: boolean; onSec?: () => void }
type AsamaDugumu = Node<AsamaVerisi, 'asama'>

/** Düğüm bir düğmedir; böylece fareyle de klavyeyle de seçilebilir. */
function AsamaKutusu({ data }: NodeProps<AsamaDugumu>) {
  const sinif = `asama${data.secili ? ' asama-secili' : ''}${data.tiklanabilir ? '' : ' asama-soru'}`
  return (
    <>
      <Handle type="target" position={Position.Left} id="sol" />
      <Handle type="target" position={Position.Bottom} id="alt-giris" />
      <Handle type="target" position={Position.Top} id="ust-giris" />
      {data.tiklanabilir ? (
        <button type="button" className={sinif} onClick={data.onSec} aria-pressed={data.secili}>
          <span className="asama-ad">{data.etiket}</span>
          {data.altEtiket && <span className="asama-alt">{data.altEtiket}</span>}
        </button>
      ) : (
        <div className={sinif}>
          <span className="asama-ad">{data.etiket}</span>
        </div>
      )}
      <Handle type="source" position={Position.Right} id="sag" />
      <Handle type="source" position={Position.Bottom} id="alt" />
      <Handle type="source" position={Position.Top} id="ust" />
    </>
  )
}

const DUGUM_TURLERI = { asama: AsamaKutusu }

// İndeksleme üst satırda N1 → N2 → N3 → N4; sorgulama alt satırda soru → N3, N4 → N5 → N6 → N7 (SRS 2.7).
const KONUMLAR: Record<DugumId | 'SORU', { x: number; y: number }> = {
  N1: { x: 0, y: 0 },
  N2: { x: 220, y: 0 },
  N3: { x: 440, y: 0 },
  N4: { x: 660, y: 0 },
  SORU: { x: 220, y: 170 },
  N5: { x: 660, y: 170 },
  N6: { x: 880, y: 170 },
  N7: { x: 1100, y: 170 },
}

const INDEKSLEME = 'var(--akis-indeksleme)'
const SORGULAMA = 'var(--akis-sorgulama)'

function kenar(id: string, kaynak: string, hedef: string, renk: string, tutamaclar: [string, string] = ['sag', 'sol']): Edge {
  return {
    id,
    source: kaynak,
    target: hedef,
    sourceHandle: tutamaclar[0],
    targetHandle: tutamaclar[1],
    style: { stroke: renk, strokeWidth: 2 },
    markerEnd: { type: MarkerType.ArrowClosed, color: renk },
  }
}

const KENARLAR: Edge[] = [
  kenar('N1-N2', 'N1', 'N2', INDEKSLEME),
  kenar('N2-N3', 'N2', 'N3', INDEKSLEME),
  kenar('N3-N4', 'N3', 'N4', INDEKSLEME),
  kenar('SORU-N3', 'SORU', 'N3', SORGULAMA, ['ust', 'alt-giris']),
  kenar('N4-N5', 'N4', 'N5', SORGULAMA, ['alt', 'ust-giris']),
  kenar('N5-N6', 'N5', 'N6', SORGULAMA),
  kenar('N6-N7', 'N6', 'N7', SORGULAMA),
]

interface Props {
  secili: DugumId | null
  onSec: (id: DugumId) => void
}

export function RagAkisi({ secili, onSec }: Props) {
  const dugumler = useMemo<AsamaDugumu[]>(
    () => [
      ...RAG_ASAMALARI.map((a) => ({
        id: a.id,
        type: 'asama' as const,
        position: KONUMLAR[a.id],
        data: {
          etiket: `${a.id} ${a.ad}`,
          altEtiket: a.opsiyonel ? 'opsiyonel' : undefined,
          secili: secili === a.id,
          tiklanabilir: true,
          onSec: () => onSec(a.id),
        },
      })),
      {
        id: 'SORU',
        type: 'asama' as const,
        position: KONUMLAR.SORU,
        data: { etiket: 'Kullanıcının sorusu', secili: false, tiklanabilir: false },
      },
    ],
    [secili, onSec],
  )

  return (
    <div className="akis" aria-label="RAG aşamalarının akış diyagramı">
      <ReactFlow
        nodes={dugumler}
        edges={KENARLAR}
        nodeTypes={DUGUM_TURLERI}
        colorMode="light"
        fitView
        fitViewOptions={{ padding: 0.12 }}
        nodesDraggable={false}
        nodesConnectable={false}
        elementsSelectable={false}
        panOnDrag={false}
        zoomOnScroll={false}
        zoomOnPinch={false}
        zoomOnDoubleClick={false}
        preventScrolling={false}
      >
        <Background gap={24} color="#e3e7ee" />
      </ReactFlow>
      <div className="akis-aciklama">
        <span className="cizgi cizgi-indeksleme" /> İndeksleme: dokümanlar bir kez işlenip depoya yazılır
        <span className="cizgi cizgi-sorgulama" /> Sorgulama: her soruda çalışır
      </div>
    </div>
  )
}
