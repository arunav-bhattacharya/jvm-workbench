package workbench.patterns.l04

import kotlin.math.roundToLong

// The worked example: a price from a distance. First with the map service in the pricer, and then behind a port.

// the map service of a different company: text as the answer, and an exception of its own
class RouteException(message: String) : Exception(message)
class RouteClient {
    fun distance(from: String, to: String): String {
        if ("Island" in to) throw RouteException("no road, code 404")
        return "dist=4.2km;eta=11min"
    }
}

// before: the pricer knows the text format, and the exception goes through it with no sign in the code
class OldPricer {
    private val routes = RouteClient()

    fun priceCents(address: String): Long {
        val raw = routes.distance("SHOP", address)
        val km = raw.substringAfter('=').substringBefore("km").toDouble()
        return 200 + (km * 50).roundToLong()
    }
}

// the port: places in, kilometers or null out
fun interface Distances { fun km(from: String, to: String): Double? }

class Pricer(private val distances: Distances) {
    fun priceCents(address: String): Long? =
        distances.km("SHOP", address)?.let { 200 + (it * 50).roundToLong() }
}

// the adapter: each thing that we know about the map service is here
class MapDistances(private val routes: RouteClient) : Distances {
    override fun km(from: String, to: String): Double? =
        try {
            routes.distance(from, to).substringAfter('=').substringBefore("km").toDouble()
        } catch (e: RouteException) {
            null
        }
}

fun main() {
    try {
        OldPricer().priceCents("Gull Island")
    } catch (e: Exception) {
        println("before: the caller sees ${e.javaClass.simpleName}: ${e.message}")
    }
    val pricer = Pricer(MapDistances(RouteClient()))
    println("12 Mill Lane: " + pricer.priceCents("12 Mill Lane"))
    println("Gull Island:  " + pricer.priceCents("Gull Island"))
    println("a test, 4 km: " + Pricer { _, _ -> 4.0 }.priceCents("12 Mill Lane"))
}
