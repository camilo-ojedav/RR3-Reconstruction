# ROADMAP

Prioridades heredadas del traspaso técnico (`docs/research/history/chatgpt_handoff.jsonl`, registros `roadmap`), con su estado real.

| # | Tarea | Estado |
|---|---|---|
| 1 | Construir repositorio inicial y validar compilación del lector binario | **Hecho** (v0.1.0): `rr3::core::Reader` + `hashCString32`, pruebas pasan con MSVC 2022 y GCC 16 |
| 2 | Importar los 151 símbolos acumulados de `rr3_analysis_v3` | **Hecho**: `reverse_engineering/symbols/functions.tsv`. Pendiente: probar `ApplySymbols.py` en Ghidra (nunca se ejecutó) |
| 3 | Extraer y validar los 125 nombres de propiedades de `TrackDesc` | Pendiente. Tabla en Ghidra `0x01fd3788` (ELF `0x01ed3788`, 1000 bytes); hay que resolver relocaciones `R_AARCH64_RELATIVE` (tipo 1027) en `.data.rel.ro` |
| 4 | Recuperar RTTI, vtables y jerarquías de clases | Pendiente |
| 5 | Reconstruir el sistema de carga de recursos y el formato NCT | Parcial: `TrackManager`/`TrackDesc`/`Reader` documentados; falta confirmar si los `.nct` físicos contienen directamente el stream decodificado o requieren transformación previa (el toolkit de SeeenW indica RC4 con clave fija) |
| 6 | Analizar descriptores originales y personalizados de pistas | Parcial: 13 descriptores RRCE (219–231) inventariados en `manifests/assets/track_descriptors.tsv` |
| 7 | Documentar los formatos M3G, FMC, spline y RR_AI | Pendiente |
| 8 | Relacionar interfaces XML con controladores C++ | Pendiente. 2 291 `.gui` descifrados a XML; la lógica de botones vive en el `.so` |
| 9 | Reconstruir vehículos, física y conducción IA | Pendiente |
| 10 | Integrar componentes independientes mediante pruebas | Pendiente |

## Limitaciones conocidas

- 41 921 funciones iniciales vs 41 250 exportadas: la diferencia requiere verificación.
- 671 stubs `halt_baddata` están en los registros exportados; no son funciones reconstruidas.
- Los nombres de símbolo son sugerencias respaldadas por pseudocódigo, no símbolos originales.
- No hay verificación contra el binario en ejecución. El port de PC (`reference/repos/`) permitiría enganchar funciones y comparar comportamiento: es la vía prevista para pasar de `TESTED` a `VERIFIED`.

## Idea de método (de las sesiones de trabajo)

Con Ghidra se nombra una función del `.so`, se reescribe en C++ y el port la sustituye por la reescritura mediante un hook; luego se comprueba que el juego se comporta igual. Así el motor se reconstruye función a función sin dejar de ser jugable en cada paso.
