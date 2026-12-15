package workbench.patterns.l06

// Two orders share one breakfast box. Where does the name of the customer go?

// wrong: one field for all the orders that share the box
private class NamedBox { var orderedBy = "" }

// correct: the box has only what is the same for each order, and the order has the rest
data class BoxItem(val name: String, val cents: Long)
class SharedBox(contents: List<BoxItem>) {
    val contents: List<BoxItem> = contents.toList()
    val price: Long get() = contents.sumOf { it.cents }
}
data class BoxOrder(val customer: String, val address: String, val boxes: Int, val box: SharedBox) {
    val price: Long get() = boxes * box.price
}

private val BREAKFAST = SharedBox(listOf(BoxItem("bread", 250), BoxItem("jam", 300), BoxItem("tea", 450)))

fun main() {
    val shared = NamedBox()
    val forAna = shared
    val forBen = shared
    forAna.orderedBy = "Ana"
    forBen.orderedBy = "Ben"
    println("name in the box:   ${forAna.orderedBy}, ${forBen.orderedBy}")

    val ana = BoxOrder("Ana", "12 Mill Lane", 1, BREAKFAST)
    val ben = BoxOrder("Ben", "3 Harbour Road", 2, BREAKFAST)
    println("name in the order: ${ana.customer} ${ana.price}, ${ben.customer} ${ben.price}")
    println("one box for both:  ${ana.box === ben.box}")
}
