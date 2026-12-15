package workbench.memory.l01

import org.openjdk.jol.info.GraphLayout
import workbench.memory.Jvm
import java.util.UUID
import kotlin.random.Random

private const val ENTRIES = 1_000_000

private fun <K> show(name: String, done: Map<K, Long>) {
    val all = GraphLayout.parseInstance(done)                    // visits each object that the map can reach
    println("%-12s %,10d objects %,12d bytes %6.1f per entry".format(
        name, all.totalCount(), all.totalSize(), all.totalSize().toDouble() / done.size))
}

/**
 * A map from upload id to thumbnail size, with 1,000,000 entries: the bytes of all its objects, for two types of key.
 * With JVM flags as arguments, for example -Pargs=-XX:+UseCompactObjectHeaders, it runs again in a child JVM.
 */
fun main(args: Array<String>) {
    if (args.isNotEmpty()) {
        Jvm.run(args.toList(), "workbench.memory.l01.MapFootprintDemoKt")
        return
    }
    System.setProperty("jol.skipHotspotSAAttach", "true")        // see LayoutDemo
    val random = Random(1)
    val ids = List(ENTRIES) { UUID(random.nextLong(), random.nextLong()) }

    val byText = HashMap<String, Long>()
    for (id in ids) byText[id.toString()] = 10_000L + random.nextInt(50_000)
    show("String keys", byText)

    val byUuid = HashMap<UUID, Long>()
    for (id in ids) byUuid[id] = 10_000L + random.nextInt(50_000)
    show("UUID keys", byUuid)
}
