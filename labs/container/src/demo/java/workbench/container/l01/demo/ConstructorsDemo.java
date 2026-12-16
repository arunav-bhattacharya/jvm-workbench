package workbench.container.l01.demo;

import workbench.container.l01.Constructors;
import workbench.container.l01.Container;
import workbench.container.l01.ContainerException;
import workbench.container.l01.Inject;

import java.lang.reflect.Constructor;
import java.util.Arrays;
import java.util.List;

/** What a container sees when it asks a Java class for its public constructors. */
public class ConstructorsDemo {
    public static class SeatingPlan {}

    public static class OpeningHours {                                // one door
        public OpeningHours(SeatingPlan plan) {}
    }

    public static class PriceList {                                   // two doors, and no mark
        public PriceList(SeatingPlan plan) { this(plan, 3); }
        public PriceList(SeatingPlan plan, int feePercent) {}
    }

    public static class PriceRules {                                  // two doors, one with a mark
        @Inject public PriceRules(SeatingPlan plan) { this(plan, 3); }
        public PriceRules(SeatingPlan plan, int feePercent) {}
    }

    public static void main(String[] args) {
        for (Class<?> type : List.of(OpeningHours.class, PriceList.class, PriceRules.class)) {
            System.out.println(type.getSimpleName() + ":");
            for (Constructor<?> c : type.getConstructors()) {
                System.out.println("  " + parameters(c) + (c.isSynthetic() ? "  synthetic" : "")
                        + (c.isAnnotationPresent(Inject.class) ? "  @Inject" : ""));
            }
            try {
                System.out.println("  picked " + parameters(Constructors.pick(type)));
                new Container(List.of(type, SeatingPlan.class));      // checks that each parameter has a component
                System.out.println("  the container accepts it");
            } catch (ContainerException e) {
                System.out.println("  refused: " + e.getMessage());
            }
        }
    }

    static List<String> parameters(Constructor<?> c) {
        return Arrays.stream(c.getParameters()).map(p -> p.getType().getSimpleName() + " " + p.getName()).toList();
    }
}
