package workbench.modernjava.l03.demo;

/** Where does an item go when it comes back? An old chain, and the same rules as one switch. */
public class ShelvingRules {

    sealed interface Item permits Book, Disc, Magazine {}

    record Book(String title, boolean newRelease) implements Item {}

    record Disc(String title) implements Item {}

    record Magazine(String title) implements Item {}

    sealed interface DeskEvent permits Returned, Borrowed {}

    record Returned(Item item, int daysLate) implements DeskEvent {}

    record Borrowed(String memberId) implements DeskEvent {}

    static String oldShelveTo(DeskEvent event) {
        if (event instanceof Returned r) {
            if (r.item() instanceof Book b) {
                if (b.newRelease()) return "reservations desk";
                return "book trolley";
            }
            if (r.item() instanceof Disc) return "disc shelf";
        }
        return "nowhere";
    }

    static String shelveTo(DeskEvent event) {
        return switch (event) {
            case Returned(Book(var title, var isNew), var late) when isNew -> "reservations desk";
            case Returned(Book b, var late) -> "book trolley";
            case Returned(Disc d, var late) -> "disc shelf";
            case Returned(Magazine m, var late) -> "reading room";   // the rule that the chain forgot
            case Borrowed b -> "nowhere";
        };
    }

    public static void main(String[] args) {
        DeskEvent[] events = {
            new Returned(new Book("Orbital", true), 0),
            new Returned(new Book("Emma", false), 2),
            new Returned(new Disc("Paddington"), 0),
            new Returned(new Magazine("Garden Monthly"), 0),
            new Borrowed("M-1042"),
        };
        for (DeskEvent e : events) {
            System.out.printf("%-18s %s%n", oldShelveTo(e), shelveTo(e));
        }
    }
}
