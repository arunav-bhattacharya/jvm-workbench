package workbench.memory.l03

import java.lang.ref.Reference
import java.lang.ref.WeakReference

private val LISTENERS = ArrayList<WeakReference<(String) -> Unit>>()

private fun register(listener: (String) -> Unit) { LISTENERS.add(WeakReference(listener)) }

private fun print(moment: String) = println("$moment ${LISTENERS.map { if (it.get() != null) "there" else "gone" }}")

/** Three listeners behind weak references. One goes at the first collection. */
fun main() {
    val seen = ArrayList<String>()
    val held: (String) -> Unit = { photo -> seen.add(photo) }
    register(held)                                                 // 1: the owner keeps a reference
    register { photo -> seen.add(photo) }                          // 2: it uses `seen`, and nobody keeps it
    register { photo -> println(photo) }                           // 3: it uses no variable, and nobody keeps it
    print("before:")
    repeat(5) { System.gc(); Thread.sleep(20) }                    // demo only: ask for a few GCs
    print("after: ")
    Reference.reachabilityFence(held)
}
