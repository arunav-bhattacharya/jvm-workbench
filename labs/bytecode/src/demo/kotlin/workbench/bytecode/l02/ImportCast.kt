package workbench.bytecode.l02

import java.util.Properties

/** Reads a cast list and hires each actor. One row has no name: getProperty is Java code, and it gives null. */
fun main() {
    val file = Properties().apply { setProperty("row.1", "ana") }
    for (row in listOf("row.1", "row.2")) {
        val a = Actor.hire(file.getProperty(row))
        println("hired ${a.name}")
    }
}
