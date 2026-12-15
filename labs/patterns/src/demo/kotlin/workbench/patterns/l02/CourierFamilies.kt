package workbench.patterns.l02

// Abstract Factory: one choice gives a booker and a tracker of the same courier company.

private enum class Carrier { BIKE, VAN }
private fun interface Books { fun book(orderId: String, grams: Int): String }
private fun interface Tracks { fun track(reference: String): String }

// the abstract factory: it makes each product of one family
private interface Services {
    fun booker(): Books
    fun tracker(): Tracks

    companion object {
        fun forCourier(courier: Carrier): Services = when (courier) {       // no else
            Carrier.BIKE -> CompanyServices("Pedal Post", "PP")
            Carrier.VAN -> CompanyServices("Big Blue Vans", "BB")
        }
    }
}

// one family is one set of settings, so its two products always match
private class CompanyServices(val company: String, val prefix: String) : Services {
    override fun booker() = Books { orderId, grams -> "$prefix-$orderId-$grams" }
    override fun tracker() = Tracks { reference ->
        require(reference.startsWith("$prefix-")) { "$reference is not from $company" }
        "$company: $reference is on its way"
    }
}

// a family for tests
private class FakeServices : Services {
    override fun booker() = Books { orderId, _ -> "FAKE-$orderId" }
    override fun tracker() = Tracks { reference -> "fake: $reference" }
}

private fun pair(booker: Books, tracker: Tracks) =
    runCatching { tracker.track(booker.book("o-17", 2_500)) }
        .onSuccess { println("pair: $it") }
        .onFailure { println("wrong pair: ${it.message}") }

private fun ship(name: String, services: Services) {                        // knows only the interface
    val reference = services.booker().book("o-17", 2_500)
    println("$name: ${services.tracker().track(reference)}")
}

fun main() {
    // Each part of the program picks its own product: nothing stops a wrong pair
    val bike = Services.forCourier(Carrier.BIKE)
    val van = Services.forCourier(Carrier.VAN)
    pair(bike.booker(), van.tracker())
    pair(van.booker(), bike.tracker())

    // One choice for the two products
    for (courier in Carrier.entries) ship("$courier family", Services.forCourier(courier))
    ship("test family", FakeServices())
}
