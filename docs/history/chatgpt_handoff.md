# Traspaso técnico de ChatGPT (`chatgpt_handoff.jsonl`)

**Aviso del propio archivo** (último registro, `export_limitation`): es un *traspaso técnico ampliado basado en el contexto disponible*, **no** una transcripción literal de todos los mensajes. Cada línea es un objeto JSON con un campo `type`.

## Contenido por tipo (322 registros, todos JSON válidos)

| Tipo (n) | Dónde quedó en el repo |
|---|---|
| `symbol` (85), `symbol_candidate` (4), `research_target` (6) | Los 85 símbolos ya estaban en `rr3_analysis_v3` (coinciden en nombre y dirección). Los 3 `StandardRaceIntro_*` y los objetivos de investigación → `reverse_engineering/symbols/candidates.tsv` |
| `structure` (6), `structure_field` (18), `subsystem` (2) | `reverse_engineering/structures/structures.json`, `docs/subsystems/README.md` |
| `format` (2), `cache_format` (2), `algorithm` (1) | `docs/formats/*`, `include/rr3/core/Hash.hpp` |
| `binary`, `binary_section` (10), `target`, `library` (9), `apk*`, `database` | `docs/architecture/overview.md` |
| `inventory` (20), `track*` (28), `gui`, `upload_*` | `docs/formats/game-files-overview.md`, `manifests/assets/` |
| `decision` (7), `user_constraint`, `user_message_summary` | `docs/decisions/0001–0004` |
| `repository`, `repository_directory` (33), `repository_files` | Estructura de este repo |
| `agent_rule` (6), `symbol_status` | `AGENTS.md` |
| `implementation`, `implementation_decision`, `test` (3) | `rr3::core::Reader` + `tests/unit/test_core.cpp` (**ahora sí ejecutados**) |
| `roadmap` (10), `blocker` (2), `handoff` (2), `command` (9) | `ROADMAP.md` |
| `analysis_stats`, `artifact` (5), `validation`, `limitation`, `ghidra` | `README.md`, ADR 0004 |

## Artefactos que menciona y dónde están
| Artefacto | Estado ahora |
|---|---|
| `rr3_analysis_v3.zip` (327 archivos, 41 250 funciones, 151 símbolos) | Extraído íntegro a `reference/files/ghidra/rr3_analysis_v3/` (inmutable). Copias mantenidas en este repo: símbolos, docs, scripts y borradores |
| `rr3_analysis_v1.zip`, `rr3_analysis_v2.zip` | Superados por v3 (sus símbolos son subconjunto exacto de v3) → `reference/files/ghidra/_superseded/` |
| `rr3_resource_inventory.zip`, `rr3_depot_inventory_v1.zip` | Extraídos íntegros a `reference/files/inventories/`; las partes pequeñas se versionan además en `manifests/assets/` |
| JSON de WinDirStat | `reference/files/inventories/` (inventario maestro, 47 438 archivos) |

## Hallazgos de esta revisión sobre el propio traspaso
- Los 85 símbolos del jsonl coinciden con `functions.tsv` de v3 (0 discrepancias de nombre).
- `HashCString32`: el pseudocódigo resuelve las dos limitaciones que el jsonl dejaba abiertas: `char` **con signo** (extensión de signo de bytes ≥ 0x80) y cadena vacía → devuelve `0`.
- Pendiente de la sección "blocker": nunca se pudo verificar integralmente los archivos de recursos subidos. Esa verificación se hizo después contra la copia local (ver `reference/README.md`).
