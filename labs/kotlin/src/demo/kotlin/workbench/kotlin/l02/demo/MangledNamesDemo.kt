package workbench.kotlin.l02.demo

@JvmInline
value class OrderId(val value: String)

fun describe(id: OrderId): String = "order $id"
fun describe(text: String): String = "text $text"       // in the class file: also one String

/** It takes no value class, and it gives one back. */
fun heaviest(): Grams = Grams(2_500)

class Scale(val last: Grams) {                          // a property of the type Grams
    fun first(): Grams = last                           // a method that gives a Grams
}

/** Prints the methods of a class file with their real names and real parameter types. */
fun printMethods(type: Class<*>, vararg names: String) {
    for (m in type.declaredMethods.sortedBy { it.name + it.parameterCount })
        if (names.any { m.name.startsWith(it) })
            println("  ${m.returnType.simpleName} ${m.name}(${m.parameterTypes.joinToString { it.simpleName }})")
}

fun main() {
    println("functions:")
    printMethods(Class.forName("workbench.kotlin.l02.demo.MangledNamesDemoKt"), "describe", "heaviest")
    println("class Scale:")
    printMethods(Scale::class.java, "first", "get")
    for (c in Scale::class.java.declaredConstructors)
        println("  ${java.lang.reflect.Modifier.toString(c.modifiers).ifEmpty { "package" }} Scale(${c.parameterTypes.joinToString { it.simpleName }})")
}
