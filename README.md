# RR3-Reconstruction

Proyecto de ingeniería inversa y reconstrucción progresiva del motor de **Real Racing 3** (v14.0.1, `com.ea.games.r3_row`, ARM64).

Objetivo: un repositorio mantenible que permita **comprender, documentar, reconstruir, probar y modificar** componentes del motor, e investigar los formatos de recursos y la incorporación de circuitos personalizados.

> Este repositorio contiene **solo trabajo propio**: código, documentación, esquemas, herramientas, símbolos y pruebas sintéticas.
> Los materiales originales (APK, `libRealRacing3.so`, datos del juego, volcados de Ghidra, partidas guardadas) **nunca se versionan**; viven en `reference/`. Ver [ADR 0002](docs/decisions/0002-reference-outside-git.md).

## Estado

| Área | Estado |
|---|---|
| Binario objetivo | `libRealRacing3.so`, ELF64 ARM64, stripped, NDK r23c, image base Ghidra `0x100000` |
| Funciones exportadas por Ghidra | Exportación original (`reference/ghidra/engine_src`): 41 250 (34 fallos, 671 stubs `halt_baddata`), **incompleta**: el binario tiene 84 636 funciones según `.eh_frame`. Exportación corregida sobre una copia (`build/ghidra/engine_src_v2`, excluida de git): **85 795** (41 fallos), que cubre 84 308 de las 84 636 |
| Símbolos nombrados | 151 (`reverse_engineering/symbols/functions.tsv`) + 1 316 candidatos OpenSSL y 24 421 candidatos entre versiones (7.6.0 → 14.0.1, `candidates_xver_v14.tsv`) sin aplicar |
| Referencia con nombres | `.so` de la 7.6.0 ARM64 (última build con nombres; 41 684 funciones con nombre) y de la 2.7.0; ver [docs/research/historical-apks.md](docs/research/historical-apks.md) y [rr3-2.7.0-archive.md](docs/research/rr3-2.7.0-archive.md) |
| Código reconstruido | `rr3::core::Reader`, `rr3::core::hashCString32` y `rr3::render::TextureGL` (reconstrucción de `mtTextureGL`, 23 funciones), todo con pruebas; ninguno verificado contra el binario en ejecución |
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

## Cómo obtener los materiales

El repositorio no incluye ni redistribuye APK, `.so` ni datos del juego. Cada persona debe conseguir los suyos.

**Qué build analiza este repo.** El `libRealRacing3.so` de referencia (MD5 `7a2dc9a829797d7d48eea903a3c4de47`) es el del **`rr3-b62.apk` de Project Resurrection (PRR)**, no el del APK vanilla 14.0.1 (MD5 del `.so` vanilla: `31be4b2e5f0c18ae5ad8333d55005739`). Ambos miden 33 110 472 bytes y se diferencian en 215 regiones (≈ 19 KB, casi todo en `.text`). Las direcciones documentadas aquí valen para la build PRR.

**Orígenes que el propio APK declara** (extraídos del `.dex` y del `.so` por análisis estático; no se ha probado ninguno en vivo):

| Qué | Dirección | Dónde aparece |
|---|---|---|
| Sitio de PRR | https://prr3.devel60.net/ | `.so` y `.dex` de `rr3-b62.apk` |
| Guía de inicio ("Help: …/getting_started") | https://prr3.devel60.net/getting_started | `.dex` de `rr3-b62.apk` |
| Actualización del APK | https://prr3.devel60.net/update | `.so` y `.dex` de `rr3-b62.apk` |
| Servidor de juego PRR | `servers.devel60.net` (HTTPS en el puerto 62002) | `.so` y `.dex` de `rr3-b62.apk` |
| Host de assets PRR | `rr3bigboobies.devel60.net` | `.so` de `rr3-b62.apk`, en el lugar de `0037-assets.cloudcell.com` |
| Host de assets de EA (vanilla) | `0037-assets.cloudcell.com`, `firemonkeys.akamaized.net`; patrón `%04u-<servicio><-stage>.cloudcell.com` | `.so` del APK vanilla |

Límites de esta tabla:
- Son **nombres de host y páginas**, no URLs completas de archivos. El cliente arma la ruta de cada archivo en tiempo de ejecución a partir de `asset_list_*.txt`, y esa lógica no está reconstruida todavía.
- No se comprobó que los hosts de EA sigan activos.
- El sitio de PRR usa Anubis (protección anti-bots) y no se pudo leer de forma automática. Las instrucciones vigentes para obtener los datos están en `getting_started`; ábrela en un navegador.
- El port de PC (`reference/repos/Real-Racing-3-PC-Port`) tampoco distribuye datos: espera una copia `com.ea.games.r3_row` propia y el APK de la misma build.

## Licencia

No se declara licencia global: el proyecto estudia material propietario de EA/Firemint que no se redistribuye aquí.
Las herramientas propias podrán recibir licencias independientes más adelante. Ver [ADR 0003](docs/decisions/0003-licensing.md).
