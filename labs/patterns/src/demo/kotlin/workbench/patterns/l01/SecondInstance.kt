package workbench.patterns.l01

import java.io.ByteArrayInputStream
import java.io.ByteArrayOutputStream
import java.io.ObjectInputStream
import java.io.ObjectOutputStream
import java.io.Serializable

// Try to make a second instance of a singleton, with reflection and with serialization.
private object PlainHall : Serializable
private data object DataHall : Serializable
private enum class EnumHall { INSTANCE }

/** Call the private constructor of the class of this object. */
private fun reflect(only: Any): Any =
    only.javaClass.getDeclaredConstructor().apply { isAccessible = true }.newInstance()

/** Write the object to bytes, and read it back. */
private fun throughBytes(only: Any): Any {
    val bytes = ByteArrayOutputStream()
    ObjectOutputStream(bytes).writeObject(only)
    return ObjectInputStream(ByteArrayInputStream(bytes.toByteArray())).readObject()
}

private fun say(how: String, only: Any, attack: () -> Any) {
    val result = runCatching(attack).fold(
        { if (it === only) "the same object" else "a second object, and == gives ${it == only}" },
        { "${it.javaClass.simpleName}: ${it.message}" },
    )
    println("$how  $result")
}

fun main() {
    say("object, reflection        ", PlainHall) { reflect(PlainHall) }
    say("object, serialization     ", PlainHall) { throughBytes(PlainHall) }
    say("data object, reflection   ", DataHall) { reflect(DataHall) }
    say("data object, serialization", DataHall) { throughBytes(DataHall) }
    say("enum, reflection          ", EnumHall.INSTANCE) {
        EnumHall::class.java.getDeclaredConstructor(String::class.java, Int::class.java).apply { isAccessible = true }.newInstance("SECOND", 1)
    }
    say("enum, serialization       ", EnumHall.INSTANCE) { throughBytes(EnumHall.INSTANCE) }
}
