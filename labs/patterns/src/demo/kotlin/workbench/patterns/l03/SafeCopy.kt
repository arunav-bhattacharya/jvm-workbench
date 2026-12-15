package workbench.patterns.l03

// The template of the breakfast box, copied in three ways.

// 1. the tool of 1996: clone() copies the fields, so the two boxes share one list
class CloneBox : Cloneable {
    var customer = "template"
    val tags = mutableListOf("weekly")
    fun copy(): CloneBox = super.clone() as CloneBox
}

// 2. a data class that stores the list of the caller. List is read-only, and the caller can hold a MutableList.
data class LeakyBox(val customer: String, val tags: List<String>)

// 3. a class that owns its copy. A data class cannot do this, because its header must have the property.
class SafeBox(val customer: String, tags: List<String>) {
    val tags: List<String> = java.util.List.copyOf(tags)
    fun forCustomer(name: String) = SafeBox(name, tags)
    fun withTag(tag: String) = SafeBox(customer, tags + tag)        // + gives a new list
}

fun main() {
    val template = CloneBox()
    val anna = template.copy()
    anna.tags += "no nuts"
    println("clone():      template ${template.tags}, Anna ${anna.tags}")

    val mine = mutableListOf("weekly")
    val leaky = LeakyBox("template", mine)
    mine += "sneaky"
    println("caller adds:  template ${leaky.tags}")

    val again = mutableListOf("weekly")
    val safe = SafeBox("template", again)
    again += "sneaky"
    val annas = safe.forCustomer("anna").withTag("no nuts")
    println("own copy:     template ${safe.tags}, Anna ${annas.tags}")

    // the type List has no add(). A cast gets one, and the list refuses it.
    runCatching { (safe.tags as MutableList<String>).add("no nuts") }
        .onFailure { println("add to it:    refused, ${it::class.simpleName}") }
    println("same list in two boxes? ${safe.forCustomer("ben").tags === safe.tags}")
}
