# Changelog

Formato basado en [Keep a Changelog](https://keepachangelog.com/es-ES/1.1.0/).

## [0.1.0] — 2026-12-01

### Añadido
- Estructura inicial del repositorio según la propuesta del traspaso técnico.
- `rr3::core::Reader` (lector binario seguro) y `rr3::core::hashCString32` con pruebas unitarias.
- 151 símbolos de `rr3_analysis_v3` (`reverse_engineering/symbols/functions.tsv`), 1 316 candidatos OpenSSL y 10 candidatos/objetivos de investigación.
- Layouts recuperados (`TrackManager`, `TrackDesc`, `Reader`, `UpgradeAnalysis*`, `CarAnalysisRecord`) en `structures.json`.
- Notas de análisis (pistas, Skia, Cloudcell) y borradores heredados.
- Inventarios no sensibles en `manifests/assets/`.
- Historial: traspaso técnico de ChatGPT (`.jsonl`) y resúmenes de las sesiones de Claude Code.
- Documentación de formatos y ADRs 0001–0004.

## [0.1.1] — 2026-12-01

### Cambiado
- `tools/port_build/*`: rutas relativas al script (antes absolutas a `Desktop\rr3`); `RR3_WS` permite otro workspace. Verificado con un build limpio del port (209/209) y `gen_ide.cmd`.
- Los repos de referencia (port de PC y toolkit de SeeenW) se copiaron a `reference/repos/`.

## [0.1.2] — 2026-12-01

### Cambiado
- Estructura ajustada a la especificada: `reference/` (excluida de git) y `build/` dentro del repo; `include/rr3/{core,resources,tracks,vehicles,physics,race,gui}`; `docs/research/` (el historial pasa a `docs/research/history/`).
- `reference/` reorganizada en `apk/ native/ ghidra/ game_data/ userdata/` (+ `repos/ inventories/ menus_xml/ chat_sessions/`).
- `tools/port_build/*` calculan rutas desde la raíz del repo (`RR3_REPO` para sobrescribir); la salida va a `build/port-build/`. Verificado: build limpio 209/209.

### Añadido
- `reference/`: `libRealRacing3.so` (MD5 coincide con el traspaso), `ghidra/engine_src` completo, proyecto y Ghidra 12.2, `menus_xml/`.
- `reverse_engineering/ghidra_scripts/ExportDecomp.java` (script de exportación usado en la sesión de Ghidra).

## [0.1.3] — 2026-12-02

### Añadido
- README: sección "Cómo obtener los materiales" (orígenes que declara el APK, y aviso de que `reference/native/libRealRacing3.so` es la build PRR, no la vanilla).
- `docs/research/realracing3-native-arm.md`: notas del repo de terceros de la v2.7.0 (referencia, sin código copiado).
- `reverse_engineering/symbols/candidates_v270.tsv`: 48 nombres de la 2.7.0 con evidencia y ancla en la 14.0.1 (direcciones de otra build; no aplicar a Ghidra). Verificados contra el `.dynsym` del `.so` real.
- `candidates.tsv`: 17 anclas de la 14.0.1 por ruta de código (`mtTextureGL`, `mtDDS`, `mtPVR`, `SaveManager`, …).

## [0.1.4] — 2026-12-02

### Añadido
- `docs/research/rr3-2.7.0-archive.md`: análisis del paquete de archive.org de la v2.7.0. El `.so` armeabi-v7a (37 140 símbolos dinámicos, 21 314 funciones con nombre) sirve de diccionario de la 14.0.1.
- `tools/parsers/rr3_cross_version.py`: `fde` (funciones por `.eh_frame`) y `vtables` (traslado de nombres 2.7.0 → 14.0.1 por slot de vtable).
- `reverse_engineering/symbols/candidates_vtable_v14.tsv`: 1 529 candidatos (612 `media`, 917 `baja`), sin aplicar a Ghidra.
- `reverse_engineering/structures/trackdesc_properties.tsv`: los 125 nombres de propiedades de `TrackDesc` con su hash (ROADMAP #3).

### Cambiado
- ROADMAP: #3 extraído, #4 parcial; nueva limitación: la exportación de Ghidra omite 44 867 de 84 636 funciones.
- `realracing3-native-arm.md`: corregida la afirmación de GLES 1.1 (el `.so` de la 2.7.0 usa GLES 2.0 programable).

## [0.1.5] — 2026-12-02

### Añadido
- `docs/research/historical-apks.md`: análisis de los APK históricos (73 versiones con `.so`; nombres C++ hasta la 7.6.0, sin ellos desde la 8.0.0).
- `manifests/assets/historical_apks_survey.tsv`: inventario por versión y ABI (SHA-256, símbolos).
- `tools/parsers/rr3_seq_align.py`, `rr3_apk_survey.py`, `rr3_extract_so.py`; `rr3_cross_version.py vtables` acepta binarios con nombres de 64 bits (resuelve relocaciones `ABS64` con símbolo).
- `reverse_engineering/symbols/candidates_xver_v14.tsv`: 24 421 candidatos (7.6.0 → 14.0.1) sin aplicar.
- `reverse_engineering/ghidra_scripts/CreateFunctionsFromFdes.java`; `ExportDecomp.java` recibe la carpeta de salida como argumento.

### Cambiado
- `candidates_vtable_v14.tsv` (2.7.0, 1 529 filas) sustituido por `candidates_xver_v14.tsv`.
- Proyecto de Ghidra corregido sobre una copia (`build/ghidra/`): 44 334 funciones creadas desde `.eh_frame` (86 466 en total) y reexportación a pseudo-C de 85 795 funciones (41 fallos), fuera de git.
- `rr3_seq_align.py` refinado: grafo de llamadas decodificado de los bytes (BL/B, con resolución de la PLT de la 7.6.0: 15 435 → 85 814 aristas), 3 pasadas con anclas nuevas, emparejamiento por posición de bloques idénticos y propagación por vecinos. Anclas ocultas: precisión 99,0 %, recuperación 90,9 %; coherencia de llamadas 93,2 % (control 33,7 %). De 18 394 a 24 421 candidatos.
- `tools/parsers/rr3_gl_wrappers.py`, `reverse_engineering/structures/gl_wrappers_14.tsv` (522 envoltorios `wrapper_gl*`/`custom_gl*` con su slot) y `reverse_engineering/analysis/gl_callers_14.tsv` (334 funciones que llaman a OpenGL).
- `reverse_engineering/ghidra_scripts/ApplyCandidates.java`: aplica los candidatos a una copia del proyecto (23 910 renombradas, 0 fallos). Reexportación con nombres en `build/ghidra/engine_src_v3/` (85 795 funciones, 30 008 con nombre), fuera de git.

## [0.2.0] — 2026-12-03

### Añadido
- `rr3::render::TextureGL` (`include/rr3/render/`, `src/render/TextureGL.cpp`): reconstrucción de `mtTextureGL` de la 14.0.1 (23 funciones) con interfaces para GL, renderizador, formatos, TGA y mensajes; `tests/unit/test_render.cpp` (29 pruebas, unas 168 comprobaciones; se comprobó por mutación que detectan errores). Compila con GCC 16 y MSVC 19.44 `/W4`.
- `reverse_engineering/symbols/reconstructed_v14.tsv`: trazabilidad de lo reconstruido (dirección, nombre de Ghidra, estado, evidencia).
- `docs/subsystems/README.md`: sección de `mtTextureGL`.

