package workbench.modernjava.l01.demo

class OldForm {
    var name: String? = null
    var phone: String? = null
    val branches: MutableList<String> = mutableListOf()           // gives out the live list
    override fun toString() = "OldForm(name=$name, branches=$branches)"
}

data class Phone(val digits: String) {
    init { require(digits.matches(Regex("[0-9]{7,15}"))) { "a phone number has 7 to 15 digits" } }
}

data class Form(val name: String, val phone: Phone, val branches: List<String>) {
    init {
        require(name.isNotBlank()) { "blank name" }                              // 1. reject
        require(branches.isNotEmpty()) { "no home branch" }
    }

    companion object {
        fun of(name: String, phone: Phone, branches: List<String>) =
            Form(name, phone, java.util.List.copyOf(branches))                   // 2. copy
    }
    // 3. no wither: copy(phone = ...) comes from the compiler, and it runs init
}

/** The worked example: a form with setters becomes a data class that checks itself. */
fun main() {
    val old = OldForm()
    old.name = "Ada"
    old.branches += "NORTH"
    println("checked: $old")
    old.name = "  "                                               // after the check, and nobody sees it
    old.branches.clear()
    println("later:   $old")

    val form = Form.of("Ada", Phone("01614960123"), listOf("NORTH"))
    println("form:    $form")
    println("changed: ${form.copy(phone = Phone("01614960999"))}")
    try { form.copy(name = "  ") } catch (e: IllegalArgumentException) { println("IAE:     ${e.message}") }
}
