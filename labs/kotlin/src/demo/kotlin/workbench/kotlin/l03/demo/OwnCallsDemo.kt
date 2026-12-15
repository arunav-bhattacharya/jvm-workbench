package workbench.kotlin.l03.demo

/** A desk that prints one document or many. */
interface PrintDesk {
    fun printOne(document: String)
    fun printAll(documents: List<String>)
}

open class LaserDesk : PrintDesk {
    override fun printOne(document: String) {}
    override fun printAll(documents: List<String>) = documents.forEach { printOne(it) }   // calls itself
}

/** Class delegation: it wraps a LaserDesk and counts. */
class CountingDesk(private val inner: PrintDesk) : PrintDesk by inner {
    var count = 0
    override fun printOne(document: String) { count++; inner.printOne(document) }
}

/** Inheritance: it is a LaserDesk and counts. */
class CountingSubclass : LaserDesk() {
    var count = 0
    override fun printOne(document: String) { count++; super.printOne(document) }
}

fun main() {
    val three = listOf("flyer.pdf", "poster.pdf", "menu.pdf")
    val wrapper = CountingDesk(LaserDesk()).apply { printAll(three) }
    val subclass = CountingSubclass().apply { printAll(three) }
    println("by:          3 documents, count = ${wrapper.count}")
    println("inheritance: 3 documents, count = ${subclass.count}")
}
