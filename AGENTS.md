# AGENTS.md — reglas para agentes y colaboradores

Estas reglas vienen del traspaso técnico original (`docs/research/history/chatgpt_handoff.jsonl`, registros `agent_rule` y `decision`).

## Reglas de trabajo

1. **Trazabilidad.** Toda reconstrucción conserva: dirección original, nombre Ghidra, nombre propuesto, evidencia, confianza y estado de validación.
2. **No inventar.** No inventar campos de clases ni firmas de funciones. Lo inferido se marca como inferido.
3. **Verificado = con pruebas.** Un módulo no se considera verificado sin pruebas correspondientes.
4. **Terceros separados.** Las dependencias de terceros (OpenSSL, Skia, libcurl, FMOD…) se mantienen separadas del motor.
5. **Referencia de solo lectura.** No modificar directamente `reference/`. Nunca ejecutar `git clean -x`/`-fdx` (borraría `reference/`).
6. **Incremental.** Trabajar en pasos pequeños y registrar cada descubrimiento (`reverse_engineering/analysis/`, `CHANGELOG.md`).
7. **Nada a GitHub automáticamente.** Ningún archivo se sube a ningún remoto sin que lo pida explícitamente el usuario.

## Qué va a git y qué no

| Sí | No (siempre fuera de git) |
|---|---|
| Código propio, documentación, esquemas, herramientas | Datos originales descargados (`.depot`, `Tracks`, `vehicles`…), sea cual sea el tamaño |
| Símbolos y reconstrucciones propias | Volcados originales de Ghidra (`annotated/`, `engine_src`) |
| Inventarios no sensibles (`manifests/`) | APK, `libRealRacing3.so` y otras bibliotecas originales |
| Pruebas con datos **sintéticos** | Partidas guardadas, `device_uid`, datos personales, sesiones de chat |

## Ciclo de vida de un símbolo

`UNKNOWN → IDENTIFIED → RENAMED → TYPED → RECONSTRUCTED → COMPILED → TESTED → VERIFIED`

- `RENAMED`: nombre aplicado en Ghidra (`ApplySymbols.py`) con evidencia en `functions.tsv`.
- `TESTED`: pruebas unitarias propias pasan (no implica equivalencia con el binario).
- `VERIFIED`: comportamiento comparado contra el binario original en ejecución.

Estado actual: ver tabla en [ROADMAP.md](ROADMAP.md).

## Convenciones de dirección

- Las direcciones de Ghidra incluyen el image base `0x100000`. Dirección virtual ELF = dirección Ghidra − `0x100000`.
  Ej.: tabla de propiedades `TrackDesc` en Ghidra `0x01fd3788` ↔ ELF `0x01ed3788`.
- En `functions.tsv` la columna `address` va en hexadecimal sin ceros a la izquierda (`0xa91c8c` = `FUN_00a91c8c`).
- Las llamadas textuales `FUN_xxxx` **no** equivalen a un grafo completo de referencias cruzadas (faltan llamadas indirectas e imports).

## Entorno

- C++20, CMake (presets), Python para herramientas. Shell principal: PowerShell (Windows).
- Pruebas: `cmake --preset dev && cmake --build --preset dev && ctest --preset dev`.
