package workbench.executors.l04

import java.util.concurrent.Callable
import java.util.concurrent.Executors
import java.util.concurrent.Future
import java.util.concurrent.TimeUnit

@Volatile private var t0 = 0L

private fun ms() = (System.nanoTime() - t0) / 1_000_000

private fun service(name: String, millis: Long, fails: Boolean) = Callable {
    try {
        Thread.sleep(millis)
    } catch (e: InterruptedException) {
        println("  $name: interrupted after ${ms()} ms")
        throw e
    }
    if (fails) {
        println("  $name: failed after ${ms()} ms")
        throw IllegalStateException("$name is down")
    }
    println("  $name: answered after ${ms()} ms")
    "$name EUR/USD 1.0842"
}

/** Three services for one exchange rate: invokeAny takes the first success, invokeAll waits with a time limit. */
fun main() {
    val names = listOf("alpha", "beta", "gamma")
    val services = listOf(
        service("alpha", 300, false),
        service("beta", 100, true),           // the fastest, and it fails
        service("gamma", 200, false),
    )
    Executors.newFixedThreadPool(3).use { pool ->
        t0 = System.nanoTime()
        val first = pool.invokeAny(services)
        println("invokeAny returned after ${ms()} ms: $first")
        Thread.sleep(50)

        t0 = System.nanoTime()
        val all = pool.invokeAll(services, 250, TimeUnit.MILLISECONDS)
        println("invokeAll with a limit of 250 ms returned after ${ms()} ms:")
        for ((i, f) in all.withIndex()) {
            val detail = when (f.state()) {
                Future.State.SUCCESS -> ", " + f.resultNow()
                Future.State.FAILED -> ", " + f.exceptionNow().message
                else -> ""
            }
            println("  ${names[i]}: ${f.state()}$detail")
        }
    }
}
