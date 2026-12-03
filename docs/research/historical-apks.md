# APK históricos (1.0.56 → 14.0.1)

Colección en `reference/Historical_apks/` (zips `ARCHIVED MEDIA - Vx.y.z.zip`, `rr3_android_old.zip` y APK sueltos). Se leyó **en memoria** y solo se extrajeron los `.so` que se usan (a `reference/Historical_apks/_extracted/`). Inventario completo: [`manifests/assets/historical_apks_survey.tsv`](../../manifests/assets/historical_apks_survey.tsv) (SHA-256, tamaño y símbolos por versión y ABI).

## Qué hay

| Contenido | Versiones |
|---|---|
| `.so` con **nombres C++** (`.dynsym` completo) | 58 versiones, de la 1.0.56 a la **7.6.0** |
| `.so` **sin nombres** (solo JNI exportado: 104–124 funciones) | 15 versiones: 8.0.0–8.8.2 y 13.3.2–14.0.1 |
| ARM64 (`arm64-v8a`) | desde la 7.4.0 |
| Solo vídeo, música e imágenes, **sin binarios** | 9.0.1 – 13.2.5 (y el zip 7.6.0, cuyo APK está en `rr3_android_old.zip`) |
| Envoltorios "mod" de un sitio de terceros (`package.apk` interno) | 3.2.2 y 3.4.0: no se usan (procedencia no fiable) |

La **7.6.0 es la última build con nombres** y la 8.0.0 la primera sin ellos (el `.so` baja de 28,1 a 20,9 MB). Los símbolos se retiran en un único salto, no gradualmente.

Evolución del `.so` ARM64 (símbolos C++ definidos): 7.4.0 55 691 · 7.5.0 55 916 · **7.6.0 55 917** (2 298 vtables, 4 028 typeinfo) · 8.0.0 0 · 14.0.1 0.

## Conclusión 1: la 7.6.0 es mucho mejor diccionario que la 2.7.0

Es **ARM64**, igual que la 14.0.1, y está a dos versiones mayores de la primera build sin nombres.

| Diccionario | Clases con vtable en ambas | Pares de slots | Candidatos A/B | Clases RTTI de la 14.0.1 cubiertas |
|---|---|---|---|---|
| 2.7.0 (ARM32) | 725 | 15 913 | 1 529 | 782 de 4 482 (17,4 %) |
| **7.6.0 (ARM64)** | **1 885** | **39 299** | **7 140** | **1 684 de 4 482 (37,6 %)** |

Contraste independiente entre ambos: de las 1 423 direcciones donde los dos diccionarios proponen nombre, **el 86,3 % coincide**. Los desacuerdos son sobre todo renombrados reales de la API entre versiones (`Hud::Update` → `OnUpdate`, `OnPlanesChanged` → `OnRenderItem`), así que, cuando discrepan, se prefiere la 7.6.0.

Aviso técnico: en la 7.6.0 las vtables usan relocaciones `R_AARCH64_ABS64` con símbolo (no `RELATIVE`); la herramienta resuelve el símbolo dinámico.

## Conclusión 2: el orden de las funciones se conserva → se pueden nombrar las no virtuales

El **94,3 %** de las anclas de vtable (6 731 de 7 140) forman una cadena creciente entre la 7.6.0 y la 14.0.1. Por tramos de 1 MB de la 14.0.1, el orden se conserva en el 82–100 % de las anclas entre 0x00a00000 y 0x016fffff (≥ 96 % desde 0x00d00000), y cae al 37–61 % en 0x01d00000–0x01efffff (Cloudcell y bibliotecas). El orden de enlazado del código del juego apenas cambió, por lo que se pueden alinear, tramo a tramo y por tamaño, las funciones que quedan entre dos anclas.

### Refinamientos (tres pasadas y propagación)

La primera versión solo comparaba tamaños y dio 18 394 candidatos. Se mejoró con cuatro mecanismos, cada uno medido:

1. **Grafo de llamadas sin Ghidra.** Se decodifican las instrucciones `BL`/`B` de ARM64 directamente de los bytes de cada función (límites por `.eh_frame`). En la 7.6.0 las funciones exportadas se llaman por la **PLT**, así que además se decodifican los stubs (`adrp; ldr; br`) y las relocaciones `JUMP_SLOT`: las aristas de la 7.6.0 pasan de 15 435 a **85 814** (14.0.1: 165 480). Un par (N, F) es *coherente* si lo que F llama, traducido con los emparejamientos conocidos, es lo que N llama.
2. **Pasadas con anclas nuevas.** Los emparejamientos fuertes de una pasada (tamaño casi idéntico y al menos una llamada coincidente) pasan a ser anclas de la siguiente, y la coherencia de llamadas se suma a la puntuación de tamaño. Tres pasadas.
3. **Emparejamiento por posición.** Si un tramo tiene la misma cantidad de funciones a ambos lados y los tamaños coinciden (≥ 90 %), se empareja por posición. Es lo que permite nombrar rachas de funciones diminutas idénticas (trampolines, *getters*), que la puntuación por tamaño no distingue.
4. **Propagación por el grafo de llamadas.** Los vecinos (llamados y llamadores) sin emparejar de un par conocido se emparejan si son únicos y mutuos por tamaño; no usa el orden de enlazado.

| Medida | Resultado |
|---|---|
| Validación con anclas ocultas (1 de cada 5; 1 346) | **precisión 99,0 %** (1 224 correctas, 12 erróneas), **recuperación 90,9 %** (la primera versión: 98,8 % y 84,5 %) |
| Coherencia de llamadas de los pares por secuencia | **93,2 %** (control: par desplazado una posición, 33,7 %); anclas de vtable como referencia: 90,7 % |
| Coherencia de los pares por propagación | 81,3 % (control 25,5 %) |
| Calibración | solo el 1 % de los pares correctos (anclas ocultas recuperadas) resulta incoherente |

La validación con anclas ocultas es sobre funciones virtuales; para funciones no virtuales la medida independiente es la coherencia de llamadas.

Resultado: **24 421 candidatos** (28,2 % de las 86 466 funciones del proyecto) en `reverse_engineering/symbols/candidates_xver_v14.tsv`:

| Método | Confianza | Candidatos |
|---|---|---|
| secuencia entre anclas (7.6.0) | media | 11 748 |
| vtable (7.6.0) | media | 4 831 |
| secuencia, sin llamadas comparables ni tamaño idéntico | baja | 4 163 |
| vtable (7.6.0), voto débil o fuera de la cadena ordenada | baja | 2 242 |
| propagación por grafo de llamadas | media / baja | 976 / 371 |
| vtable (2.7.0), donde la 7.6.0 no propone nada | baja | 90 |

Confianza `media` = al menos una llamada coincidente, o mismo tamaño (≥ 40 bytes), o bloque posicional de ≥ 6 funciones con tamaños idénticos (986 candidatos). Se descartaron **923** pares con tamaño parecido pero callees incompatibles (probablemente otra función). En 67 casos un candidato de vtable *fuera* de la cadena ordenada contradecía a la secuencia (proponía métodos genéricos de clases base, síntoma de slot mal alineado): se prefiere la secuencia, con confianza baja y la alternativa en `evidence`.

### Lo que no se puede emparejar: código nuevo

Quedan **17 tramos con 25 662 funciones de la 14.0.1** (30 % del binario) donde la 7.6.0 casi no tiene funciones: p. ej. `0x178ccb8–0x1a814d4` son 9 670 funciones frente a 194; `0x1cea6e0–0x1d3f140`, 2 049 frente a 5. No es un fallo del método: es código que no existía (se comprobó que no son tramos equilibrados). Para esas regiones el diccionario no sirve y hacen falta otras técnicas (cadenas, constantes, bibliotecas conocidas como Skia o OpenSSL).

## Conclusión 3: las rutas de código fuente no sirven de puente

Las cadenas `E:\dev\builds\r3_update_a\source\…` solo existen en las builds recientes: 534 rutas en la 13.3.2 y en la 14.0.1 (99,6 % en común), 21–33 en las demás. Útiles para la 14.0.1 (ya usadas), inútiles para enlazar con la 7.6.0.

## Conclusión 4: 13.3.2 → 14.0.1 es un cambio pequeño

El `.so` ARM64 pasa de 33 097 936 a 33 110 472 bytes (+12,5 KB); del APK solo cambian los `.so`, los `.dex` y metadatos de AndroidX (1 513 entradas idénticas). Las 6 builds 13.3.2–14.0.1 (13.3.2, 13.4.5, 13.5.1, 13.6.1, 13.7.1, 14.0.1) permiten ver el desarrollo de las últimas funciones por diferencias (pendiente de hacer). El hueco 8.8.2 → 13.3.2 (9.0.1–13.2.5) **no tiene binarios** en la colección.

## Conclusión 5: el backend gráfico (OpenGL) es pequeño y ya está localizado

El bloque de 524 funciones `0x138b08c–0x138d28c` (522 envoltorios de OpenGL y 2 destructores de `ndSingleton<mtGLWrapper>`) tiene la misma cantidad de funciones en la 7.6.0 y en la 14.0.1, con tamaños idénticos en 523 de 524, y se empareja por posición. Son `wrapper_glXxx(args…, char const* archivo, int línea)` y `custom_glXxx`: trampolines de 16 bytes que saltan por una tabla de punteros que rellena `mtGLWrapper::InitPointers(int)` (`0x138d28c`; `ResetPointers()` en `0x1392dd0`). Cada llamada a GL del juego pasa la ruta y la línea de su código fuente.

Comprobación independiente con el pseudo-C de `mtTextureGL` (leído antes de tener los nombres): `FUN_0138b79c(…, 0x813D, …)` = `wrapper_glTexParameteri(uint, uint, int, char const*, int)` (`GL_TEXTURE_MAX_LEVEL`); `FUN_0138b77c(…, 0x84FE, …)` = `wrapper_glTexParameterf` (`GL_TEXTURE_MAX_ANISOTROPY_EXT`); `FUN_0138b4bc(0x84FF, &x, ruta, línea)` = `wrapper_glGetFloatv(uint, float*, char const*, int)` (`GL_MAX_TEXTURE_MAX_ANISOTROPY_EXT`).

- Tabla de despacho: [`reverse_engineering/structures/gl_wrappers_14.tsv`](../../reverse_engineering/structures/gl_wrappers_14.tsv) (522 envoltorios con su función GL, firma, slot del puntero (508 decodificados) y número de llamadores).
- Lista de trabajo: [`reverse_engineering/analysis/gl_callers_14.tsv`](../../reverse_engineering/analysis/gl_callers_14.tsv): **solo 334 funciones de las 84 636 llaman a OpenGL** (298 con candidato de nombre; 36 sin nombre, entre ellas ayudantes de compilación de shaders). Están entre `0xc1a950` y `0x158fb94`, sobre todo en `0x12d0000–0x158ffff`.
- Por clase: `mtRenderGL` 39, `mtTextureGL` 12, `mtFramebufferGL` 8, `mtShaderGL` 8, `mtRenderbufferGL` 6, `mtIndexBufferGL` 6, `mtVertexBufferGL` 6, `CarLiveryBaker` 5 (calcomanías por render a textura), `mtRenderQuery` 4, `mtRenderGLPP` 4, `ManagerFontFT` 3 (subida de glifos), más instanciaciones de `mtShaderUniformCacheGL<…>`.
- Las funciones de GL más llamadas: `glUniform1iv` (49 llamadores), `glUniformMatrix4fv` (25), `glUniform{1,2,3,4}fv` (24 cada una), `glGetIntegerv` (14), `glEnable` (11), `glBindBuffer`/`glBindTexture`/`glTexParameteri` (10 cada una).

Consecuencia para el plan gráfico: la capa que habla con OpenGL son unas 300 funciones y todas tienen nombre candidato o están a un paso. Es un primer objetivo abarcable para reconstruir código legible.

## Método

```
rr3_apk_survey.py   <carpeta> inventario.tsv                               # versiones, ABI, símbolos
rr3_extract_so.py   <zip|apk> <apk interno|-> <abi> <salida>               # extrae un .so
rr3_cross_version.py fde     --so14 14.so --ghidra-index idx.tsv --out fde.tsv
rr3_cross_version.py vtables --named 7.6.0.so --so14 14.so --fde fde.tsv --out-dir out/
rr3_seq_align.py    --named 7.6.0.so --so14 14.so --fde14 fde.tsv --aligned out/vtable_map_aligned.tsv \
                    --vtable-candidates out/vtable_candidates.tsv [--secondary otro/vtable_candidates.tsv] \
                    --passes 3 --out candidatos.tsv
rr3_gl_wrappers.py  --so14 14.so --fde14 fde.tsv --candidates candidatos.tsv --out gl_wrappers.tsv --callers-out gl_callers.tsv
```

Todo son candidatos con estado `IDENTIFIED` (AGENTS.md reglas 1 y 2); no se han aplicado a Ghidra.

## Límites y pendientes

- Los tamaños comparan ARM64 con ARM64, pero una función puede cambiar de tamaño entre versiones; los emparejamientos de funciones muy pequeñas (≤ 24 bytes) solo se aceptan por posición dentro de un bloque de longitud idéntica.
- La medida de precisión (99,0 %) es sobre anclas de vtable; para las no virtuales se usa la coherencia del grafo de llamadas (93,2 % frente a 33,7 % de control), que es un indicador y no una verificación.
- El grafo de llamadas ignora las llamadas indirectas (`blr`, vtables) y las de las que solo se conoce el destino en ejecución.
- **Hecho:** los candidatos se cargaron en la **copia** del proyecto (`ApplyCandidates.java`: 23 910 aplicados, 0 fallos; `Clase::metodo` pasa a `Clase__metodo`, confianza baja con sufijo `__q`) y se reexportó a `build/ghidra/engine_src_v3/` (85 795 funciones, 37 fallos, 30 008 con nombre). Ejemplo: `mtTextureGL__SetTextureSettingsLinearFilter` llama a `wrapper_glTexParameteri(tex, 0x2800, 0x2601, "…mtTextureGL.cpp", 0x75)`.
- Siguiente paso: reconstruir en C++ legible las 334 funciones del backend gráfico a partir de ese pseudo-C.
- Código nuevo (25 662 funciones): necesita cadenas, constantes y reconocimiento de bibliotecas (Skia, OpenSSL, curl).
