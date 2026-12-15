package workbench.jmm.l04

import kotlin.concurrent.thread

private class PlainCard {
    @JvmField var currency: String? = null
    @JvmField var visaCents = 0L
    @JvmField var mcCents = 0L
    @JvmField var amexCents = 0L
    init { currency = "EUR"; visaCents = 120; mcCents = 135; amexCents = 300 }
}

private class FinalCard {
    @JvmField val currency: String?
    @JvmField val visaCents: Long
    @JvmField val mcCents: Long
    @JvmField val amexCents: Long
    init { currency = "EUR"; visaCents = 120; mcCents = 135; amexCents = 300 }
}

private class Registry {
    @JvmField var current: PlainCard? = null                 // 1. a plain reference to a card with plain fields
    @Volatile @JvmField var currentSafe: PlainCard? = null   // 2. a volatile reference to a card with plain fields
    @JvmField var currentFinal: FinalCard? = null            // 3. a plain reference to a card with final fields
}

private const val CARDS = 1 shl 21   // 2,097,152 cards in each round, one registry for each card

@Volatile private var example: String? = null   // the first half-built card that a request thread got

/**
 * A loader thread makes a rate card and stores the reference in a field of a registry. A request thread waits
 * for the reference and reads the four fields of the card at once. Counts the cards that the request thread
 * got with a field that still had its default value.
 *
 * Three ways: plain fields behind a plain reference, plain fields behind a volatile reference, and final
 * fields behind a plain reference.
 */
fun main() {
    for (round in 1..5) {
        println("round %d: half-built cards  plain reference: %,5d   volatile reference: %d   final fields: %d"
            .format(round, round(1), round(2), round(3)))
    }
    println("each round: %,d cards".format(CARDS))
    println("one half-built card: " + (example ?: "none in this launch"))
}

private fun round(way: Int): Int {
    val registries = Array(CARDS) { Registry() }
    val halfBuilt = IntArray(1)

    val request = thread(isDaemon = true, name = "request") {   // a daemon: the JVM can exit if it never sees a reference
        var n = 0
        for (r in registries) {
            val currency: String?
            val visa: Long
            val mc: Long
            val amex: Long
            if (way == 1) {
                var c = r.current
                while (c == null) { Thread.onSpinWait(); c = r.current }   // wait for the reference
                amex = c.amexCents; mc = c.mcCents; visa = c.visaCents; currency = c.currency
            } else if (way == 2) {
                var c = r.currentSafe
                while (c == null) { Thread.onSpinWait(); c = r.currentSafe }
                amex = c.amexCents; mc = c.mcCents; visa = c.visaCents; currency = c.currency
            } else {
                var c = r.currentFinal
                while (c == null) { Thread.onSpinWait(); c = r.currentFinal }
                amex = c.amexCents; mc = c.mcCents; visa = c.visaCents; currency = c.currency
            }
            if (currency == null || visa != 120L || mc != 135L || amex != 300L) {
                n++
                if (example == null) example = "currency=$currency visa=$visa mc=$mc amex=$amex"
            }
        }
        halfBuilt[0] = n
    }
    val loader = thread(name = "loader") {
        for (r in registries) {
            if (way == 1) r.current = PlainCard()            // make, construct, publish
            else if (way == 2) r.currentSafe = PlainCard()
            else r.currentFinal = FinalCard()
        }
    }
    loader.join()
    request.join(10_000)
    check(!request.isAlive) { "the request thread still waits for a reference" }
    return halfBuilt[0]
}
