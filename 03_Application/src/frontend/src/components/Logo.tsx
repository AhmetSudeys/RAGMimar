/** RAGMimar işareti: üst üste dizilmiş üç katman, indeksleme hattını anlatır. */
export function LogoIsareti() {
  return (
    <svg className="logo-isaret" viewBox="0 0 24 24" aria-hidden="true">
      <rect x="3" y="4" width="12" height="4" rx="1" fill="#e2862f" />
      <rect x="6" y="10" width="12" height="4" rx="1" fill="#ece7dd" opacity="0.85" />
      <rect x="9" y="16" width="12" height="4" rx="1" fill="#ece7dd" opacity="0.5" />
    </svg>
  )
}
