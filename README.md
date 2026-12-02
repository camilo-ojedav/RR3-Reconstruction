# RR3-Reconstruction

Proyecto de ingeniería inversa y reconstrucción progresiva del motor de **Real Racing 3** (v14.0.1, `com.ea.games.r3_row`, ARM64).

Objetivo: un repositorio mantenible que permita **comprender, documentar, reconstruir, probar y modificar** componentes del motor, e investigar los formatos de recursos y la incorporación de circuitos personalizados.

> Este repositorio contiene **solo trabajo propio**: código, documentación, esquemas, herramientas, símbolos y pruebas sintéticas.
> Los materiales originales (APK, `libRealRacing3.so`, datos del juego, volcados de Ghidra, partidas guardadas) **nunca se versionan**; viven en `reference/`. Ver [ADR 0002](docs/decisions/0002-reference-outside-git.md).

## Estado

| Área | Estado |
|---|---|
| Binario objetivo | `libRealRacing3.so`, ELF64 ARM64, stripped, NDK r23c, image base Ghidra `0x100000` |
| Funciones exportadas por Ghidra | 41 250 (34 fallos de decompilación, 671 stubs `halt_baddata`) |
| Símbolos nombrados | 151 (`reverse_engineering/symbols/functions.tsv`) + 1 316 candidatos OpenSSL sin aplicar |
| Código reconstruido | `rr3::core::Reader`, `rr3::core::hashCString32` (con pruebas) |
| Verificación contra el binario en ejecución | **ninguna todavía** |

Detalle y prioridades en [ROADMAP.md](ROADMAP.md). Historial de cómo se llegó aquí en [docs/research/history/](docs/research/history/).

## Estructura

```
include/rr3/        cabeceras públicas y tipos recuperados
src/                reconstrucción semántica en C++20 (core, resources, tracks, vehicles, physics, race, gui, metagame, platform)
reverse_engineering/
  symbols/          dirección ↔ nombre (functions.tsv es la fuente de verdad)
  structures/       layouts de objetos recuperados (structures.json)
  signatures/       firmas de funciones
  ghidra_scripts/   herramientas repetibles (ApplySymbols.py)
  analysis/         evidencia e investigación (+ drafts/ de reconstrucciones heredadas)
docs/
  architecture/  formats/  subsystems/  decisions/  history/
tools/              inventory/  parsers/  converters/  port_build/
tests/              unit/  integration/  fixtures/ (solo datos sintéticos)
resources/          gui/  schemas/  config/   (solo material propio o autorizado)
manifests/          assets/ (inventarios no sensibles)  dependencies/
patches/            modificaciones reproducibles y autorizadas
```

`reference/` y `build/` están en `.gitignore`.

## Compilar y probar

Requiere CMake ≥ 3.21 y un compilador C++20 (MSVC 2022, GCC, Clang).

```powershell
cmake --preset dev
cmake --build --preset dev
ctest --preset dev
```

## Material de referencia

El material original vive en `reference/`, **dentro del repo pero excluido de git**: `apk/`, `native/`, `ghidra/`, `game_data/`, `userdata/` y además `repos/` (port de PC y toolkit), `inventories/`, `menus_xml/` y `chat_sessions/`. La salida de compilaciones va a `build/` (también excluida).
El mapa completo está en `reference/README.md` (solo existe en el equipo local).

> **No ejecutes `git clean -x` / `-fdx`** en este repo: borraría `reference/` (≈ 25 GB que no están en ningún remoto).

## Licencia

No se declara licencia global: el proyecto estudia material propietario de EA/Firemint que no se redistribuye aquí.
Las herramientas propias podrán recibir licencias independientes más adelante. Ver [ADR 0003](docs/decisions/0003-licensing.md).
