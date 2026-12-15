package workbench.startup.l04.demo

import java.lang.ref.WeakReference

private interface Hook { fun beforeCheckpoint() }

private val context = mutableListOf<WeakReference<Hook>>()

private class PoolWithField {
    var open = true
    private val hook = object : Hook {
        override fun beforeCheckpoint() { open = false }
    }
    init { context += WeakReference(hook) }                 // below the property: Kotlin runs the class from top to bottom
}

private class PoolWithNoField {
    var open = true
    init {
        context += WeakReference(object : Hook {
            override fun beforeCheckpoint() { open = false }
        })
    }
}

private fun hooks() = context.mapNotNull { it.get() }

/**
 * A context that holds its hooks with weak references, as the global context of CRaC does. One pool keeps its hook in a
 * field, and the other one does not. Then a garbage collection runs, and the context calls the hooks.
 */
fun main() {
    val a = PoolWithField()
    val b = PoolWithNoField()
    println("hooks in the context:           ${hooks().size}")
    System.gc()
    println("hooks after a collection:       ${hooks().size}")
    hooks().forEach { it.beforeCheckpoint() }
    println("pool with the hook in a field:  ${if (a.open) "still open" else "closed"}")
    println("pool with no field:             ${if (b.open) "still open" else "closed"}")
}
