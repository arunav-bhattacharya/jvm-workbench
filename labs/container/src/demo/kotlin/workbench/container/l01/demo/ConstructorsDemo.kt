package workbench.container.l01.demo

import workbench.container.l01.Constructors
import workbench.container.l01.Container
import workbench.container.l01.ContainerException
import workbench.container.l01.Inject
import java.lang.reflect.Constructor

// What a container sees when it asks a Kotlin class for its public constructors.
class CSeatingPlan

class COpeningHours(val plan: CSeatingPlan)                           // no default value

class CPriceList(val plan: CSeatingPlan, val feePercent: Int = 3)     // one default value

class CPriceRules @Inject constructor(val feePercent: Int = 3)        // each parameter has a default value

fun main() {
    for (type in listOf(COpeningHours::class.java, CPriceList::class.java, CPriceRules::class.java)) {
        println("${type.simpleName}:")
        for (c in type.constructors) {
            println("  " + parameters(c) + (if (c.isSynthetic) "  synthetic" else "") +
                (if (c.isAnnotationPresent(Inject::class.java)) "  @Inject" else ""))
        }
        try {
            println("  picked " + parameters(Constructors.pick(type)))
            Container(listOf(type, CSeatingPlan::class.java))         // checks that each parameter has a component
            println("  the container accepts it")
        } catch (e: ContainerException) {
            println("  refused: ${e.message}")
        }
    }
}

private fun parameters(c: Constructor<*>): List<String> = c.parameters.map { "${it.type.simpleName} ${it.name}" }
