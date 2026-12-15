package workbench.bytecode.l05

open class KHandCueRunner {
    open fun run(cue: String) = "ran $cue (${this.check(cue)})"     // calls check on `this`
    open fun check(cue: String) = "checked $cue"
    fun stage() = "main stage"                                      // final: no `open`
}

class KTimedCueRunner : KHandCueRunner() {
    override fun run(cue: String): String {
        val start = System.nanoTime()
        try {
            return super.run(cue)                                   // the original body, on this object
        } finally {
            log("run", start)
        }
    }

    override fun check(cue: String): String {
        val start = System.nanoTime()
        try {
            return super.check(cue)
        } finally {
            log("check", start)
        }
    }
    // stage() is final: no override is possible

    private fun log(method: String, start: Long) =
        println("  $method: ${(System.nanoTime() - start) / 1000} microseconds")
}

/** A subclass written by hand measures each call. The class KHandCueRunner has no interface. */
fun main() {
    val runner: KHandCueRunner = KTimedCueRunner()                  // the caller sees a KHandCueRunner
    repeat(2) { println(runner.run("LX-14")) }
    println(runner.stage())
}
