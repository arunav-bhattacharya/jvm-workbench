package workbench.memory.l06

import workbench.memory.Jvm

private const val UPLOADS = 380_000

@Volatile private var uploadSink: Any? = null

private fun serve(maxEntries: Int) {
    val cache = ArrayDeque<ByteArray>()
    repeat(UPLOADS) {
        uploadSink = ByteArray(20 * 1024)                                  // the upload: garbage after this step
        cache.add(ByteArray(512))                                         // the thumbnail: it stays in the cache
        if (cache.size > maxEntries) cache.removeFirst()
    }
    check(cache.isNotEmpty())
}

/** The heap that is in use after each young collection: for a cache with a limit, and for one with no limit. */
fun main(args: Array<String>) {
    if (args.isNotEmpty()) return serve(args[0].toInt())
    val after = Regex("""Pause Young .*->(\d+)M\(""")
    for (maxEntries in listOf(40_000, Int.MAX_VALUE)) {
        val log = Jvm.lines(listOf("-XX:+UseG1GC", "-Xmx256m", "-Xlog:gc"), "workbench.memory.l06.LiveSetDemoKt", "$maxEntries")
        println(if (maxEntries == 40_000) "a cache with 40,000 entries at most:" else "a cache with no limit:")
        println("  " + log.mapNotNull { after.find(it)?.groupValues?.get(1)?.toInt() })
    }
}
