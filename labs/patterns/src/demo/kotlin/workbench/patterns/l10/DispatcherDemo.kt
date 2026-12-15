package workbench.patterns.l10

// Mediator: the bike, the van, the counter and the stock room talk only to the dispatcher.

fun interface Colleague { fun receive(message: String) }

class Dispatcher {
    private val routes = mutableMapOf<String, MutableList<Colleague>>()
    fun on(message: String, c: Colleague) { routes.getOrPut(message) { mutableListOf() } += c }
    fun send(from: String, message: String) {
        println("$from says: $message")
        routes[message].orEmpty().forEach { it.receive(message) }
    }
}

class Bike(private val dispatcher: Dispatcher, private val parcelKg: Int) : Colleague {
    override fun receive(message: String) {
        if (message == "packed" && parcelKg > 10) dispatcher.send("bike", "too heavy")   // it names no van
        else println("  bike: rides")
    }
}

fun main() {
    val dispatcher = Dispatcher()
    val van = Colleague { println("  van: comes for the parcel") }
    val counter = Colleague { println("  counter: sends a text to the customer") }

    dispatcher.on("packed", Bike(dispatcher, 30))                    // the rules: who hears what
    dispatcher.on("packed", counter)
    dispatcher.on("too heavy", van)

    dispatcher.send("stock room", "packed")
}
