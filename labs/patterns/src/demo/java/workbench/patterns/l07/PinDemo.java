package workbench.patterns.l07;

import java.util.List;
import java.util.function.ToLongFunction;

/** Pin the old price code with a grid of parcels, and then compare two new versions with it. */
public class PinDemo {
    record Job(String way, int grams, String district) {}

    // the old code: one if/else chain, and one more special case each year
    static long old(Job j) {
        if (j.way().equals("bike")) {
            long price = 200 + j.grams() * 30 / 1_000;
            if (!j.district().equals("Old Town")) price += j.grams() * 10 / 1_000;   // the hills
            return price;
        } else if (j.way().equals("van")) {
            return 450;
        } else {
            return 0;                                                                // the customer comes to the shop
        }
    }

    // new version 1: one rate for the kilogram, so one division
    static long oneDivision(Job j) {
        return switch (j.way()) {
            case "bike" -> 200 + j.grams() * (j.district().equals("Old Town") ? 30 : 40) / 1_000;
            case "van" -> 450;
            default -> 0;
        };
    }

    // new version 2: two divisions, the same as the old code
    static long twoDivisions(Job j) {
        return switch (j.way()) {
            case "bike" -> 200 + j.grams() * 30 / 1_000 + (j.district().equals("Old Town") ? 0 : j.grams() * 10 / 1_000);
            case "van" -> 450;
            default -> 0;
        };
    }

    static void pin(String name, ToLongFunction<Job> candidate) {
        int parcels = 0, different = 0;
        for (String way : List.of("bike", "van", "pickup")) {
            for (int grams : new int[] {0, 1, 999, 2_500, 5_000}) {
                for (String district : List.of("Old Town", "Hilltop")) {
                    Job j = new Job(way, grams, district);
                    parcels++;
                    if (candidate.applyAsLong(j) != old(j)) {
                        different++;
                        System.out.printf("  %s, %d g, %s: old %d, new %d%n", way, grams, district, old(j), candidate.applyAsLong(j));
                    }
                }
            }
        }
        System.out.printf("%s: %d parcels, %d different%n", name, parcels, different);
    }

    public static void main(String[] args) {
        pin("one division", PinDemo::oneDivision);
        pin("two divisions", PinDemo::twoDivisions);
    }
}
