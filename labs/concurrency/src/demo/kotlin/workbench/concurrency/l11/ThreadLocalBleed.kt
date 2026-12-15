package workbench.concurrency.l11

import java.util.concurrent.Executors

// Six requests run on a pool of one thread. The handler sets the user only when the request has one.
// First with no remove(), then with remove() in a finally block. The last lines compare set(null) and remove().
private val USER = ThreadLocal<String>()

private fun leaky(user: String?): String {
    if (user != null) USER.set(user)
    return "request($user) on ${Thread.currentThread().name} ran as ${USER.get()}"
}

private fun clean(user: String?): String {
    if (user != null) USER.set(user)
    try {
        return "request($user) on ${Thread.currentThread().name} ran as ${USER.get()}"
    } finally {
        USER.remove()                                        // the thread goes back with no value
    }
}

fun main() {
    val requests = listOf("alice", null, "bob", null, null, "carol")
    for ((h, handler) in listOf(::leaky, ::clean).withIndex()) {
        val pool = Executors.newSingleThreadExecutor()
        println(if (h == 0) "no remove():" else "remove() in finally:")
        for (user in requests) println("  " + pool.submit<String> { handler(user) }.get())
        pool.shutdown()
    }

    val withDefault: ThreadLocal<String?> = ThreadLocal.withInitial { "guest" }
    withDefault.set("alice")
    withDefault.set(null)
    println("after set(null): ${withDefault.get()}")         // the thread keeps an entry with null
    withDefault.remove()
    println("after remove():  ${withDefault.get()}")         // no entry: the initial value again
}
