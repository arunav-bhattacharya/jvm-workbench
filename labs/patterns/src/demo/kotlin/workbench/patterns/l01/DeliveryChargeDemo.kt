package workbench.patterns.l01

import java.util.concurrent.CountDownLatch
import java.util.concurrent.atomic.AtomicInteger
import kotlin.concurrent.thread

// The worked example: a charge for each district, with the zones passed in and loaded at the first use.
private fun interface Zones { fun centsFor(district: String): Long }

private class DeliveryCharge(private val zones: Zones) {
    fun chargeCents(district: String, parcels: Int): Long = zones.centsFor(district) * parcels
}

private class FileZones(private val file: () -> Map<String, Long>) : Zones {
    // by lazy is the volatile field, the lock and the second check in one line
    private val table: Map<String, Long> by lazy { file() }

    override fun centsFor(district: String) = table[district] ?: 400L
}

fun main() {
    println("test with 300 cents: ${DeliveryCharge { 300 }.chargeCents("HARBOUR", 2)}")

    val reads = AtomicInteger()
    val charge = DeliveryCharge(FileZones {                    // main makes one, and passes it in
        reads.incrementAndGet()
        Thread.sleep(20)
        mapOf("HARBOUR" to 300L, "OLD TOWN" to 250L)
    })
    val go = CountDownLatch(1)
    val orders = List(8) { thread { go.await(); charge.chargeCents("OLD TOWN", 3) } }
    go.countDown()
    orders.forEach { it.join() }
    println("OLD TOWN, 3 parcels: ${charge.chargeCents("OLD TOWN", 3)}")
    println("HILLTOP, 1 parcel:   ${charge.chargeCents("HILLTOP", 1)}")
    println("8 orders together, the zones file was read ${reads.get()} time(s)")
}
