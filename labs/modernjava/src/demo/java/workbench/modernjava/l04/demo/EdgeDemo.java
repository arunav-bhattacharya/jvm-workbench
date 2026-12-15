package workbench.modernjava.l04.demo;

/** One function reads the reply from outside. It gives a value of the model, or a reason why not. */
public class EdgeDemo {

    // the reply as it came: each field can be null
    record RawHold(String status, String pickupCode, Integer holdShelf, Integer waitDays) {}

    // the model: each record refuses wrong values
    sealed interface Hold permits Ready, Waitlisted {}

    record Ready(String pickupCode, int shelf) implements Hold {
        Ready {
            if (shelf < 1) throw new IllegalArgumentException("hold shelves start at 1: " + shelf);
        }
    }

    record Waitlisted(int days) implements Hold {
        Waitlisted {
            if (days < 1) throw new IllegalArgumentException("a wait is 1 day or more: " + days);
        }
    }

    // the result of the reading
    sealed interface Parsed permits Ok, Rejected {}

    record Ok(Hold hold) implements Parsed {}

    record Rejected(String problem) implements Parsed {}

    static Parsed parse(RawHold raw) {
        try {
            return switch (raw.status()) {
                case "READY" -> raw.pickupCode() == null || raw.holdShelf() == null
                        ? new Rejected("ready with no code or no shelf")
                        : new Ok(new Ready(raw.pickupCode(), raw.holdShelf()));
                case "WAITLISTED" -> raw.waitDays() == null
                        ? new Rejected("waiting list with no days")
                        : new Ok(new Waitlisted(raw.waitDays()));
                case null, default -> new Rejected("unknown status: '" + raw.status() + "'");
            };
        } catch (IllegalArgumentException e) {
            return new Rejected(e.getMessage());     // a constructor refused a value
        }
    }

    public static void main(String[] args) {
        RawHold[] replies = {
            new RawHold("READY", "K7P2QX", 12, null),
            new RawHold("READY", null, 12, null),
            new RawHold("READY ", "K7P2QX", 12, null),   // a space at the end
            new RawHold("WAITLISTED", null, null, 0),
            new RawHold(null, null, null, null),
        };
        for (RawHold r : replies) {
            System.out.println(parse(r));
        }
    }
}
