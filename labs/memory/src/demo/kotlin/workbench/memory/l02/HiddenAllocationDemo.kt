package workbench.memory.l02

import com.sun.management.ThreadMXBean
import java.lang.management.ManagementFactory
import kotlin.random.Random

private val THREADS = ManagementFactory.getThreadMXBean() as ThreadMXBean
private const val UPLOADS = 20_000
private const val USERS = 500
@Volatile private var sink: Any? = null                            // results escape here

private fun boxedTotals(userIds: IntArray, sizes: LongArray): Map<Int, Long> {
    val totals = HashMap<Int, Long>()
    for (i in userIds.indices) {
        totals.merge(userIds[i], sizes[i]) { a, b -> a + b }       // boxes the key, the size and the sum
    }
    return totals
}

private fun arrayTotals(userIds: IntArray, sizes: LongArray): LongArray {
    val totals = LongArray(USERS)
    for (i in userIds.indices) totals[userIds[i]] += sizes[i]
    return totals
}

private fun show(what: String, work: () -> Unit) {
    work()                                                         // the first run pays for the setup
    val before = THREADS.currentThreadAllocatedBytes
    work()
    val bytes = THREADS.currentThreadAllocatedBytes - before
    println("%-30s %,10d bytes".format(what, bytes))
}

/** 20,000 uploads from 500 users: the bytes that some usual lines of code allocate. */
fun main() {
    val random = Random(42)
    val ids = IntArray(UPLOADS) { random.nextInt(USERS) }
    val sizes = LongArray(UPLOADS) { random.nextLong(1_000, 250_000) }
    val sizeList: List<Long> = sizes.toList()

    show("totals in a HashMap") { sink = boxedTotals(ids, sizes) }
    show("totals in a LongArray") { sink = arrayTotals(ids, sizes) }
    show("a name for each upload") { for (id in ids) sink = "img-$id" }
    show("double each size in a list") { sink = sizeList.map { it * 2 } }
    show("a lambda for each upload") { for (id in ids) sink = { println(id) } }
}
