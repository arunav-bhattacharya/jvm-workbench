package workbench.performance.l02

// Kotlin twin of TypeProfileDemo.java: what C2 decides about one call, b.millis(), for four mixes of types.
// Each mix runs in a second JVM with -XX:+PrintInlining, so each one starts with no notes.

private fun readingMillis(blocks: Array<KBlock>): Long {
    var sum = 0L
    for (b in blocks) sum += b.millis()                              // the call that C2 decides about
    return sum
}

// the numbers of paragraphs and headings in each document of 1,000 blocks; the other blocks are quotes
private class Mix(val name: String, val paragraphs: Int, val headings: Int)
private val mixes = listOf(Mix("one type", 1000, 0), Mix("two types", 500, 500),
    Mix("three types", 334, 333), Mix("three, one with 96%", 960, 20))

private fun work(mix: Mix) {
    val blocks = Array(1000) {
        when {
            it < mix.paragraphs -> KParagraph(it.toLong())
            it < mix.paragraphs + mix.headings -> KHeading(it.toLong())
            else -> KQuote(it.toLong())
        }
    }
    var sum = 0L
    repeat(20_000) { sum += readingMillis(blocks) }
    println("sum $sum")
}

fun main(args: Array<String>) {
    if (args.isNotEmpty()) return work(mixes[args[0].toInt()])
    val java = ProcessHandle.current().info().command().orElse("java")
    for ((m, mix) in mixes.withIndex()) {
        println(mix.name)
        val p = ProcessBuilder(java, "-Xbatch", "-XX:+UnlockDiagnosticVMOptions", "-XX:+PrintInlining",
            "-XX:CompileCommand=quiet", "-XX:CompileCommand=dontinline,*::readingMillis",
            "-cp", System.getProperty("java.class.path"), "workbench.performance.l02.TypeProfileDemoKt", "$m").start()
        val words = Regex("""(\w+::millis) \(\d+ bytes\)\s+(inline \(hot\)|.*virtual call)""")   // the words of C2
        p.inputReader().readLines().flatMap { words.findAll(it) }
            .map { "   ${it.groupValues[1]}   ${it.groupValues[2]}" }.distinct().forEach(::println)
        p.waitFor()
    }
}
