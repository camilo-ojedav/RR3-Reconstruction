# 0001 — Lenguaje y herramientas

**Estado:** aceptada · **Origen:** traspaso técnico (`decision`)

## Decisión
- **C++20** para la reconstrucción semántica del motor.
- **CMake** (con presets) para compilación multiplataforma.
- **Python** para herramientas (inventarios, parsers, conversores).

## Motivo
El motor original es C++ (NDK r23c, libc++). C++20 aporta `std::span` y `constexpr` ampliado, útiles para lectores binarios seguros. CMake permite el mismo árbol en Windows (MSVC) y Linux.

## Consecuencias
- Las reconstrucciones **no** buscan compatibilidad binaria con el original; son implementaciones seguras que replican el comportamiento observado (ver `Reader`).
- Las dependencias de terceros se mantienen separadas del motor (`manifests/dependencies/`).
