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
