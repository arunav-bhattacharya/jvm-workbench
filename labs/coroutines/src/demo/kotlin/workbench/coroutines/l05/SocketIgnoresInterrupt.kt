package workbench.coroutines.l05

import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.runBlocking
import kotlinx.coroutines.runInterruptible
import kotlinx.coroutines.withTimeoutOrNull
import java.net.InetAddress
import java.net.ServerSocket
import java.net.Socket
import java.net.SocketTimeoutException

/** A read from a java.net.Socket does not listen to an interrupt, so runInterruptible cannot stop it. */
fun main() = runBlocking {
    // a bakery that takes the call and never answers
    ServerSocket(0, 1, InetAddress.getLoopbackAddress()).use { bakery ->
        val t0 = System.nanoTime()
        val ms = { (System.nanoTime() - t0) / 1_000_000 }
        val answer = withTimeoutOrNull(300) {
            runInterruptible(Dispatchers.IO) {
                Socket(bakery.inetAddress, bakery.localPort).use { line ->
                    line.soTimeout = 1_500 // the timeout of the client itself
                    try {
                        line.getInputStream().read()
                    } catch (e: SocketTimeoutException) {
                        println("  the read ended with SocketTimeoutException at ${ms()} ms")
                        -1 // no answer
                    }
                }
            }
        }
        println("withTimeoutOrNull(300) { runInterruptible { socket read } } returned $answer after ${ms()} ms")
    }
}
