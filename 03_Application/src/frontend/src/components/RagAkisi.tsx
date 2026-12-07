import { Background, Handle, Position, ReactFlow, type Node, type NodeProps } from '@xyflow/react'
import '@xyflow/react/dist/style.css'
import { useMemo } from 'react'
import type { DugumId } from '../types'
import { KENARLAR, KONUMLAR } from './akisDuzeni'
import { RAG_ASAMALARI } from './ragAsamalari'

type AsamaVerisi = {
  kod?: string
  etiket: string
  altEtiket?: string
  secili: boolean
  tiklanabilir: boolean
  onSec?: () => void
}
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
          {data.kod && <span className="asama-kod">{data.kod}</span>}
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
          kod: a.id,
          etiket: a.ad,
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
      <div className="cerceve-baslik">
        <span>Bir RAG sisteminin aşamaları</span>
        <span className="mono">7 aşama</span>
      </div>
      <ReactFlow
        nodes={dugumler}
        edges={KENARLAR}
        nodeTypes={DUGUM_TURLERI}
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
        <Background gap={22} size={1} color="#3a362f" />
      </ReactFlow>
      <div className="akis-aciklama">
        <span className="cizgi cizgi-indeksleme" /> İndeksleme: dokümanlar bir kez işlenip depoya yazılır
        <span className="cizgi cizgi-sorgulama" /> Sorgulama: her soruda çalışır
      </div>
    </div>
  )
}
