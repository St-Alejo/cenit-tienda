import type { ReactNode } from "react";

/** Titular que sube desde detrás de una máscara (`.linea`) al entrar en pantalla, como el del hero. */
export function Titular({
  as: Tag = "h2",
  className = "",
  i = 0,
  children,
}: {
  as?: "h1" | "h2" | "h3";
  className?: string;
  i?: number;
  children: ReactNode;
}) {
  return (
    <Tag className={className}>
      <span className="linea">
        <span className="revela block" style={{ ["--i" as string]: i }}>
          {children}
        </span>
      </span>
    </Tag>
  );
}
