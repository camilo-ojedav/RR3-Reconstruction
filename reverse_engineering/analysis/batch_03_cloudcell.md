# Cloudcell y bibliotecas auxiliares

## Evidencia y alcance
- `rr3_1c30000.c`, `FUN_01c3b54c`: OpenSSL 3.3.0 (9 Apr 2024); compilado 23 May 2024 UTC para android-arm64; aarch64-linux-android21-clang. No identifica fecha ni versión de RR3.
- Skia (rutas third_party/skia), Expat (`rr3_1a00000.c`), libpng (`rr3_1a10000.c` y siguientes), libcurl (`rr3_1aa0000.c` y siguientes), Nimble (`rr3_1a60000.c` y siguientes), OpenSSL (`rr3_1ae0000.c` a `rr3_1d50000.c`, evidencia en muchos bloques), Cloudcell (`rr3_1d60000.c` a `rr3_1e00000.c`), SQLite (evidencia en `rr3_1e60000.c` a `rr3_1f10000.c`). Rangos orientativos, no clasificación de cada función.

## Recursos (rr3_1dd0000.c)
- 0x1dd1440 LoadCacheList: abre /asset_list_base.txtCache.txt y procesa registros.
- 0x1dd3a54 LoadAssetList: lee manifiesto de recursos, comprueba caché y espacio.
- 0x1dd5770 StartListDownload: inicia gestión de descarga, incluye casos ya actualizados y load-only.
- 0x1dd64b4 SaveCacheList: guarda manifiesto de caché, fsync y fclose.
- 0x1ddc7ac ProcessAssetServerFile: registra descarga exitosa.
- 0x1ddd760 FinaliseDownloadedAssetFile: compara cabecera FMASZ1, usa rutinas de descompresión con cadena 1.2.8. No se ha validado el formato con un archivo real.

## Telemetría (rr3_1e30000.c)
0x1e32484 abre base de tracker, habilita foreign_keys; 0x1e3bd78 crea las tablas session, context y event. No prueba que la partida guardada esté en SQLite.

## Próximos pasos
Cruzar AssetManager y TrackManager con manifiestos de recursos y descriptores .bin.nct reales. Obtener ELF original y tabla PTR_s_File_Name_01fd3788; verificar offset/base de carga. No se ha probado la carga de pistas modificadas.
