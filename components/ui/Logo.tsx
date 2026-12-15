/** Logotipo «cénit»: palabra en minúsculas con el punto naranja suspendido (el cénit). */
export function Logo({ className = "", conPunto = true }: { className?: string; conPunto?: boolean }) {
  return (
    <span className={`relative inline-flex items-baseline font-semibold tracking-[-0.045em] ${className}`} role="img" aria-label="Cénit">
      <span aria-hidden="true">cénit</span>
      {conPunto && (
        <span
          aria-hidden="true"
          className="absolute -right-[0.42em] -top-[0.08em] block size-[0.3em] rounded-full bg-cenit"
        />
      )}
    </span>
  );
}

/** Isotipo: el punto dentro de un arco fino (favicon, sellos). */
export function Isotipo({ className = "" }: { className?: string }) {
  return (
    <svg viewBox="0 0 32 32" className={className} aria-hidden="true">
      <path d="M4 25a12 12 0 0 1 24 0" fill="none" stroke="currentColor" strokeWidth="2.2" strokeLinecap="round" />
      <circle cx="16" cy="8" r="4" fill="#FF5A1F" />
    </svg>
  );
}
