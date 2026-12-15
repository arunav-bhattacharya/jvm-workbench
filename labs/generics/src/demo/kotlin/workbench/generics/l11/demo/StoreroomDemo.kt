package workbench.generics.l11.demo

interface Item<ID : Comparable<ID>> { val id: ID }
data class Supplier(override val id: Long, val name: String) : Item<Long>
data class Crate(override val id: String, val grams: Int) : Item<String>

/** The half that reads. It only gives a T, so it can have out: a glass display case. */
interface DisplayCase<out T> { fun findAll(): List<T> }

/** The full storeroom also takes a T, in save. So it has no out. */
interface Storeroom<T : Item<ID>, ID : Comparable<ID>> : DisplayCase<T> {
    fun save(item: T): T
}

/** The stock check. It reads items of each kind. */
fun printAll(display: DisplayCase<Item<*>>) {
    for (item in display.findAll()) println("  item ${item.id}")
}

fun main() {
    val suppliers: DisplayCase<Supplier> = object : DisplayCase<Supplier> {
        override fun findAll() = listOf(Supplier(2, "Hill Farm"), Supplier(7, "Orchard Lane"))
    }
    val crates: DisplayCase<Crate> = object : DisplayCase<Crate> {
        override fun findAll() = listOf(Crate("c-1", 12_000))
    }
    println("suppliers:"); printAll(suppliers)       // a DisplayCase<Supplier> is a DisplayCase<Item<*>>
    println("crates:"); printAll(crates)

    val storeroom: Storeroom<Supplier, Long> = object : Storeroom<Supplier, Long> {
        override fun save(item: Supplier) = item
        override fun findAll() = listOf(Supplier(9, "River Fields"))
    }
    println("the storeroom, through its display case:"); printAll(storeroom)   // it is a DisplayCase too

    // Wrong line. Remove the slashes, predict the error, and run.
    // val anyItem: Storeroom<Item<Long>, Long> = storeroom
}
