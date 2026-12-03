#!/usr/bin/env python3
"""Traslado de nombres a la 14.0.1 por alineamiento ordenado entre anclas de vtable (con refinamiento por grafo de llamadas).

Idea: el orden de enlazado de las funciones se conserva casi por completo entre versiones (≈ 94 % de las anclas de
vtable entre la 7.6.0 y la 14.0.1 estan en orden creciente). Con las anclas de `rr3_cross_version.py vtables` se alinea,
tramo a tramo y por tamano, el resto de funciones (no virtuales) que quedan entre dos anclas consecutivas.

Pasadas siguientes (--passes > 1): los emparejamientos de la pasada anterior aportan
  * anclas nuevas (emparejamientos fuertes: tamano casi identico y al menos un callee coincidente), que acortan los tramos, y
  * un grafo de llamadas (instrucciones BL/B de ARM64 decodificadas de los bytes; no hace falta Ghidra): un par (N, F) es
    coherente si lo que F llama, traducido con los emparejamientos conocidos, es lo que N llama. Esa coherencia se suma a
    la puntuacion de tamano al alinear.

Entradas: binario con nombres (.dynsym, p.ej. 7.6.0 ARM64), la 14.0.1, la salida `vtable_map_aligned.tsv` y
`vtable_candidates.tsv` de `rr3_cross_version.py vtables`, y la lista de FDE de la 14.0.1 (`rr3_cross_version.py fde`).
Salida: TSV de candidatos (NO aplicados a Ghidra). Requiere `nm` y `c++filt`.

Validacion incorporada: se oculta 1 de cada 5 anclas y se mide cuantas recupera el alineamiento (por pasada), y se mide la
coherencia del grafo de llamadas de los pares resultantes frente a un control negativo (par desplazado una posicion).
"""
import argparse
import array
import bisect
import collections
import csv
import math
import os
import struct
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rr3_cross_version as xv  # noqa: E402

GHIDRA_BASE = xv.GHIDRA_BASE
GAP = -0.5
W_CALLS = 0.6          # peso de la coherencia del grafo de llamadas en la puntuacion
PEN_CALLS = -0.25      # penalizacion si ambos llaman a funciones conocidas pero sin ninguna en comun
ACCEPT = 0.55


def sc(a, b):
    r = max(b, 1) / max(a, 1)
    if a <= 24 and b <= 40:
        return 0.15
    return max(-1.0, 1.0 - abs(math.log(r)) / math.log(1.6))


def lis_chain(seq):
    """Subsecuencia estrictamente creciente mas larga (por el segundo elemento)."""
    tails, tidx, prev = [], [], [-1] * len(seq)
    for i, (_, y) in enumerate(seq):
        k = bisect.bisect_left(tails, y)
        if k == len(tails):
            tails.append(y)
            tidx.append(i)
        else:
            tails[k] = y
            tidx[k] = i
        prev[i] = tidx[k - 1] if k > 0 else -1
    out, i = [], tidx[-1]
    while i != -1:
        out.append(i)
        i = prev[i]
    return [seq[i] for i in reversed(out)]


def split_sig(dem):
    k = dem.find("operator()")
    k = dem.find("(", k + len("operator()")) if k >= 0 else dem.find("(")
    return (dem[:k], dem[k:]) if k > 0 else (dem, "")


def plt_map(elf):
    """va del stub de la PLT -> va de la funcion a la que salta (solo si el simbolo esta definido en la propia biblioteca).

    En un .so con simbolos exportados las llamadas a funciones propias pasan por la PLT; sin esto el grafo de llamadas del
    binario con nombres queda casi vacio. Stub de 16 bytes: adrp x16, pagina; ldr x17, [x16, #off]; add x16, ...; br x17.
    """
    if ".plt" not in elf.sections:
        return {}
    slots = elf.jmprel_sym()
    plt_va, plt_off, plt_size = elf.sections[".plt"]
    out = {}
    d = elf.d
    for e in range(plt_va + 32, plt_va + plt_size, 16):          # PLT0 ocupa 32 bytes
        o = elf.va2off(e)
        w0, w1 = struct.unpack_from("<II", d, o)
        if (w0 & 0x9F000000) != 0x90000000 or (w1 & 0xFFC00000) != 0xF9400000:
            continue
        immlo, immhi = (w0 >> 29) & 3, (w0 >> 5) & 0x7FFFF
        imm = (immhi << 2) | immlo
        if imm & 0x100000:
            imm -= 0x200000
        page = (e & ~0xFFF) + (imm << 12)
        slot = page + ((w1 >> 10) & 0xFFF) * 8
        tgt = slots.get(slot)
        if tgt:
            out[e] = tgt
    return out


def callgraph(elf, funcs, plt=None):
    """Callees de cada funcion (indices) decodificando BL/B de ARM64. Solo cuentan destinos que son inicio de otra funcion
    (las llamadas por PLT se resuelven con `plt_map`)."""
    data = elf.d
    idx = {s: i for i, (s, _) in enumerate(funcs)}
    plt = plt or {}
    plt_lo = hi = None
    if ".plt" in elf.sections:
        plt_lo = elf.sections[".plt"][0]
        hi = plt_lo + elf.sections[".plt"][2]
    out = []
    for i, (s, size) in enumerate(funcs):
        off = elf.va2off(s)
        words = array.array("I")
        words.frombytes(data[off:off + size - (size % 4)])
        cs = set()
        for k, w in enumerate(words):
            t = w & 0xFC000000
            if t == 0x94000000 or t == 0x14000000:          # BL / B
                imm = w & 0x3FFFFFF
                if imm & 0x2000000:
                    imm -= 0x4000000
                tgt = s + 4 * k + imm * 4
                if plt_lo is not None and plt_lo <= tgt < hi:
                    tgt = plt.get(plt_lo + ((tgt - plt_lo) // 16) * 16 if (tgt - plt_lo) >= 0 else tgt)
                    if tgt is None:
                        continue
                j = idx.get(tgt)
                if j is not None and j != i:
                    cs.add(j)
        out.append(cs)
    return out


class Aligner:
    def __init__(self, f_named, f14, cgn, cg14, max_segment):
        self.fn, self.f14, self.cgn, self.cg14, self.maxseg = f_named, f14, cgn, cg14, max_segment
        self.skipped = self.skipped_funcs = self.banded = 0
        self.positional = {}
        self.skipped_list = []
        self.rev14 = [set() for _ in f14]
        self.revn = [set() for _ in f_named]
        for j, cs in enumerate(cg14):
            for c in cs:
                self.rev14[c].add(j)
        for i, cs in enumerate(cgn):
            for d in cs:
                self.revn[d].add(i)

    def propagate(self, res, rounds=6, th=0.75, margin=0.15, max_set=24):
        """Empareja vecinos (callees y callers) de pares conocidos cuando el candidato es unico y mutuo por tamano.
        No usa el orden de enlazado: sirve donde los tramos son demasiado largos. Devuelve {i14: i_named} solo con pares nuevos."""
        cur = dict(res)
        used_n = set(res.values())
        new = {}
        for r in range(rounds):
            added = 0
            for j, i in list(cur.items()):
                for set14, setn in ((self.cg14[j], self.cgn[i]), (self.rev14[j], self.revn[i])):
                    A = [c for c in set14 if c not in cur and self.f14[c][1] >= 32]
                    B = [d for d in setn if d not in used_n and self.fn[d][1] >= 32]
                    if not A or not B or len(A) > max_set or len(B) > max_set:
                        continue
                    best, rbest = {}, {}
                    for c in A:
                        sb = sorted(((sc(self.fn[d][1], self.f14[c][1]), d) for d in B), reverse=True)
                        if sb[0][0] >= th and (len(sb) == 1 or sb[0][0] - sb[1][0] >= margin):
                            best[c] = sb[0][1]
                    for d in B:
                        sb = sorted(((sc(self.fn[d][1], self.f14[c][1]), c) for c in A), reverse=True)
                        if sb[0][0] >= th and (len(sb) == 1 or sb[0][0] - sb[1][0] >= margin):
                            rbest[d] = sb[0][1]
                    for c, d in best.items():
                        if rbest.get(d) == c and c not in cur and d not in used_n:
                            cur[c] = d
                            new[c] = d
                            used_n.add(d)
                            added += 1
            if not added:
                break
        return new

    def agree(self, j, i, cur):
        """Coherencia de llamadas del par (j de la 14.0.1, i del binario con nombres), en [-0.25, 1]."""
        M = {cur[c] for c in self.cg14[j] if c in cur}
        C = self.cgn[i]
        if not M or not C:
            return 0.0
        inter = len(M & C)
        return inter / len(M) if inter else PEN_CALLS

    def nw(self, sn, s14, cur):
        n, k = len(sn), len(s14)
        sizes_n = [self.fn[x][1] for x in sn]
        sizes_14 = [self.f14[x][1] for x in s14]
        use_cg = bool(cur)
        S = [[0.0] * k for _ in range(n)]
        for a in range(n):
            for b in range(k):
                v = sc(sizes_n[a], sizes_14[b])
                if use_cg and v > -0.6:
                    v += W_CALLS * self.agree(s14[b], sn[a], cur)
                S[a][b] = v
        D = [[0.0] * (k + 1) for _ in range(n + 1)]
        T = [[0] * (k + 1) for _ in range(n + 1)]
        for a in range(1, n + 1):
            D[a][0], T[a][0] = a * GAP, 1
        for b in range(1, k + 1):
            D[0][b], T[0][b] = b * GAP, 2
        for a in range(1, n + 1):
            for b in range(1, k + 1):
                best, t = D[a - 1][b - 1] + S[a - 1][b - 1], 0
                if D[a - 1][b] + GAP > best:
                    best, t = D[a - 1][b] + GAP, 1
                if D[a][b - 1] + GAP > best:
                    best, t = D[a][b - 1] + GAP, 2
                D[a][b], T[a][b] = best, t
        a, b, out = n, k, []
        while a > 0 or b > 0:
            t = T[a][b]
            if a > 0 and b > 0 and t == 0:
                out.append((a - 1, b - 1, S[a - 1][b - 1]))
                a, b = a - 1, b - 1
            elif a > 0 and (b == 0 or t == 1):
                a -= 1
            else:
                b -= 1
        return out[::-1]

    def nw_band(self, sn, s14, cur, W):
        """Needleman-Wunsch en banda (|a*k/n - b| <= W) para tramos largos con tamano parecido a ambos lados."""
        n, k = len(sn), len(s14)
        sizes_n = [self.fn[x][1] for x in sn]
        sizes_14 = [self.f14[x][1] for x in s14]
        use_cg = bool(cur)
        ratio = k / n

        def pair(a, b):
            v = sc(sizes_n[a], sizes_14[b])
            if use_cg and v > -0.6:
                v += W_CALLS * self.agree(s14[b], sn[a], cur)
            return v

        NEG = -1e18
        lo = [max(0, int(a * ratio) - W) for a in range(n + 1)]
        hi = [min(k, int(a * ratio) + W) for a in range(n + 1)]
        D = [None] * (n + 1)
        T = [None] * (n + 1)
        D[0] = [b * GAP for b in range(hi[0] + 1)]
        T[0] = [2] * (hi[0] + 1)
        for a in range(1, n + 1):
            l, h = lo[a], hi[a]
            row = [NEG] * (h - l + 1)
            tr = [0] * (h - l + 1)
            pl, ph = lo[a - 1], hi[a - 1]
            prow = D[a - 1]
            for b in range(l, h + 1):
                if b == 0:
                    best, t = (prow[0 - pl] + GAP if pl <= 0 <= ph else NEG), 1
                else:
                    best, t = NEG, 0
                    if pl <= b - 1 <= ph:
                        best = prow[b - 1 - pl] + pair(a - 1, b - 1)
                    if pl <= b <= ph and prow[b - pl] + GAP > best:
                        best, t = prow[b - pl] + GAP, 1
                    if b - 1 >= l and row[b - 1 - l] + GAP > best:
                        best, t = row[b - 1 - l] + GAP, 2
                row[b - l] = best
                tr[b - l] = t
            D[a], T[a] = row, tr
        a, b, out = n, k, []
        while a > 0 or b > 0:
            if a == 0:
                b -= 1
                continue
            if not (lo[a] <= b <= hi[a]):
                break                                # se salio de la banda: se aborta el tramo
            t = T[a][b - lo[a]]
            if b > 0 and t == 0:
                out.append((a - 1, b - 1, pair(a - 1, b - 1)))
                a, b = a - 1, b - 1
            elif t == 1:
                a -= 1
            else:
                b -= 1
        return out[::-1]

    def seeds(self, sn, s14, minsize):
        """Semillas tipo patience diff: funciones cuyo tamano es unico a ambos lados del tramo; subsecuencia creciente mas larga."""
        cn, c14 = {}, {}
        for x in sn:
            cn.setdefault(self.fn[x][1], []).append(x)
        for y in s14:
            c14.setdefault(self.f14[y][1], []).append(y)
        pairs = sorted((c14[sz][0], cn[sz][0]) for sz in cn
                       if sz >= minsize and len(cn[sz]) == 1 and len(c14.get(sz, ())) == 1)
        return lis_chain(pairs) if pairs else []

    def _segment(self, a14, an, b14, bn, res, cur, depth):
        s14 = list(range(a14 + 1, b14))
        sn = list(range(an + 1, bn))
        if not s14 or not sn:
            return
        # Tramos con la misma cantidad de funciones y (casi) los mismos tamanos: se emparejan por posicion. Cubre rachas de
        # funciones diminutas identicas (trampolines, getters) que la puntuacion por tamano no puede distinguir.
        n = len(s14)
        if n == len(sn) and n >= 3:
            same = sum(1 for x, y in zip(sn, s14) if self.fn[x][1] == self.f14[y][1])
            if same == n or (n >= 6 and same >= 0.9 * n):
                for x, y in zip(sn, s14):
                    if self.fn[x][1] == self.f14[y][1] or n >= 6:
                        res[y] = x
                        self.positional[y] = n
                return
        if len(s14) > self.maxseg or len(sn) > self.maxseg:
            sd = self.seeds(sn, s14, 64 if depth == 0 else 40) if depth < 8 else []
            if not sd:
                lo_n, hi_n = sorted((len(s14), len(sn)))
                if lo_n >= 30 and hi_n <= 1.35 * lo_n and hi_n <= 6000:           # tramo equilibrado: alinear en banda
                    W = min(300, max(40, int(0.1 * hi_n)))
                    for a_, b_, score in self.nw_band(sn, s14, cur, W):
                        if score >= ACCEPT:
                            res[s14[b_]] = sn[a_]
                    self.banded += 1
                    return
                self.skipped += 1
                self.skipped_funcs += len(s14)
                self.skipped_list.append((a14, b14, len(s14), an, bn, len(sn)))
                return
            for j, i in sd:
                res[j] = i
            pts = [(a14, an)] + sd + [(b14, bn)]
            for (x, y), (u, v) in zip(pts, pts[1:]):
                self._segment(x, y, u, v, res, cur, depth + 1)
            return
        for a, b, score in self.nw(sn, s14, cur):
            if score >= ACCEPT:
                res[s14[b]] = sn[a]

    def run(self, anchors, cur=None):
        """anchors: [(i14, i_named)] crecientes. Devuelve {i14: i_named} (anclas incluidas) y tramos omitidos."""
        res = {x: y for x, y in anchors}
        self.skipped = self.skipped_funcs = self.banded = 0
        self.positional = {}
        self.skipped_list = []
        for (a14, an), (b14, bn) in zip(anchors, anchors[1:]):
            self._segment(a14, an, b14, bn, res, cur, 0)
        return res, self.skipped

    def strong(self, res, cur):
        """Emparejamientos fiables para usar como anclas de la pasada siguiente."""
        out = []
        for j, i in res.items():
            sz_n, sz_14 = self.fn[i][1], self.f14[j][1]
            if sz_n >= 32 and sc(sz_n, sz_14) >= 0.9:
                M = {cur[c] for c in self.cg14[j] if c in cur}
                if M & self.cgn[i]:
                    out.append((j, i))
        return sorted(out)

    def coherence(self, pairs, cur, shift=False):
        """% de pares con al menos un callee traducido coincidente, entre los evaluables (con callees traducibles en ambos lados)."""
        ev = ok = 0
        for j, i in pairs:
            if shift:
                i += 1
                if i >= len(self.fn):
                    continue
            M = {cur[c] for c in self.cg14[j] if c in cur}
            C = self.cgn[i]
            if M and C:
                ev += 1
                ok += 1 if (M & C) else 0
        return ok, ev


def classify(al, j, i, cur):
    if al.positional.get(j, 0) >= 6 and al.f14[j][1] == al.fn[i][1]:
        return "posicional", al.positional[j]
    """Clasifica un par no ancla: 'llamadas' (>=1 callee coincidente), 'tamano' (mismo tamano >= 40 bytes),
    'incoherente' (callees comparables pero ninguno coincide), 'sin_llamadas' (no comparable)."""
    M = {cur[c] for c in al.cg14[j] if c in cur}
    C = al.cgn[i]
    shared = len(M & C)
    if shared:
        return "llamadas", shared
    if al.f14[j][1] == al.fn[i][1] and al.f14[j][1] >= 40:
        return "tamano", 0
    if M and C:
        return "incoherente", 0
    return "sin_llamadas", 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--named", required=True, help="binario con nombres (ELF64)")
    ap.add_argument("--so14", required=True, help="la 14.0.1 (ELF64), para decodificar el grafo de llamadas")
    ap.add_argument("--label", default="7.6.0", help="etiqueta del diccionario")
    ap.add_argument("--fde14", required=True)
    ap.add_argument("--aligned", required=True, help="vtable_map_aligned.tsv")
    ap.add_argument("--vtable-candidates", required=True, help="vtable_candidates.tsv del mismo diccionario")
    ap.add_argument("--secondary", help="vtable_candidates.tsv de un diccionario secundario (p.ej. 2.7.0)")
    ap.add_argument("--secondary-label", default="2.7.0")
    ap.add_argument("--out", required=True)
    ap.add_argument("--max-segment", type=int, default=250)
    ap.add_argument("--passes", type=int, default=3, help="1 = solo orden y tamano; >1 = refinamiento con anclas nuevas y grafo de llamadas")
    a = ap.parse_args()

    e = xv.Elf64(a.named)
    e14 = xv.Elf64(a.so14)
    f_named = xv.fde_functions(e)
    nm = subprocess.run(["nm", "-D", "--defined-only", "-S", a.named], capture_output=True, text=True, check=True).stdout
    names, mang_addr = {}, {}
    for l in nm.splitlines():
        p = l.split(" ", 3)
        if len(p) == 4 and p[2] in "TtWw":
            ad = int(p[0], 16)
            names.setdefault(ad, p[3])
            mang_addr.setdefault(p[3], ad)
    dem = subprocess.run(["c++filt"], input="\n".join(names.values()), capture_output=True, text=True, check=True).stdout.splitlines()
    dname = dict(zip(names.keys(), dem))

    f14 = sorted((int(p[0], 16), int(p[2])) for p in (ln.split("\t") for ln in open(a.fde14, encoding="utf-8").read().splitlines()[1:]))
    idx_n = {s: i for i, (s, _) in enumerate(f_named)}
    idx14 = {s: i for i, (s, _) in enumerate(f14)}
    print("%s: %d funciones (FDE), %d con nombre | 14.0.1: %d funciones" % (a.label, len(f_named), sum(1 for s, _ in f_named if s in names), len(f14)))
    pm = plt_map(e)
    cgn = callgraph(e, f_named, pm)
    cg14 = callgraph(e14, f14, plt_map(e14))
    print("PLT de %s: %d stubs hacia funciones propias" % (a.label, len(pm)))
    print("grafo de llamadas: %d aristas (%s), %d aristas (14.0.1)" % (sum(len(x) for x in cgn), a.label, sum(len(x) for x in cg14)))

    anch = {}
    for r in csv.DictReader(open(a.aligned, encoding="utf-8"), delimiter="\t"):
        if r["tier"] in ("A", "B") and r["name270_mangled"] in mang_addr:
            a14 = int(r["addr14_ghidra"], 16) - GHIDRA_BASE
            an = mang_addr[r["name270_mangled"]]
            if a14 in idx14 and an in idx_n:
                anch.setdefault(a14, an)
    pts = sorted((idx14[x], idx_n[y]) for x, y in anch.items())
    chain = lis_chain(pts)
    print("anclas: %d, en cadena creciente: %d (%.1f%%)" % (len(pts), len(chain), 100.0 * len(chain) / max(1, len(pts))))

    al = Aligner(f_named, f14, cgn, cg14, a.max_segment)
    hold = {chain[k] for k in range(2, len(chain), 5)}
    base_anchors = [x for x in chain if x not in hold]

    def staged(anchors0, label):
        """Ejecuta las pasadas; devuelve (res, cur, hist)."""
        res, sk = al.run(anchors0)
        hist = [("pasada 1", res, sk)]
        cur = dict(res)
        anchors = anchors0
        for p in range(2, a.passes + 1):
            promoted = al.strong(res, cur)
            merged = sorted(set(anchors0) | set(promoted))
            # mantener un orden estrictamente creciente en ambos ejes
            merged = lis_chain(merged)
            res, sk = al.run(merged, cur)
            hist.append(("pasada %d" % p, res, sk))
            cur = dict(res)
            anchors = merged
        return res, cur, hist

    # ---- validacion con anclas ocultas, por pasada
    hres, hcur, hist = staged(base_anchors, "holdout")
    print("VALIDACION con %d anclas ocultas:" % len(hold))
    for name, res, sk in hist:
        ok = sum(1 for x, y in hold if res.get(x) == y)
        bad = sum(1 for x, y in hold if x in res and res[x] != y)
        print("  %s: correctas %d, erroneas %d, sin par %d -> precision %.1f%%, recuperacion %.1f%% (tramos omitidos %d, emparejadas %d)" % (
            name, ok, bad, len(hold) - ok - bad, 100.0 * ok / max(1, ok + bad), 100.0 * ok / max(1, len(hold)), sk, len(res)))

    hprop = al.propagate(hres)
    hall = dict(hres)
    hall.update(hprop)
    ok = sum(1 for x, y in hold if hall.get(x) == y)
    bad = sum(1 for x, y in hold if x in hall and hall[x] != y)
    print("  + propagacion por grafo de llamadas: %d pares nuevos | anclas ocultas: correctas %d, erroneas %d, sin par %d -> precision %.1f%%, recuperacion %.1f%%" % (
        len(hprop), ok, bad, len(hold) - ok - bad, 100.0 * ok / max(1, ok + bad), 100.0 * ok / max(1, len(hold))))
    cal = collections.Counter(classify(al, j, i, hcur)[0] for j, i in hold if hres.get(j) == i)
    tot = sum(cal.values())
    print("CALIBRACION (anclas ocultas recuperadas correctamente, %d): %s" % (tot, ", ".join("%s %d (%.0f%%)" % (k, v, 100.0 * v / tot) for k, v in cal.most_common())))
    wrong = collections.Counter(classify(al, j, i, hcur)[0] for j, i in hold if j in hres and hres[j] != i)
    print("  las erroneas se clasifican como: %s" % dict(wrong))

    # ---- ejecucion completa
    res, cur, hist = staged(chain, "full")
    anchors14 = {x for x, _ in chain}
    print("EJECUCION COMPLETA:  (tramos alineados en banda: %d; omitidos al final: %d, con %d funciones de la 14.0.1)" % (al.banded, al.skipped, al.skipped_funcs))
    prev = set()
    for name, r, sk in hist:
        seq_pairs = [(j, i) for j, i in r.items() if j not in anchors14]
        ok, ev = al.coherence(seq_pairs, r)
        okc, evc = al.coherence(seq_pairs, r, shift=True)
        print("  %s: emparejadas %d (no ancla %d), tramos omitidos %d | coherencia de llamadas %d/%d = %.1f%% (control desplazado %d/%d = %.1f%%)" % (
            name, len(r), len(seq_pairs), sk, ok, ev, 100.0 * ok / max(1, ev), okc, evc, 100.0 * okc / max(1, evc)))
    prop = al.propagate(res)
    pairs_p = sorted(prop.items())
    okp, evp = al.coherence(pairs_p, {**res, **prop})
    okc, evc = al.coherence(pairs_p, {**res, **prop}, shift=True)
    print("  + propagacion: %d pares nuevos | coherencia de llamadas %d/%d = %.1f%% (control desplazado %d/%d = %.1f%%)" % (
        len(prop), okp, evp, 100.0 * okp / max(1, evp), okc, evc, 100.0 * okc / max(1, evc)))
    print("TRAMOS OMITIDOS (14.0.1: direccion Ghidra, n funciones | %s: n funciones y cuantas con nombre):" % a.label)
    for a14_, b14_, n14_, an_, bn_, nn_ in sorted(al.skipped_list, key=lambda x: -x[2]):
        named_in = sum(1 for k in range(an_ + 1, bn_) if f_named[k][0] in names)
        print("   0x%07x-0x%07x  %6d fn (%5.1f%% del binario) | %s: %6d fn, %d con nombre" % (
            f14[a14_][0] + GHIDRA_BASE, f14[b14_][0] + GHIDRA_BASE, n14_, 100.0 * n14_ / len(f14), a.label, nn_, named_in))
    res_seq = res
    res = dict(res_seq)
    res.update(prop)
    cur = dict(res)
    ok, ev = al.coherence([(j, i) for j, i in chain], res)
    print("  referencia: anclas de vtable coherentes %d/%d = %.1f%%" % (ok, ev, 100.0 * ok / max(1, ev)))

    # ---- candidatos
    def load_cands(p):
        d = {}
        for r in csv.DictReader(open(p, encoding="utf-8"), delimiter="\t"):
            d[int(r["address"], 16)] = r
        return d

    vt = load_cands(a.vtable_candidates)
    sec = load_cands(a.secondary) if a.secondary else {}
    chain_set = set(chain)
    norm = lambda s: "".join(s.split())
    rows = {}
    conflicts = 0
    dropped = collections.Counter()
    for j, i in res.items():
        s14, sn = f14[j][0], f_named[i][0]
        g = s14 + GHIDRA_BASE
        seqname = dname.get(sn) if sn in names else None
        if g in vt:
            r = vt[g]
            vtname = r["proposed"] + r["signature"]
            if (j, i) in chain_set or seqname is None or norm(seqname) == norm(vtname):
                rows[g] = (r["proposed"], r["signature"], r["confidence"], "vtable", a.label, f14[j][1], f_named[i][1], r["votes"],
                           "slot de vtable alineado %s->14.0.1 por tamano" % a.label)
            else:
                n, sg = split_sig(seqname)
                rows[g] = (n, sg, "baja", "secuencia", a.label, f14[j][1], f_named[i][1], "",
                           "conflicto: la vtable (fuera de la cadena ordenada) proponia %s; se prefiere el alineamiento ordenado" % vtname)
                conflicts += 1
        elif sn in names:
            kind, shared = classify(al, j, i, cur)
            dropped[kind] += 1 if kind == "incoherente" else 0
            if kind == "incoherente" and al.positional.get(j, 0) < 6:
                continue                    # tamano parecido pero llaman a cosas distintas: probablemente otra funcion
            n, sg = split_sig(dname[sn])
            if kind == "posicional":
                conf, ev = "media", "tramo de %d funciones con igual cantidad y tamanos identicos a ambos lados (emparejamiento por posicion, %s)" % (shared, a.label)
            elif kind == "llamadas":
                conf, ev = "media", "alineamiento ordenado entre anclas de vtable (%s); %d llamada(s) coincidente(s)" % (a.label, shared)
            elif kind == "tamano":
                conf, ev = "media", "alineamiento ordenado entre anclas de vtable (%s); mismo tamano" % a.label
            else:
                conf, ev = "baja", "alineamiento ordenado entre anclas de vtable (%s); solo tamano similar, sin llamadas comparables" % a.label
            how = "propagacion" if j in prop else "secuencia"
            if how == "propagacion":
                ev = ev.replace("alineamiento ordenado entre anclas de vtable", "propagacion por grafo de llamadas (vecino unico y mutuo de un par conocido)")
            rows[g] = (n, sg, conf, how, a.label, f14[j][1], f_named[i][1], ("bloque %d" % shared) if kind == "posicional" else str(shared), ev)
    for g, r in vt.items():
        if g not in rows:
            rows[g] = (r["proposed"], r["signature"], "baja", "vtable", a.label, r["size14"], r["size270"], r["votes"],
                       "slot de vtable (fuera de la cadena ordenada)")
    added2 = 0
    for g, r in sec.items():
        if g not in rows:
            rows[g] = (r["proposed"], r["signature"], "baja", "vtable", a.secondary_label, r["size14"], r["size270"], r["votes"],
                       "slot de vtable alineado %s->14.0.1 por tamano" % a.secondary_label)
            added2 += 1
    with open(a.out, "w", encoding="utf-8", newline="\n") as f:
        f.write("address\tproposed\tsignature\tconfidence\tmethod\tdictionary\tsize14\tsize_named\tvotes\tevidence\n")
        for g in sorted(rows):
            f.write("0x%x\t%s\t%s\n" % (g, rows[g][0], "\t".join(str(x) for x in rows[g][1:])))
    by = {}
    for r in rows.values():
        by[(r[3], r[2])] = by.get((r[3], r[2]), 0) + 1
    print("candidatos totales:", len(rows), "| desglose (metodo, confianza):", by, "| aportados por diccionario secundario:", added2,
          "| conflictos vtable/secuencia resueltos a favor del orden:", conflicts, "| descartados por incoherentes:", dict(dropped))


if __name__ == "__main__":
    main()
