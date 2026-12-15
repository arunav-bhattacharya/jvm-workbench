package workbench.patterns.l03;

import java.util.Arrays;
import java.util.TreeSet;

/** A label for a parcel: seven arguments in a row, and then a record that checks plus a builder that only collects. */
public class LabelDemo {

    // before: each argument has only a position
    static final class OldLabel {
        final String address, name, note;
        final boolean fragile, thisWayUp, express;
        final int copies;

        OldLabel(String address, String name, boolean fragile, boolean thisWayUp, boolean express, int copies, String note) {
            this.address = address; this.name = name; this.fragile = fragile;
            this.thisWayUp = thisWayUp; this.express = express; this.copies = copies; this.note = note;
        }

        String marks() { return (fragile ? "FRAGILE " : "") + (thisWayUp ? "THIS-WAY-UP " : "") + (express ? "EXPRESS " : "") + "x" + copies; }
    }

    // after: the record has the rules, and each path to a label goes through them
    record NewLabel(String address, String name, boolean fragile, boolean thisWayUp, boolean express, int copies, String note) {
        NewLabel {
            if (copies < 1) throw new IllegalArgumentException("copies must be 1 or more, not " + copies);
            if (thisWayUp && !fragile) throw new IllegalArgumentException("a this-way-up arrow needs a fragile label");
        }

        String marks() { return (fragile ? "FRAGILE " : "") + (thisWayUp ? "THIS-WAY-UP " : "") + (express ? "EXPRESS " : "") + "x" + copies; }
        NewLabel withExpress(boolean e) { return new NewLabel(address, name, fragile, thisWayUp, e, copies, note); }
        static Builder builder(String address, String name) { return new Builder(address, name); }
    }

    // the builder has the defaults, and no rules
    static final class Builder {
        private final String address, name;
        private boolean fragile, thisWayUp, express;
        private int copies = 1;
        private String note;

        private Builder(String address, String name) { this.address = address; this.name = name; }
        Builder fragile() { fragile = true; return this; }
        Builder thisWayUp() { thisWayUp = true; return this; }
        Builder express() { express = true; return this; }
        Builder copies(int n) { copies = n; return this; }
        Builder note(String n) { note = n; return this; }
        NewLabel build() { return new NewLabel(address, name, fragile, thisWayUp, express, copies, note); }
    }

    static String tryIt(java.util.function.Supplier<NewLabel> label) {
        try {
            return label.get().marks();
        } catch (IllegalArgumentException e) {
            return "refused: " + e.getMessage();
        }
    }

    public static void main(String[] args) {
        // the clerk wants FRAGILE and EXPRESS, and puts the second true one place too early
        System.out.println("seven arguments:   " + new OldLabel("12 Mill Lane", "Anna", true, true, false, 2, null).marks());

        NewLabel label = NewLabel.builder("12 Mill Lane", "Anna").fragile().copies(2).build();
        System.out.println("with names:        " + label.marks());
        System.out.println("a changed copy:    " + label.withExpress(true).marks());
        System.out.println("0 copies:          " + tryIt(() -> NewLabel.builder("12 Mill Lane", "Anna").copies(0).build()));
        System.out.println("arrow, no fragile: " + tryIt(() -> NewLabel.builder("12 Mill Lane", "Anna").thisWayUp().build()));

        // what Java sees of the Kotlin class Label in LabelDemo.kt: the number of parameters of each public constructor
        var sizes = new TreeSet<Integer>();
        Arrays.stream(Label.class.getConstructors()).filter(c -> !c.isSynthetic()).forEach(c -> sizes.add(c.getParameterCount()));
        System.out.println("Kotlin constructors that Java can call, by number of parameters: " + sizes);
    }
}
