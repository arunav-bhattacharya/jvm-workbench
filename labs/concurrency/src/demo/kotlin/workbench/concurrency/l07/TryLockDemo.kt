package workbench.concurrency.l07

import java.util.concurrent.TimeUnit
import java.util.concurrent.locks.ReentrantLock
import kotlin.concurrent.thread
import kotlin.concurrent.withLock

// The end-of-day interest job holds the ledger lock for 1.5 s.
// Three threads want in, each in a different way. Each line starts with the time since they started.
// -Pargs=2000 lets the cash machine wait 2,000 ms in place of 200 ms.
private val ledger = ReentrantLock()
private val monitor = Any()                       // older code still guards the ledger with this
private var start = 0L

private fun say(line: String) = println("%5d ms  %s".format((System.nanoTime() - start) / 1_000_000, line))

fun main(args: Array<String>) {
    val limit = args.firstOrNull()?.toLong() ?: 200
    val interest = thread(name = "interest") {
        ledger.withLock {
            synchronized(monitor) {               // the job holds the lock AND the monitor
                try { Thread.sleep(1_500) } catch (e: InterruptedException) { Thread.currentThread().interrupt() }
            }
        }
    }
    Thread.sleep(100)                             // let the interest job get in first

    val cashMachine = thread(start = false, name = "cash-machine") {
        if (ledger.tryLock(limit, TimeUnit.MILLISECONDS)) {        // wait at most `limit` ms
            try { say("cash-machine: got the lock") } finally { ledger.unlock() }
        } else {
            say("cash-machine: no lock, asks the customer to try again")
        }
    }

    val statement = thread(start = false, name = "statement") {
        try {
            ledger.lockInterruptibly()                             // an interrupt can cancel this wait
            try { say("statement: got the lock") } finally { ledger.unlock() }
        } catch (e: InterruptedException) {
            say("statement: interrupted while it waited, and stops")
        }
    }

    val teller = thread(start = false, name = "teller") {
        synchronized(monitor) {                                    // no way to give up here
            say("teller: got the monitor, interrupted=${Thread.currentThread().isInterrupted}")
        }
    }

    start = System.nanoTime()
    cashMachine.start()
    statement.start()
    teller.start()
    Thread.sleep(400)
    say("main: statement is ${statement.state}, teller is ${teller.state}; main interrupts the two")
    statement.interrupt()                         // the program is shutting down
    teller.interrupt()
    listOf(cashMachine, statement, teller, interest).forEach { it.join() }
}
