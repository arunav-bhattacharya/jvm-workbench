package workbench.kotlin.l03.demo

import com.sun.management.ThreadMXBean
import java.lang.management.ManagementFactory

/** One printed page, with its size in four ways. Each size comes from the number of the page. */
class FieldPage(val number: Int) { val size: String = sizeOf(number) }
class GetterPage(val number: Int) { val size: String get() = sizeOf(number) }
class LazyPage(val number: Int) { val size: String by lazy { sizeOf(number) } }
class NoLockPage(val number: Int) { val size: String by lazy(LazyThreadSafetyMode.NONE) { sizeOf(number) } }

fun sizeOf(number: Int): String = if (number % 10 == 0) "A3" else "A4"

const val PAGES = 100_000
val counter = ManagementFactory.getThreadMXBean() as ThreadMXBean

/** Makes the pages, keeps them, reads no size, and prints the bytes of new objects for each page. */
inline fun pageBytes(name: String, make: (Int) -> Any) {
    val kept = arrayOfNulls<Any>(PAGES)
    make(0)                                        // loads the classes before the count starts
    val before = counter.currentThreadAllocatedBytes
    for (i in 0..<PAGES) kept[i] = make(i)
    val bytes = counter.currentThreadAllocatedBytes - before
    println("%-18s %3.0f bytes".format(name, bytes / PAGES.toDouble()))
}

fun main() {
    println("for each page, and nobody reads the size:")
    pageBytes("getter") { GetterPage(it) }
    pageBytes("field") { FieldPage(it) }
    pageBytes("by lazy, no lock") { NoLockPage(it) }
    pageBytes("by lazy") { LazyPage(it) }
}
