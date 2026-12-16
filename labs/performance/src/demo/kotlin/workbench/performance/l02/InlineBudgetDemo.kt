package workbench.performance.l02

// Kotlin twin of InlineBudgetDemo.java: C2 decides about one check at three call sites. The sites differ only in one thing:
// how many calls of the caller reach them. Each line comes from a second JVM with -XX:+PrintInlining.

private object Budget {
    @JvmStatic fun check(words: Long): Long {                        // 66 bytes: the text of the error counts too
        if (words <= 0 || words > MAX_WORDS) {
            throw IllegalArgumentException("word count must be between 1 and %d, got %d".format(MAX_WORDS, words))
        }
        return words
    }

    @JvmStatic fun shortCheck(words: Long): Long {                   // 21 bytes: the error is in its own function
        if (words <= 0 || words > MAX_WORDS) throw badWordCount(words)
        return words
    }

    @JvmStatic fun always(words: Long, i: Int): Long = i + check(words)
    @JvmStatic fun oneInTwo(words: Long, i: Int): Long = if (i and 1 == 0) check(words) else i.toLong()
    @JvmStatic fun oneInEight(words: Long, i: Int): Long = if (i and 7 == 0) check(words) else i.toLong()
    @JvmStatic fun shortOneInEight(words: Long, i: Int): Long = if (i and 7 == 0) shortCheck(words) else i.toLong()

    fun work(caller: String) {
        var sum = 0L
        for (i in 0 until 200_000) {
            sum += when (caller) {
                "always" -> always(1_234, i)
                "oneInTwo" -> oneInTwo(1_234, i)
                "oneInEight" -> oneInEight(1_234, i)
                else -> shortOneInEight(1_234, i)
            }
        }
        println("sum $sum")
    }

    // starts the second JVM, and returns what C2 said about the check
    fun ask(caller: String): String {
        val java = ProcessHandle.current().info().command().orElse("java")
        val p = ProcessBuilder(java, "-Xbatch", "-XX:+UnlockDiagnosticVMOptions", "-XX:+PrintInlining",
            "-XX:CompileCommand=quiet", "-XX:CompileCommand=dontinline,*::$caller",
            "-cp", System.getProperty("java.class.path"), "workbench.performance.l02.InlineBudgetDemoKt", caller).start()
        val said = p.inputReader().readLines()                       // C1 uses other words: "inline", "callee is too large"
            .lastOrNull { "heck (" in it && ("(hot)" in it || "too big" in it) }
        p.waitFor()
        return said?.substringAfterLast("::") ?: "nothing"
    }
}

fun main(args: Array<String>) {
    if (args.isNotEmpty()) return Budget.work(args[0])
    for (caller in listOf("always", "oneInTwo", "oneInEight", "shortOneInEight"))
        println("%-16s %s".format(caller, Budget.ask(caller)))
}
