package workbench.kotlin.l06.demo

import workbench.kotlin.OpenForProxies

/** 1. The class has the annotation of the build file. */
@OpenForProxies
class FrontDesk { fun print() = "front" }

/** 2. Only the superclass has it. */
class NightDesk : MarkedDesk() { fun lock() = "locked" }

@OpenForProxies
abstract class MarkedDesk

/** 3. An annotation that has the annotation. */
@OpenForProxies
annotation class ShopService

@ShopService
class PackingDesk { fun print() = "packing" }

/** 4. An annotation with the same short name, and a different full name. */
object OtherLibrary {
    annotation class OpenForProxies
}

@OtherLibrary.OpenForProxies
class BackDesk { fun print() = "back" }

fun main() {
    describe(FrontDesk::class.java)
    describe(NightDesk::class.java)
    describe(PackingDesk::class.java)
    describe(BackDesk::class.java)
}
