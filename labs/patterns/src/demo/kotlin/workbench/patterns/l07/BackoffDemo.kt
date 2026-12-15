package workbench.patterns.l07

import java.time.Duration

// The wait before a retry: first an if/else chain, and then one strategy that the program selects at the start.

// the old code decides again for each attempt
private fun oldWait(policy: String, attempt: Int): Duration =
    if (policy == "fixed") {
        Duration.ofMillis(200)
    } else if (policy == "doubling") {
        val ms = 100L shl (attempt - 1)                           // 100, 200, 400, ...
        Duration.ofMillis(minOf(ms, 5_000))
    } else if (policy == "none") {
        Duration.ZERO
    } else {
        Duration.ofMillis(200)                                    // a wrong name means "fixed", and nobody hears it
    }

fun interface Backoff {
    fun delay(attempt: Int): Duration                             // one decision, one method

    companion object {
        fun fixed(d: Duration) = Backoff { d }
        fun doubling(base: Duration, max: Duration) = Backoff { attempt ->
            minOf(base.multipliedBy(1L shl (attempt - 1)), max)
        }
    }
}

fun fromSettings(name: String): Backoff = when (name) {
    "fixed" -> Backoff.fixed(Duration.ofMillis(200))
    "doubling" -> Backoff.doubling(Duration.ofMillis(100), Duration.ofSeconds(5))
    "none" -> Backoff { Duration.ZERO }
    else -> throw IllegalArgumentException("unknown courier.backoff: $name")
}

fun main() {
    var same = 0
    var all = 0
    for (policy in listOf("fixed", "doubling", "none")) {
        val backoff = fromSettings(policy)                        // one time, at the start
        for (attempt in 1..9) {
            all++
            if (backoff.delay(attempt) == oldWait(policy, attempt)) same++
        }
    }
    println("same wait: $same of $all")
    println("doubling, attempt 9: ${fromSettings("doubling").delay(9).toMillis()} ms")
    println("old code, 'doubeling', attempt 9: ${oldWait("doubeling", 9).toMillis()} ms")
    try {
        fromSettings("doubeling")
    } catch (e: IllegalArgumentException) {
        println("new code: ${e.message}")
    }
}
