# Inventarios no sensibles

Derivados del APK `rr3-b62.apk`, de los manifiestos y de la copia local de datos (`com.ea.games.r3_row`). **No contienen contenido del juego**, solo listados, tamaños y hashes.

| Archivo | Contenido |
|---|---|
| `jni_exports.tsv` | Símbolos dinámicos definidos (124 JNI), VA ELF y VA Ghidra (base `0x100000`) |
| `track_descriptors.tsv` | 167 rutas `Tracks/data/*.bin.nct` referenciadas por manifiestos (no son archivos físicos) |
| `track_coverage.tsv`, `event_files.tsv` | Cobertura de pistas y archivos de eventos en el primer lote de depot |
| `depot_files.tsv`, `depot_stats.json` | Primer lote de depot recibido (2 519 archivos): ruta, tamaño, CRC32, presencia en caché/manifiestos |
| `archive_inventory.tsv` | Inventario del APK, su `res.zip` interno y `menus.zip` |
| `menus.tsv`, `menu_tags.tsv`, `menu_parse_errors.tsv` | 2 291 XML de interfaz: 2 129 analizados, 162 no estándar |
| `userdata_summary.tsv` | Solo recuentos agregados de la carpeta de usuario; sin contenido de partidas |

Los catálogos grandes **no** se versionan (18 MB + 4 MB): `asset_catalog.tsv` (114 307 registros de 1 236 manifiestos) y `cache_catalog.tsv` (37 293 rutas + hash) están en `reference/files/inventories/`.

Advertencia heredada: el catálogo no demuestra que un recurso esté instalado ni que un circuito adicional pueda cargarse. "Nordschleife" no aparece literalmente en las rutas de los manifiestos (Nürburgring sí: GP, sprint, mullenbach).
