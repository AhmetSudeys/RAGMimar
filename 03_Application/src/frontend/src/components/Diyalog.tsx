import { useEffect, useRef, type ReactNode } from 'react'

interface Props {
  acik: boolean
  baslik: string
  onKapat: () => void
  children: ReactNode
}

/** Tarayıcının yerel <dialog> öğesi: odak tuzağı ve Esc ile kapanma kendiliğinden gelir. */
export function Diyalog({ acik, baslik, onKapat, children }: Props) {
  const ref = useRef<HTMLDialogElement>(null)

  useEffect(() => {
    const d = ref.current
    if (!d) return
    if (acik && !d.open) d.showModal()
    if (!acik && d.open) d.close()
  }, [acik])

  return (
    <dialog ref={ref} className="diyalog" aria-labelledby="diyalog-baslik" onClose={onKapat}>
      <h2 id="diyalog-baslik">{baslik}</h2>
      {children}
    </dialog>
  )
}
