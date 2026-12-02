# Catálogo de circuitos

## Evidencia
- `rr3_11b0000.c`, `0x011b07f4`: inicializa el objeto global; lista recursos, filtra por sufijo `.bin.nct` (constante little endian 0x74636e2e6e69622e y función EndsWith comprobada), construye rutas y carga cada descriptor. La ruta `Tracks/data/` se infiere del símbolo de cadena y las asignaciones, no se ha leído directamente del binario. Luego carga `ttk.dat.nct`, con una rama de manejo de fallo.
- `rr3_1520000.c`, `0x01522398`: crea el administrador de 0x80 bytes y lo guarda a través de `PTR_DAT_0206d648`. El puntero global no es necesariamente la dirección final del objeto.
- `0x0152268c`: reserva 0x528 bytes, inicializa, llama a TrackDesc::load, compara IDs, rechaza duplicados y registra el puntero. La condición en descriptor +0x60 controla la inclusión en una segunda colección. Su significado exacto es desconocido.
- `rr3_1510000.c`, `0x0151b1e0`: el diagnóstico identifica `TrackDesc::load`. Crea una tabla de 125 entradas (0x7d) a partir de `PTR_s_File_Name_01fd3788`, mediante HashCString32. Lee pares de clave uint32 y cadena prefijada por longitud; el switch interpreta cada campo como cadena, entero, real u otro tipo. El mapa de nombres completo exige leer la tabla en Ghidra. No se ha comprobado si los archivos físicos están comprimidos o cifrados antes de entregar los datos al lector.
- `rr3_1520000.c`, `0x0152305c`: búsqueda lineal por cadena en descriptor +0x48, comparación exacta, retorna puntero o cero. `0x01522da4` busca por ID resuelto en +0x30. `0x01523298` obtiene por índice sin validación visible.
- `0x015229c0`: lee archivo de hashes de colisiones: versión uint32 (espera 1), cantidad uint32, registros con ID uint32 y string prefijado por longitud; `0x015232a4` compara con el valor esperado. Se documenta su existencia, no se propone cambiar la validación.
- `0x0152343c`: diagnóstico de splines y lista de luces más cercanas, busca `ai_spline`.

## Layout parcial (ARM64)
| Objeto | Offset | Observación |
|---|---|---|
| TrackManager | 0x00 | descriptor seleccionado por ID/nombre |
| TrackManager | 0x08 | otro descriptor seleccionado; semántica no determinada |
| TrackManager | 0x10/0x18/0x20 | inicio/fin/capacidad de vector de punteros |
| TrackManager | 0x28/0x30/0x38 | vector secundario de punteros |
| TrackManager | 0x48/0x50 | colección usada en lista de luces |
| TrackManager | 0x60 | indicador de comprobación de hashes según constructor |
| TrackManager | 0x68/0x70/0x78 | vector de registros de hash (32 bytes) |
| TrackDesc | 0x18 | string, campo 0 del switch |
| TrackDesc | 0x30 | handle del ID, no un int simple |
| TrackDesc | 0x48 | string de búsqueda por nombre |
| TrackDesc | 0x60/0x61 | indicadores, semántica parcial |

## Límites y siguiente etapa
No se encontró `nordschleife`, `nurburgring` o `nürburgring` como texto en los fragmentos exportados; no prueba ausencia del recurso. Para reconstruir el esquema de 125 campos, exportar desde Ghidra la tabla `0x01fd3788` (125 punteros de 8 bytes y cadenas referenciadas), junto con sus XREFs. Para verificar el catálogo, extraer la lista real de recursos `Tracks/data/` y un descriptor `.bin.nct` de muestra de una instalación a la que se tenga acceso legítimo. Investigar después `FUN_013bc330` (apertura de recursos), `FUN_00ca9d74` (enumeración) y referencias a `PTR_DAT_0206d648`. Ya están incluidos los fragmentos si están dentro del rango exportado.
