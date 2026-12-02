# tools/port_build

Scripts para compilar el port de PC (`Real-Racing-3-PC-Port`) con VS 2022 Build Tools + Ninja. Usados en las sesiones de trabajo del 2026-12-01.

Layout (relativo a la raíz del repo):

| Qué | Dónde |
|---|---|
| Fuente del port | `reference/repos/Real-Racing-3-PC-Port/port` |
| Dependencias (`third_party`) | `reference/repos/Real-Racing-3-PC-Port/port/third_party` |
| Salida y descargas del build | `build/port-build/{out,dl,vs}` |

Las rutas se calculan **relativas al propio script** (`<repo>\tools\port_build\`). Para usar otra raíz, define `RR3_REPO`.

- `get_deps.sh` — baja las dependencias a `third_party` (ver `manifests/dependencies/port_build_dependencies.tsv`). Ejecutar con Git Bash.
- `build.cmd [objetivo]` — configura (si hace falta) y compila `rr3_pc`; deja `rr3_pc.exe` en `build\port-build\out`.
- `gen_ide.cmd` — genera `out\compile_commands.json` y la solución de Visual Studio en `build\port-build\vs`.

Requisito: Visual Studio 2022 Build Tools en `C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools`.
`out/` y `vs/` son regenerables; no copiarlos entre ubicaciones (la caché de CMake guarda rutas absolutas).
