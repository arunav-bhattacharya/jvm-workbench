package workbench.patterns.l11

import java.time.Clock
import java.time.Duration
import java.time.Instant
import java.time.ZoneId
import java.time.ZoneOffset

// The three states of a circuit breaker, for one thread. The clock is in the hand of the demo, so nobody waits.

sealed interface BreakerState
data class Closed(val failures: Int) : BreakerState
data class Open(val until: Instant) : BreakerState
data object HalfOpen : BreakerState

class NotPermitted : RuntimeException("the breaker is open")

class Breaker(private val limit: Int, private val openFor: Duration, private val clock: Clock) {
    var state: BreakerState = Closed(0)
        private set

    fun <T> call(op: () -> T): T {                                   // not safe for many threads: the lab makes it safe
        val s = state
        if (s is Open) {
            if (clock.instant() < s.until) throw NotPermitted()      // no call at all
            state = HalfOpen                                         // this call is the probe
        }
        try {
            return op().also { state = Closed(0) }
        } catch (e: RuntimeException) {
            state = afterFailure(state)
            throw e
        }
    }

    private fun afterFailure(s: BreakerState): BreakerState = when (s) {
        is Closed if s.failures + 1 < limit -> Closed(s.failures + 1)
        is Closed -> Open(clock.instant() + openFor)                 // one failure too many
        is HalfOpen -> Open(clock.instant() + openFor)               // the probe failed
        is Open -> s
    }
}

class HandClock : Clock() {
    private var now = Instant.parse("2026-01-10T10:00:00Z")
    fun forward(seconds: Long) { now = now.plusSeconds(seconds); println("-- $seconds seconds later") }
    override fun instant() = now
    override fun getZone(): ZoneId = ZoneOffset.UTC
    override fun withZone(zone: ZoneId) = this
}

private var calls = 0

private fun book(breaker: Breaker, lineWorks: Boolean) {
    val answer = try {
        breaker.call { calls++; check(lineWorks) { "line is down" }; "booked" }
    } catch (e: RuntimeException) { e.message }
    println("$answer, calls to the vans: $calls, ${breaker.state}")
}

fun main() {
    val clock = HandClock()
    val breaker = Breaker(3, Duration.ofSeconds(30), clock)
    repeat(3) { book(breaker, lineWorks = false) }
    book(breaker, lineWorks = false)                                 // open: the vans get no call
    clock.forward(31)
    book(breaker, lineWorks = false)                                 // the probe fails
    clock.forward(31)
    book(breaker, lineWorks = true)                                  // the probe works
}
