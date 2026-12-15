package workbench.generics.l01.demo

/** The worked example of the lesson: a storeroom that keeps one kind of item under a label. */
data class Apple(val variety: String, val grams: Int)
data class Lemon(val variety: String, val grams: Int)

class Storeroom<T> {
    private val boxes = HashMap<String, T>()

    fun put(label: String, item: T) { boxes[label] = item }
    fun get(label: String): T? = boxes[label]

    // no <T> here: this function uses the T of the class
    fun getOrPut(label: String, fill: () -> T): T {
        boxes[label]?.let { return it }
        val item = fill()
        boxes[label] = item
        return item
    }
}

fun main() {
    val apples = Storeroom<Apple>()
    apples.put("shelf 2", Apple("Gala", 180))
    val gala: Apple? = apples.get("shelf 2")                    // no cast
    println("shelf 2: $gala")
    println("back corner: ${apples.get("back corner")}")
    println("shelf 3: ${apples.getOrPut("shelf 3") { Apple("Fuji", 150) }}")
    println("shelf 3 again: ${apples.getOrPut("shelf 3") { Apple("Braeburn", 240) }}")

    // Wrong move. Remove the two slashes, predict the error, then run.
    // apples.put("shelf 2", Lemon("Eureka", 120))
}
