"""Inventario de APK historicos de Real Racing 3: por version y ABI, tamano del .so, SHA-256, simbolos dinamicos
(totales, definidos, C++ mangled, vtables, typeinfo) y tamano del .dex.

Lee zips y APK (incluso anidados) en memoria; no extrae ni escribe junto a las entradas.
Uso: python tools/parsers/rr3_apk_survey.py <carpeta_con_zips_y_apk> <salida.tsv>
Un .so con >10 000 simbolos C++ definidos conserva nombres (hasta la 7.6.0); desde la 8.0.0 solo exporta JNI.
"""
import hashlib, io, os, re, struct, sys, zipfile

folder, out = sys.argv[1:3]


def vkey(name):
    m = re.search(r"V(\d+)\.(\d+)\.(\d+)", name) or re.search(r"(\d+)-(\d+)-(\d+)", name) or re.search(r"(\d+)\.(\d+)\.(\d+)", name)
    return tuple(int(x) for x in m.groups()) if m else (999,)


def elf_info(b):
    """sections-based summary of an ELF (32/64 bit, little endian)."""
    if b[:4] != b"\x7fELF":
        return None
    is64 = b[4] == 2
    if is64:
        shoff = struct.unpack_from("<Q", b, 0x28)[0]
        shentsize, shnum, shstrndx = struct.unpack_from("<HHH", b, 0x3A)
        machine = struct.unpack_from("<H", b, 0x12)[0]
    else:
        shoff = struct.unpack_from("<I", b, 0x20)[0]
        shentsize, shnum, shstrndx = struct.unpack_from("<HHH", b, 0x2E)
        machine = struct.unpack_from("<H", b, 0x12)[0]
    secs = []
    for i in range(shnum):
        o = shoff + i * shentsize
        if is64:
            name, typ, flags, addr, off, size, link, info, align, entsize = struct.unpack_from("<IIQQQQIIQQ", b, o)
        else:
            name, typ, flags, addr, off, size, link, info, align, entsize = struct.unpack_from("<IIIIIIIIII", b, o)
        secs.append((name, typ, addr, off, size, link, entsize))
    shstr = secs[shstrndx]
    names = {}
    for i, s in enumerate(secs):
        e = b.index(b"\0", shstr[3] + s[0])
        names[i] = b[shstr[3] + s[0]:e].decode("latin1")
    info = {"bits": 64 if is64 else 32, "machine": machine, "sections": set(names.values())}
    for i, s in enumerate(secs):
        if names[i] == ".text":
            info["text"] = s[4]
        if s[1] == 11:                      # SHT_DYNSYM
            strtab = secs[s[5]]
            esz = 24 if is64 else 16
            total = defined = funcs = mangled = vtab = tinfo = 0
            for k in range(s[4] // esz):
                eo = s[3] + k * esz
                if is64:
                    nm, inf, oth, shndx, val, sz = struct.unpack_from("<IBBHQQ", b, eo)
                else:
                    nm, val, sz, inf, oth, shndx = struct.unpack_from("<IIIBBH", b, eo)
                total += 1
                if shndx == 0:
                    continue
                defined += 1
                if (inf & 0xF) == 2:
                    funcs += 1
                p = strtab[3] + nm
                if b[p:p + 2] == b"_Z":
                    mangled += 1
                    if b[p:p + 4] == b"_ZTV":
                        vtab += 1
                    elif b[p:p + 4] == b"_ZTI":
                        tinfo += 1
            info.update(dyn_total=total, dyn_defined=defined, dyn_funcs=funcs, dyn_mangled=mangled, vtables=vtab, typeinfos=tinfo)
    info["has_symtab"] = any(n == ".symtab" for n in names.values())
    info["has_debug"] = any(n.startswith(".debug") for n in names.values())
    info["has_ehframe"] = ".eh_frame" in names.values() or ".ARM.exidx" in names.values()
    return info


rows = []


def survey_apk(label, apk_bytes, apk_name):
    z = zipfile.ZipFile(io.BytesIO(apk_bytes))
    dex = sorted(n for n in z.namelist() if re.fullmatch(r"classes\d*\.dex", n))
    dexsize = sum(z.getinfo(n).file_size for n in dex)
    libs = [n for n in z.namelist() if re.fullmatch(r"lib/[^/]+/libRealRacing3\.so", n)]
    if not libs:
        rows.append([label, apk_name, len(apk_bytes), "", "", "", "", "", "", "", "", "", "", "", dexsize, "(sin libRealRacing3.so)"])
    for n in sorted(libs):
        b = z.read(n)
        abi = n.split("/")[1]
        i = elf_info(b) or {}
        rows.append([label, apk_name, len(apk_bytes), abi, len(b), hashlib.sha256(b).hexdigest(),
                     i.get("bits", ""), i.get("text", ""), i.get("dyn_total", ""), i.get("dyn_defined", ""),
                     i.get("dyn_funcs", ""), i.get("dyn_mangled", ""), i.get("vtables", ""), i.get("typeinfos", ""),
                     dexsize, ("symtab " if i.get("has_symtab") else "") + ("debug " if i.get("has_debug") else "") + ("eh " if i.get("has_ehframe") else "")])


files = sorted(os.listdir(folder), key=vkey)
for name in files:
    p = os.path.join(folder, name)
    if not os.path.isfile(p):
        continue
    low = name.lower()
    try:
        if low.endswith(".apk"):
            survey_apk(name, open(p, "rb").read(), name)
        elif low.endswith(".zip"):
            z = zipfile.ZipFile(p)
            apks = [n for n in z.namelist() if n.lower().endswith(".apk")]
            if not apks:
                rows.append([name, "", os.path.getsize(p), "", "", "", "", "", "", "", "", "", "", "", "", "(sin APK; miembros: %s)" % ", ".join(z.namelist()[:6])])
            for a in apks:
                survey_apk(name, z.read(a), a)
    except Exception as e:
        rows.append([name, "", "", "", "", "", "", "", "", "", "", "", "", "", "", "ERROR %r" % (e,)])
    print(name, "->", len(rows), "filas", flush=True)

with open(out, "w", encoding="utf-8", newline="\n") as f:
    f.write("zip_o_apk\tapk\tapk_bytes\tabi\tso_bytes\tso_sha256\tbits\ttext_bytes\tdyn_total\tdyn_defined\tdyn_funcs\tdyn_mangled\tvtables\ttypeinfos\tdex_bytes\tnotas\n")
    for r in rows:
        f.write("\t".join(str(x) for x in r) + "\n")
print("hecho:", len(rows))
