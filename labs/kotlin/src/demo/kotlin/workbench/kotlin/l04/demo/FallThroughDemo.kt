package workbench.kotlin.l04.demo

data class Person(val name: String, val phone: String)

/** One section of the form. It has no `copies` and no `deliverTo`. There is no marker here, on purpose. */
class OpenPersonBuilder {
    var name = ""
    var phone = ""
    fun build() = Person(name, phone)
}

/** The full form. There is no marker here too. */
class OpenFormBuilder(private val id: String) {
    var copies = 1
    private var customer: Person? = null
    private var deliverTo: Person? = null

    fun customer(block: OpenPersonBuilder.() -> Unit) { customer = OpenPersonBuilder().apply(block).build() }
    fun deliverTo(block: OpenPersonBuilder.() -> Unit) { deliverTo = OpenPersonBuilder().apply(block).build() }

    fun build() = "$id: $copies copies for ${customer?.name}, deliver to ${deliverTo?.name}"
}

fun openForm(id: String, block: OpenFormBuilder.() -> Unit): String = OpenFormBuilder(id).apply(block).build()

fun main() {
    println(openForm("ord-17") {
        copies = 250
        customer { name = "Corner Bakery"; phone = "555-0142" }
        deliverTo { name = "Back door"; phone = "555-0143" }
    })

    // two wrong lines in the section of the customer
    println(openForm("ord-18") {
        copies = 250
        deliverTo { name = "Back door"; phone = "555-0143" }
        customer {
            name = "Corner Bakery"
            copies = 5
            deliverTo { name = "oops" }
        }
    })
}
