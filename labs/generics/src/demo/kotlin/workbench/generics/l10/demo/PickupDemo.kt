package workbench.generics.l10.demo

// The first draft is a copy of GiftBoxBuilder. Remove the slashes, predict the error, and run.
// class DraftPickup : Builder<GiftBoxBuilder>() { override fun self(): GiftBoxBuilder = this }

/** An order that a customer takes at the counter. */
data class Pickup(val grams: Int, val time: String)

/** B is PickupBuilder, so the setters of the base class return a PickupBuilder. */
class PickupBuilder : Builder<PickupBuilder>() {
    private var time: String? = null
    fun pickupAt(time: String): PickupBuilder { this.time = time; return this }
    override fun self() = this
    fun build(): Pickup = Pickup(grams, checkNotNull(time) { "a pickup time is required" })
}

fun main() {
    println(PickupBuilder().grams(2_500).pickupAt("17:30").build())
    try {
        PickupBuilder().grams(2_500).build()
    } catch (e: IllegalStateException) {
        println("IllegalStateException: ${e.message}")
    }
}
