package workbench.functional.l01.demo;

import java.time.LocalTime;
import java.util.ArrayList;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Set;

/** Java twin of CookTonight.kt: the decision is a value, the core returns it, and the shell does its effect. */
public class CookTonightJava {

    record Recipe(String name, int minutes, Set<String> ingredients) {}

    static final LocalTime DINNER_TIME = LocalTime.of(19, 30);

    // The things outside: the time of the evening, the cupboard, and a log of each effect.
    static LocalTime now = LocalTime.of(18, 0);
    static final Set<String> inCupboard = new LinkedHashSet<>(List.of("flour", "eggs", "milk"));
    static final List<String> log = new ArrayList<>();

    /** Before: the two rules and the three effects are in one method. */
    static void cookTonightBefore(Recipe recipe) {
        if (now.plusMinutes(recipe.minutes()).isAfter(DINNER_TIME)) { log.add(recipe.name() + ": not enough time"); return; }
        if (!inCupboard.containsAll(recipe.ingredients())) { log.add(recipe.name() + ": something is missing"); return; }
        log.add("timer: " + recipe.minutes() + " min");
        inCupboard.removeAll(recipe.ingredients());
    }

    /** Step 1: the decision is a value. */
    sealed interface Plan {
        record Cook(String recipe, int minutes, Set<String> ingredients) implements Plan {}
        record Skip(String recipe, String reason) implements Plan {}
    }

    /** Step 2: the core. The recipe, the time and the cupboard come in as values, and the decision goes out. */
    static Plan decide(Recipe recipe, LocalTime now, Set<String> inCupboard) {
        if (now.plusMinutes(recipe.minutes()).isAfter(DINNER_TIME)) return new Plan.Skip(recipe.name(), "not enough time");
        if (!inCupboard.containsAll(recipe.ingredients())) return new Plan.Skip(recipe.name(), "something is missing");
        return new Plan.Cook(recipe.name(), recipe.minutes(), recipe.ingredients());
    }

    /** Step 3: the shell. It reads, calls the core, and does the effect of each kind of decision. */
    static void cookTonight(Recipe recipe) {
        switch (decide(recipe, now, Set.copyOf(inCupboard))) {
            case Plan.Cook plan -> {
                log.add("timer: " + plan.minutes() + " min");
                inCupboard.removeAll(plan.ingredients());
            }
            case Plan.Skip plan -> log.add(plan.recipe() + ": " + plan.reason());
        }
    }

    public static void main(String[] args) {
        Recipe pancakes = new Recipe("pancakes", 25, new LinkedHashSet<>(List.of("flour", "eggs", "milk")));
        Recipe stew = new Recipe("stew", 120, Set.of("flour"));
        Recipe omelette = new Recipe("omelette", 10, new LinkedHashSet<>(List.of("eggs", "cheese")));
        LocalTime six = LocalTime.of(18, 0);
        Set<String> cupboard = new LinkedHashSet<>(List.of("flour", "eggs", "milk"));

        // Three checks of the core, one for each branch. No fake, no reset.
        System.out.println(decide(pancakes, six, cupboard));
        System.out.println(decide(stew, six, cupboard));
        System.out.println(decide(omelette, six, cupboard));

        // The shell, two times.
        cookTonight(omelette);
        cookTonight(pancakes);
        System.out.println("log: " + log);
        System.out.println("cupboard: " + inCupboard);
    }
}
