package workbench.modernjava.l04.demo;

import java.time.LocalDate;

/** The worked example: reports from a delivery van, from text fields to a model with three records. */
public class VanReports {

    // DELIVERED has a date, DELAYED has a reason, and DAMAGED has a number of books. Only this comment says so.
    record RawReport(String type, String crateId, LocalDate arrived, String reason, Integer books) {}

    sealed interface VanReport permits Delivered, Delayed, Damaged {}

    record Delivered(String crateId, LocalDate arrived) implements VanReport {}

    record Delayed(String crateId, String reason) implements VanReport {}

    record Damaged(String crateId, int books) implements VanReport {
        Damaged {
            if (books < 1) throw new IllegalArgumentException("damaged books: " + books);
        }
    }

    sealed interface ReadResult permits Good, Bad {}

    record Good(VanReport report) implements ReadResult {}

    record Bad(String problem) implements ReadResult {}

    static <T> T need(T value, String name) {
        if (value == null) throw new IllegalArgumentException("missing: " + name);
        return value;
    }

    static ReadResult read(RawReport raw) {
        try {
            String crate = need(raw.crateId(), "crateId");
            return switch (raw.type()) {
                case "DELIVERED" -> new Good(new Delivered(crate, need(raw.arrived(), "arrived")));
                case "DELAYED" -> new Good(new Delayed(crate, need(raw.reason(), "reason")));
                case "DAMAGED" -> new Good(new Damaged(crate, need(raw.books(), "books")));
                case null, default -> new Bad("unknown type: " + raw.type());
            };
        } catch (IllegalArgumentException e) {
            return new Bad(e.getMessage());
        }
    }

    static String nextJob(VanReport report) {
        return switch (report) {
            case Delivered(var crate, var date) -> "unpack " + crate + ", arrived " + date;
            case Delayed(var crate, var reason) -> "tell the branch about " + crate + ": " + reason;
            case Damaged(var crate, var books) -> "order " + books + " books for " + crate;
        };
    }

    public static void main(String[] args) {
        RawReport[] inbox = {
            new RawReport("DELIVERED", "C-7", LocalDate.of(2026, 9, 14), null, null),
            new RawReport("DELAYED", "C-8", null, "snow", null),
            new RawReport("DAMAGED", "C-9", null, null, 3),
            new RawReport("DELIVERED", "C-10", null, null, null),
            new RawReport("DAMAGED", "C-11", null, null, 0),
        };
        for (RawReport raw : inbox) {
            System.out.println(switch (read(raw)) {
                case Good(var report) -> nextJob(report);
                case Bad(var problem) -> "REJECTED: " + problem;
            });
        }
    }
}
