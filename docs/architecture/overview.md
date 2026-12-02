# Arquitectura de Real Racing 3 (lo que se sabe)

## Binario objetivo
| | |
|---|---|
| Juego | Real Racing 3 14.0.1 (`version_code` 14001), paquete `com.ea.games.r3_row` |
| Biblioteca | `libRealRacing3.so` — ELF64 ARM64, NDK r23c, **stripped** |
| MD5 | `7a2dc9a829797d7d48eea903a3c4de47` · Build-ID `2de55b89018a3c996c8ef863db591296` |
| Ghidra | image base `0x100000`; ELF VA = dirección Ghidra − `0x100000` |
| Secciones | `.text` `0x988000` (+0x148faf0) · `.rodata` `0x388000` · `.data.rel.ro` `0x1e1aae0` · `.rela.dyn` `0xbe88` (24 B/entrada) · `.dynsym` `0x2f0` · `.init_array` `0x1f6cd90` · `.got` `0x1f6d598` · `.data` `0x1f80880` · `.bss` `0x1f94f20` |
| Tamaño | ≈ 21,5 MB de código ARM64; sólo 124 funciones exportadas (JNI) |

El APK (1 760 archivos, API mín. 26 / objetivo 36) incluye `armeabi-v7a` y `arm64-v8a`.

## Motor
- Casi todo C++: motor **mt3D** de Firemint; capa de plataforma separada en `src/ndPlatform/ndAndroid`. El binario conserva ≈ 1 500 rutas de código fuente originales (`GameModes/Metagame/QuestManager/UpgradeAnalysisManager.cpp`, …), que son la mejor pista para nombrar funciones.
- Gráficos OpenGL ES 2.0 (GLES 3 si está disponible), sin Vulkan. Quedan restos de builds de Mac/Win32 (nombres de extensiones ANGLE/GL de escritorio).
- Del sistema usa sólo libc/POSIX, hilos, sockets y zlib. Lo dependiente de Android entra por **JNI**: 124 funciones exportadas, ≈ 40 clases Java. Ciclo: `onCreateJNI → onViewCreatedJNI → onViewChangedJNI(w,h) → onViewRenderJNI` por frame.
- Mandos: `ControllerManager` (además de teclado y táctil). Audio: FMOD Ex sobre OpenSL ES.
- El canario de stack se lee en `tpidr_el0+0x28` ≈ 11 800 veces: un loader debe preparar esa zona.

## Bibliotecas de terceros embebidas
Skia (2D; **no** implica que el render 3D la use) · OpenSSL 3.3.0 (versión en `0x01c3b54c`, 1 316 candidatos) · libcurl · Expat · libpng · SQLite · FMOD (`libfmodex.so`) · Nimble (`libNimble.so`) · libc++ (`libc++_shared.so`). Se mantienen separadas del motor.

## Lo que reemplaza Java en Android
Texto (`Font`/`GlyphVector`, subido como textura), todo el HTTP (`HttpRequest`), vídeos (`MoviePlayer`); el resto (anuncios, analytics, Facebook, Play Integrity, ARCore) son accesorios.

## El port de PC (referencia)
`Real-Racing-3-PC-Port` (de PythonnXD) **no emula Android completo**: carga el ELF original con un *so-loader* (`elf_loader.cpp`), traduce ARM64→x86-64 en tiempo real con **dynarmic**, y aporta libc de Android (`rr3_bionic`), JNI falso (`jni_env.cpp`, `java_firemint.cpp`), SDL2 y ANGLE para GLES. Es la herramienta prevista para validar reconstrucciones mediante *hooks* (ver ROADMAP).

## Variantes de APK observadas
- **Vanilla 14.0.1** (`RR3 v14.0.1_row.apk`).
- **`rr3-b62.apk`**: build modificada para servidores privados de Project Resurrection (parches en el `.so`, clase `com.prr.PrrAttest`, `servers.devel60.net`).
- Otras analizadas el 2026-11-18: `develified` (10 bytes cambiados en el `.so`: salto en `0xa8579c` y función en `0x1416554` que devuelve siempre 1) y `rr3-b57` (≈ 170 regiones, ≈ 10 KB). Ver [../history/claude_sessions.md](../history/claude_sessions.md).
