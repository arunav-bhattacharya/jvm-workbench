package workbench.patterns.l03;

import java.util.ArrayList;
import java.util.List;

/** The Java twin of SafeCopy.kt: the template of the breakfast box, copied in three ways. */
public class SafeCopyJava {

    // 1. the tool of 1996: clone() copies the fields, so the two boxes share one list
    static final class CloneBox implements Cloneable {
        String customer = "template";
        final List<String> tags = new ArrayList<>(List.of("weekly"));
        CloneBox copy() {
            try {
                return (CloneBox) super.clone();
            } catch (CloneNotSupportedException e) {       // this cannot occur, because the class is Cloneable
                throw new AssertionError(e);
            }
        }
    }

    // 2. a record that stores the list of the caller
    record LeakyBox(String customer, List<String> tags) {}

    // 3. a record that owns an unmodifiable copy. Each path goes through the compact constructor.
    record SafeBox(String customer, List<String> tags) {
        SafeBox {
            tags = List.copyOf(tags);
        }
        SafeBox forCustomer(String name) { return new SafeBox(name, tags); }
        SafeBox withTag(String tag) {
            List<String> more = new ArrayList<>(tags);      // a new list, and not a change of the old one
            more.add(tag);
            return new SafeBox(customer, more);
        }
    }

    public static void main(String[] args) {
        CloneBox template = new CloneBox();
        CloneBox anna = template.copy();
        anna.tags.add("no nuts");
        System.out.println("clone():      template " + template.tags + ", Anna " + anna.tags);

        List<String> mine = new ArrayList<>(List.of("weekly"));
        LeakyBox leaky = new LeakyBox("template", mine);
        mine.add("sneaky");
        System.out.println("caller adds:  template " + leaky.tags());

        List<String> again = new ArrayList<>(List.of("weekly"));
        SafeBox safe = new SafeBox("template", again);
        again.add("sneaky");
        SafeBox annas = safe.forCustomer("anna").withTag("no nuts");
        System.out.println("own copy:     template " + safe.tags() + ", Anna " + annas.tags());

        try {
            safe.tags().add("no nuts");
        } catch (UnsupportedOperationException e) {
            System.out.println("add to it:    refused, " + e.getClass().getSimpleName());
        }
        SafeBox ben = safe.forCustomer("ben");
        System.out.println("same list in two boxes? " + (ben.tags() == safe.tags()));
    }
}
