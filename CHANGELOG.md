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
