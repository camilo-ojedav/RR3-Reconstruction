# 0004 — Método de anotación de Ghidra

**Estado:** aceptada · **Origen:** traspaso técnico (`method`, `validation`)

## Decisión
- Mantener el pseudocódigo **original** intacto, generar una **copia anotada** y conservar un **diccionario reversible** de sustituciones (`symbols/functions.tsv`).
- Identificar funciones por: mensajes de diagnóstico, rutas originales de código fuente (1 692 rutas en el pseudocódigo; 1 504 extraídas del binario el 2026-11-18), referencias cruzadas, constantes, tablas y estructuras.
- No confundir llamadas textuales `FUN_` con un grafo completo de referencias cruzadas.
- Convertir direcciones Ghidra → ELF restando el image base (`0x100000`).

## Validación hecha (v3)
- 327 archivos de código y 41 250 direcciones coinciden con el índice final de Ghidra.
- Las sustituciones de v3 (5 721 en 212 archivos) son reversibles byte a byte.

## Limitaciones
- `ApplySymbols.py` **no se ha ejecutado** en Ghidra.
- 1 316 candidatos OpenSSL (OpenSSL 3.3.0) no se aplican automáticamente.
- Los nombres son sugerencias, no símbolos originales.
