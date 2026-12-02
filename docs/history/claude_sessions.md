# Sesiones de Claude Code

Resumen de tres transcripciones (`reference/files/claude-sessions/*.jsonl`), sobre el proyecto que vivía en `C:\Users\camilo\Desktop\rr3`.

## 1. 2026-11-18 — análisis de APK (`d3b6609c`)
- Herramientas instaladas (scoop): apktool 3.0.3, jadx 1.5.6, radare2 6.2.6, Ghidra 12.2 (+ JDK).
- Se decompilaron 4 APK de RR3 14.0.1. `develified` y `prv3_final_beta` son idénticos (mismo MD5).
- **`develified`**: 10 bytes cambiados en el `.so` (un `cbz` → salto incondicional en `0xa8579c`; función en `0x1416554` que lee un flag global y pasa a devolver siempre 1). Propósito sin comprobar.
- **`rr3-b57`** (mod de servidor privado): ≈ 170 regiones / ≈ 10 KB cambiados; redirige a `servers.devel60.net`, menús "PRR|…", paquete `com.ea.games.r3_row`, clase `com.prr.PrrAttest`, `GetDeviceMacAddress()` devuelve SHA-256 de la firma del APK.
- Informe de portabilidad (`ANALISIS_PORT.md`, ver abajo) y 1 504 rutas de código fuente extraídas del binario.

### Conclusiones de portabilidad
Mayormente C++ (mt3D), GLES 2/3, POSIX + zlib, JNI de 124 funciones, audio FMOD. El contenido completo son 114 307 archivos (~20 GB) del CDN de EA; cada textura existe en 4 formatos (para PC sirve DXT, ≈ 3,3 GB). Los `.z` son 4 bytes de tamaño + zlib. Camino realista: *so-loader* ARM64.

## 2. 2026-11-30 (mañana) — mod y español (`dc9da409`)
- Release del port en `C:\Games\RealRacing3PC`; idioma parcheado en el exe (`en`/`en_US` → `es`/`es_ES`).
- Mod **Nordschleife v0.4.2 "TwelveScenes Full Test"**: 7 969 archivos al `.depot`; **sobrescribe 42 archivos del juego** (textos de todos los idiomas, `events.dat.nct`, cielo, destellos…), con respaldo previo. Añade series `rrce_series_10000` y `rrce_series_10001` y 13 variantes (RRCE 219–231), registradas bajo el nombre de Richmond.

## 3. 2026-11-30 → 2026-12-01 — port, datos, Ghidra (`3adbff12`, 4 MB)
- **Datos por ADB**: MTP/FTP no pueden leer `Android/data`; `adb exec-out tar` sí (39 511 archivos, 8,36 GB, verificados contra el teléfono). Ejecutar adb desde PowerShell (Git Bash reescribe `/sdcard`).
- **Modo práctica**: toolkit `SeeenW/Real-Racing-3-Mod-Tookit` (RC4 clave fija para `.nct`; `career.py` lee/escribe `events.dat`). Script `make_practice.py` convierte la serie 10001 en Time Trial (tipo 13) con Ferrari 499P (auto 570) como overlay en `userdata\.depot\data\events.dat.nct` (borrarlo revierte). Sin probar en juego al cierre.
- **Español del mod**: 18 claves `RRCE_*` (7 en chino, 11 en inglés) traducidas → `text_es.txt`/`text_en.txt` en `userdata\.depot`.
- **Teclado que se desconecta**: el port anuncia el "PC Keyboard Controller" (id 1000) una sola vez (`input_pc.cpp:297`) y nunca lo re-anuncia; pérdida de foco llama a `ResetAllInputs` (`main.cpp:854`). Sospechosos: clic de ratón (el juego pasa a táctil), pérdida de foco, reinicio de mandos al cambiar de pantalla.
- **Visor experimental** (three.js, física arcade propia): carga Nordschleife y 499P desde los `.m3g`; **no usa el motor de RR3**. El propio usuario lo descartó como objetivo.
- **Menús**: 2 291 de 2 388 `.gui` descifrados a XML (`menus_xml/`). La lógica de botones está en el `.so`.
- **Ghidra 12.2 headless** (JDK 25) sobre `libRealRacing3.so`: 41 921 funciones iniciales → 41 250 exportadas a `re/engine_src` (34 fallos). Un `.c` por 64 KB de código + `_indice.tsv`.
- **Port compilado desde fuente** (VS 2022 Build Tools, Ninja): dependencias con `get_deps.sh` (zlib v1.4, azahar ext-boost, azahar dynarmic, SDL2 2.30.11, ANGLE mmozeiko 2026-11-29, rg_etc1, stb_image). Primer cambio nativo: `[game] language=es_ES` en `rr3_pc.ini`. Cambios **sin commit** en su repo.
- **Contenido en el proyecto**: copia de 43 751 archivos / 14,7 GB en `Real-Racing-3-PC-Port\com.ea.games.r3_row` (con el mod y el save). Sin hacer: que el juego lea el contenido desde ahí (`readonly_files_dir` en el `.ini`).
- Estado al cierre: ver [../../ROADMAP.md](../../ROADMAP.md).

## Pendientes arrastrados desde las sesiones
- Probar en juego el modo práctica (serie Nordschleife convertida) y el español.
- Commitear el cambio `game_locale.h` del port.
- `libRealRacing3.so` y `re/engine_src` completos permanecen en `Desktop\rr3\re\` (no fueron copiados al workspace). El `.so` puede extraerse del APK (`lib/arm64-v8a/`).
- Los repos del port y del toolkit ya están copiados en `reference/repos/` del workspace; las rutas `Desktop\rr3\…` de este resumen son las de las sesiones originales.
