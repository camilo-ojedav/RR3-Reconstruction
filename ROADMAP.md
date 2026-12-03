# ROADMAP

Prioridades heredadas del traspaso técnico (`docs/research/history/chatgpt_handoff.jsonl`, registros `roadmap`), con su estado real.

| # | Tarea | Estado |
|---|---|---|
| 1 | Construir repositorio inicial y validar compilación del lector binario | **Hecho** (v0.1.0): `rr3::core::Reader` + `hashCString32`, pruebas pasan con MSVC 2022 y GCC 16 |
| 2 | Importar los 151 símbolos acumulados de `rr3_analysis_v3` | **Hecho**: `reverse_engineering/symbols/functions.tsv`. Pendiente: probar `ApplySymbols.py` en Ghidra (nunca se ejecutó) |
| 3 | Extraer y validar los 125 nombres de propiedades de `TrackDesc` | **Extraídos** (125/125, `reverse_engineering/structures/trackdesc_properties.tsv`, relocaciones resueltas). Pendiente: validar los hashes contra un `.bin.nct` descifrado y tipar cada campo |
| 4 | Recuperar RTTI, vtables y jerarquías de clases | Parcial: 782 de 1 317 clases de la 2.7.0 tienen RTTI también en la 14.0.1 y 725 tienen vtable en ambas ([rr3-2.7.0-archive.md](docs/research/rr3-2.7.0-archive.md)). Pendiente: volcar todas las vtables y la herencia de la 14.0.1 |
| 5 | Reconstruir el sistema de carga de recursos y el formato NCT | Parcial: `TrackManager`/`TrackDesc`/`Reader` documentados; falta confirmar si los `.nct` físicos contienen directamente el stream decodificado o requieren transformación previa (el toolkit de SeeenW indica RC4 con clave fija) |
| 6 | Analizar descriptores originales y personalizados de pistas | Parcial: 13 descriptores RRCE (219–231) inventariados en `manifests/assets/track_descriptors.tsv` |
| 7 | Documentar los formatos M3G, FMC, spline y RR_AI | Pendiente |
| 8 | Relacionar interfaces XML con controladores C++ | Pendiente. 2 291 `.gui` descifrados a XML; la lógica de botones vive en el `.so` |
| 9 | Reconstruir vehículos, física y conducción IA | Pendiente |
| 9b | Reconstruir el backend gráfico (`mt3D`, 334 funciones que llaman a OpenGL) | Parcial: `mtTextureGL` reconstruido y probado (`rr3::render::TextureGL`, ver [subsistemas](docs/subsystems/README.md)). Siguiente: `mtShaderGL`, `mtFramebufferGL`, `mtVertexBufferGL`/`mtIndexBufferGL`, `mtRenderGL` |
| 10 | Integrar componentes independientes mediante pruebas | Pendiente |

## Limitaciones conocidas

- **La exportación de Ghidra es incompleta**: `.eh_frame` de la 14.0.1 lista 84 636 funciones y `engine_src` solo tiene 41 250. Faltan 44 867 (5,9 MB, 28 % del código), sobre todo código alcanzado solo por vtable. **Corregido sobre una copia** del proyecto en `build/ghidra/` (`reference/ghidra/` intacto): `CreateFunctionsFromFdes.java` creó 44 334 funciones sin fallos (proyecto: 86 466) y la reexportación (`build/ghidra/engine_src_v2/`, 140 MB, fuera de git) tiene **85 795 funciones con 41 fallos** y cubre 84 308 de las 84 636 FDE. Las 671 funciones del proyecto que no se exportan coinciden con la diferencia que ya tenía la exportación original (probablemente las externas/imports). Las líneas y archivos citados en `functions.tsv` siguen refiriéndose a la exportación original. **Con nombres aplicados** (`ApplyCandidates.java`: 23 910 funciones renombradas en la copia, 0 fallos) se reexportó a `build/ghidra/engine_src_v3/`: 85 795 funciones, 37 fallos, 30 008 (35 %) con nombre; los de confianza baja llevan el sufijo `__q` (6 028).
- El `.so` de `reference/native/` es la build **PRR** (`rr3-b62.apk`), no la vanilla; difieren en 215 regiones (≈ 19 KB).
- Los `.so` de versiones antiguas con nombres sirven de diccionario. El mejor es la **7.6.0 ARM64** (la última build con símbolos exportados): 24 421 candidatos en `reverse_engineering/symbols/candidates_xver_v14.tsv` (vtable + alineamiento ordenado entre anclas + grafo de llamadas; 99,0 % de precisión en la validación con anclas ocultas y 93,2 % de coherencia de llamadas). Ver [docs/research/historical-apks.md](docs/research/historical-apks.md). La colección no tiene binarios de la 9.0.1 a la 13.2.5.
- 671 stubs `halt_baddata` están en los registros exportados; no son funciones reconstruidas.
- Los nombres de símbolo son sugerencias respaldadas por pseudocódigo, no símbolos originales.
- No hay verificación contra el binario en ejecución. El port de PC (`reference/repos/`) permitiría enganchar funciones y comparar comportamiento: es la vía prevista para pasar de `TESTED` a `VERIFIED`.

## Idea de método (de las sesiones de trabajo)

Con Ghidra se nombra una función del `.so`, se reescribe en C++ y el port la sustituye por la reescritura mediante un hook; luego se comprueba que el juego se comporta igual. Así el motor se reconstruye función a función sin dejar de ser jugable en cada paso.
