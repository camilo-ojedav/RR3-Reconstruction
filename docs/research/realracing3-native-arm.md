# Referencia: `EapRules/realracing3-native-arm`

Notas sobre un repositorio de terceros que sirve de **fuente de hechos** para documentar el juego. No se copia código suyo.

| | |
|---|---|
| Origen | https://github.com/EapRules/realracing3-native-arm |
| Copia local | `reference/repos/realracing3-native-arm/` (commit `f08f60c`, excluida de git) |
| Licencia | GPL-3.0. Este proyecto no declara licencia ([ADR 0003](../decisions/0003-licensing.md)): no se incorpora código, solo observaciones |
| Qué es | Port de Real Racing 3 **v2.7.0, armeabi-v7a (32 bits)** a consolas portátiles ARM con Linux. Carga el `libRealRacing3.so` original con un cargador ELF tipo bionic y un JNI falso |
| Binario objetivo | `libRealRacing3.so` 11 150 536 bytes, SHA-1 `615c9aa4…`, SHA-256 `dcad5752d22ea3df0070f95930aa6edee1a2662db0363ad5338deb8f94540ab9` |

## Alcance y límites

- **No es la misma build.** Aquí se analiza la 14.0.1 arm64 (build PRR, ver [README](../../README.md)); ese repo trata la 2.7.0 de 2014. Las direcciones **no son comparables**.
- No reconstruye el motor: documenta, en los comentarios de cada parche, lo que sus autores leyeron del binario.
- Todo lo que sigue sale de esos comentarios. **No se ha contrastado contra el binario.**
- Los comentarios de `android/input_bridge.cpp` sobre `Hud::`, `Playable::`, `Interactive::` y `Settings::` (con offsets `+0x…`) describen armas, enemigos y apuntado: vienen de **otro juego** (plantilla heredada del port de Vita). Se excluyen.

## Qué aporta

### 1. Nombres de símbolos de la 2.7.0
Según ese repo, el `.so` de la 2.7.0 conserva `.dynsym` con nombres C++ sin ofuscar (la 14.0.1 solo exporta 124 funciones JNI). Se recogieron 48 nombres, **verificados después contra el `.dynsym` real** (3 `xt::java::*` se descartaron porque no pertenecen a este binario, y 4 direcciones citadas caían a mitad de función y se corrigieron), con su evidencia en [`reverse_engineering/symbols/candidates_v270.tsv`](../../reverse_engineering/symbols/candidates_v270.tsv), y 17 anclas de la 14.0.1 en `candidates.tsv`.

- Una coincidencia ya comprobada: `CC_AssetManager_Class::LoadAssetList` (2.7.0, `0x94f374`) ↔ `CC_AssetManager_LoadAssetList` (14.0.1, `0x1dd3a54`, ya en `functions.tsv`). La numeración Cloudcell se conserva entre versiones.
- Las clases Java de Cloudcell se **renombraron** entre versiones: `CC_HttpRequest_Class` → `HttpRequest`, `CC_FacebookWorker_Class` → `FacebookWorker`, y `CC_GooglePlusWorker_Class` tiene como equivalente probable `GooglePlayWorker` (a confirmar).
- Ver la sección "Cómo usarlo" más abajo.

### 2. Texturas y mt3D
- `mtTextureGL::load` llama a `LoadFromDataDds`, `LoadFromDataPvr` y `LoadFromDataTga` (`const uchar*, uint, int`; la de TGA no lleva el último entero). Un fallo de descompresión ("deScrambleDataDecompression error: Z_DATA_ERROR") devuelve un puntero nulo que `LoadFromDataDds` desreferencia sin comprobar.
- Coherente con el formato `.z` ya documentado (4 bytes de tamaño + zlib), que se aplica **antes** del decodificador.
- Los assets son variantes por familia de GPU: `.dxt.dds` (Tegra), `.atc.dds` (Adreno), ETC1 (Mali) y `.ptc.pvr` (PowerVR). El motor las filtra con `isTextureFilename && !isPrimaryFilename`.
- En la 14.0.1 las anclas por ruta de código son `mtTextureGL.cpp` (5 funciones desde `0x158692c`), `mtDDS.cpp` (`0x1399190`), `mtPVR.cpp` (`0x1399440`, `0x13995a4`) y `mtTextureReader.cpp` (`0x1399868`).

### 3. Perfil de dibujo (2.7.0)
- Los sprites se envían como `TRIANGLE_STRIP` de 4 vértices con `glDrawArrays`; las mallas, indexadas con `glDrawElements`.
- Un frame típico en la 2.7.0: 128–250 draws y ≈ 43 000 triángulos. Se enlazan 58 programas y se compilan 116 shaders.
- **Corrección (comprobada en el binario):** el repo habla de GLES 1.1 de función fija, pero eso describe las tablas de su *cargador*. El `.so` de la 2.7.0 importa todo el núcleo de GLES 2.0 programable (`glCreateShader`, `glLinkProgram`, `glUniform*`…) y convierte shaders a `#version 300 es`; ver [rr3-2.7.0-archive.md](rr3-2.7.0-archive.md). El pipeline es comparable al de la 14.0.1.
- Método útil: agrupar los draws por (programa, framebuffer, modo, depth, cull, blend, indexado). Un grupo con depth activo y miles de vértices indica geometría de escena; solo quads con blend indican interfaz.

### 4. Descarga de assets
- 21 listas de assets, 12 702 entradas, comparadas por md5 contra la caché de instalación.
- `AssetDownloadService::OnUpdate` sale en su primera instrucción si `CC_AssetManager+0x8d == 1`. `ShowNoWifiMessage` lo pone a 1 y solo tres rutas lo devuelven a 0 (`CancelAllDownloads`, `ContinueDownloadingVia3G`, `OnResume`). Sin diálogo no hay botón y la barra de carga se congela. Es un mecanismo que puede explicar el bloqueo en "Downloading assets" que describe el port de PC (no comprobado en la 14.0.1).
- El host de descarga de la 2.7.0 era `0037-connect.cloudcell.com` y, según ese repo, **ya no resuelve**.
- Archivos que el juego exige en la raíz de datos: `gametext.txt`, `joystick_config.txt` (perfil `[Android Gamepad]`), `dataoffsets.txt` y las fuentes `EurostileLTStd*.otf`, `myriadp0.otf`, `HelveticaNeueBold.ttf`, `LCD.ttf`, `minion_pro_italic.otf`, `r3_symbols.ttf`, `r3_decals.ttf`. Carpetas de resolución: `assets_480x320`, `assets_960x640`, `assets_2048x1536`.

### 5. Guardado y control (2.7.0)
- `SaveManager::SavePlayerProfile` vuelca 124 bytes **sin cabecera, sin suma de verificación y sin cifrado**; el offset `+20` es `ControlMethods_e` (0–7) y `+24` el flag "flipped" (`CGlobal+0x43dc`). No hay garantía de que la 14.0.1 conserve ese formato.
- Esquemas de control: 6, 0 y 5 fuerzan acelerador 1.0; el resto lee `JoystickInput::getAcceleration()`. El esquema 7 es `Wheel_Manual` ("Wheel B").
- `TutorialMode`: `+0x5c` temporizador, `+0x68` estado, `+0x8c` fase, `+0x144` `GameTaskQueue`.

### 6. Capa de plataforma
Unas 35 clases Java con el comportamiento que el motor espera (`com.firemint.realracing3.{Font,GlyphVector,Platform,AudioStreamManager,LocalNotificationsCenter,MainActivity}`, `com.firemonkeys.cloudcellapi.*`, `com.ea.blast.*`, `com.ea.EAIO.*`). Confirma que el texto se rasteriza en Java y se sube como textura.

## Cómo usarlo

1. **Pistas para nombrar**: los nombres de `candidates_v270.tsv` orientan la búsqueda de equivalentes en la 14.0.1. Entran en `functions.tsv` solo con evidencia propia en la 14.0.1 (reglas 1 y 2 de `AGENTS.md`); aquí quedan como `IDENTIFIED` de confianza baja.
2. **Version Tracking**: el `.so` de la 2.7.0 ya está disponible en `reference/rr3_2.7.0/` (SHA-256 coincidente). Su análisis, y un primer traslado de nombres por vtable, están en [rr3-2.7.0-archive.md](rr3-2.7.0-archive.md). Importarlo en Ghidra para Version Tracking sigue siendo el siguiente salto de cobertura.
3. **Verificación**: el censo de GL de `gl_stats.cpp` es un modelo para comparar un frame del juego con el reconstruido (ROADMAP, paso de `TESTED` a `VERIFIED`).

## Qué no sirve

El cargador (derivado de gmloader-next), el empaquetado PortMaster, el emulador qemu y `eapx` son específicos del port.
