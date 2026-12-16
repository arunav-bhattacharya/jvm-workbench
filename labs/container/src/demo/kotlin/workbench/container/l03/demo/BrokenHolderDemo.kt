package workbench.container.l03.demo

import workbench.container.l03.SingletonCell

// A constructor fails one time, and then the cause is repaired. Which container works again without a restart?
private var bookingAddress: String? = null                                // the missing setting

class KBookingLink {
    init { checkNotNull(bookingAddress) { "no address" } }
}

object KBookingLinkHolder {                                               // an object is a holder class
    val INSTANCE = KBookingLink()
}

fun main() {
    val cell = SingletonCell { KBookingLink() }
    println("no address:")
    report("cell  ") { cell.get() }
    report("holder") { KBookingLinkHolder.INSTANCE }
    bookingAddress = "https://booking.example/v2"
    println("with an address:")
    report("cell  ") { cell.get() }
    report("holder") { KBookingLinkHolder.INSTANCE }
}

private fun report(name: String, get: () -> Any) =
    try {
        get()
        println("  $name works")
    } catch (t: Throwable) {                                              // an Error too, for this demo only
        println("  $name ${t.javaClass.simpleName}: ${t.message}")
    }
