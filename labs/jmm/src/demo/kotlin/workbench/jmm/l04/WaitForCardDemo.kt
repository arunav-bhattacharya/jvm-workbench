package workbench.jmm.l04

import kotlin.concurrent.thread

private data class RateCard(val currency: String, val feesByScheme: Map<String, Long>)   // final fields only

private var current: RateCard? = null                  // a plain reference
@Volatile private var currentSafe: RateCard? = null    // a volatile reference

/**
 * A request thread waits for the first rate card. The card is immutable: each of its fields is final.
 * The reference to the card is in a plain field, or in a volatile field with the argument "volatile".
 * Does the request thread get the card?
 */
fun main(args: Array<String>) {
    val safe = args.isNotEmpty() && args[0] == "volatile"
    val request = thread(isDaemon = true, name = "request") {   // a daemon: the JVM can exit if it never stops
        if (safe) waitOnVolatile() else waitOnPlain()
    }

    Thread.sleep(1_000)        // give the JIT time to compile the loop
    val card = RateCard("EUR", mapOf("VISA" to 120L))
    current = card             // a plain write
    currentSafe = card         // a volatile write
    println("loader published a card for ${card.currency}")

    request.join(3_000)
    println("request thread still waiting 3 s later? ${request.isAlive}")
}

private fun waitOnPlain() {
    var spins = 0L
    while (current == null) spins++       // plain reads of the reference
    println("request thread (plain reference) got $current after %,d spins".format(spins))
}

private fun waitOnVolatile() {
    var spins = 0L
    while (currentSafe == null) spins++   // a volatile read of the reference in each pass
    println("request thread (volatile reference) got $currentSafe after %,d spins".format(spins))
}
