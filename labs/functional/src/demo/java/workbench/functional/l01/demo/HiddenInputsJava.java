package workbench.functional.l01.demo;

import java.time.Clock;
import java.time.Instant;
import java.time.LocalDate;
import java.time.ZoneOffset;
import java.util.ArrayList;
import java.util.List;

/** Java twin of HiddenInputs.kt: one call with one argument gives two answers on two dates. */
public class HiddenInputsJava {

    /** One bag in the cupboard: the size that the shop sells, the grams that are left, and the date on the bag. */
    record Bag(int sizeGrams, int leftGrams, LocalDate bestBefore) {}

    // Three globals. Each part of the program can read them and change them.
    static Bag flour = new Bag(1_000, 700, LocalDate.of(2026, 3, 31));
    static Clock clock = Clock.systemDefaultZone();
    static final List<String> shoppingList = new ArrayList<>();

    /** The shopping helper. The signature has one input. The body has three inputs and two outputs. */
    static int flourToBuy(int neededGrams) {
        Bag bag = flour;                               // hidden input 1: a global
        LocalDate today = LocalDate.now(clock);        // hidden input 2: the calendar
        int usable = today.isAfter(bag.bestBefore()) ? 0 : bag.leftGrams();
        int missing = Math.max(neededGrams - usable, 0);
        int toBuy = (missing + bag.sizeGrams() - 1) / bag.sizeGrams() * bag.sizeGrams();   // whole bags only
        shoppingList.add(today + ": buy " + toBuy + " g flour");                           // a hidden output
        return toBuy;
    }

    static Clock clockOn(String date) {
        return Clock.fixed(Instant.parse(date + "T10:00:00Z"), ZoneOffset.UTC);
    }

    public static void main(String[] args) {
        for (String date : List.of("2026-03-31", "2026-04-01")) {
            clock = clockOn(date);                     // the calendar turns one page
            System.out.println("on " + date + ": flourToBuy(1500) = " + flourToBuy(1_500));
        }
        clock = Clock.systemDefaultZone();
        System.out.println("on your date, " + LocalDate.now() + ": flourToBuy(1500) = " + flourToBuy(1_500));
        System.out.println("lines on the shopping list: " + shoppingList.size());
    }
}
