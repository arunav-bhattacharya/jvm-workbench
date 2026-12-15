package workbench.generics.l07.demo

/** Kotlin has no raw type. Java code with a raw type can still put a wrong value into a list of Kotlin. */
fun main() {
    val varieties: MutableList<String> = mutableListOf("Gala")
    RawListDemoJava.addRaw(varieties)                    // the Java method puts 42 in
    println("varieties = $varieties")
    try {
        val last: String = varieties[1]                  // the error appears here, not in addRaw
        println(last)
    } catch (e: ClassCastException) {
        println("ClassCastException: ${e.message}")
    }

    val box = RawListDemoJava.rawBox()                   // a raw List from Java
    box.add(42)                                          // Kotlin does not stop this line
    println("box = $box, its first item as Any?: ${box[0]}")

    // Remove the slashes of one line at a time, predict the error, and run.
    // val raw: List = varieties                         // wrong line 1
    // RawListDemoJava.addRaw("Gala")                    // wrong line 2: read the type in the message
}

// fun addSome(list: MutableList<*>) { list.add(42) }    // wrong line 3
