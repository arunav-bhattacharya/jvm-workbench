package workbench.memory.l07

import workbench.memory.Jvm
import java.util.UUID

private fun <K, V> lru(maxEntries: Int): MutableMap<K, V> =
    object : LinkedHashMap<K, V>(16, 0.75f, true) {                        // true: get() moves an entry to the end
        override fun removeEldestEntry(eldest: MutableMap.MutableEntry<K, V>?): Boolean =
            size > maxEntries                                              // the first entry is the one that nobody used for the longest time
    }

/** The thumbnail cache with a limit of 1,000 entries, next to the one of LeakDemo. How much memory does each one keep alive? */
fun main(args: Array<String>) {
    if (args.isEmpty()) {
        val small = lru<Int, String>(3)
        for (id in 1..3) small[id] = "thumbnail"
        println("put 1, 2, 3:  ${small.keys}")
        small[1]
        println("then get 1:   ${small.keys}")
        small[4] = "thumbnail"
        println("then put 4:   ${small.keys}")
        for (uploads in listOf("20000", "100000")) Jvm.run(listOf("-Xmx512m"), "workbench.memory.l07.CacheLimitDemoKt", uploads)
        return
    }
    val uploads = args[0].toInt()
    liveBytes()                                                            // the first call loads its own classes
    val start = liveBytes()
    val cache = lru<String, KCachedThumbnail>(1_000)
    repeat(uploads) {
        val id = UUID.randomUUID().toString()
        cache.getOrPut(id) { KCachedThumbnail(id, System.currentTimeMillis(), FORMATS[0], ByteArray(2_048)) }
    }
    val limited = liveBytes() - start
    repeat(uploads) { handle(UUID.randomUUID().toString()) }
    val noLimit = liveBytes() - start - limited
    println("%,7d uploads: %5.1f MB with a limit of %,d entries, %5.1f MB with no limit".format(uploads, limited / 1e6, cache.size, noLimit / 1e6))
}
