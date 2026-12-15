package workbench.concurrency.l01

private const val SALES = 1_000_000
private const val WORKERS = 4

/** Adds 1,000,000 sales on four threads, five times. Argument: run, start, or join (the default). */
fun main(args: Array<String>) {
    val mode = args.firstOrNull() ?: "join"
    val amounts = LongArray(SALES) { it % 100 + 1L }     // a sale of 1 to 100 cents
    val correct = amounts.sum()
    for (run in 1..5) {
        val partial = LongArray(WORKERS)                 // one slot for each worker
        val names = run == 1                             // print the thread names in the first run only
        val workers = List(WORKERS) { w ->
            Thread({
                var sum = 0L
                for (i in w * SALES / WORKERS until (w + 1) * SALES / WORKERS) sum += amounts[i]
                partial[w] = sum
                if (names) println("  slice $w summed on ${Thread.currentThread().name}")
            }, "sales-worker-$w").also {
                if (mode == "run") it.run()              // a plain call: no new thread
                else it.start()                          // a new thread calls run()
            }
        }
        if (mode == "join") workers.forEach { it.join() }    // wait for each worker

        println("run %d: total %,d of %,d".format(run, partial.sum(), correct))

        if (mode == "start") workers.forEach { it.join() }   // too late for the total above
    }
}
