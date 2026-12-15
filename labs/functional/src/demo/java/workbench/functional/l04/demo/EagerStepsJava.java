package workbench.functional.l04.demo;

import java.util.List;
import java.util.concurrent.atomic.AtomicInteger;

/** Java twin of EagerSteps.kt: the order of the work in a stream. */
public class EagerStepsJava {

    record Cookie(String id, int grams, boolean golden) {}

    static final List<Cookie> DAY = List.of(
            new Cookie("c1", 45, true), new Cookie("c2", 90, false), new Cookie("c3", 50, true),
            new Cookie("c4", 80, false), new Cookie("c5", 30, true));

    public static void main(String[] args) {
        List<String> ids = DAY.stream()
                .filter(c -> { System.out.println("  filter " + c.id()); return c.golden(); })
                .map(c -> { System.out.println("  map " + c.id()); return c.id(); })
                .toList();
        System.out.println("result: " + ids);

        AtomicInteger looks = new AtomicInteger();
        boolean anyBig = DAY.stream().anyMatch(c -> { looks.incrementAndGet(); return c.grams() > 75; });
        System.out.println("any: " + anyBig + " after " + looks + " cookies");
    }
}
