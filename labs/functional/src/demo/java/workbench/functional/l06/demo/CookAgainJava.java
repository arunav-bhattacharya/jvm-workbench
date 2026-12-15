package workbench.functional.l06.demo;

import java.util.List;
import java.util.Map;
import java.util.Optional;

/** The same button with Optional, and then with one line for each null. */
public class CookAgainJava {
    record SavedRecipe(String id, boolean cookedBefore, List<String> ingredients) {}

    static final Map<String, SavedRecipe> RECIPES = Map.of(
            "soup", new SavedRecipe("soup", true, List.of("pumpkin")),
            "omelet", new SavedRecipe("omelet", true, List.of("eggs")),
            "pie", new SavedRecipe("pie", false, List.of("apples")));

    /** Gives the number of the order, or null when the shop refuses it. */
    static String order(List<String> ingredients) { return ingredients.contains("eggs") ? null : "order-7"; }

    sealed interface Outcome {}
    record Ordered(String orderId) implements Outcome {}
    record NotAvailable(String recipeId) implements Outcome {}
    record NotFound(String recipeId) implements Outcome {}
    record NeverCooked(String recipeId) implements Outcome {}
    record Refused(String recipeId) implements Outcome {}

    /** One chain. Each empty Optional on the way ends in the same last line. */
    static Outcome cookAgainChain(String id) {
        return Optional.ofNullable(RECIPES.get(id))
                .filter(SavedRecipe::cookedBefore)
                .map(r -> order(r.ingredients()))        // null becomes an empty Optional
                .<Outcome>map(Ordered::new)
                .orElseGet(() -> new NotAvailable(id));
    }

    /** One line for each null. Each failure has its own outcome. */
    static Outcome cookAgain(String id) {
        SavedRecipe recipe = RECIPES.get(id);
        if (recipe == null) return new NotFound(id);
        if (!recipe.cookedBefore()) return new NeverCooked(id);
        String orderId = order(recipe.ingredients());
        if (orderId == null) return new Refused(id);
        Outcome done = new Ordered(orderId);
        System.out.println("  log: " + done);
        return done;
    }

    public static void main(String[] args) {
        for (String id : List.of("soup", "stew", "pie", "omelet")) System.out.println(id + ": " + cookAgainChain(id));
        for (String id : List.of("soup", "stew", "pie", "omelet")) System.out.println(id + ": " + cookAgain(id));
    }
}
