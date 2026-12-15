package workbench.coroutines.l10

import kotlinx.coroutines.ExperimentalCoroutinesApi
import kotlinx.coroutines.async
import kotlinx.coroutines.delay
import kotlinx.coroutines.launch
import kotlinx.coroutines.test.TestScope
import kotlinx.coroutines.test.currentTime
import kotlinx.coroutines.test.runTest

/** A rehearsal dinner on a fake clock: runTest is for tests, and a plain main can call it too. */
@OptIn(ExperimentalCoroutinesApi::class)
private fun rehearse(round: Int) {
    val realStart = System.nanoTime()
    fun real() = (System.nanoTime() - realStart) / 1_000_000
    var virtual = 0L
    runTest {
        fun TestScope.log(what: String) {
            if (round == 1) println("virtual %5d ms (real %4d ms)  %s".format(currentTime, real(), what))
        }
        launch {
            delay(1_000); log("soup simmered")
            delay(200); log("soup seasoned")
            delay(2_000); log("bread baked")
        }
        val roast = async {
            delay(3_000); log("roast cooked")
            delay(500); log("roast rested")
        }
        roast.await()
        log("await returned")
        virtual = currentTime
    }
    println("round $round: $virtual virtual ms took ${real()} ms of real time")
}

fun main() {
    rehearse(1)   // includes the start of the test library
    rehearse(2)
}
