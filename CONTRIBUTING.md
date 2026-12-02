# Contribuir

1. Lee [AGENTS.md](AGENTS.md): reglas de trazabilidad y qué va (y qué no) a git.
2. Un cambio = un tema. Mensajes de commit estilo Conventional Commits (`feat:`, `fix:`, `docs:`, `refactor:`, `test:`, `chore:`).
3. Cada símbolo nuevo en `reverse_engineering/symbols/functions.tsv` lleva: dirección, nombre original (`FUN_…`), nombre propuesto, confianza (`alta`/`media`/`baja`), archivo y línea del pseudocódigo, evidencia.
4. Cada reconstrucción en `src/` cita en su cabecera las direcciones que reimplementa y lleva pruebas en `tests/unit/`.
5. Datos de prueba **sintéticos** en `tests/fixtures/`. Nunca archivos originales del juego.
6. Antes de abrir un PR: `cmake --build --preset dev && ctest --preset dev`.
7. No añadir al repo: APK, `.so`, `.depot`, saves, volcados de Ghidra, sesiones de chat (ver `.gitignore`).
