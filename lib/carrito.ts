"use client";

import { useSyncExternalStore } from "react";

export interface Linea {
  slug: string;
  color: string;
  opcion: string;
  cantidad: number;
}

const CLAVE = "cenit-pedido";
const vacio: Linea[] = [];
let cache: Linea[] | null = null;
const oyentes = new Set<() => void>();

function leer(): Linea[] {
  if (cache) return cache;
  try {
    const v = JSON.parse(localStorage.getItem(CLAVE) ?? "[]");
    cache = Array.isArray(v) ? v : [];
  } catch {
    cache = [];
  }
  return cache!;
}

function escribir(l: Linea[]) {
  cache = l;
  try {
    localStorage.setItem(CLAVE, JSON.stringify(l));
  } catch {}
  oyentes.forEach((f) => f());
}

function suscribir(f: () => void) {
  oyentes.add(f);
  const otro = (e: StorageEvent) => {
    if (e.key === CLAVE) {
      cache = null;
      f();
    }
  };
  window.addEventListener("storage", otro);
  return () => {
    oyentes.delete(f);
    window.removeEventListener("storage", otro);
  };
}

export const useCarrito = () => useSyncExternalStore(suscribir, leer, () => vacio);

export const mismo = (a: Linea, b: Pick<Linea, "slug" | "color" | "opcion">) =>
  a.slug === b.slug && a.color === b.color && a.opcion === b.opcion;

export function agregar(item: Omit<Linea, "cantidad">, n = 1) {
  const l = leer();
  const i = l.findIndex((x) => mismo(x, item));
  if (i >= 0) escribir(l.map((x, j) => (j === i ? { ...x, cantidad: Math.min(9, x.cantidad + n) } : x)));
  else escribir([...l, { ...item, cantidad: n }]);
}

export function cambiar(item: Omit<Linea, "cantidad">, cantidad: number) {
  const l = leer();
  escribir(cantidad <= 0 ? l.filter((x) => !mismo(x, item)) : l.map((x) => (mismo(x, item) ? { ...x, cantidad: Math.min(9, cantidad) } : x)));
}

export const vaciar = () => escribir([]);
