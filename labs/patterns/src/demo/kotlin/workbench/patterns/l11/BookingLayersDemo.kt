package workbench.patterns.l11

import java.time.Duration
import java.util.concurrent.Semaphore

// The worked example: a retry around a breaker around a bulkhead around one booking. The van company is down.

class LinesBusy : RuntimeException("all lines are busy")

fun <T> limited(lines: Semaphore, op: () -> T): T {
    if (!lines.tryAcquire()) throw LinesBusy()
    try { return op() } finally { lines.release() }
}

fun <T> retrying(attempts: Int, op: () -> T): T {
    var i = 1
    while (true) {
        try {
            return op()
        } catch (e: NotPermitted) {
            throw e                                                  // a fast "no": do not ask again
        } catch (e: LinesBusy) {
            throw e
        } catch (e: RuntimeException) {
            if (i++ == attempts) throw e                             // a lost line: ask again
        }
    }
}

private var vanCalls = 0

private fun vans(): String { vanCalls++; error("line is down") }

fun main() {
    val lines = Semaphore(20)
    val breaker = Breaker(3, Duration.ofSeconds(30), HandClock())
    val book = { retrying(3) { breaker.call { limited(lines) { vans() } } } }

    for (customer in listOf("Ana", "Ben", "Carla")) {
        try { book() } catch (e: RuntimeException) {
            println("$customer: ${e.message}, calls to the vans: $vanCalls, free lines: ${lines.availablePermits()}")
        }
    }
}
