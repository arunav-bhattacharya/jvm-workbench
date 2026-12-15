package workbench.functional.l01.demo;

import java.time.Clock;
import java.time.Instant;
import java.time.LocalDate;
import java.time.ZoneOffset;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;
import java.util.UUID;

/** Java twin of PureOrNot.kt: call each method two times with the same arguments, and look at the things outside it. */
public class PureOrNotJava {

    static final int FLOUR_GRAMS_PER_CUP = 120;

    record Bag(int sizeGrams, int leftGrams, LocalDate bestBefore) {}
    record Item(String name, int grams) {}

    static Clock clock = Clock.systemDefaultZone();
    static int portions = 0;

    // Six methods. Which of them are pure?
    static int gramsFor(int cups) { return cups * FLOUR_GRAMS_PER_CUP; }                            // 1

    static boolean isFresh(Bag bag) { return !LocalDate.now(clock).isAfter(bag.bestBefore()); }     // 2

    static int totalGrams(List<Item> items) {                                                       // 3
        items.sort(Comparator.comparing(Item::name));
        return items.stream().mapToInt(Item::grams).sum();
    }

    static String newJarLabel() { return UUID.randomUUID().toString().substring(0, 8); }            // 4

    static String shortName(String recipe) { return recipe.substring(0, Math.min(12, recipe.length())); }   // 5

    static int portion(int grams) {                                                                 // 6
        portions++;
        return grams / 4;
    }

    static Clock clockOn(String date) {
        return Clock.fixed(Instant.parse(date + "T10:00:00Z"), ZoneOffset.UTC);
    }

    public static void main(String[] args) {
        System.out.println("1 gramsFor(2):      " + gramsFor(2) + ", " + gramsFor(2));

        Bag bag = new Bag(1_000, 700, LocalDate.of(2026, 3, 31));
        clock = clockOn("2026-03-31");
        boolean march = isFresh(bag);
        clock = clockOn("2026-04-01");
        System.out.println("2 isFresh(bag):     " + march + " on 2026-03-31, " + isFresh(bag) + " on 2026-04-01");

        List<Item> items = new ArrayList<>(List.of(new Item("sugar", 100), new Item("flour", 200), new Item("eggs", 30)));
        List<String> before = items.stream().map(Item::name).toList();
        int first = totalGrams(items);
        int second = totalGrams(items);
        System.out.println("3 totalGrams(list): " + first + ", " + second + "; the list was " + before
                + ", and is now " + items.stream().map(Item::name).toList());

        System.out.println("4 newJarLabel():    " + (newJarLabel().equals(newJarLabel()) ? "two equal labels" : "two different labels"));
        System.out.println("5 shortName(name):  " + shortName("Sunday pancakes") + ", " + shortName("Sunday pancakes"));
        int p1 = portion(600);
        int p2 = portion(600);
        System.out.println("6 portion(600):     " + p1 + ", " + p2 + "; portions went from 0 to " + portions);
    }
}
