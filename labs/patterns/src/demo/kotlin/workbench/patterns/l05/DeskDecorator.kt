package workbench.patterns.l05

// A decorator for an interface with three methods. Only one method changes, and `by` writes the other two.

interface CourierDesk {
    fun book(grams: Int): String
    fun track(ref: String): String
    fun cancel(ref: String): String
}

class CountingDesk(private val inner: CourierDesk) : CourierDesk by inner {
    var bookings = 0
        private set
    override fun book(grams: Int): String { bookings++; return inner.book(grams) }
}

class PedalPost : CourierDesk {
    override fun book(grams: Int) = "PP-$grams"
    override fun track(ref: String) = "$ref is on its way"
    override fun cancel(ref: String) = "$ref is canceled"
}

fun main() {
    val desk = CountingDesk(PedalPost())
    val ref = desk.book(1_250)
    println(desk.track(ref))
    println(desk.cancel(ref))
    println("bookings: ${desk.bookings}")
}
