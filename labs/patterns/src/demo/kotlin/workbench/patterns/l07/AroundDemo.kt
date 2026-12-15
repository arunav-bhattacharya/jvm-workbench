package workbench.patterns.l07

import java.io.IOException

// Execute around: one function has the steps, and the caller gives it the middle step as a lambda.

/** A courier library of a different company. */
class CourierLibrary {
    private var calls = 0
    fun book(address: String): String {
        calls++
        if (address.isEmpty()) return ""
        if (calls == 1) throw IOException("line busy")
        return "PP-${1_248 + calls}"
    }
}

inline fun <T> logged(name: String, body: () -> T): T {
    println("  start $name")
    try {
        return body()                                             // the step of the caller
    } finally {
        println("  end   $name")
    }
}

inline fun <T> retrying(attempts: Int, body: () -> T): T {
    var i = 1
    while (true) {
        try {
            return body()
        } catch (e: IOException) {
            println("  attempt $i: ${e.message}")
            if (i++ == attempts) throw e
        }
    }
}

fun bookOrNull(lib: CourierLibrary, address: String): String? {
    val ref = logged("book") {
        retrying(3) { lib.book(address).ifEmpty { return null } }  // returns from bookOrNull
    }
    return ref
}

fun main() {
    val lib = CourierLibrary()
    println("12 Mill Lane: ${bookOrNull(lib, "12 Mill Lane")}")
    println("no address:   ${bookOrNull(lib, "")}")
}
