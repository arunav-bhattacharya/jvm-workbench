package workbench.functional.l04.demo;

import java.util.List;
import java.util.Map;
import java.util.stream.Collectors;
import java.util.stream.IntStream;

/** Java twin of MatchReviews.kt. */
public class MatchReviewsJava {

    record Recipe(int id, String name) {}
    record Review(int recipeId, int stars) {}
    record Match(Recipe recipe, Review review) {}

    static long comparisons = 0;

    /** Two loops, written as a chain: for each recipe, look at each review. */
    static List<Match> matchSlow(List<Recipe> recipes, List<Review> reviews) {
        return recipes.stream()
                .flatMap(r -> reviews.stream()
                        .filter(rv -> { comparisons++; return rv.recipeId() == r.id(); })
                        .map(rv -> new Match(r, rv)))
                .toList();
    }

    /** One map from id to recipe, and then one lookup for each review. */
    static List<Match> matchFast(List<Recipe> recipes, List<Review> reviews) {
        Map<Integer, Recipe> byId = recipes.stream().collect(Collectors.toMap(Recipe::id, r -> r));
        return reviews.stream()
                .filter(rv -> byId.containsKey(rv.recipeId()))
                .map(rv -> new Match(byId.get(rv.recipeId()), rv))
                .toList();
    }

    /** The same, and the reviews with no recipe are in the group `false`. */
    static Map<Boolean, List<Review>> knownAndOrphans(List<Recipe> recipes, List<Review> reviews) {
        Map<Integer, Recipe> byId = recipes.stream().collect(Collectors.toMap(Recipe::id, r -> r));
        return reviews.stream().collect(Collectors.partitioningBy(rv -> byId.containsKey(rv.recipeId())));
    }

    public static void main(String[] args) {
        List<Recipe> recipes = IntStream.range(0, 10_000).mapToObj(i -> new Recipe(i, "recipe " + i)).toList();
        List<Review> reviews = IntStream.range(0, 2_000).mapToObj(i -> new Review(i * 6, i % 5 + 1)).toList();
        for (int run = 0; run < 3; run++) {
            comparisons = 0;
            long start = System.nanoTime();
            List<Match> slow = matchSlow(recipes, reviews);
            double slowMs = (System.nanoTime() - start) / 1e6;
            start = System.nanoTime();
            List<Match> fast = matchFast(recipes, reviews);
            double fastMs = (System.nanoTime() - start) / 1e6;
            System.out.printf("slow: %d matches, %,d comparisons, %.1f ms. fast: %d matches, %.2f ms%n",
                    slow.size(), comparisons, slowMs, fast.size(), fastMs);
        }
        Map<Boolean, List<Review>> split = knownAndOrphans(recipes, reviews);
        System.out.println("matched: " + split.get(true).size() + ", reviews with no recipe: " + split.get(false).size());
    }
}
