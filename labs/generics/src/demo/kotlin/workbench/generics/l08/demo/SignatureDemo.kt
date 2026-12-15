package workbench.generics.l08.demo

/** A class with a generic property. The class file keeps the full type of the declaration. */
class Shelf { val names: List<String> = listOf("Gala") }

fun main() {
    val field = Shelf::class.java.getDeclaredField("names")
    println("the declaration: ${field.genericType}")
    println("the object: ${Shelf().names.javaClass.name}")

    val row: Array<String> = arrayOf("Gala")
    println("an array: ${row.javaClass.componentType}")
}

// Wrong line. Remove the slashes, predict the error, and run.
// fun <T> rowOf(x: T): Array<T> = arrayOf(x)
