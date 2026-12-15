package workbench.patterns.l09;

import java.util.List;

/** The worked example: an order with a sixth state for a parcel that nobody was at home to receive. */
public class WaitingAtShopDemo {
    sealed interface OrderState permits Placed, Packed, OutForDelivery, Delivered, Cancelled, WaitingAtShop {}
    record Placed(String orderNo) implements OrderState {}
    record Packed(String orderNo, int parcels) implements OrderState {}
    record OutForDelivery(String orderNo, int parcels, String courier) implements OrderState {}
    record Delivered(String orderNo, String signedBy) implements OrderState {}
    record Cancelled(String orderNo, String reason) implements OrderState {}
    record WaitingAtShop(String orderNo, int parcels) implements OrderState {}        // the new state

    sealed interface OrderEvent permits Pack, Ship, Deliver, Cancel, NobodyHome {}
    record Pack(int parcels) implements OrderEvent {}
    record Ship(String courier) implements OrderEvent {}
    record Deliver(String signedBy) implements OrderEvent {}
    record Cancel(String reason) implements OrderEvent {}
    record NobodyHome() implements OrderEvent {}                                      // the new event

    static OrderState transition(OrderState s, OrderEvent e) {
        return switch (s) {
            case Placed(var no) -> switch (e) {
                case Pack(var parcels) when parcels > 0 -> new Packed(no, parcels);
                case Cancel(var reason) -> new Cancelled(no, reason);
                default -> throw illegal(s, e);
            };
            case Packed(var no, var parcels) -> switch (e) {
                case Ship(var courier) -> new OutForDelivery(no, parcels, courier);
                case Cancel(var reason) -> new Cancelled(no, reason);
                default -> throw illegal(s, e);
            };
            case OutForDelivery(var no, var parcels, var courier) -> switch (e) {
                case Deliver(var who) when !who.isBlank() -> new Delivered(no, who);
                case NobodyHome() -> new WaitingAtShop(no, parcels);                  // the parcel comes back
                default -> throw illegal(s, e);
            };
            case WaitingAtShop(var no, var parcels) -> switch (e) {
                case Ship(var courier) -> new OutForDelivery(no, parcels, courier);   // a second try
                case Deliver(var who) when !who.isBlank() -> new Delivered(no, who);  // the customer signs at the shop
                case Cancel(var reason) -> new Cancelled(no, reason);                 // the parcel is in the shop
                default -> throw illegal(s, e);
            };
            case Delivered d -> throw illegal(s, e);
            case Cancelled c -> throw illegal(s, e);
        };
    }

    static IllegalStateException illegal(OrderState s, OrderEvent e) {
        return new IllegalStateException(e.getClass().getSimpleName() + " not allowed in " + s.getClass().getSimpleName());
    }

    static OrderState replay(String orderNo, List<OrderEvent> events) {
        OrderState s = new Placed(orderNo);
        for (OrderEvent e : events) s = transition(s, e);
        return s;
    }

    public static void main(String[] args) {
        System.out.println(replay("7790", List.of(new Pack(1), new Ship("Big Blue Vans"), new NobodyHome(), new Deliver("Ben"))));
        System.out.println(transition(new WaitingAtShop("7790", 1), new Cancel("moved away")));
    }
}
