package workbench.flows.l02

import kotlinx.coroutines.flow.flow
import kotlinx.coroutines.runBlocking

class MissingIngredientException(message: String) : RuntimeException(message)

/** The work of the cook can fail: tonight no fish is in the house. */
fun cook(dish: String): String {
    if (dish == "fish") throw MissingIngredientException("no $dish in the house")
    return "a plate of $dish"
}

/** The dinner with each catch at the place of its failure, and no try around emit. */
fun main() = runBlocking {
    val card = listOf("soup", "fish", "salad", "roast")
    var skipped = 0
    val plates = flow {
        for (dish in card) {
            val plate = try {
                cook(dish)                              // the work of the producer
            } catch (e: MissingIngredientException) {
                skipped++
                println("SKIPPED $dish: ${e.message}")
                continue
            }
            emit(plate)                                 // no try around emit
        }
    }

    val eaten = mutableListOf<String>()
    var sentBack = 0
    plates.collect { plate ->
        try {
            eat(eaten, plate.removePrefix("a plate of "))   // the call that can send a plate back
        } catch (e: SentBackException) {
            sentBack++
            println("SORRY $plate came back. ${e.message}")
        }
    }
    println("collect returned normally. eaten=$eaten, sent back=$sentBack, skipped=$skipped")
    check(eaten.size + sentBack + skipped == card.size) { "lost plates" }
    println("eaten + sent back + skipped = ${card.size}: no plate is lost")
}
