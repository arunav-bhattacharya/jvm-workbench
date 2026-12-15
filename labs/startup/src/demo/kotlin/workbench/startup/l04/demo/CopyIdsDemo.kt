package workbench.startup.l04.demo

import java.io.ByteArrayOutputStream
import java.io.ObjectInputStream
import java.io.ObjectOutputStream
import java.io.Serializable
import java.util.Random
import java.util.UUID

private class Service : Serializable {
    var instanceId = newId()
    var tickets = 41
    var jitter = Random()

    fun nextEventId() = "$instanceId-${++tickets}"

    /** The hook: make each value again that must be different in each copy. */
    fun afterRestore() {
        instanceId = newId()
        jitter = Random()
    }

    private fun newId() = UUID.randomUUID().toString().take(8)
}

/**
 * Many copies from one image. A model with a normal JVM: the demo writes the state of a service into bytes one time, and
 * makes three copies from the same bytes, as three restores do. Then each copy makes the id of its next event.
 */
fun main() {
    val image = checkpoint(Service())
    for (hook in listOf(false, true)) {
        println(if (hook) "with afterRestore:" else "with no hook:")
        for (copy in 1..3) {
            val s = restore(image)
            if (hook) s.afterRestore()
            println("  copy $copy: event ${s.nextEventId()}, wait ${s.jitter.nextInt(250)} ms")
        }
    }
}

private fun checkpoint(s: Service): ByteArray =
    ByteArrayOutputStream().also { bytes -> ObjectOutputStream(bytes).use { it.writeObject(s) } }.toByteArray()

private fun restore(image: ByteArray): Service = ObjectInputStream(image.inputStream()).use { it.readObject() as Service }
