package workbench.coroutines.l08

import kotlinx.coroutines.CoroutineStart
import kotlinx.coroutines.delay
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.launch
import kotlinx.coroutines.runBlocking

interface Soup { val soup: String }
data class Menu(override val soup: String) : Soup          // two menus with the same soup are equal
class PlainMenu(override val soup: String) : Soup          // no equals: a menu is equal to itself only

/**
 * A collector that needs 100 ms for each menu, and a cook who sets three menus in that time.
 * Then the cook sets a menu that has the same soup. With the argument "class", the menu is a plain class.
 */
fun main(args: Array<String>) = runBlocking {
    val plain = args.firstOrNull() == "class"
    fun menu(soup: String): Soup = if (plain) PlainMenu(soup) else Menu(soup)
    println(if (plain) "the menu is a plain class" else "the menu is a data class")

    val board = MutableStateFlow(menu("tomato"))
    val hall = launch(start = CoroutineStart.UNDISPATCHED) {
        board.collect { menu ->
            println("the board in the hall shows ${menu.soup} soup")
            delay(100) // to write the menu on the board is slow
        }
    }
    // the cook sets three menus while the helper writes the first one
    board.value = menu("leek")
    board.value = menu("pea")
    board.value = menu("onion")
    delay(150)
    println("the cook sets onion again (a new object, the same soup)")
    board.value = menu("onion")
    delay(150)
    println("the end: value = ${board.value.soup}")
    hall.cancel()
}
