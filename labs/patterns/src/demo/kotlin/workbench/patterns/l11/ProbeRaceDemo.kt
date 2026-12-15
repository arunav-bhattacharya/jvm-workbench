package workbench.patterns.l11

import java.util.concurrent.CyclicBarrier
import java.util.concurrent.atomic.AtomicInteger
import java.util.concurrent.atomic.AtomicReference
import kotlin.concurrent.thread

// The wait is over, and eight threads find the breaker open at the same time. How many of them call the vans?

private enum class State { OPEN, HALF_OPEN }

private fun race(name: String, atomic: Boolean) {
    val rounds = 500
    val threads = 8
    val state = AtomicReference(State.OPEN)
    val probes = AtomicInteger()
    val ready = AtomicInteger()
    val roundsWith = IntArray(threads + 1)                           // roundsWith[n]: rounds in which n threads called the vans
    val start = CyclicBarrier(threads) { state.set(State.OPEN); probes.set(0); ready.set(0) }
    val end = CyclicBarrier(threads) { roundsWith[probes.get()]++ }

    val team = List(threads) {
        thread {
            repeat(rounds) {
                start.await()
                ready.incrementAndGet()                              // wait until all eight are here, so they start together
                while (ready.get() < threads) Thread.yield()
                val mine = if (atomic) state.compareAndSet(State.OPEN, State.HALF_OPEN)        // one step
                else (state.get() == State.OPEN).also { if (it) state.set(State.HALF_OPEN) }   // look, and then write
                if (mine) probes.incrementAndGet()                   // this thread calls the vans
                end.await()
            }
        }
    }
    team.forEach { it.join() }
    val most = roundsWith.indexOfLast { it > 0 }
    println("%-14s one call in %d of %d rounds, most calls in one round: %d".format(name, roundsWith[1], rounds, most))
}

fun main() {
    race("get, then set", atomic = false)
    race("compareAndSet", atomic = true)
}
