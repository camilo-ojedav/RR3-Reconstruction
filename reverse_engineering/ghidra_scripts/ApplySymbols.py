# Ghidra Jython script. Ejecutar sobre copia del programa analizado.
#@category RR3
from ghidra.program.model.symbol import SourceType
import csv
f = askFile('Seleccione symbols/functions.tsv', 'Abrir')
rows = list(csv.DictReader(open(f.getAbsolutePath(), 'rb'), delimiter='\t'))
count = 0
skip = 0
for row in rows:
    if monitor.isCancelled():
        break
    fn = getFunctionAt(toAddr(int(row['address'], 16)))
    if fn is None or fn.getName() != row['original']:
        print('SKIP: ' + row['address'] + ' ' + row['original'])
        skip += 1
        continue
    try:
        fn.setName(row['proposed'], SourceType.USER_DEFINED)
        count += 1
    except Exception as e:
        print('ERROR: ' + row['address'] + ' ' + str(e))
        skip += 1
print('Renamed: %d; skipped: %d' % (count, skip))
