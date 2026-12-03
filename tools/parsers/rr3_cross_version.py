#!/usr/bin/env python3
"""Cruce de versiones de libRealRacing3.so: 2.7.0 (ARM32, con .dynsym completo) -> 14.0.1 (ARM64, stripped).

Subcomandos
-----------
fde         Funciones de la 14.0.1 desde .eh_frame_hdr/.eh_frame (inicio + tamaño) y su presencia en la exportación de Ghidra.
vtables     Alinea las vtables (métodos virtuales) de clases comunes y propone nombres por posición.

Requisitos: Python 3.9+, `nm` y `c++filt` (binutils) en el PATH. Solo lee; nunca modifica los binarios.
Los binarios originales no se versionan (ver docs/decisions/0002-reference-outside-git.md).

Ejemplo
-------
python tools/parsers/rr3_cross_version.py fde     --so14 libRealRacing3_14.so --ghidra-index final_ghidra_index.tsv --out fde.tsv
python tools/parsers/rr3_cross_version.py vtables --named libRealRacing3_27.so --so14 libRealRacing3_14.so \
       --fde fde.tsv --out-dir out/

Método y límites: docs/research/rr3-2.7.0-archive.md. Las coincidencias son *candidatas* (AGENTS.md, regla 2).
"""
import argparse
import collections
import math
import os
import struct
import subprocess
import sys

GHIDRA_BASE = 0x100000


# ------------------------------------------------------------------------------ ELF helpers
class Elf64:
    def __init__(self, path):
        self.d = open(path, "rb").read()
        d = self.d
        if d[:4] != b"\x7fELF" or d[4] != 2:
            raise SystemExit("%s: se esperaba ELF64" % path)
        self.phoff = struct.unpack_from("<Q", d, 0x20)[0]
        self.shoff = struct.unpack_from("<Q", d, 0x28)[0]
        self.phentsize, self.phnum = struct.unpack_from("<HH", d, 0x36)
        self.shentsize, self.shnum, self.shstrndx = struct.unpack_from("<HHH", d, 0x3A)
        self.loads, self.dynamic = [], None
        for i in range(self.phnum):
            t, fl, off, va, pa, fsz, msz, al = struct.unpack_from("<IIQQQQQQ", d, self.phoff + i * self.phentsize)
            if t == 1:
                self.loads.append((va, off, fsz))
            elif t == 2:
                self.dynamic = (off, fsz)
        self.sections = {}
        shstr = struct.unpack_from("<Q", d, self.shoff + self.shstrndx * self.shentsize + 0x18)[0]
        for i in range(self.shnum):
            b = self.shoff + i * self.shentsize
            name, typ, flags, addr, off, size = struct.unpack_from("<IIQQQQ", d, b)
            n = d[shstr + name:d.index(b"\0", shstr + name)].decode()
            self.sections[n] = (addr, off, size)

    def va2off(self, va):
        for v, o, f in self.loads:
            if v <= va < v + f:
                return o + (va - v)
        return None

    def relocs_sym(self):
        """offset -> (tipo, addend, valor_del_simbolo|None) de .rela.dyn; resuelve simbolos del .dynsym (builds con simbolos exportados)."""
        d = self.d
        dsym_va, dsym_off, dsym_size = self.sections[".dynsym"]
        syms = []
        for k in range(dsym_size // 24):
            nm, inf, oth, shndx, val, sz = struct.unpack_from("<IBBHQQ", d, dsym_off + 24 * k)
            syms.append(val if shndx != 0 else None)
        dt = {}
        off, fsz = self.dynamic
        for i in range(fsz // 16):
            tag, val = struct.unpack_from("<qQ", d, off + 16 * i)
            if tag == 0:
                break
            dt.setdefault(tag, val)
        base = self.va2off(dt[7])
        out = {}
        for i in range(dt[8] // 24):
            o, info, add = struct.unpack_from("<QQq", d, base + 24 * i)
            sym = info >> 32
            out[o] = (info & 0xFFFFFFFF, add, syms[sym] if sym < len(syms) else None)
        return out

    def jmprel_sym(self):
        """va de cada slot de la GOT de la PLT -> valor del simbolo dinamico (None si es un import). Para resolver llamadas por PLT."""
        d = self.d
        dsym_va, dsym_off, dsym_size = self.sections[".dynsym"]
        syms = []
        for k in range(dsym_size // 24):
            nm, inf, oth, shndx, val, sz = struct.unpack_from("<IBBHQQ", d, dsym_off + 24 * k)
            syms.append(val if shndx != 0 else None)
        dt = {}
        off, fsz = self.dynamic
        for i in range(fsz // 16):
            tag, val = struct.unpack_from("<qQ", d, off + 16 * i)
            if tag == 0:
                break
            dt.setdefault(tag, val)
        if 23 not in dt or 2 not in dt:
            return {}
        base = self.va2off(dt[23])
        out = {}
        for i in range(dt[2] // 24):
            o, info, add = struct.unpack_from("<QQq", d, base + 24 * i)
            sym = info >> 32
            out[o] = syms[sym] if sym < len(syms) else None
        return out

    def relocs(self):
        """offset -> (tipo, addend) de .rela.dyn (RELA)."""
        d = self.d
        dt = {}
        off, fsz = self.dynamic
        for i in range(fsz // 16):
            tag, val = struct.unpack_from("<qQ", d, off + 16 * i)
            if tag == 0:
                break
            dt.setdefault(tag, val)
        base = self.va2off(dt[7])
        out = {}
        for i in range(dt[8] // 24):
            o, info, add = struct.unpack_from("<QQq", d, base + 24 * i)
            out[o] = (info & 0xFFFFFFFF, add)
        return out


R_AARCH64_RELATIVE = 1027
R_AARCH64_ABS64 = 257


# ------------------------------------------------------------------------------ fde
def fde_functions(elf):
    d = elf.d
    hdr_va, hdr_off, _ = elf.sections[".eh_frame_hdr"]
    ver, enc_ptr, enc_cnt, enc_tab = d[hdr_off:hdr_off + 4]
    if (ver, enc_cnt, enc_tab) != (1, 0x03, 0x3B):
        raise SystemExit("codificación de .eh_frame_hdr no soportada: %r" % ((ver, enc_ptr, enc_cnt, enc_tab),))
    count = struct.unpack_from("<I", d, hdr_off + 8)[0]
    out = []
    for i in range(count):
        loc, fde = struct.unpack_from("<ii", d, hdr_off + 12 + 8 * i)
        fde_off = hdr_off + fde               # el primer LOAD tiene offset == vaddr
        length, _cie = struct.unpack_from("<II", d, fde_off)
        if length in (0, 0xFFFFFFFF):
            continue
        pc_begin = struct.unpack_from("<i", d, fde_off + 8)[0]
        pc_range = struct.unpack_from("<I", d, fde_off + 12)[0]
        start = hdr_va + loc
        if fde_off + 8 + pc_begin != start:
            raise SystemExit("FDE inconsistente en la entrada %d" % i)
        out.append((start, pc_range))
    out.sort()
    return out


def read_ghidra_index(path):
    known = {}
    for ln in open(path, encoding="utf-8").read().splitlines()[1:]:
        p = ln.split("\t")
        known[int(p[0], 16) - GHIDRA_BASE] = int(p[2])
    return known


def cmd_fde(a):
    elf = Elf64(a.so14)
    funcs = fde_functions(elf)
    known = read_ghidra_index(a.ghidra_index) if a.ghidra_index else {}
    text_size = elf.sections[".text"][2]
    starts = {s for s, _ in funcs}
    print("funciones por .eh_frame:", len(funcs))
    if known:
        print("  en la exportación de Ghidra:", len(starts & set(known)))
        print("  ausentes de la exportación:", len(starts - set(known)),
              "(%d bytes)" % sum(r for s, r in funcs if s not in known))
        print("  en la exportación sin FDE (stubs/ensamblador):", len(set(known) - starts))
    print("cobertura del .text: %.1f%%" % (100.0 * sum(r for _, r in funcs) / text_size))
    with open(a.out, "w", encoding="utf-8", newline="\n") as f:
        f.write("vaddr\tghidra\tsize\tin_ghidra_export\n")
        for s, r in funcs:
            f.write("0x%x\t0x%x\t%d\t%d\n" % (s, s + GHIDRA_BASE, r, 1 if s in known else 0))


# ------------------------------------------------------------------------------ vtables
def run(cmd, data=None):
    return subprocess.run(cmd, input=data, capture_output=True, text=True, check=True).stdout


def load_syms27(so27):
    lines = run(["nm", "-D", "--defined-only", "-S", so27]).splitlines()
    rows = []
    for l in lines:
        p = l.split(" ", 3)
        if len(p) == 4:
            rows.append((int(p[0], 16), int(p[1], 16), p[2], p[3]))
    dem = run(["c++filt"], "\n".join(r[3] for r in rows)).splitlines()
    return [(a, s, t, m, dm) for (a, s, t, m), dm in zip(rows, dem)]


def sc_pair(a, b):
    if a is None or b is None:
        return -0.2
    if a <= 24 and b <= 40:
        return 0.35
    r = max(b, 1) / max(a, 1)
    return max(-1.0, 1.0 - abs(math.log(r)) / math.log(2.2))


GAP = -0.45


def align(s27, s14):
    n, m = len(s27), len(s14)
    D = [[0.0] * (m + 1) for _ in range(n + 1)]
    T = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        D[i][0], T[i][0] = i * GAP, 1
    for j in range(1, m + 1):
        D[0][j], T[0][j] = j * GAP, 2
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            best, t = D[i - 1][j - 1] + sc_pair(s27[i - 1], s14[j - 1]), 0
            if D[i - 1][j] + GAP > best:
                best, t = D[i - 1][j] + GAP, 1
            if D[i][j - 1] + GAP > best:
                best, t = D[i][j - 1] + GAP, 2
            D[i][j], T[i][j] = best, t
    i, j, pairs = n, m, []
    while i > 0 or j > 0:
        t = T[i][j]
        if i > 0 and j > 0 and t == 0:
            pairs.append((i - 1, j - 1))
            i, j = i - 1, j - 1
        elif i > 0 and (j == 0 or t == 1):
            i -= 1
        else:
            j -= 1
    return pairs[::-1]


def cmd_vtables(a):
    os.makedirs(a.out_dir, exist_ok=True)
    named = a.named or a.so27
    syms = load_syms27(named)
    by_addr27 = {}
    for ad, s, t, m, dm in syms:
        if t in "TtWw" and ad not in by_addr27:
            by_addr27[ad] = (s, m, dm)
    ztv = {m[4:]: (ad, s) for ad, s, t, m, dm in syms if m.startswith("_ZTV")}
    zti = {m[4:]: ad for ad, s, t, m, dm in syms if m.startswith("_ZTI")}
    d27 = open(named, "rb").read()
    is64 = d27[4] == 2
    if is64:                                  # binario con nombres de 64 bits (p.ej. 7.6.0 arm64): punteros = addends de las relocaciones
        nelf = Elf64(named)
        nrel = nelf.relocs_sym()
        PTR, HDR = 8, 16

        def slot_value(va):
            r = nrel.get(va)
            if not r:
                return 0
            if r[0] == R_AARCH64_RELATIVE:
                return r[1]
            if r[0] == R_AARCH64_ABS64 and r[2] is not None:      # puntero por simbolo: S + A
                return r[2] + r[1]
            return 0
    else:                                     # 32 bits (ARM32/x86): el valor esta en el propio archivo
        phoff = struct.unpack_from("<I", d27, 0x1C)[0]
        phes, phn = struct.unpack_from("<H", d27, 0x2A)[0], struct.unpack_from("<H", d27, 0x2C)[0]
        loads27 = []
        for i in range(phn):
            t, off, va, pa, fsz, msz, fl, al = struct.unpack_from("<8I", d27, phoff + i * phes)
            if t == 1:
                loads27.append((va, off, fsz))
        PTR, HDR = 4, 8

        def slot_value(va):
            for v, o, f in loads27:
                if v <= va < v + f:
                    return struct.unpack_from("<I", d27, o + (va - v))[0]
            return 0

    def vtable27(cls):
        ad, size = ztv[cls]
        ti = zti.get(cls)
        out = []
        for k in range((size - HDR) // PTR):
            v = slot_value(ad + HDR + PTR * k)
            if ti is not None and v == ti:       # empieza una vtable secundaria
                return out[:-1]
            out.append(v)
        return out

    elf = Elf64(a.so14)
    reloc = elf.relocs()
    rev = collections.defaultdict(list)
    for o, (t, add) in reloc.items():
        if t == R_AARCH64_RELATIVE:
            rev[add].append(o)
    text_va, _, text_sz = elf.sections[".text"]
    size14, in_export = {}, {}
    for ln in open(a.fde, encoding="utf-8").read().splitlines()[1:]:
        p = ln.split("\t")
        size14[int(p[0], 16)] = int(p[2])
        in_export[int(p[0], 16)] = p[3] == "1"
    d14 = elf.d

    def vtable14(clsname):
        pat = b"\x00" + clsname.encode() + b"\x00"
        pos, best = 0, None
        while True:
            i = d14.find(pat, pos)
            if i < 0:
                return best
            pos = i + 1
            for slot in rev.get(i + 1, []):       # .rodata: offset de archivo == vaddr
                for q in rev.get(slot - 8, []):   # puntero a typeinfo dentro de una vtable
                    if struct.unpack_from("<q", d14, q - 8)[0] != 0:
                        continue                  # offset_to_top != 0: vtable secundaria
                    fns, s = [], q + 8
                    while s in reloc:
                        t, add = reloc[s]
                        if t == R_AARCH64_RELATIVE:
                            if not (text_va <= add < text_va + text_sz):
                                break
                            fns.append(add)
                        else:
                            fns.append(None)
                        s += 8
                    if best is None or len(fns) > len(best):
                        best = fns

    rows, stat = [], collections.Counter()
    for c in sorted(set(ztv) & set(zti)):
        f14 = vtable14(c)
        if f14 is None:
            stat["sin_14"] += 1
            continue
        s27 = vtable27(c)
        stat["ambas"] += 1
        sz27 = [by_addr27.get(v & ~1, (None,))[0] for v in s27]
        sz14 = [size14.get(f) if f is not None else None for f in f14]
        pairs = align(sz27, sz14)
        matched = dict(pairs)
        for i, j in pairs:
            if f14[j] is None or (s27[i] & ~1) not in by_addr27:
                continue
            info = by_addr27[s27[i] & ~1]
            x, y = sz27[i], sz14[j]
            sc = sc_pair(x, y)
            tiny = x is not None and x <= 24
            nb = sum(1 for d in (-1, 1) if (i + d) in matched and matched[i + d] - j == d)
            tier = ("A" if sc >= 0.55 and nb == 2 and not tiny else
                    "B" if sc >= 0.3 and nb >= 1 and not tiny else
                    "C" if sc >= 0.0 else "D")
            rows.append((c, i, j, len(s27), len(f14), f14[j], y, info[1], info[2], x, tier))
    print(dict(stat), "pares:", len(rows), dict(collections.Counter(r[10] for r in rows)))

    with open(os.path.join(a.out_dir, "vtable_map_aligned.tsv"), "w", encoding="utf-8", newline="\n") as f:
        f.write("class_mangled\tslot27\tslot14\tn27\tn14\taddr14_ghidra\tsize14\tin_ghidra_export\tsize270\ttier\tname270_mangled\tname270\n")
        for c, i, j, n27, n14, fa, y, mang, dem, x, tier in rows:
            f.write("%s\t%d\t%d\t%d\t%d\t0x%x\t%s\t%d\t%s\t%s\t%s\t%s\n" % (
                c, i, j, n27, n14, fa + GHIDRA_BASE, y, 1 if in_export.get(fa) else 0, x, tier, mang, dem))

    # candidatos: una fila por función de la 14.0.1, solo niveles A/B, voto por nombre
    votes = collections.defaultdict(collections.Counter)
    meta = {}
    for c, i, j, n27, n14, fa, y, mang, dem, x, tier in rows:
        if tier not in "AB":
            continue
        votes[fa][(mang, dem)] += 2 if tier == "A" else 1
        prev = meta.get(fa)
        best = "A" if tier == "A" or (prev and prev[3] == "A") else "B"
        meta[fa] = (y, x, in_export.get(fa, False), best)

    def split_sig(dem):
        k = dem.find("operator()")
        k = dem.find("(", k + len("operator()")) if k >= 0 else dem.find("(")
        return (dem[:k], dem[k:]) if k > 0 else (dem, "")

    out = os.path.join(a.out_dir, "vtable_candidates.tsv")
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write("address\tproposed\tsignature\tconfidence\tin_ghidra_export\tsize14\tsize270\tvotes\tevidence\n")
        n = skipped = 0
        for fa in sorted(votes):
            (mang, dem), v = votes[fa].most_common(1)[0]
            total = sum(votes[fa].values())
            if v * 10 < total * 6:          # la misma función recibe nombres distintos desde varias clases: ambigua
                skipped += 1
                continue
            y, x, ex, tier = meta[fa]
            name, sig = split_sig(dem)
            conf = "media" if tier == "A" and v == total else "baja"
            f.write("0x%x\t%s\t%s\t%s\t%d\t%d\t%s\t%d/%d\tslot de vtable alineado 2.7.0->14.0.1 por tamano\n" % (
                fa + GHIDRA_BASE, name, sig, conf, 1 if ex else 0, y, x, v, total))
            n += 1
    print("candidatos (funciones distintas, A/B):", n, "->", out, "| descartados por ambiguos:", skipped)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    f = sub.add_parser("fde")
    f.add_argument("--so14", required=True)
    f.add_argument("--ghidra-index")
    f.add_argument("--out", required=True)
    f.set_defaults(fn=cmd_fde)
    v = sub.add_parser("vtables")
    v.add_argument("--named", help="binario con nombres (2.7.0 ARM32, 7.6.0 ARM64...)")
    v.add_argument("--so27", help="alias de --named")
    v.add_argument("--so14", required=True)
    v.add_argument("--fde", required=True)
    v.add_argument("--out-dir", required=True)
    v.set_defaults(fn=cmd_vtables)
    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    sys.exit(main())
