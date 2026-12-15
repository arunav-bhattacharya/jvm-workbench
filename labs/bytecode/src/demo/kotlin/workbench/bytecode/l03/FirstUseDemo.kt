package workbench.bytecode.l03

object FirstUse {
    fun delay(extra: Int): (Int) -> Int = { s -> s + extra }
    fun early(less: Int): (Int) -> Int = { s -> s - less }
}

// Two lines with a lambda, each run three times. A child JVM with the class log on shows when the JDK makes a class for them.
fun main(args: Array<String>) {
    if (args.isEmpty()) return child()
    for (run in 1..3) {
        println("run $run")
        val start = System.nanoTime()
        val later = FirstUse.delay(run)
        val end = System.nanoTime()
        println("  delay: ${(end - start) / 1_000.0} microseconds, 90 -> ${later(90)}")
        println("  early: 90 -> ${FirstUse.early(run)(90)}")
    }
}

private fun child() {
    val p = ProcessBuilder(
        System.getProperty("java.home") + "/bin/java", "-Xlog:class+load=info:stdout:none",
        "-cp", System.getProperty("java.class.path"), "workbench.bytecode.l03.FirstUseDemoKt", "child",
    ).redirectErrorStream(true).start()
    p.inputReader().forEachLine { line ->
        if (line.startsWith("workbench.bytecode.l03.FirstUse\$\$Lambda")) println("  load FirstUse\$\$Lambda")
        else if (line.startsWith("run ") || line.startsWith("  ")) println(line)
    }
}
