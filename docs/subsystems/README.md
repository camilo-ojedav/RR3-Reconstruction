# Subsistemas documentados

Estado de cada uno: todo es **inferido de pseudocódigo**; ninguno verificado en ejecución.

## Pistas — `TrackManager` / `TrackDesc`
- `TrackManager` (128 bytes, `rr3_1520000.c`): descriptor seleccionado (+0x00), secundario (+0x08), vector de punteros a descriptores (+0x10/+0x18/+0x20), segundo vector según flag `TrackDesc+0x60` (+0x28), colección de luces cercanas (+0x48), flag de comprobación de hashes de colisión (+0x60), vector de registros de hashes de 32 bytes (+0x68).
- `TrackDesc` (1 320 bytes, `rr3_1510000.c`): `File_Name` (+0x18), handle numérico de circuito (+0x30), nombre de búsqueda (+0x48), flags (+0x60 semántica pendiente, +0x61 colisiones), entero sin identificar (+0x64).
- Funciones: 21 símbolos `TrackManager_*` / `TrackDesc_*` (`0x01519c88`–`0x0152343c`). Detalle y formato en [../formats/track-descriptors-and-nct.md](../formats/track-descriptors-and-nct.md). Notas en `reverse_engineering/analysis/tracks.md`.

## Lectura binaria — `Reader`
16 bytes inferidos: `uint32 size` (+0), `uint32 cursor` (+4), `ptr data` (+8). Reimplementado en `rr3::core::Reader`. El original puede avanzar el cursor sin bytes suficientes; la reimplementación no.

## Metajuego — `UpgradeAnalysisManager`
Fuente original: `GameModes/Metagame/QuestManager/UpgradeAnalysisManager.cpp`. Campos: `m_nCarId`, `m_bLegacy`, `nQuestType`, `m_vAnalysisData`, `m_vAreaData`, `m_eAreaType`, `m_veLevelData`, `m_veAnalysingAreas`, `m_veLockedUpgrades`, `m_llAnalysisEndTime`, `m_nAnalysisLength`. Serialización versión 2.
`UpgradeAnalysisLevel` (24 B): `int32 state` (+0), desconocido/padding (+4), `int64 analysisEndTime` (+8), `int64 analysisLength` (+16). `UpgradeAnalysisArea` (32 B) y `CarAnalysisRecord` (40 B): sólo tamaño inferido.

## Equipos — `RaceTeamManager`
Objetivos: vueltas completadas, distancia, coches adelantados, mejor tiempo, velocidad máxima, eventos ganados/completados, coches doblados. Caché: `m_nOfflineWarningDismissedGoalId`, `m_nCachedPersonalScore`, `m_nCachedScoreGoalId`. Símbolos `LoadRaceTeamTrackRules`, `ValidateRaceTeamTrackRequirements`, `SerializeRaceTeamCachedScore`.

## Recursos y nube — Cloudcell
`CC_AssetManager_*`, `CC_FileManager_*`, `CC_BinaryBlob_*`, `AndroidAssetManagerService_ProcessDownloads`. Ver [../formats/asset-cache.md](../formats/asset-cache.md) y `reverse_engineering/analysis/batch_03_cloudcell.md`.

## Gráficos 2D — Skia
35 símbolos `Sk*` en v3 (los 17 del traspaso van de `0x017eee3c` a `0x01892b10`). Notas en `reverse_engineering/analysis/batch_02_skia.md`.

## Intro de carrera (candidatos)
`StandardRaceIntro_Initialize` (`0x0100b660`), `_SetupGridAnimation` (`0x0100beb4`), `_FindHookTransform` (`0x0100c2e8`). Sin validar; ver `reverse_engineering/symbols/candidates.tsv`.

## Gráficos mt3D — `mtTextureGL` (reconstruido)
Primer componente del backend gráfico reconstruido como C++ legible: [`include/rr3/render/TextureGL.hpp`](../../include/rr3/render/TextureGL.hpp), [`src/render/TextureGL.cpp`](../../src/render/TextureGL.cpp), pruebas en `tests/unit/test_render.cpp` (compila con GCC 16 y MSVC 19.44 `/W4`). Trazabilidad función a función en [`reverse_engineering/symbols/reconstructed_v14.tsv`](../../reverse_engineering/symbols/reconstructed_v14.tsv) (23 reconstruidas, 1 parcial, 2 sin reconstruir). Estado: `TESTED`, no `VERIFIED`.

- **Cómo habla con OpenGL**: a través de `wrapper_glXxx(args…, archivo, línea)` (tabla en [`gl_wrappers_14.tsv`](../../reverse_engineering/structures/gl_wrappers_14.tsv)). En la reconstrucción se separa en interfaces (`IGlApi`, `IRenderBackend`, `IFormatInfo`, `ITgaDecoder`, `IMessageSink`) para poder probar la lógica con un GL falso que registra las llamadas.
- **Campos** (offsets del objeto original, en la cabecera): nombre GL `+0x9c`, `mtTextureTargets` `+0xa0` (0 = 2D, 1 = cubo), destino GL `+0xa4`, almacenamiento `+0x2c/+0x30` frente a tamaño pedido `+0x34/+0x38`, nivel de mip máximo `+0x48`, formato `+0x50`, banderas `+0x5c` (lineal) y `+0x5d` (repeat), `+0xa8` (textura de error).
- **Hallazgos** (comprobados con el pseudo-C): `load` decide el formato buscando la **subcadena** `.pvr`/`.dds`/`.tga` (no solo el sufijo); `SetTextureSettingsLinearFilter` y `…NearestFilter` terminan llamando a `setRepeat` (ranura virtual `+0x50` de la vtable); la textura de error es un damero 64×64 magenta/negro RGBA4444 que se crea una sola vez y se comparte; los nombres GL se reservan de 32 en 32; `createEmpty` guarda el *índice* del último mip (`floor(log2)`) mientras que `generateMipmaps` guarda el *número* de niveles (`bit_width`), una diferencia del original que se conserva; `loadFromDataTga` no guarda el tamaño en el objeto.
- **Diferencias con la 2.7.0**: no hay `LoadFromDataDds/Pvr` separados (un único `LoadFromData` con código de formato 1 = PVR, 2 = DDS); `createFromData` pasa de 5 a 7 parámetros (formato interno y de datos separados); se añade un panel de depuración ImGui y desaparece `DrawFullScreen`.
- **Pendiente**: `LoadFromData` (PVR/DDS, depende de `mtTextureReader`), el cargador genérico, el caso especial de la pista *lemans* (`arc_lemans_pit_02_michelin`) y el registro en `VolatileManager`.

