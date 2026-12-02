# Lote 02 — Skia y utilidades gráficas

Se recibieron 20 archivos nuevos, no incluidos en el ZIP inicial. La exportación de Ghidra sigue en curso. No se presupone que las direcciones sin fragmento estén ausentes definitivamente.

## Evidencia
- Trazas `SkCanvas::draw...()` permiten nombrar métodos con confianza alta.
- Rutas `source/third_party/skia/skia_src/src/core/` prueban que Skia está integrado. No prueban que sea el motor 3D de RR3.
- `FUN_0182044c` resuelve raíces cuadráticas estrictamente en (0,1); `FUN_0180bc48` reserva un bloque con cabecera 0x28 y copia datos opcionales; `FUN_0187e718` implementa copia si el contador de referencias supera uno.
- `FUN_01874d40` lee bitmaps serializados e incluye diagnóstico de incompatibilidad con SkBitmapHeap.

## Política de nombres
Los nombres derivados de trazas conservan clase y método. Los demás son etiquetas descriptivas, no símbolos recuperados; los de confianza media necesitan confirmación. No se modifican tipos ni lógica. No se confirma la versión de Skia ni se atribuyen todos los fragmentos a ella.

## Continuación
Mantener índice acumulativo y comparar con el índice final de Ghidra por dirección, archivo y tamaño. Revisar archivos que contienen referencias al juego, recursos y streaming antes de dedicar esfuerzo a funciones gráficas genéricas.
