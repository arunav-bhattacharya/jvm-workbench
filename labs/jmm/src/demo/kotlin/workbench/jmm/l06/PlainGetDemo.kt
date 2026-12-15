package workbench.jmm.l06

import java.lang.invoke.MethodHandles
import java.lang.invoke.VarHandle
import kotlin.concurrent.thread

private class Shop {
    @Volatile var closed = false

    companion object {
        // the lookup runs inside the class, so it can reach the private field behind the property
        val CLOSED: VarHandle = MethodHandles.lookup().findVarHandle(Shop::class.java, "closed", Boolean::class.javaPrimitiveType)
    }
}

private val CLOSED = Shop.CLOSED

/*
 * A worker loops until the shop is closed. The field closed is volatile, and main writes it after one second.
 * The argument picks the read of the loop: plain (VarHandle.get, the default), opaque (VarHandle.getOpaque)
 * or field (an ordinary read of the volatile property).
 */
fun main(args: Array<String>) {
    val mode = args.firstOrNull() ?: "plain"
    val shop = Shop()
    val worker = thread(name = "worker", isDaemon = true) {   // the JVM can exit when the worker still loops
        var spins = 0L
        when (mode) {
            "field" -> while (!shop.closed) spins++                              // a volatile read
            "opaque" -> while (!(CLOSED.getOpaque(shop) as Boolean)) spins++     // an opaque read
            else -> while (!(CLOSED.get(shop) as Boolean)) spins++               // a plain read
        }
        println("%s: the worker saw the write after %,d spins".format(mode, spins))
    }

    Thread.sleep(1000)
    shop.closed = true            // a volatile write
    worker.join(3000)
    println("%s: worker still in its loop 3 s after the write? %b".format(mode, worker.isAlive))
}
