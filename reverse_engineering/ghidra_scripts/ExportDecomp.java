// Exporta todas las funciones de libRealRacing3.so como pseudo-C, un archivo por cada 64 KB de direcciones.
// Uso: analyzeHeadless <proyecto> rr3 -process libRealRacing3.so -noanalysis -scriptPath <esta carpeta> -postScript ExportDecomp.java <carpeta_de_salida>
// Sin argumento escribe en ./ghidra_export (relativa al directorio de trabajo).
import ghidra.app.decompiler.DecompInterface;
import ghidra.app.decompiler.DecompileResults;
import ghidra.app.script.GhidraScript;
import ghidra.program.model.listing.Function;
import ghidra.program.model.listing.FunctionManager;

import java.io.BufferedWriter;
import java.io.File;
import java.io.FileWriter;

public class ExportDecomp extends GhidraScript {
    private static final int TIMEOUT_S = 25;

    @Override
    public void run() throws Exception {
        String[] args = getScriptArgs();
        File dir = new File(args.length > 0 ? args[0] : "ghidra_export");
        dir.mkdirs();
        DecompInterface di = new DecompInterface();
        di.openProgram(currentProgram);
        FunctionManager fm = currentProgram.getFunctionManager();
        int total = fm.getFunctionCount();
        println("funciones: " + total);

        BufferedWriter idx = new BufferedWriter(new FileWriter(new File(dir, "_indice.tsv")));
        idx.write("direccion\tnombre\ttamano\tarchivo\testado\n");
        BufferedWriter cur = null;
        long curBucket = -1;
        int n = 0, failed = 0;
        long t0 = System.currentTimeMillis();

        for (Function f : fm.getFunctions(true)) {
            if (monitor.isCancelled()) break;
            long addr = f.getEntryPoint().getOffset();
            long bucket = addr >> 16;
            if (bucket != curBucket) {
                if (cur != null) cur.close();
                cur = new BufferedWriter(new FileWriter(new File(dir, String.format("rr3_%06x.c", bucket << 16))));
                cur.write("// libRealRacing3.so (ARM64) - pseudo-C de Ghidra, direcciones con base 0x100000\n\n");
                curBucket = bucket;
            }
            String file = String.format("rr3_%06x.c", bucket << 16);
            String state = "ok";
            String body;
            try {
                DecompileResults r = di.decompileFunction(f, TIMEOUT_S, monitor);
                if (r.decompileCompleted()) {
                    body = r.getDecompiledFunction().getC();
                } else {
                    state = "fallo";
                    failed++;
                    body = "// no se pudo decompilar: " + r.getErrorMessage() + "\n";
                }
            } catch (Exception e) {
                state = "error";
                failed++;
                body = "// error: " + e + "\n";
            }
            cur.write(String.format("// ---- %s @ 0x%x (%d bytes) ----\n", f.getName(), addr, f.getBody().getNumAddresses()));
            cur.write(body);
            cur.write("\n");
            idx.write(String.format("0x%x\t%s\t%d\t%s\t%s\n", addr, f.getName(), f.getBody().getNumAddresses(), file, state));
            n++;
            if (n % 500 == 0) {
                double min = (System.currentTimeMillis() - t0) / 60000.0;
                println(String.format("%d/%d funciones, %d fallos, %.1f min", n, total, failed, min));
                idx.flush();
                cur.flush();
            }
        }
        if (cur != null) cur.close();
        idx.close();
        println("LISTO: " + n + " funciones exportadas, " + failed + " fallos");
    }
}
