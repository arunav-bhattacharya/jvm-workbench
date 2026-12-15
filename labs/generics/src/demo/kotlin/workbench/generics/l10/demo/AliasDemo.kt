package workbench.generics.l10.demo

/** An alias is a name, so each String fits. */
typealias CrateName = String

/** A value class is a type of its own. */
@JvmInline value class CrateId(val value: String)

fun findByName(name: CrateName) = "crate $name"
fun findById(id: CrateId) = "crate ${id.value}"

fun main() {
    val supplier = "Orchard Hill"
    println(findByName(supplier))                  // it compiles, and it is a mistake
    println(findById(CrateId("C-7")))
    println("the type of the parameter in Java: ${Class.forName("workbench.generics.l10.demo.AliasDemoKt")
        .declaredMethods.filter { it.name.startsWith("findBy") }.map { it.parameterTypes[0].simpleName }}")

    // Wrong line. Remove the slashes, predict the error, and run.
    // println(findById(supplier))
}
