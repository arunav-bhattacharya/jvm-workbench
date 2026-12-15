package workbench.bytecode.l01

import java.lang.reflect.InvocationTargetException

class KSeats {
    fun two(): Int = 2
}

class KFogMachine {
    fun start() = println("fog")
}

class KScene {
    fun play(withFog: Boolean) {
        println("the scene starts")
        if (withFog) KFogMachine().start()   // the one place that uses KFogMachine
    }
}

/** Defines the classes of this demo itself. It does not have KFogMachine. */
private class KCrew : ClassLoader("crew", KCrew::class.java.classLoader) {
    override fun loadClass(name: String, resolve: Boolean): Class<*> = when (name) {
        KFogMachine::class.java.name -> throw ClassNotFoundException(name)
        KScene::class.java.name -> findLoadedClass(name) ?: define(name, bytes(name))
        else -> super.loadClass(name, resolve)
    }
    fun define(name: String, b: ByteArray): Class<*> = defineClass(name, b, 0, b.size)
}

private fun bytes(name: String): ByteArray =
    KSeats::class.java.classLoader.getResourceAsStream(name.replace('.', '/') + ".class")!!.use { it.readAllBytes() }

/** Two broken programs that load with no error. Each one fails later, at a different step. */
fun main() {
    // 1. A wrong instruction: two() ends with "return a reference" (0xb0), and not with "return an int" (0xac).
    val b = bytes(KSeats::class.java.name)
    for (i in 0 until b.size - 1) if (b[i] == 0x05.toByte() && b[i + 1] == 0xac.toByte()) b[i + 1] = 0xb0.toByte()
    val seats = KCrew().define(KSeats::class.java.name, b)
    println("defineClass accepted the broken KSeats")
    try {
        seats.declaredMethods
    } catch (e: VerifyError) {
        println("first use: VerifyError: ${e.message?.lines()?.first()}")
    }

    // 2. A missing class: KScene names KFogMachine, and the crew does not have it.
    val scene = KCrew().loadClass(KScene::class.java.name).getDeclaredConstructor().newInstance()
    val play = scene.javaClass.getMethod("play", Boolean::class.java)
    play.invoke(scene, false)
    println("play(false) worked with no KFogMachine")
    try {
        play.invoke(scene, true)
    } catch (e: InvocationTargetException) {
        println("play(true): ${e.cause}")
        println("   cause: ${e.cause?.cause}")
    }

    // 3. Your code asks for a name.
    try {
        Class.forName("theatre.Crown")
    } catch (e: ClassNotFoundException) {
        println("Class.forName: $e")
    }
}
