package workbench.patterns.l05;

import java.util.ArrayList;
import java.util.List;

/** Four rules for the price of a delivery. Each rule is one object around the rule before it. */
public class FeeLayers {

    interface Fee { long cents(int km, int grams); }

    // the center: it has no fee in it
    record PerKm(long perKm) implements Fee {
        public long cents(int km, int grams) { return step(km * perKm); }
    }

    // three decorators: each one is a Fee, has a Fee, asks it first, and then adds one rule
    record Start(Fee inner, long start) implements Fee {
        public long cents(int km, int grams) { return step(inner.cents(km, grams) + start); }
    }
    record Heavy(Fee inner, long extra) implements Fee {
        public long cents(int km, int grams) { return step(inner.cents(km, grams) + (grams > 5_000 ? extra : 0)); }
    }
    record Cap(Fee inner, long max) implements Fee {
        public long cents(int km, int grams) { return step(Math.min(inner.cents(km, grams), max)); }
    }

    // the value after each rule, for the output
    static final List<Long> path = new ArrayList<>();
    static long step(long cents) { path.add(cents); return cents; }

    static void show(String name, Fee fee, int km, int grams) {
        path.clear();
        fee.cents(km, grams);
        System.out.println(name + ", " + grams / 1_000 + " kg, " + km + " km: " + path);
    }

    public static void main(String[] args) {
        Fee capOutside = new Cap(new Heavy(new Start(new PerKm(50), 200), 300), 800);
        Fee capInside = new Heavy(new Cap(new Start(new PerKm(50), 200), 800), 300);
        show("cap outside", capOutside, 4, 2_000);
        show("cap outside", capOutside, 4, 12_000);
        show("cap outside", capOutside, 20, 12_000);
        show("cap inside", capInside, 20, 12_000);
    }
}
