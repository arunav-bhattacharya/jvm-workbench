package workbench.patterns.l09

// The worked example: an order with a sixth state for a parcel that nobody was at home to receive.

sealed interface ParcelState {
    data class Placed(val orderNo: String) : ParcelState
    data class Packed(val orderNo: String, val parcels: Int) : ParcelState
    data class OutForDelivery(val orderNo: String, val parcels: Int, val courier: String) : ParcelState
    data class Delivered(val orderNo: String, val signedBy: String) : ParcelState
    data class Cancelled(val orderNo: String, val reason: String) : ParcelState
    data class WaitingAtShop(val orderNo: String, val parcels: Int) : ParcelState     // the new state
}

sealed interface ParcelEvent {
    data class Pack(val parcels: Int) : ParcelEvent
    data class Ship(val courier: String) : ParcelEvent
    data class Deliver(val signedBy: String) : ParcelEvent
    data class Cancel(val reason: String) : ParcelEvent
    data object NobodyHome : ParcelEvent                                              // the new event
}

private fun transition(s: ParcelState, e: ParcelEvent): ParcelState = when (s) {
    is ParcelState.Placed -> when (e) {
        is ParcelEvent.Pack if e.parcels > 0 -> ParcelState.Packed(s.orderNo, e.parcels)
        is ParcelEvent.Cancel -> ParcelState.Cancelled(s.orderNo, e.reason)
        else -> throw illegal(s, e)
    }
    is ParcelState.Packed -> when (e) {
        is ParcelEvent.Ship -> ParcelState.OutForDelivery(s.orderNo, s.parcels, e.courier)
        is ParcelEvent.Cancel -> ParcelState.Cancelled(s.orderNo, e.reason)
        else -> throw illegal(s, e)
    }
    is ParcelState.OutForDelivery -> when (e) {
        is ParcelEvent.Deliver if e.signedBy.isNotBlank() -> ParcelState.Delivered(s.orderNo, e.signedBy)
        ParcelEvent.NobodyHome -> ParcelState.WaitingAtShop(s.orderNo, s.parcels)            // the parcel comes back
        else -> throw illegal(s, e)
    }
    is ParcelState.WaitingAtShop -> when (e) {
        is ParcelEvent.Ship -> ParcelState.OutForDelivery(s.orderNo, s.parcels, e.courier)   // a second try
        is ParcelEvent.Deliver if e.signedBy.isNotBlank() -> ParcelState.Delivered(s.orderNo, e.signedBy)   // at the shop
        is ParcelEvent.Cancel -> ParcelState.Cancelled(s.orderNo, e.reason)                  // the parcel is in the shop
        else -> throw illegal(s, e)
    }
    is ParcelState.Delivered, is ParcelState.Cancelled -> throw illegal(s, e)
}

private fun illegal(s: ParcelState, e: ParcelEvent) =
    IllegalStateException("${e::class.simpleName} not allowed in ${s::class.simpleName}")

fun main() {
    val events = listOf(ParcelEvent.Pack(1), ParcelEvent.Ship("Big Blue Vans"), ParcelEvent.NobodyHome, ParcelEvent.Deliver("Ben"))
    println(events.fold<ParcelEvent, ParcelState>(ParcelState.Placed("7790"), ::transition))
    println(transition(ParcelState.WaitingAtShop("7790", 1), ParcelEvent.Cancel("moved away")))
}
