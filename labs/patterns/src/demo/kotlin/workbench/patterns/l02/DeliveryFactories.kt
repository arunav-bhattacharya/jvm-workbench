package workbench.patterns.l02

// The worked example: four constructors that look the same, and then factories with names.

// Before: the types of the parameters decide what you get
private class OldDelivery {
    val kind: String
    val note: String
    constructor(orderId: String, grams: Int) : this(orderId, grams, "")
    constructor(orderId: String) : this(orderId, "")
    constructor(orderId: String, grams: Int, note: String) { kind = "to the door"; this.note = note }
    constructor(orderId: String, note: String) { kind = "collect in the shop"; this.note = note }
    override fun toString() = "$kind, note '$note'"
}

// After: the name says what you get, and the factory picks the class
private sealed interface Delivery {
    val orderId: String

    data class Collect(override val orderId: String, val note: String) : Delivery
    data class ToDoor(override val orderId: String, val grams: Int, val note: String) : Delivery {
        init { require(grams > 0) { "a parcel needs a weight" } }   // the rule is in the class, so nobody goes around it
    }

    companion object {
        fun collect(orderId: String, note: String): Delivery = Collect(orderId, note)
        fun toDoor(orderId: String, grams: Int, note: String): Delivery = ToDoor(orderId, grams, note)
    }
}

private fun plan(delivery: Delivery): String = when (delivery) {    // no else
    is Delivery.Collect -> "shelf behind the till: ${delivery.orderId}"
    is Delivery.ToDoor -> if (delivery.grams > 5_000) "van: ${delivery.orderId}" else "bike: ${delivery.orderId}"
}

fun main() {
    println("OldDelivery(\"o-1\", \"after 5pm\") -> ${OldDelivery("o-1", "after 5pm")}")
    println(Delivery.collect("o-1", "after 5pm"))
    println(plan(Delivery.collect("o-1", "after 5pm")))
    println(plan(Delivery.toDoor("o-2", 12_000, "blue gate")))
    runCatching { Delivery.toDoor("o-3", 0, "") }.onFailure { println("toDoor with 0 g: ${it.message}") }
}
