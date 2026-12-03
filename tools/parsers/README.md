# tools/parsers

Parsers binarios y XML.

| Herramienta | Qué hace |
|---|---|
| `rr3_cross_version.py fde` | Lista las funciones de la 14.0.1 desde `.eh_frame` (inicio y tamaño) y marca cuáles faltan en la exportación de Ghidra |
| `rr3_cross_version.py vtables` | Alinea las vtables de un binario con nombres (2.7.0 ARM32, 7.6.0 ARM64…) y la 14.0.1 y propone nombres por slot |
| `rr3_seq_align.py` | Extiende esos nombres a las funciones no virtuales: alineamiento por orden y tamaño entre anclas de vtable, refinado con el grafo de llamadas (BL/B de ARM64 y PLT), pasadas con anclas nuevas, emparejamiento posicional y propagación (`candidates_xver_v14.tsv`) |
| `rr3_gl_wrappers.py` | Tabla de despacho de OpenGL de la 14.0.1 (`wrapper_gl*`/`custom_gl*`, slot del puntero, llamadores) y lista de las funciones que llaman a GL |
| `rr3_apk_survey.py` | Inventario de zips/APK históricos: `.so` por versión y ABI, SHA-256, símbolos C++ |
| `rr3_extract_so.py` | Extrae un `.so` de un APK (también anidado) |

Requieren Python 3.9+ y binutils (`nm`, `c++filt`). Leen binarios de `reference/`; no los modifican. Método y resultados: [../../docs/research/historical-apks.md](../../docs/research/historical-apks.md) y [../../docs/research/rr3-2.7.0-archive.md](../../docs/research/rr3-2.7.0-archive.md).
