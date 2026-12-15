package workbench.modernjava.l01.demo

import java.io.ByteArrayInputStream
import java.io.ByteArrayOutputStream
import java.io.InvalidObjectException
import java.io.ObjectInputStream
import java.io.ObjectOutputStream
import java.io.Serializable

// a request to copy the pages first to last of a book, as a plain data class
data class PageRangeK(val first: Int, val last: Int) : Serializable {
    init { require(first <= last) { "first > last: $first > $last" } }
}

@JvmRecord                                                            // a real JVM record
data class PageRangeR(val first: Int, val last: Int) : Serializable {
    init { require(first <= last) { "first > last: $first > $last" } }
}

/** Java deserialization does not run the init block of a plain data class. With @JvmRecord, it does. */
fun main() {
    for (range in listOf<Any>(PageRangeK(1, 5), PageRangeR(1, 5))) {
        val bytes = serialize(range)
        swapLastTwoInts(bytes)                                        // now the bytes say: first = 5, last = 1
        try {
            val back = ObjectInputStream(ByteArrayInputStream(bytes)).use { it.readObject() }
            println("changed bytes gave: $back")
        } catch (e: InvalidObjectException) {
            println("changed bytes rejected: ${e.message}")
        }
    }
}

private fun serialize(o: Any): ByteArray {
    val buf = ByteArrayOutputStream()
    ObjectOutputStream(buf).use { it.writeObject(o) }
    return buf.toByteArray()
}

// the stream ends with the two int fields; a swap turns (1, 5) into (5, 1)
private fun swapLastTwoInts(b: ByteArray) {
    val n = b.size
    for (i in 0 until 4) {
        val t = b[n - 8 + i]
        b[n - 8 + i] = b[n - 4 + i]
        b[n - 4 + i] = t
    }
}
