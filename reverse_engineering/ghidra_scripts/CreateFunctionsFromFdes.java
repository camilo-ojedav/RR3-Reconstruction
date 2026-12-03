// Crea en Ghidra las funciones que .eh_frame declara y que el proyecto no tiene.
// La exportacion original (41 250 funciones) omitia 44 867 de las 84 636 que lista .eh_frame (ver docs/research/rr3-2.7.0-archive.md).
// Entrada: TSV de `tools/parsers/rr3_cross_version.py fde` (columnas: vaddr, ghidra, size, in_ghidra_export).
// Uso:  analyzeHeadless <carpeta> <proyecto> -process libRealRacing3.so -preScript CreateFunctionsFromFdes.java <fde.tsv> [<registro.tsv>]
// Trabajar siempre sobre una COPIA del proyecto (reference/ es de solo lectura, AGENTS.md regla 5).
import ghidra.app.script.GhidraScript;
import ghidra.program.model.address.Address;
import ghidra.program.model.listing.Function;

import java.io.BufferedReader;
import java.io.BufferedWriter;
import java.io.File;
import java.io.FileReader;
import java.io.FileWriter;

public class CreateFunctionsFromFdes extends GhidraScript {
    @Override
    public void run() throws Exception {
        String[] args = getScriptArgs();
        if (args.length < 1) {
            printerr("Falta el TSV de FDE como primer argumento");
            return;
        }
        File logFile = new File(args.length > 1 ? args[1] : args[0] + ".resultado.tsv");
        int total = 0, existed = 0, inside = 0, created = 0, redisassembled = 0, failed = 0;

        try (BufferedReader in = new BufferedReader(new FileReader(args[0]));
             BufferedWriter log = new BufferedWriter(new FileWriter(logFile))) {
            log.write("ghidra\testado\tdetalle\n");
            String line = in.readLine(); // cabecera
            while ((line = in.readLine()) != null) {
                if (monitor.isCancelled()) break;
                String[] p = line.split("\t");
                if (p.length < 3) continue;
                total++;
                long off = Long.decode(p[1]);
                long size = Long.parseLong(p[2]);
                Address ad = toAddr(off);

                if (getFunctionAt(ad) != null) { existed++; continue; }

                Function cont = getFunctionContaining(ad);
                if (cont != null) {
                    inside++;
                    log.write(p[1] + "\tdentro_de_funcion\t" + cont.getEntryPoint() + "\n");
                    continue;
                }

                boolean ok = true;
                if (getInstructionAt(ad) == null) {
                    ok = disassemble(ad);
                    if (!ok && getDataAt(ad) != null && getDataAt(ad).isDefined()) {
                        // hay datos definidos donde el FDE dice que empieza codigo: limpiar el tramo y reintentar
                        clearListing(ad, ad.add(Math.max(size, 4) - 1));
                        ok = disassemble(ad);
                        if (ok) redisassembled++;
                    }
                }
                Function fn = ok ? createFunction(ad, null) : null;
                if (fn == null) {
                    failed++;
                    log.write(p[1] + "\tfallo\tsize=" + size + "\n");
                } else {
                    created++;
                }
                if (total % 5000 == 0) {
                    println(String.format("%d procesadas, %d creadas, %d existian, %d dentro de otra, %d fallos", total, created, existed, inside, failed));
                }
            }
        }
        println(String.format("LISTO: %d FDE; creadas %d (reensambladas %d), ya existian %d, dentro de otra funcion %d, fallos %d. Registro: %s",
                total, created, redisassembled, existed, inside, failed, logFile));
    }
}
