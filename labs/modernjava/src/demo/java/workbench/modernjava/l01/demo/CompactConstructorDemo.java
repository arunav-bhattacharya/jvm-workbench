package workbench.modernjava.l01.demo;

import java.util.Locale;
import java.util.Objects;

/** Every way of making a record goes through its canonical constructor. */
public class CompactConstructorDemo {

    record Shelfmark(String section, int shelf) {
        Shelfmark {                                               // compact canonical constructor
            Objects.requireNonNull(section, "section");
            if (shelf < 1) throw new IllegalArgumentException("shelf must be 1 or more: " + shelf);
            section = section.toUpperCase(Locale.ROOT);           // reassign the parameter
        }                                                         // javac assigns the fields here

        Shelfmark(String section) { this(section, 1); }           // any other constructor calls it first

        static Shelfmark parse(String label) {                    // a factory: still goes through it
            String[] parts = label.trim().split(" ");
            return new Shelfmark(parts[0], Integer.parseInt(parts[1]));
        }
    }

    public static void main(String[] args) {
        System.out.println(new Shelfmark("fic", 12));
        System.out.println(new Shelfmark("bio"));
        System.out.println(Shelfmark.parse("ref 7"));
        try { new Shelfmark("FIC", 0); } catch (IllegalArgumentException e) { System.out.println("IAE: " + e.getMessage()); }
        try { new Shelfmark(null, 1); } catch (NullPointerException e) { System.out.println("NPE: " + e.getMessage()); }
    }
}
