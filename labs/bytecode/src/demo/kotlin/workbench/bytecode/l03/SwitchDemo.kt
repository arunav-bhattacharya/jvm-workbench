package workbench.bytecode.l03

sealed interface KStep
data class KLight(val seconds: Int) : KStep
enum class KHouse : KStep { OPEN }

// The same choice with `when`.
fun say(step: KStep) = when (step) {
    is KLight -> "light at ${step.seconds} s"
    KHouse.OPEN -> "open the doors"
}

fun main() {
    println(say(KLight(90)))
    println(say(KHouse.OPEN))
}
