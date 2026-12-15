package workbench.generics.l10.demo

/** The short form: a cast in the base class, and no self() in the subclass. The compiler cannot check this cast. */
abstract class CastBuilder<B : CastBuilder<B>> {
    protected var grams = 0
    @Suppress("UNCHECKED_CAST")
    fun grams(grams: Int): B { this.grams = grams; return this as B }
}
class CastGiftBox : CastBuilder<CastGiftBox>() {
    fun ribbon(colour: String) = "gift box, $grams g, $colour ribbon"
}
class CastPickup : CastBuilder<CastGiftBox>()          // a copy of CastGiftBox, and the name in B is still the old one

/** A wrong name in B also compiles with self(), but only with an object of the other class. */
class Liar : Builder<GiftBoxBuilder>() {
    override fun self() = GiftBoxBuilder()
}

fun main() {
    println(CastGiftBox().grams(1_200).ribbon("red"))
    try {
        println(CastPickup().grams(500).ribbon("red"))
    } catch (e: ClassCastException) {
        println("ClassCastException: ${e.message?.substringBefore(" (")}")
    }

    val liar = Liar()
    val form = liar.grams(500)
    println("the form is a ${form::class.simpleName}, the same object? ${(form as Any) === liar}")
}

// Wrong line. Remove the slashes, predict the error, and run.
// class WrongName : Builder<GiftBoxBuilder>() { override fun self(): GiftBoxBuilder = this }
