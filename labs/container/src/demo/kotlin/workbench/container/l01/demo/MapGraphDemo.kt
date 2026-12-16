package workbench.container.l01.demo

import java.io.File
import java.net.URLClassLoader
import java.nio.file.Path
import java.util.concurrent.ConcurrentHashMap

// A container that keeps its parts with computeIfAbsent. It wires the same five classes again and again: does it work?
class MSeatingPlan
class MSalesBook
class MPriceList(val plan: MSeatingPlan)
class MSeatFinder(val plan: MSeatingPlan)
class MBoxOffice(val prices: MPriceList, val finder: MSeatFinder, val book: MSalesBook)

object MapContainer {
    private val made = ConcurrentHashMap<Class<*>, Any>()

    private fun build(type: Class<*>): Any = made.computeIfAbsent(type) { t ->
        val c = t.constructors[0]
        c.newInstance(*c.parameterTypes.map { build(it) }.toTypedArray())                  // changes the map again
    }

    /** Wires the box office one time, and says how it ended. */
    @JvmStatic
    fun wire(): String = try {
        build(MBoxOffice::class.java)
        "built ${made.size} parts"
    } catch (e: IllegalStateException) {
        e.toString()
    }
}

fun main(args: Array<String>) {
    if (args.isNotEmpty()) {                                          // a child JVM: one start, one result
        println(MapContainer.wire())
        return
    }
    for (flag in listOf("-Xshare:auto", "-Xshare:off")) {
        for (start in 1..3) println("java %-13s start %d: %s".format(flag, start, child(flag)))
    }

    // a new class loader gives five new classes, so five new hash codes, and an empty map
    val classPath = System.getProperty("java.class.path").split(File.pathSeparator).map { Path.of(it).toUri().toURL() }.toTypedArray()
    val results = (1..1_000).groupingBy {
        URLClassLoader(classPath, ClassLoader.getPlatformClassLoader()).use { loader ->
            loader.loadClass(MapContainer::class.java.name).getMethod("wire").invoke(null) as String
        }
    }.eachCount().toSortedMap()
    println("1,000 fresh copies of the classes: $results")
}

private fun child(flag: String): String {
    val p = ProcessBuilder(Path.of(System.getProperty("java.home"), "bin", "java").toString(), flag,
        "-cp", System.getProperty("java.class.path"), "workbench.container.l01.demo.MapGraphDemoKt", "once").start()
    return p.inputReader().readLine().also { p.waitFor() }
}
