# Caché de listas de assets (`asset_list_base.txtCache.txt`)

Fuente: jsonl de traspaso + `reference/files/inventories/depot_inventory/`. Reconstruido por `CC_AssetManager_LoadCacheList` (`0x01dd1440`) / `SaveCacheList` (`0x01dd64b4`).

| Campo | Valor |
|---|---|
| Magic | `0xA4F6F39D` |
| Versión | 4 |
| Cabecera | 8 bytes |
| Valor de contexto | 7469 — **no** es el número de archivos; significado pendiente |
| Registro | `path TAB hash LF` |
| Registros | 37 293 (37 292 con ruta que empieza por `/`) |

`hash` es un digest hexadecimal de 32 caracteres (aspecto de MD5; ver `cache_catalog.tsv`). `asset_list_updates.txt` aporta 790 registros de actualización.

## Descarga de assets
`CC_AssetManager_*` (`0x01dd1440…0x01dddea4`): `LoadAssetList`, `StartListDownload`, `ProcessAssetServerFile`, `FinaliseDownloadedAssetFile`, `AssetDownloadError`, `PartialsToSingleDownload`, `SyncAndClose`. Capa de archivos: `CC_FileManager_*` (`0x01d70200…`). Notas en `reverse_engineering/analysis/batch_03_cloudcell.md`.
