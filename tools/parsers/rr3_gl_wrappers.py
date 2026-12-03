#!/usr/bin/env python3
"""Tabla de despacho de OpenGL de la 14.0.1: cada envoltorio `wrapper_glXxx` / `custom_glXxx` (con su slot de puntero y los
llamadores que tiene en el juego).

El motor llama a OpenGL a traves de trampolines de 16 bytes (`adrp x16; ldr x16, [x16, #off]; br x16`) que saltan por una
tabla de punteros que rellena `mtGLWrapper::InitPointers` (con eglGetProcAddress). Cada envoltorio recibe, ademas de los
argumentos GL, la ruta y la linea del codigo fuente (`char const*, int`), de modo que cada llamada a GL identifica su origen.

Entradas: la 14.0.1, la lista de FDE (`rr3_cross_version.py fde`) y los candidatos (`candidates_xver_v14.tsv`).
Salidas: `--out` TSV `address, slot, gl_function, kind, signature, callers, confidence`; `--callers-out` (opcional) TSV con las
funciones del juego que llaman a OpenGL: `address, proposed, confidence, method, size, n_gl_calls, gl_functions`
(la lista de trabajo del backend grafico).
"""
import argparse
import csv
import os
import re
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rr3_cross_version as xv  # noqa: E402
import rr3_seq_align as sa  # noqa: E402

TAB = "\t"
NL = "\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--so14", required=True)
    ap.add_argument("--fde14", required=True)
    ap.add_argument("--candidates", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--callers-out", help="TSV de funciones del juego que llaman a OpenGL")
    a = ap.parse_args()

    e = xv.Elf64(a.so14)
    f14 = sorted((int(p[0], 16), int(p[2])) for p in (l.split(TAB) for l in open(a.fde14, encoding="utf-8").read().splitlines()[1:]))
    idx = {s: i for i, (s, _) in enumerate(f14)}
    cg = sa.callgraph(e, f14, sa.plt_map(e))
    callers = [0] * len(f14)
    for cs in cg:
        for c in cs:
            callers[c] += 1

    rows = []
    for r in csv.DictReader(open(a.candidates, encoding="utf-8"), delimiter=TAB):
        m = re.match(r"^(wrapper|custom)_(gl\w+)$", r["proposed"])
        if not m:
            continue
        g = int(r["address"], 16)
        va = g - xv.GHIDRA_BASE
        slot = ""
        o = e.va2off(va)
        w0, w1 = struct.unpack_from("<II", e.d, o)
        if (w0 & 0x9F000000) == 0x90000000 and (w1 & 0xFFC00000) == 0xF9400000:
            immlo, immhi = (w0 >> 29) & 3, (w0 >> 5) & 0x7FFFF
            imm = (immhi << 2) | immlo
            if imm & 0x100000:
                imm -= 0x200000
            slot = "0x%x" % ((((va & ~0xFFF) + (imm << 12)) + ((w1 >> 10) & 0xFFF) * 8) + xv.GHIDRA_BASE)
        rows.append((g, slot, m.group(2), m.group(1), r["signature"], callers[idx[va]] if va in idx else 0, r["confidence"]))
    rows.sort()

    if a.callers_out:
        names = {}
        for r in csv.DictReader(open(a.candidates, encoding="utf-8"), delimiter=TAB):
            names[int(r["address"], 16) - xv.GHIDRA_BASE] = (r["proposed"] + r["signature"], r["confidence"], r["method"])
        wname = {idx[g - xv.GHIDRA_BASE]: nm for g, _, nm, *_ in rows if (g - xv.GHIDRA_BASE) in idx}
        out = []
        for j, cs in enumerate(cg):
            gl = sorted(wname[c] for c in cs if c in wname)
            if gl:
                va, size = f14[j]
                nm, conf, how = names.get(va, ("", "", ""))
                out.append((va + xv.GHIDRA_BASE, nm, conf, how, size, len(gl), ";".join(gl)))
        with open(a.callers_out, "w", encoding="utf-8", newline=NL) as f:
            f.write(TAB.join(["address", "proposed", "confidence", "method", "size", "n_gl_calls", "gl_functions"]) + NL)
            for g, nm, conf, how, size, n, gl in sorted(out):
                f.write(TAB.join(["0x%x" % g, nm, conf, how, str(size), str(n), gl]) + NL)
        print("funciones del juego que llaman a OpenGL:", len(out), "| sin nombre:", sum(1 for o in out if not o[1]))

    with open(a.out, "w", encoding="utf-8", newline=NL) as f:
        f.write(TAB.join(["address", "slot", "gl_function", "kind", "signature", "callers", "confidence"]) + NL)
        for g, slot, name, kind, sig, nc, conf in rows:
            f.write(TAB.join(["0x%x" % g, slot, name, kind, sig, str(nc), conf]) + NL)
    with_slot = sum(1 for r in rows if r[1])
    print("envoltorios GL:", len(rows), "| con slot decodificado:", with_slot, "| llamadores totales:", sum(r[5] for r in rows))
    for g, slot, name, kind, sig, nc, conf in sorted(rows, key=lambda r: -r[5])[:15]:
        print("  %6d llamadores  %-34s %s" % (nc, name, sig[:50]))


if __name__ == "__main__":
    main()
