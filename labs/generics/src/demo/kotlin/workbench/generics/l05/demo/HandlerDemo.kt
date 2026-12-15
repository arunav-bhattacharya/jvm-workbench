package workbench.generics.l05.demo

/** A function type takes its parameter in, and gives its result out. */
fun main() {
    val weighAny: (Fruit) -> Unit = { println("scale: $it, ${it.grams} g") }
    val label: (Fruit) -> String = { "price card for $it" }

    val weighApple: (Apple) -> Unit = weighAny        // a wider parameter type: correct
    val appleLabel: (Apple) -> Any = label            // a wider parameter and a narrower result: correct
    weighApple(Apple("Gala", 180))
    println(appleLabel(Apple("Fuji", 150)))

    // Wrong line 1. Remove the slashes, predict the error, and run.
    // val tooWide: (Fruit) -> Unit = weighApple

    // Wrong line 2. Remove the slashes, predict the error, and run.
    // val tooNarrow: (Fruit) -> String = appleLabel
}
