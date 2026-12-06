import { MarkerType, type Edge } from '@xyflow/react'
import type { DugumId } from '../types'

// İndeksleme üst satırda N1 → N2 → N3 → N4; sorgulama alt satırda soru → N3, N4 → N5 → N6 → N7 (SRS 2.7).
export const KONUMLAR: Record<DugumId | 'SORU', { x: number; y: number }> = {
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

export const KENARLAR: Edge[] = [
  kenar('N1-N2', 'N1', 'N2', INDEKSLEME),
  kenar('N2-N3', 'N2', 'N3', INDEKSLEME),
  kenar('N3-N4', 'N3', 'N4', INDEKSLEME),
  kenar('SORU-N3', 'SORU', 'N3', SORGULAMA, ['ust', 'alt-giris']),
  kenar('N4-N5', 'N4', 'N5', SORGULAMA, ['alt', 'ust-giris']),
  kenar('N5-N6', 'N5', 'N6', SORGULAMA),
  kenar('N6-N7', 'N6', 'N7', SORGULAMA),
]
