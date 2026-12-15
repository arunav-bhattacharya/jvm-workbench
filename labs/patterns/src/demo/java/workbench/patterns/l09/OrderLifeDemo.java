package workbench.patterns.l09;

import java.util.List;

/** The life of an order as data: the states and the events are records, and one function has all the rules. */
public class OrderLifeDemo {
    sealed interface OrderState permits Placed, Packed, OutForDelivery, Delivered, Cancelled {}
    record Placed(String orderNo) implements OrderState {}
    record Packed(String orderNo, int parcels) implements OrderState {}
    record OutForDelivery(String orderNo, int parcels, String courier) implements OrderState {}
    record Delivered(String orderNo, String signedBy) implements OrderState {}
    record Cancelled(String orderNo, String reason) implements OrderState {}

    sealed interface OrderEvent permits Pack, Ship, Deliver, Cancel {}
    record Pack(int parcels) implements OrderEvent {}
    record Ship(String courier) implements OrderEvent {}
    record Deliver(String signedBy) implements OrderEvent {}
    record Cancel(String reason) implements OrderEvent {}

    static OrderState transition(OrderState s, OrderEvent e) {
        return switch (s) {                                          // no default: a new state stops the build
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
                default -> throw illegal(s, e);                      // Cancel comes here: the van is on the road
            };
            case Delivered d -> throw illegal(s, e);                 // final
            case Cancelled c -> throw illegal(s, e);                 // final
        };
    }

    static IllegalStateException illegal(OrderState s, OrderEvent e) {
        return new IllegalStateException(e.getClass().getSimpleName() + " not allowed in " + s.getClass().getSimpleName());
    }

    public static void main(String[] args) {
        OrderState s = new Placed("7781");
        for (OrderEvent e : List.of(new Pack(1), new Ship("Big Blue Vans"), new Cancel("wrong color"),
                new Deliver("Ana"), new Pack(1))) {                  // the same five clicks as in OrderButtonsDemo
            String button = e.getClass().getSimpleName();
            try {
                s = transition(s, e);
                System.out.printf("%-8s -> %s%n", button, s);
            } catch (IllegalStateException ex) {
                System.out.printf("%-8s -> refused: %s%n", button, ex.getMessage());
            }
        }
    }
}
