package workbench.generics.l06.demo

/** The three array types, for the output of javap. */
fun plainArray(row: Array<Fruit>) = row.size
fun outArray(row: Array<out Fruit>) = row.size
fun inArray(row: Array<in Fruit>) = row.size

/** Inside this function, the element type of the list has a name: T. */
fun <T> swap(list: MutableList<T>, i: Int, j: Int) {
    val keep = list[i]
    list[i] = list[j]
    list[j] = keep
}

fun main() {
    val apples = mutableListOf(Apple("Gala", 180), Apple("Fuji", 150))
    val view: MutableList<out Fruit> = apples
    swap(view, 0, 1)                       // the compiler captures the type behind `out`
    println("after swap: $apples")
    view[0] = view[1]                      // Kotlin accepts this line: the value is from the same list
    println("after view[0] = view[1]: $apples")
    // view[0] = Apple("Gala", 180)        // wrong line 1

    // Wrong line 2. The message shows how Kotlin reads the parameter Object[] of Java.
    // java.util.Arrays.deepToString("Gala")

    val names: Array<String> = arrayOf("Gala", "Fuji")
    try {
        java.util.Arrays.fill(names, 42)   // fill(Object[] a, Object val): it compiles
    } catch (e: ArrayStoreException) {
        println("ArrayStoreException: ${e.message}")
    }
}
