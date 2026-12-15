package workbench.patterns.l09

// A label with an else: a new state gets the wrong label, and the build says nothing.

private sealed interface State {
    data class Requested(val id: String) : State
    data class Approved(val id: String) : State
    data class Binned(val id: String) : State
    data class OnHold(val id: String) : State                // the new state: nobody changed the label
}

private fun label(s: State): String = when (s) {
    is State.Requested -> "waiting for approval"
    is State.Approved -> "approved"
    else -> "binned"                                         // correct until OnHold came
}

fun main() {
    println("rt-31: ${label(State.Binned("rt-31"))}")
    println("rt-33: ${label(State.OnHold("rt-33"))}")
}
