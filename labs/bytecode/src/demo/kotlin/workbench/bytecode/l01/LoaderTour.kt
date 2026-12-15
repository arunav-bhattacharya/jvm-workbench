package workbench.bytecode.l01

import java.lang.management.ManagementFactory

/** Which loader defined which class, the chain of parents, and what each loader can find when you ask it directly. */
fun main() {
    show(String::class.java)                  // java.lang.String, in java.base
    show(java.sql.Connection::class.java)     // java.sql, a platform module
    show(TourMarker::class.java)              // this program, on the class path
    show(Unit::class.java)                    // the Kotlin standard library jar, also on the class path

    val chain = generateSequence(TourMarker::class.java.classLoader) { it.parent }
        .joinToString("") { "${it.name} -> " }
    println("parents: ${chain}bootstrap (null)")

    println("\n%-18s %-12s %-12s %s".format("ask this loader", "String", "Connection", "TourMarker"))
    for (asked in listOf(null, ClassLoader.getPlatformClassLoader(), TourMarker::class.java.classLoader)) {
        println("%-18s %-12s %-12s %s".format(name(asked),
            ask(asked, "java.lang.String"), ask(asked, "java.sql.Connection"), ask(asked, TourMarker::class.java.name)))
    }
    println("\nclasses loaded so far: ${ManagementFactory.getClassLoadingMXBean().loadedClassCount}")
}

private class TourMarker

/** Ask one loader for a class, and say which loader defined the class that came back. */
private fun ask(asked: ClassLoader?, className: String): String =
    try {
        name(Class.forName(className, false, asked).classLoader)
    } catch (e: ClassNotFoundException) {
        "not found"
    }

private fun show(c: Class<*>) =
    println("%-34s loader=%-9s module=%s".format(c.name, name(c.classLoader), c.module.name))

private fun name(l: ClassLoader?) = l?.name ?: "bootstrap"
