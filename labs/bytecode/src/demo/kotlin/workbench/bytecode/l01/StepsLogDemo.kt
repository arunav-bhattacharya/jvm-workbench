package workbench.bytecode.l01

/** Runs InitPuzzle.kt in a child JVM with the class log on. It prints each load, each verification and each initialization. */
fun main() {
    val event = Regex("(Start class verification for: |\\d+ Initializing ')?workbench.bytecode.l01.(KParent|KChild|KLimits|KLazy)[ ';].*|" +
        "(Start class verification for: )workbench.bytecode.l01.(KParent|KChild|KLimits|KLazy)")
    val p = ProcessBuilder(
        System.getProperty("java.home") + "/bin/java", "-Xlog:class+load=info,class+init=info:stdout:none",
        "-cp", System.getProperty("java.class.path"), "workbench.bytecode.l01.InitPuzzleKt",
    ).redirectErrorStream(true).start()
    p.inputReader().useLines { lines ->
        for (line in lines) {
            val m = event.matchEntire(line)
            when {
                m != null -> {
                    val start = m.groupValues[1] + m.groupValues[3]
                    val kind = if (start.isEmpty()) "load" else if (start.startsWith("Start")) "verify" else "initialize"
                    println("      $kind ${m.groupValues[2]}${m.groupValues[4]}")
                }
                Regex("\\d\\. .*").matches(line) -> println(line)   // a step of the puzzle
            }
        }
    }
}
