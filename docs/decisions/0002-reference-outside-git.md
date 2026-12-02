# 0002 — Material original fuera de Git

**Estado:** aceptada · **Origen:** traspaso técnico (`decision`, `user_message_summary`)

## Decisión
- Todo recurso original descargado queda **fuera de git, sea cual sea su tamaño**.
- También fuera: datos personales, partidas guardadas, bibliotecas originales y APK.
- Se versionan: código propio, documentación, inventarios no sensibles, esquemas, herramientas y pruebas sintéticas.
- Los volcados originales de Ghidra se conservan **localmente**; se versionan los símbolos y las reconstrucciones propias.
- Los archivos pesados se usan solo como **referencia** y no se modifican.

## Ubicación
`reference/` en la raíz del repo, listada en `.gitignore` (igual que `build/`). Subcarpetas: `apk/`, `native/`, `ghidra/`, `game_data/`, `userdata/`, más `repos/`, `inventories/`, `menus_xml/` y `chat_sessions/`.
Mapa del contenido: `reference/README.md` (solo local).

**Riesgo:** al estar dentro del árbol de trabajo, `git clean -x`/`-fdx` la borraría. No usar esas opciones.

## Motivo
Los materiales son propiedad de EA/Firemint; el repo debe poder compartirse sin redistribuirlos. Además, el material pesa decenas de GB.
