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
