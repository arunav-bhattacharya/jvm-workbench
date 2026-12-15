package workbench.kotlin.l04.demo

import java.util.function.Consumer

/** A second entry function for Java callers. `Consumer` takes one value and returns nothing. */
fun parcelForJava(id: String, block: Consumer<ParcelBuilder>): Parcel =
    parcel(id) { block.accept(this) }

fun main() {
    println(parcel("P-21") { item("menus", 900) })
    println(parcelForJava("P-22") { it.item("menus", 900) })        // a Consumer has no receiver: the builder is `it`
    val types = Class.forName("workbench.kotlin.l04.demo.ParcelDemoKt").methods.single { it.name == "parcel" }.genericParameterTypes
    println("type for Java: ${types[1]}")
}
