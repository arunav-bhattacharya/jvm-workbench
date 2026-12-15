package workbench.nio.l01

import java.io.IOException
import java.lang.management.ManagementFactory
import java.net.InetAddress
import java.net.ServerSocket
import java.net.Socket
import java.util.concurrent.CopyOnWriteArrayList
import java.util.concurrent.ExecutorService
import java.util.concurrent.Executors
import java.util.concurrent.atomic.AtomicReference
import kotlin.concurrent.thread

/**
 * Opens N idle connections to a blocking server, and counts the platform threads that they hold.
 * First with one platform thread for each connection, then with one virtual thread for each connection.
 * Args: [clients, default 2000] [seconds to hold the connections open, default 0]
 */
fun main(args: Array<String>) {
    val clients = args.getOrNull(0)?.toInt() ?: 2_000
    val holdSeconds = args.getOrNull(1)?.toInt() ?: 0
    runIdleClients("platform thread per connection", Executors.newCachedThreadPool(), clients, holdSeconds)
    runIdleClients("virtual thread per connection", Executors.newVirtualThreadPerTaskExecutor(), clients, holdSeconds)
}

private fun runIdleClients(label: String, handlers: ExecutorService, clients: Int, holdSeconds: Int) {
    val mx = ManagementFactory.getThreadMXBean()   // counts platform threads only
    val before = mx.threadCount
    val handlerThreads = CopyOnWriteArrayList<Thread>()
    val failure = AtomicReference<Throwable>()
    val open = ArrayList<Socket>()
    val loopback = InetAddress.getLoopbackAddress()
    try {
        ServerSocket(0, 128, loopback).use { server ->
            thread(isDaemon = true, name = "acceptor") {
                try {
                    while (true) {
                        val s = server.accept()                 // waits until a client connects
                        handlers.execute {                      // one task for each connection
                            handlerThreads += Thread.currentThread()
                            try {
                                s.use { it.getInputStream().read() }   // blocks until the client sends a byte or closes
                            } catch (_: IOException) {
                            }
                        }
                    }
                } catch (_: IOException) {
                    // the server closed
                } catch (t: Throwable) {
                    failure.set(t)                              // the pool did not start one more thread
                }
            }

            while (open.size < clients && failure.get() == null) {
                // the server keeps only 128 connections that wait for accept(), so do not run far ahead of it
                if (open.size - handlerThreads.size < 100) open += Socket(loopback, server.localPort)
                else Thread.sleep(1)
            }
            while (handlerThreads.size < open.size && failure.get() == null) Thread.sleep(10)

            println("$label:")
            if (failure.get() == null) println("   %,d idle clients connected".format(clients))
            else println("   stopped at %,d handler threads: %s".format(handlerThreads.size, failure.get()))
            println("   platform threads: %,d before, %,d now".format(before, mx.threadCount))
            println("   a handler blocked in read() reports state ${handlerThreads.first().state}")
            if (holdSeconds > 0) {
                println("   holding the connections for $holdSeconds s (pid ${ProcessHandle.current().pid()})")
                Thread.sleep(holdSeconds * 1_000L)
            }
        }
    } finally {
        for (s in open) {
            try {
                s.use { it.setSoLinger(true, 0) }   // close with a reset: the port of the client is free at once
            } catch (_: IOException) {
            }
        }
    }
    handlers.shutdown()
    handlerThreads.forEach { it.join() }   // the next count starts after these threads end
}
