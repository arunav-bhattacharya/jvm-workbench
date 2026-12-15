package workbench.patterns.l06;

import java.util.List;

/** Two orders share one breakfast box. Where does the name of the customer go? */
public class SharedBoxDemo {

    // wrong: one field for all the orders that share the box
    static final class NamedBox {
        String orderedBy;
    }

    // correct: the box has only what is the same for each order, and the order has the rest
    record Item(String name, long cents) {}
    record Box(List<Item> contents) {
        Box { contents = List.copyOf(contents); }
        long price() { return contents.stream().mapToLong(Item::cents).sum(); }
    }
    record Order(String customer, String address, int boxes, Box box) {
        long price() { return boxes * box.price(); }
    }

    static final Box BREAKFAST = new Box(List.of(new Item("bread", 250), new Item("jam", 300), new Item("tea", 450)));

    public static void main(String[] args) {
        NamedBox shared = new NamedBox();
        NamedBox forAna = shared, forBen = shared;
        forAna.orderedBy = "Ana";
        forBen.orderedBy = "Ben";
        System.out.println("name in the box:   " + forAna.orderedBy + ", " + forBen.orderedBy);

        Order ana = new Order("Ana", "12 Mill Lane", 1, BREAKFAST);
        Order ben = new Order("Ben", "3 Harbour Road", 2, BREAKFAST);
        System.out.println("name in the order: " + ana.customer() + " " + ana.price() + ", " + ben.customer() + " " + ben.price());
        System.out.println("one box for both:  " + (ana.box() == ben.box()));
    }
}
