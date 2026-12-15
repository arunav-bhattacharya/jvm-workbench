package workbench.kotlin.l04.demo

const val LIMIT_GRAMS = 2000

data class Item(val name: String, val grams: Int)

data class Parcel(val id: String, val note: String, val items: List<Item>)

/** The words that you can use in a `parcel { }` block: one property and one function. */
class ParcelBuilder(private val id: String) {
    var note = ""
    private val items = mutableListOf<Item>()

    fun item(name: String, grams: Int) {
        require(grams > 0) { "$name has $grams g" }                       // one value: check it here
        items += Item(name, grams)
    }

    fun build(): Parcel {
        val total = items.sumOf { it.grams }
        require(total <= LIMIT_GRAMS) { "parcel $id has $total g, and the limit is $LIMIT_GRAMS g" }   // all values: check here
        return Parcel(id, note, items.toList())
    }
}

/** The entry function: make a builder, run the block with the builder as `this`, and build. */
fun parcel(id: String, block: ParcelBuilder.() -> Unit): Parcel =
    ParcelBuilder(id).apply(block).build()

/** A new word for the block. The paper for a fragile item has 10% of the weight of the item. */
fun ParcelBuilder.fragile(name: String, grams: Int) {
    item(name, grams)
    item("paper for $name", grams / 10)
}

fun main() {
    val menus = parcel("P-17") {
        note = "ring the bell"
        item("menus", 900)
        item("flyers", 600)
    }
    println(menus)

    try { parcel("P-18") { item("menus", -900) } } catch (e: IllegalArgumentException) { println("in the block: ${e.message}") }
    try { parcel("P-19") { item("menus", 900); item("posters", 1400) } } catch (e: IllegalArgumentException) { println("in build():  ${e.message}") }

    println(parcel("P-20") { fragile("glass frame", 800) }.items)
}
