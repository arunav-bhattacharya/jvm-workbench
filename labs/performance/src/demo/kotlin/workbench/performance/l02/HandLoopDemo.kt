package workbench.performance.l02

// Kotlin twin of HandLoopDemo.java: compares two equal texts of 64 KB, with a loop of your own and with contentEquals,
// which calls java.util.Arrays.equals. It prints the middle of 21 times.

fun sameByHand(a: ByteArray, b: ByteArray): Boolean {
    if (a.size != b.size) return false
    for (i in a.indices) if (a[i] != b[i]) return false
    return true
}

fun sameWithJdk(a: ByteArray, b: ByteArray): Boolean = a.contentEquals(b)

private fun time(name: String, jdk: Boolean, a: ByteArray, b: ByteArray) {
    val nanos = LongArray(21)
    var same = 0
    for (round in -30 until nanos.size) {                            // the first 30 rounds are the warm-up
        val t0 = System.nanoTime()
        for (i in 0 until 1_000) if (if (jdk) sameWithJdk(a, b) else sameByHand(a, b)) same++
        if (round >= 0) nanos[round] = (System.nanoTime() - t0) / 1_000
    }
    nanos.sort()
    println("%-14s %,7d ns for one compare   (%d equal)".format(name, nanos[10], same))
}

fun main() {
    val a = ByteArray(64 * 1024) { ('a'.code + it % 26).toByte() }
    val b = a.clone()
    time("your loop", false, a, b)
    time("contentEquals", true, a, b)
}
