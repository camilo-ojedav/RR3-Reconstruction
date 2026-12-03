# Descriptores de pista (`Tracks/data/*.bin.nct`) y flujo `TrackDesc`

Fuentes: `TrackManager_*` / `TrackDesc_*` / `Reader_*` (ver `reverse_engineering/symbols/functions.tsv`), pseudocódigo en `reference/ghidra/rr3_analysis_v3/annotated/rr3_1510000.c` y `rr3_1520000.c`.

## Carga
1. `InitializeTrackCatalog` (`0x011b07f4`) enumera `Tracks/data/`, filtra nombres terminados en `.bin.nct` y registra los descriptores.
2. `TrackManager_LoadAndRegisterTrack` (`0x0152268c`) reserva `0x528` bytes (1320) para un `TrackDesc`, lo carga con `TrackDesc_Load` (`0x0151b1e0`) y **rechaza IDs duplicados**.
3. `TrackManager_LoadCollisionHashes` (`0x015229c0`) carga `ttk.dat.nct`: versión esperada **1**, registros de ID + cadena de hash.
4. Búsqueda: por ID (`FindById`), por nombre (`FindByName`, compara en el vector del manager) o por nombre derivado.

## Flujo decodificado (inferido del cargador)

```
repetir hasta fin de stream:
    uint32_le  property_hash
    uint32_le  string_length      (máx. 2048)
    byte[string_length] value
```

Estado: **inferido**. No está confirmado si los `.nct` físicos contienen directamente este stream o requieren una transformación previa. El toolkit de terceros (`SeeenW/Real-Racing-3-Mod-Tookit`) indica que los `.nct` usan **RC4 con una clave fija**; el flujo anterior sería el contenido ya descifrado. Pendiente de validar con una muestra.

### Cadena con prefijo de longitud (`LengthPrefixedString`)
`uint32_le length` + `byte[length]`. Longitud máxima admitida: 2048 (`0x800`). Implementada en `rr3::core::Reader::readString`.

### Tabla de propiedades
Hay una tabla de **125 punteros** a nombres de propiedades `TrackDesc`: Ghidra `0x01fd3788` (ELF `0x01ed3788`), 1000 bytes. **Extraída** (125/125): los punteros en disco están a cero y el valor está en el addend de la relocación `R_AARCH64_RELATIVE` (tipo 1027) de cada slot. Tabla con índice, nombre y hash en [`reverse_engineering/structures/trackdesc_properties.tsv`](../../reverse_engineering/structures/trackdesc_properties.tsv) (`File_Name`, `ID`, `Display_Name`, `Playable_Track`, … `glassFresnelFeedbackScale`). El orden del slot es el índice de propiedad. Falta tipar cada campo (cadena, entero, real…) a partir del `switch` de `TrackDesc_Load`.

### Hash de propiedades
`HashCString32` (`0x00e34ea0`) — ver `include/rr3/core/Hash.hpp`. Pendiente confirmar que `property_hash` usa exactamente esta función: los 125 hashes de la tabla son distintos entre sí (sin colisiones), pero falta compararlos con las claves de un `.bin.nct` descifrado.

## Descriptores en el inventario
- `manifests/assets/track_descriptors.tsv`: 167 rutas `Tracks/data/*.bin.nct` referenciadas por los manifiestos del APK (son referencias, no archivos físicos).
- El mod RRCE añade `custom-track-219 … 231.bin.nct` (2 563–2 608 bytes cada uno). Los IDs 219–231 se **infieren** de nombres de directorios y descriptores, no de una lectura binaria.
- Los circuitos RRCE usan **Richmond como plantilla** (hipótesis de confianza alta, validación binaria pendiente): `richmond.rr_ai` y `richmond_variation.m3g` tienen el mismo tamaño que en la pista original; `richmond.m3g`, `.fmc`, `.spline` difieren. Igual tamaño ≠ igual contenido.

## Eventos
`events.dat.nct` (~14 MB) define cada carrera (pista, autos, rivales, vueltas, tipo). Está cifrado (RC4, clave fija según el toolkit). Tipo de evento 13 = Time Trial. El mod RRCE añade 39 `.evt` (`richmond-rrce<ID>.evt`, `_mp.evt`, `_speedsnap.evt` para cada ID 219–231).
