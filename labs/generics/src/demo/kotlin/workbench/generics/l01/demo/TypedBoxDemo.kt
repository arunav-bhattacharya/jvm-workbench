package workbench.generics.l01.demo

/** The storeroom of AnyBoxDemo, with a label on the box: a Box<String> holds the name of an apple. */

// the back room: the label says String, so the compiler checks each value that goes in
fun restockTyped(box: Box<String>) {
    box.value = "Fuji"
    // box.value = 12                       // wrong move: remove the two slashes, and run
}

// the counter: no cast, because the value of a Box<String> is a String
fun signForTyped(box: Box<String>): String = "Today's apple: ${box.value}"

fun main() {
    val box = Box("Gala")                   // Box<String>
    restockTyped(box)
    println("restockTyped() returned.")
    println(signForTyped(box))
}
