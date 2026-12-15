package workbench.startup.l01.demo

import java.nio.file.Path

/**
 * Eight ways to touch a class. A second JVM does each one to a class of its own, with a log of the class loads
 * and of the static initializers. The table shows what each way did.
 */
object InitTriggers {
    var initialized = 0
    fun tick(): Int = ++initialized

    class A { companion object { val ran = tick() } }
    class B { companion object { val ran = tick() } }
    class C { companion object { val ran = tick() } }
    class D { companion object { val ran = tick(); const val VERSION = "v1" } }
    class E { companion object { val ran = tick(); fun version() = "v1" } }
    class F { companion object { val ran = tick(); var version = "v1" } }
    class G { companion object { val ran = tick() } }
    open class H { companion object { val ran = tick() } }
    class SubH : H()

    val uses = listOf(
        "A  val a: A? = null", "B  B::class.java", "C  arrayOfNulls<C>(3)", "D  D.VERSION, a const val",
        "E  E.version()", "F  F.version, a var", "G  G()", "H  SubH()")

    /** The eight uses, in the order of the list. */
    @Suppress("UNUSED_VARIABLE")
    fun use() {
        val a: A? = null
        val b = B::class.java
        val c = arrayOfNulls<C>(3)
        val d = D.VERSION
        val e = E.version()
        val f = F.version
        val g = G()
        val h = SubH()
    }
}

fun main(args: Array<String>) {
    if (args.isNotEmpty()) return InitTriggers.use()
    val java = Path.of(System.getProperty("java.home"), "bin", "java").toString()
    val child = ProcessBuilder(java, "-Xlog:class+load,class+init", "-cp", System.getProperty("java.class.path"),
        "workbench.startup.l01.demo.InitTriggersDemoKt", "use").redirectErrorStream(true).start()
    val log = child.inputReader().readLines()
    println("%-30s %-8s %s".format("use", "loaded", "static code ran"))
    for (use in InitTriggers.uses) {
        val name = InitTriggers::class.java.name + "$" + use.first()
        val loaded = log.any { "$name source:" in it }
        val ran = log.any { "Initializing '${name.replace('.', '/')}'" in it }
        println("%-30s %-8s %s".format(use, if (loaded) "yes" else "no", if (ran) "yes" else "no"))
    }
}
