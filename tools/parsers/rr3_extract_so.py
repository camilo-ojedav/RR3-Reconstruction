"""Extrae un libRealRacing3.so de un APK (opcionalmente dentro de un zip, o de un envoltorio con package.apk) sin tocar nada mas.

Uso: python tools/parsers/rr3_extract_so.py <zip|apk> <subcadena_del_apk_interno|-> <abi> <salida>
No sobrescribe: falla si <salida> ya existe. Trabajar con binarios en reference/ (fuera de git).
"""
import io, os, sys, zipfile, hashlib

container, inner, abi, out = sys.argv[1:5]
z = zipfile.ZipFile(container)
if inner != "-":
    cand = [n for n in z.namelist() if n.lower().endswith(".apk") and inner in n]
    if len(cand) != 1:
        raise SystemExit("APK interno ambiguo o ausente: %r" % cand)
    z = zipfile.ZipFile(io.BytesIO(z.read(cand[0])))
    # envoltorio 'mod' con package.apk interno
    if "package.apk" in z.namelist() and not any(n.startswith("lib/") for n in z.namelist()):
        z = zipfile.ZipFile(io.BytesIO(z.read("package.apk")))
name = "lib/%s/libRealRacing3.so" % abi
b = z.read(name)
os.makedirs(os.path.dirname(out), exist_ok=True)
with open(out, "xb") as f:
    f.write(b)
print(out, len(b), hashlib.sha256(b).hexdigest()[:16])
