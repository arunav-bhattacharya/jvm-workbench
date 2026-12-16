package workbench.events.l03.demo.door

@JvmInline
value class Weight(val grams: Long) {
    init { require(grams >= 0) { "weight must not be negative: $grams" } }
}

/** Two doors to the same function. DoorDemoJava.java uses them both. */
object Prices {
    /** The loose door: a name that Java can call. For Java, the parameter is a plain long. */
    @JvmStatic
    @JvmName("priceOfWeight")
    fun price(weight: Weight): Long = 300 + weight.grams / 10      // in cents

    /** The facade: it takes the number and makes the Weight itself, so the init block runs. */
    @JvmStatic
    fun price(grams: Long): Long = price(Weight(grams))
}

/** In Kotlin, each way to a price goes through the constructor of Weight. */
fun main() {
    println("2,500 g:          ${Prices.price(Weight(2_500))} cents")
    for ((name, price) in listOf("value class:" to { Prices.price(Weight(-5_000)) }, "facade:" to { Prices.price(-5_000) })) {
        try {
            println("%-17s %d cents for -5,000 g".format(name, price()))
        } catch (e: IllegalArgumentException) {
            println("%-17s refused: %s".format(name, e.message))
        }
    }
}
