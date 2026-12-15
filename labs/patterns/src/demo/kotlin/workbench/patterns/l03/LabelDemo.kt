package workbench.patterns.l03

// The Kotlin twin of LabelDemo.java. Names and defaults are in the language, so this file has no builder.

// before: each argument has only a position
class OldLabel(
    val address: String, val name: String, val fragile: Boolean, val thisWayUp: Boolean,
    val express: Boolean, val copies: Int, val note: String?,
) {
    fun marks() = marksOf(fragile, thisWayUp, express, copies)
}

// after: defaults in the header, and the rules in init. @JvmOverloads is for callers in Java.
data class Label @JvmOverloads constructor(
    val address: String,
    val name: String,
    val fragile: Boolean = false,
    val thisWayUp: Boolean = false,
    val express: Boolean = false,
    val copies: Int = 1,
    val note: String? = null,
) {
    init {
        require(copies >= 1) { "copies must be 1 or more, not $copies" }
        require(!thisWayUp || fragile) { "a this-way-up arrow needs a fragile label" }
    }

    fun marks() = marksOf(fragile, thisWayUp, express, copies)
}

private fun marksOf(fragile: Boolean, thisWayUp: Boolean, express: Boolean, copies: Int) =
    (if (fragile) "FRAGILE " else "") + (if (thisWayUp) "THIS-WAY-UP " else "") + (if (express) "EXPRESS " else "") + "x$copies"

private fun tryIt(label: () -> Label): String =
    try {
        label().marks()
    } catch (e: IllegalArgumentException) {
        "refused: ${e.message}"
    }

fun main() {
    // the clerk wants FRAGILE and EXPRESS, and puts the second true one place too early
    println("seven arguments:   " + OldLabel("12 Mill Lane", "Anna", true, true, false, 2, null).marks())

    val label = Label("12 Mill Lane", "Anna", fragile = true, copies = 2)
    println("with names:        " + label.marks())
    println("a changed copy:    " + label.copy(express = true).marks())
    println("0 copies:          " + tryIt { label.copy(copies = 0) })
    println("arrow, no fragile: " + tryIt { Label("12 Mill Lane", "Anna", thisWayUp = true) })
}
