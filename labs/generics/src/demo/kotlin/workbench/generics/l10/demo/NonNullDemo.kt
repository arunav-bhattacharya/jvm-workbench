package workbench.generics.l10.demo

/** T can be a nullable type such as String?. The result is T with null taken out. */
fun <T> List<T>.firstNotNullValue(): T & Any {
    for (item in this) if (item != null) return item     // after the check, item is a T & Any
    throw NoSuchElementException("no non-null element")
}

/** The example of the Kotlin documentation: a second value that is not null. */
fun <T> elvis(x: T, y: T & Any): T & Any = x ?: y

/** Implements the Java interface in NotNullTransformer.java, whose methods are annotated @NotNull. */
class UpperCaser<T : CharSequence?> : NotNullTransformer<T> {
    @Suppress("UNCHECKED_CAST")
    override fun transform(value: T & Any): T & Any = value.toString().uppercase() as (T & Any)
}

fun main() {
    val varieties: List<String?> = listOf(null, "Gala", "Fuji")   // the first form has no variety
    val first: String = varieties.firstNotNullValue()       // T = String?, result String
    val note: String? = null
    val shown: String = elvis(note, "no note")
    println("first = $first, shown = $shown")
    println("transformed = ${UpperCaser<String?>().transform("Gala")}")

    // Wrong line 2. Remove the slashes, predict the error, and run.
    // UpperCaser<String?>().transform(null)
}

// Remove the slashes of one line at a time, predict the error, and run.
// fun <T> forget(x: T): T & Any = x              // wrong line 1
// fun <T : Any> pointless(x: T & Any) {}         // wrong line 3
