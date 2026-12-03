// Aplica candidatos de nombre (candidates_xver_v14.tsv) a funciones aun sin nombre (FUN_*) de un proyecto de Ghidra.
// Trabajar SIEMPRE sobre una copia del proyecto (reference/ es de solo lectura, AGENTS.md regla 5).
// Uso: analyzeHeadless <carpeta> <proyecto> -process libRealRacing3.so -noanalysis -scriptPath <esta carpeta>
//        -postScript ApplyCandidates.java <candidates_xver_v14.tsv> [<registro.tsv>]
// Nombres: "A::B::metodo(args)" -> "A__B__metodo" (solo caracteres de identificador). Confianza baja -> sufijo "__q".
// Si el nombre ya existe se le anade "_<direccion>". No toca funciones que ya tengan nombre propio (functions.tsv).
import ghidra.app.script.GhidraScript;
import ghidra.program.model.listing.Function;
import ghidra.program.model.symbol.SourceType;

import java.io.BufferedReader;
import java.io.BufferedWriter;
import java.io.File;
import java.io.FileReader;
import java.io.FileWriter;
import java.util.HashSet;
import java.util.Set;

public class ApplyCandidates extends GhidraScript {
    private static String sanitize(String s) {
        s = s.replace("::", "__");
        s = s.replaceAll("[^A-Za-z0-9_~]+", "_");
        s = s.replace("~", "dtor_");
        s = s.replaceAll("_+$", "").replaceAll("^_+", "");
        if (s.length() > 120) s = s.substring(0, 120);
        return s.isEmpty() ? "unnamed" : s;
    }

    @Override
    public void run() throws Exception {
        String[] args = getScriptArgs();
        File logFile = new File(args.length > 1 ? args[1] : args[0] + ".aplicado.tsv");
        Set<String> used = new HashSet<>();
        for (Function f : currentProgram.getFunctionManager().getFunctions(true)) used.add(f.getName());
        int total = 0, applied = 0, skippedNamed = 0, missing = 0, failed = 0;
        try (BufferedReader in = new BufferedReader(new FileReader(args[0]));
             BufferedWriter log = new BufferedWriter(new FileWriter(logFile))) {
            log.write("address\testado\tnombre\n");
            String line = in.readLine();
            while ((line = in.readLine()) != null) {
                if (monitor.isCancelled()) break;
                String[] p = line.split("\t", -1);
                if (p.length < 4) continue;
                total++;
                Function fn = getFunctionAt(toAddr(Long.decode(p[0])));
                if (fn == null) { missing++; continue; }
                String cur = fn.getName();
                if (!(cur.startsWith("FUN_") || cur.startsWith("_INIT_"))) { skippedNamed++; continue; }
                String name = sanitize(p[1]);
                if (p[3].equals("baja")) name += "__q";
                if (used.contains(name)) name += "_" + Long.toHexString(fn.getEntryPoint().getOffset());
                try {
                    fn.setName(name, SourceType.IMPORTED);
                    used.add(name);
                    applied++;
                    log.write(p[0] + "\tok\t" + name + "\n");
                } catch (Exception e) {
                    failed++;
                    log.write(p[0] + "\tfallo\t" + name + " " + e + "\n");
                }
            }
        }
        println(String.format("LISTO: %d candidatos; aplicados %d, ya tenian nombre %d, sin funcion %d, fallos %d. Registro: %s",
                total, applied, skippedNamed, missing, failed, logFile));
    }
}
