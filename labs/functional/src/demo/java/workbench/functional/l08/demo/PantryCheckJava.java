package workbench.functional.l08.demo;

import java.time.Clock;
import java.time.LocalDate;
import java.time.ZoneOffset;
import java.time.temporal.ChronoUnit;
import java.util.List;
import java.util.function.Consumer;
import java.util.function.Supplier;

/** The same split in Java: records for the decisions, a static method for the core. */
public class PantryCheckJava {
    record Jar(String name, LocalDate useBy, boolean onShoppingList) {}

    /** Before: the loop reads the clock, decides, and acts. A test needs a pantry, a phone and a clock. */
    record OldPantryCheck(Supplier<List<Jar>> jars, Consumer<String> remove, Consumer<String> buy, Clock clock) {
        void run() {
            for (Jar jar : jars.get()) {
                long daysLeft = ChronoUnit.DAYS.between(LocalDate.now(clock), jar.useBy());
                if (daysLeft < 0) remove.accept(jar.name());
                else if (daysLeft <= 2 && !jar.onShoppingList()) buy.accept(jar.name());
            }
        }
    }

    /** What to do with one jar: a value, and not an action. */
    sealed interface JarAction {}
    record ThrowOut(String name) implements JarAction {}
    record Buy(String name, long daysLeft) implements JarAction {}
    record Wait(String name) implements JarAction {}

    /** The core: each rule is here, and the date is a parameter. */
    static List<JarAction> decideJars(List<Jar> jars, LocalDate today) {
        return jars.stream().<JarAction>map(jar -> {
            long daysLeft = ChronoUnit.DAYS.between(today, jar.useBy());
            if (daysLeft < 0) return new ThrowOut(jar.name());
            if (daysLeft <= 2 && !jar.onShoppingList()) return new Buy(jar.name(), daysLeft);
            return new Wait(jar.name());
        }).toList();
    }

    /** The shell: read, call the core, act. It has no rule. */
    record PantryCheck(Supplier<List<Jar>> jars, Consumer<String> remove, Consumer<String> buy, Clock clock) {
        void run() {
            for (JarAction action : decideJars(jars.get(), LocalDate.now(clock))) {
                switch (action) {
                    case ThrowOut t -> remove.accept(t.name());
                    case Buy b -> buy.accept(b.name());
                    case Wait w -> { }
                }
            }
        }
    }

    public static void main(String[] args) {
        LocalDate today = LocalDate.of(2026, 3, 10);
        List<Jar> jars = List.of(
                new Jar("jam", LocalDate.of(2026, 3, 9), false), new Jar("pesto", LocalDate.of(2026, 3, 12), false),
                new Jar("olives", LocalDate.of(2026, 3, 11), true), new Jar("honey", LocalDate.of(2027, 1, 1), false));
        System.out.println("the core, two days:");
        System.out.println("  10 March: " + decideJars(jars, today));
        System.out.println("  13 March: " + decideJars(jars, today.plusDays(3)));
        Clock clock = Clock.fixed(today.atStartOfDay().toInstant(ZoneOffset.UTC), ZoneOffset.UTC);
        System.out.println("the old loop and the new shell, 10 March:");
        new OldPantryCheck(() -> jars, n -> System.out.println("  old: remove " + n), n -> System.out.println("  old: buy " + n), clock).run();
        new PantryCheck(() -> jars, n -> System.out.println("  new: remove " + n), n -> System.out.println("  new: buy " + n), clock).run();
    }
}
