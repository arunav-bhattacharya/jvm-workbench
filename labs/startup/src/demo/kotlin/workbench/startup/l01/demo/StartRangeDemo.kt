package workbench.startup.l01.demo

const val STARTS = 15

/** One start proves nothing. This demo starts the service 15 times with each set of flags, in turns, and gives the range. */
fun main() {
    warmUpClient()
    val archive = emptyList<String>()
    val noArchive = listOf("-Xshare:off")
    start(TIMER, archive)                                            // not counted: the files come into memory
    start(TIMER, noArchive)
    val pairs = List(STARTS) { start(TIMER, archive) to start(TIMER, noArchive) }   // in turns, so other work hits both the same
    println("JDK ${Runtime.version()}, $STARTS starts each, in ms: lowest, middle, highest")
    printStarts("with the archive of the JDK", pairs.map { it.first })
    printStarts("with -Xshare:off", pairs.map { it.second })
}

fun printStarts(title: String, starts: List<Start>) {
    println(title)
    fun row(name: String, clock: (Start) -> Double) {
        val ms = starts.map(clock).sorted()
        println("  %-15s %6.1f  %6.1f  %6.1f".format(name, ms.first(), ms[ms.size / 2], ms.last()))
    }
    row("Create VM", Start::createVm)
    row("started in", Start::startedIn)
    row("first 200", Start::first200)
    row("first request", Start::firstRequest)
    row("second request", Start::secondRequest)
}
