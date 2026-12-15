package workbench.memory.l03

import java.lang.ref.Reference
import java.lang.ref.WeakReference

private class KAlbum(val name: String) {
    var next: KAlbum? = null                                       // a reference to another album
}

private var front: KAlbum? = null                                  // a top-level property is a static field: a root

/** The GC keeps what a root can reach. Three albums that refer to each other go, when no root leads to them. */
fun main() {
    front = KAlbum("front")
    front!!.next = KAlbum("holiday")                               // reachable through the static field
    val open = KAlbum("open")                                      // a local variable of a live thread is a root

    val probes = listOf(
        "static field" to WeakReference(front), "through the static field" to WeakReference(front!!.next),
        "local variable" to WeakReference(open), "ring of three" to ring(),
    )                                                              // no root leads to the ring now
    repeat(5) { System.gc(); Thread.sleep(20) }                    // demo only: ask for a few GCs

    for ((name, probe) in probes) println("%-26s %s".format(name, if (probe.get() != null) "kept" else "collected"))
    Reference.reachabilityFence(open)                              // `open` is in use until this line
}

private fun ring(): WeakReference<KAlbum> {
    val a = KAlbum("ring 1")
    val b = KAlbum("ring 2")
    val c = KAlbum("ring 3")
    a.next = b
    b.next = c
    c.next = a                                                     // the ring: each album has a reference to it
    return WeakReference(a)
}
