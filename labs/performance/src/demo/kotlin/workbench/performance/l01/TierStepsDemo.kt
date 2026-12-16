package workbench.performance.l01

// Kotlin twin of TierStepsDemo.java: counts the calls (or the laps of a loop) before each compile. It starts a second JVM:
// -XX:+PrintCompilation prints a line for each compile, and -Xbatch makes the program wait for each compile.
// The program prints a number before each call, so the last number before a compile line is the call that started it.
// Each argument is one more flag for the second JVM, for example -XX:CompileThreshold=3000.

private object Steps {
    class Doc(val words: Long)

    @JvmStatic fun seconds(words: Long): Long = (words * 60 + 237) / 238              // no branch, no call

    @JvmStatic fun checked(words: Long): Long {                                       // one branch
        if (words <= 0) return 0
        return (words * 60 + 237) / 238
    }

    @JvmStatic fun scanBook(lines: Int): Long {                                       // one call, one long loop
        var total = 0L
        for (i in 1..lines) {
            if (i % 1024 == 0) println("#$i")
            total += i xor (i ushr 3)
        }
        return total
    }

    fun child() {
        val doc = Doc(1_234)
        var sum = 0L
        for (i in 1L..8_000L) { println("#$i"); sum += doc.words }
        for (i in 1L..8_000L) { println("#$i"); sum += seconds(i) }
        for (i in 1L..8_000L) { println("#$i"); sum += checked(i) }
        sum += scanBook(200_000)
        println("sum $sum")
    }
}

fun main(args: Array<String>) {
    if (args.firstOrNull() == "child") return Steps.child()
    val java = ProcessHandle.current().info().command().orElse("java")
    val p = ProcessBuilder(java, "-Xbatch", "-XX:+PrintCompilation", *args, "-cp", System.getProperty("java.class.path"),
        "workbench.performance.l01.TierStepsDemoKt", "child").start()
    val compile = Regex("""( |%)....\s(\d)\s+\S*l01\.Steps\S*::(getWords|seconds|checked|scanBook) .*bytes\)$""")
    val steps = LinkedHashMap<String, String>()
    var last = ""
    p.inputReader().forEachLine { line ->
        if (line.startsWith("#")) { last = line.substring(1); return@forEachLine }
        val (kind, tier, method) = compile.find(line)?.destructured ?: return@forEachLine
        val loop = method == "scanBook"
        if (loop && kind == " ") return@forEachLine                                   // keep the loop compiles only
        val step = "tier %s at %s %,d".format(tier, if (loop) "lap" else "call", last.toLong())
        steps.merge(method, step) { a, b -> "$a, $b" }
    }
    p.waitFor()
    steps.forEach { (method, text) -> println("%-9s %s".format(method, text)) }
}
