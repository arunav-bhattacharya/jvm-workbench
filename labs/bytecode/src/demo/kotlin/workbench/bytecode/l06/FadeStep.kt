package workbench.bytecode.l06

/** A small class with one long number, to read its bytes by hand: xxd for the bytes, javap -v for the names. */
fun millis(): Long = 1_000L

fun main() {
    println("${millis()} ms")
}
