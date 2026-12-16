package workbench.performance.l03

// Kotlin twin of OrderDemo.java: two word counters with the same code, timed by hand in one JVM.
// Each line of the output comes from a new JVM, which times the counters in the order of the line.

fun interface KtCounter { fun count(line: String): Long }

private class KtFirst : KtCounter { override fun count(line: String) = words(line) }
private class KtSecond : KtCounter { override fun count(line: String) = words(line) }   // the same code, with a different name

private fun words(line: String): Long {
    var n = 1L
    for (c in line) if (c == ' ') n++
    return n
}

private fun nanosPerCall(counter: KtCounter, lines: Array<String>): Double {            // the two counters share this loop
    var sum = 0L
    val t0 = System.nanoTime()
    for (i in 0 until 20_000_000) sum += counter.count(lines[i and 1023])
    val t1 = System.nanoTime()
    if (sum == 42L) println()                                                           // the result is used
    return (t1 - t0) / 20_000_000.0
}

fun main(args: Array<String>) {
    if (args.isNotEmpty()) {
        val lines = Array(1024) { "the report $it" }
        println(args.joinToString("   ") { name ->
            "%s %6.2f ns".format(name, nanosPerCall(if (name == "First") KtFirst() else KtSecond(), lines))
        })
        return
    }
    val java = ProcessHandle.current().info().command().orElse("java")
    for (order in listOf("First Second", "Second First", "First", "Second")) {
        val command = listOf(java, "-cp", System.getProperty("java.class.path"), "workbench.performance.l03.OrderDemoKt") + order.split(" ")
        ProcessBuilder(command).inheritIO().start().waitFor()
    }
}
