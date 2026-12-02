#!/usr/bin/env bash
# Baja las dependencias del port a port/third_party (no vienen en el repo).
set -euo pipefail
# Rutas relativas a este script: <WS>/RR3-Reconstruction/tools/port_build/get_deps.sh (override: RR3_WS)
WS="${RR3_WS:-$(cd "$(dirname "${BASH_SOURCE[0]}")/../../.." && pwd)}"
TP="$WS/reference/repos/Real-Racing-3-PC-Port/port/third_party"
TMP="$WS/workbench/port-build/dl"
mkdir -p "$TP" "$TMP" "$TP/single_header"
cd "$TMP"

step() { echo; echo "=== $1"; }

step "zlib v1.4"
[ -f "$TP/zlib/CMakeLists.txt" ] || git clone -q --depth 1 --branch v1.4 https://github.com/madler/zlib.git "$TP/zlib"

step "boost (azahar-emu/ext-boost)"
[ -d "$TP/boost" ] || git clone -q --depth 1 https://github.com/azahar-emu/ext-boost.git "$TP/boost"

step "dynarmic (azahar-emu, con externals)"
[ -f "$TP/dynarmic/CMakeLists.txt" ] || git clone -q --depth 1 --recurse-submodules --shallow-submodules https://github.com/azahar-emu/dynarmic.git "$TP/dynarmic"

step "SDL2 2.30.11 (VC prebuilt)"
if [ ! -f "$TP/SDL2/lib/x64/SDL2.lib" ]; then
  curl -sSL -o sdl.zip https://github.com/libsdl-org/SDL/releases/download/release-2.30.11/SDL2-devel-2.30.11-VC.zip
  unzip -q -o sdl.zip -d sdl_x && mv sdl_x/SDL2-2.30.11 "$TP/SDL2"
fi

step "ANGLE x64 (mmozeiko/build-angle 2026-11-29)"
if [ ! -f "$TP/angle/angle-x64/lib/libEGL.dll.lib" ]; then
  curl -sSL -o angle.zip https://github.com/mmozeiko/build-angle/releases/download/2026-11-29/angle-x64-2026-11-29.zip
  mkdir -p "$TP/angle/angle-x64" && unzip -q -o angle.zip -d "$TP/angle/angle-x64"
fi

step "rg_etc1 + stb_image"
curl -sSL -o "$TP/single_header/rg_etc1.h"   https://raw.githubusercontent.com/richgel999/rg-etc1/master/rg_etc1.h
curl -sSL -o "$TP/single_header/rg_etc1.cpp" https://raw.githubusercontent.com/richgel999/rg-etc1/master/rg_etc1.cpp
curl -sSL -o "$TP/single_header/stb_image.h" https://raw.githubusercontent.com/nothings/stb/master/stb_image.h

step "RESUMEN"
for d in zlib boost dynarmic SDL2 angle/angle-x64 single_header; do printf '%-20s ' "$d"; du -sh "$TP/$d" | cut -f1; done
echo "LISTO"
