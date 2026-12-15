package workbench.bytecode.l07

import net.bytebuddy.agent.ByteBuddyAgent
import java.lang.instrument.ClassFileTransformer
import java.security.ProtectionDomain

class KLateSeatMap {
    fun free() = 42
}

class KWatcher(private val name: String) : ClassFileTransformer {
    override fun transform(
        loader: ClassLoader?, className: String?, redefined: Class<*>?, domain: ProtectionDomain?, bytes: ByteArray,
    ): ByteArray? {
        if (className?.endsWith("KLateSeatMap") == true) {
            println("  $name sees KLateSeatMap, ${bytes.size} bytes, loaded before: ${redefined != null}")
        }
        return null
    }
}

/** A transformer that comes after the class: it sees nothing until retransformClasses asks for the class again. */
fun main() {
    println("KLateSeatMap is loaded: ${KLateSeatMap().free()}")
    val inst = ByteBuddyAgent.install()

    inst.addTransformer(KWatcher("watcher 1"))
    println("after addTransformer: ${KLateSeatMap().free()}")

    inst.addTransformer(KWatcher("watcher 2"), true)         // true: it can retransform
    inst.retransformClasses(KLateSeatMap::class.java)
    println("after retransformClasses: ${KLateSeatMap().free()}")
}
