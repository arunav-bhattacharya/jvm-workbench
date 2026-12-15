package workbench.bytecode.l01

private fun trace(name: String): Int { println("    $name.<clinit>"); return 1 }

interface KWithDefault {
    fun hello() {}                               // a default method in the class file
    companion object { @JvmField val X: Int = trace("KWithDefault") }
}

interface KNoDefault {
    companion object { @JvmField val Y: Int = trace("KNoDefault") }
}

class KImpl : KWithDefault, KNoDefault {
    companion object { @JvmField var z: Int = trace("KImpl") }
}

/** A new object initializes an interface only when the interface has a default method. */
fun main() {
    println("KImpl()")
    KImpl()
    println("read KNoDefault.Y")
    KNoDefault.Y
}
