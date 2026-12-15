package workbench.memory.l03

import java.util.WeakHashMap
import java.util.concurrent.atomic.AtomicLong

private data class KUpload(val owner: String, val id: Int)
private data class KProgress(val bytes: AtomicLong, val onDone: () -> Unit)

private val HOLDS_KEY = WeakHashMap<KUpload, KProgress>()
private val HOLDS_NAME = WeakHashMap<KUpload, KProgress>()

private fun trackWrong(upload: KUpload) {
    HOLDS_KEY[upload] = KProgress(AtomicLong()) { notifyOwner(upload.owner) }
}

private fun trackRight(upload: KUpload) {
    val owner = upload.owner                                       // read the name now
    HOLDS_NAME[upload] = KProgress(AtomicLong()) { notifyOwner(owner) }
}

private fun notifyOwner(owner: String) = println("done: $owner")

/** A WeakHashMap with 1,000 finished uploads. It empties only when the callback does not hold its key. */
fun main() {
    for (i in 0 until 1_000) {
        trackWrong(KUpload("mia", i))                              // the upload ends: no other reference to it
        trackRight(KUpload("mia", i))
    }
    repeat(5) { System.gc(); Thread.sleep(20) }                    // demo only: ask for a few GCs
    println("callback holds the upload: ${HOLDS_KEY.size} entries left")
    println("callback holds the name:   ${HOLDS_NAME.size} entries left")
}
