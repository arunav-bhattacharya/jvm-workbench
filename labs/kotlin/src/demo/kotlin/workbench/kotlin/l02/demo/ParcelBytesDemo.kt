package workbench.kotlin.l02.demo

import com.sun.management.ThreadMXBean
import java.lang.management.ManagementFactory

/** The usual wrapper: an ordinary class with one property. */
data class GramsBox(val value: Long)

/** Four parcels that know their weight in four ways. */
class LongParcel(val grams: Long)
class ValueParcel(val weight: Grams)
class NullableParcel(val weight: Grams?)
class BoxParcel(val weight: GramsBox)

const val PARCELS = 100_000
val threads = ManagementFactory.getThreadMXBean() as ThreadMXBean

/** Makes the parcels, keeps them, and prints the bytes of new objects for each parcel. */
inline fun parcelBytes(name: String, make: (Long) -> Any) {
    val kept = arrayOfNulls<Any>(PARCELS)
    val before = threads.currentThreadAllocatedBytes
    for (i in 0..<PARCELS) kept[i] = make(1_000L + i)
    val bytes = threads.currentThreadAllocatedBytes - before
    println("%-20s %3.0f bytes".format(name, bytes / PARCELS.toDouble()))
}

fun main() {
    println("for each parcel, with its weight:")
    parcelBytes("Long") { LongParcel(it) }
    parcelBytes("value class Grams") { ValueParcel(Grams(it)) }
    parcelBytes("Grams?") { NullableParcel(Grams(it)) }
    parcelBytes("data class GramsBox") { BoxParcel(GramsBox(it)) }
}
