# tools/port_build

Scripts para compilar el port de PC (`Real-Racing-3-PC-Port`) con VS 2022 Build Tools + Ninja. Usados en las sesiones de trabajo del 2026-12-01.

Layout esperado (`<WS>` = raíz del workspace, p. ej. `S:\rr3-rebuild`):

| Qué | Dónde |
|---|---|
| Fuente del port | `<WS>\reference\repos\Real-Racing-3-PC-Port\port` |
| Dependencias (`third_party`) | `<WS>\reference\repos\Real-Racing-3-PC-Port\port\third_party` |
| Salida y descargas del build | `<WS>\workbench\port-build\{out,dl}` |

Las rutas se calculan **relativas al propio script** (`<WS>\RR3-Reconstruction\tools\port_build\`). Si el workspace está en otro sitio basta con definir `RR3_WS`.

- `get_deps.sh` — baja las dependencias a `third_party` (ver `manifests/dependencies/port_build_dependencies.tsv`). Ejecutar con Git Bash.
- `build.cmd [objetivo]` — configura (si hace falta) y compila `rr3_pc`; deja `rr3_pc.exe` en `workbench\port-build\out`.
- `gen_ide.cmd` — genera `out\compile_commands.json` y la solución de Visual Studio en `workbench\port-build\vs`.

Requisito: Visual Studio 2022 Build Tools en `C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools`.
`out/` y `vs/` son regenerables; no copiarlos entre ubicaciones (la caché de CMake guarda rutas absolutas).
