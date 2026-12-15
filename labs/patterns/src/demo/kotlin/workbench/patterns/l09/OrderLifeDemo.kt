package workbench.patterns.l09

// The life of an order as data: the states and the events are data classes, and one function has all the rules.

sealed interface OrderState {
    data class Placed(val orderNo: String) : OrderState
    data class Packed(val orderNo: String, val parcels: Int) : OrderState
    data class OutForDelivery(val orderNo: String, val parcels: Int, val courier: String) : OrderState
    data class Delivered(val orderNo: String, val signedBy: String) : OrderState
    data class Cancelled(val orderNo: String, val reason: String) : OrderState
}

sealed interface OrderEvent {
    data class Pack(val parcels: Int) : OrderEvent
    data class Ship(val courier: String) : OrderEvent
    data class Deliver(val signedBy: String) : OrderEvent
    data class Cancel(val reason: String) : OrderEvent
}

private fun transition(s: OrderState, e: OrderEvent): OrderState = when (s) {   // no else: a new state stops the build
    is OrderState.Placed -> when (e) {
        is OrderEvent.Pack if e.parcels > 0 -> OrderState.Packed(s.orderNo, e.parcels)
        is OrderEvent.Cancel -> OrderState.Cancelled(s.orderNo, e.reason)
        else -> throw illegal(s, e)
    }
    is OrderState.Packed -> when (e) {
        is OrderEvent.Ship -> OrderState.OutForDelivery(s.orderNo, s.parcels, e.courier)
        is OrderEvent.Cancel -> OrderState.Cancelled(s.orderNo, e.reason)
        else -> throw illegal(s, e)
    }
    is OrderState.OutForDelivery -> when (e) {
        is OrderEvent.Deliver if e.signedBy.isNotBlank() -> OrderState.Delivered(s.orderNo, e.signedBy)
        else -> throw illegal(s, e)                                  // Cancel comes here: the van is on the road
    }
    is OrderState.Delivered, is OrderState.Cancelled -> throw illegal(s, e)     // final
}

private fun illegal(s: OrderState, e: OrderEvent) =
    IllegalStateException("${e::class.simpleName} not allowed in ${s::class.simpleName}")

fun main() {
    var s: OrderState = OrderState.Placed("7781")
    for (e in listOf(OrderEvent.Pack(1), OrderEvent.Ship("Big Blue Vans"), OrderEvent.Cancel("wrong color"),
        OrderEvent.Deliver("Ana"), OrderEvent.Pack(1))) {            // the same five clicks as in OrderButtonsDemo
        val button = e::class.simpleName
        try {
            s = transition(s, e)
            println("%-8s -> %s".format(button, s))
        } catch (ex: IllegalStateException) {
            println("%-8s -> refused: %s".format(button, ex.message))
        }
    }
}
