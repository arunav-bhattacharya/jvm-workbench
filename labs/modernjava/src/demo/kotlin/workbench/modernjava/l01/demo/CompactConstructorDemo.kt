package workbench.modernjava.l01.demo

// Kotlin's init block is the twin of the compact constructor: it runs each time that code makes an object.
// Kotlin cannot reassign a constructor parameter, so a factory changes the value before that.
data class SpineLabel(val section: String, val shelf: Int) {
    init {
        require(shelf >= 1) { "shelf must be 1 or more: $shelf" }
        require(section == section.uppercase()) { "section must be upper case: $section" }
    }

    constructor(section: String) : this(section, 1)                   // any other constructor calls it first

    companion object {
        fun of(section: String, shelf: Int) = SpineLabel(section.uppercase(), shelf)   // tidy, then construct
        fun parse(label: String): SpineLabel {
            val (section, shelf) = label.trim().split(" ")
            return of(section, shelf.toInt())
        }
    }
}

/** Each way of making the object runs init: a constructor, a factory and copy(). */
fun main() {
    println(SpineLabel.of("fic", 12))
    println(SpineLabel("BIO"))
    println(SpineLabel.parse("ref 7"))
    try { SpineLabel("FIC", 0) } catch (e: IllegalArgumentException) { println("IAE: ${e.message}") }
    try { SpineLabel("fic", 12) } catch (e: IllegalArgumentException) { println("IAE: ${e.message}") }
}
