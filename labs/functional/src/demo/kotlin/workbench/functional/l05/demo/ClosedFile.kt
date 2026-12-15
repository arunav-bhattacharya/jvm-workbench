package workbench.functional.l05.demo

import java.io.IOException
import java.nio.file.Files
import kotlin.io.path.bufferedReader
import kotlin.io.path.useLines
import kotlin.io.path.writeText

/** A sequence can leave the block that closes its file. Then the first read is too late. */
fun main() {
    val file = Files.createTempFile("recipes", ".txt")
    file.writeText("pancakes\nwaffles\n")

    // `use` closes the file at the end of its block. The sequence read no line before that.
    val lines: Sequence<String> = file.bufferedReader().use { it.lineSequence() }
    try {
        println("after use:     ${lines.toList()}")
    } catch (e: IOException) {
        println("after use:     ${e::class.java.name}: ${e.message}")
    }

    // Do the work inside the block, while the file is open.
    println("in useLines:   ${file.useLines { it.map(String::uppercase).toList() }}")
    Files.delete(file)
}
