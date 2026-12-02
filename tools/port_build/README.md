# tools/port_build

Scripts para compilar el port de PC (`Real-Racing-3-PC-Port`) con VS 2022 Build Tools + Ninja. Usados en las sesiones de trabajo del 2026-12-01.

- `get_deps.sh` — baja las dependencias a `port/third_party` (ver `manifests/dependencies/port_build_dependencies.tsv`).
- `build.cmd [objetivo]` — configura (si hace falta) y compila `rr3_pc`; salida en `build_rr3\out`.
- `gen_ide.cmd` — genera la solución de Visual Studio.

**Rutas absolutas**: apuntan a `C:\Users\camilo\Desktop\rr3\…` (repo del port y salida). Ajustarlas antes de usarlas en otra ubicación. Las salidas/logs de ese build están en `workbench/port-build/`.
