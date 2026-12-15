package workbench.bytecode.l03

class KLights {
    fun fire(name: String, seconds: Int) = println("$name at $seconds s")
}

// A lambda that reads a property: what does it capture?
class KCueRunner(private val lights: KLights) {
    fun run(cues: List<KCue>, offset: Int) {
        cues.forEach { c -> lights.fire(c.name, c.seconds + offset) }      // forEach is inline: no lambda object
    }

    fun runStored(cues: List<KCue>, offset: Int) {
        val fire: (KCue) -> Unit = { c -> lights.fire(c.name, c.seconds + offset) }
        cues.forEach(fire)
    }

    fun runDesk(cues: List<KCue>, offset: Int) {
        val desk = lights                               // the lambda now captures the desk, and not this
        val fire: (KCue) -> Unit = { c -> desk.fire(c.name, c.seconds + offset) }
        cues.forEach(fire)
    }
}

fun main() {
    val cues = listOf(KCue("thunder", 90), KCue("dawn", 120))
    KCueRunner(KLights()).run(cues, 5)
    KCueRunner(KLights()).runStored(cues, 10)
    KCueRunner(KLights()).runDesk(cues, 15)
}
