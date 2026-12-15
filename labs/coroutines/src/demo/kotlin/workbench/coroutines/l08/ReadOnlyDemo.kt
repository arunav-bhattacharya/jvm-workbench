package workbench.coroutines.l08

import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow

/** Explicit backing field: the type for callers is StateFlow, and the field is the MutableStateFlow. */
class FieldBoard {
    val status: StateFlow<String>
        field = MutableStateFlow("WAITING")

    fun cook() { status.value = "COOKING" }   // in the class, status is the MutableStateFlow
}

/** Two properties and asStateFlow(): callers get a read-only object around the private flow. */
class WrappedBoard {
    private val _status = MutableStateFlow("WAITING")
    val status: StateFlow<String> = _status.asStateFlow()

    fun cook() { _status.value = "COOKING" }
}

/** A caller that tries to get the writable flow back with a cast. */
private fun castAndWrite(label: String, status: StateFlow<String>) {
    val writable = status as? MutableStateFlow<String>
    if (writable == null) {
        println("%-24s the cast to MutableStateFlow failed; value = %s".format(label, status.value))
    } else {
        writable.value = "CHANGED BY A CALLER"
        println("%-24s the cast to MutableStateFlow worked; value = %s".format(label, status.value))
    }
}

fun main() {
    val field = FieldBoard()
    val wrapped = WrappedBoard()
    field.cook(); wrapped.cook()
    println("after cook(): ${field.status.value} and ${wrapped.status.value}")
    // field.status.value = "SERVED"   // does not compile: for a caller, status is a StateFlow
    castAndWrite("explicit backing field:", field.status)
    castAndWrite("asStateFlow():", wrapped.status)
}
