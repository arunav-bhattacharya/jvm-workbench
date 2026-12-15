// Java equivalent of CatchWhereItFails.kt: the hand-written push flow, with each catch at the place of its
// failure and no try around the call of the diner.
package workbench.flows.l02;

import java.util.ArrayList;
import java.util.List;
import java.util.function.Consumer;

public class CatchWhereItFailsJava {
    static class SentBackException extends RuntimeException {
        SentBackException(String message) { super(message); }
    }

    static class MissingIngredientException extends RuntimeException {
        MissingIngredientException(String message) { super(message); }
    }

    static final List<String> CARD = List.of("soup", "fish", "salad", "roast");
    static int skipped = 0, sentBack = 0;

    static String cook(String dish) {
        if (dish.equals("fish")) throw new MissingIngredientException("no " + dish + " in the house");
        return "a plate of " + dish;
    }

    static void plates(Consumer<String> diner) {
        for (String dish : CARD) {
            String plate;
            try {
                plate = cook(dish);                       // the work of the producer
            } catch (MissingIngredientException e) {
                skipped++;
                System.out.println("SKIPPED " + dish + ": " + e.getMessage());
                continue;
            }
            diner.accept(plate);                          // no try around the call of the diner
        }
    }

    public static void main(String[] args) {
        List<String> eaten = new ArrayList<>();
        plates(plate -> {
            try {
                if (plate.endsWith("salad")) throw new SentBackException("too salty: salad");   // the call that can send a plate back
                eaten.add(plate.replace("a plate of ", ""));
            } catch (SentBackException e) {
                sentBack++;
                System.out.println("SORRY " + plate + " came back. " + e.getMessage());
            }
        });
        System.out.println("plates returned normally. eaten=" + eaten + ", sent back=" + sentBack + ", skipped=" + skipped);
        if (eaten.size() + sentBack + skipped != CARD.size()) throw new IllegalStateException("lost plates");
        System.out.println("eaten + sent back + skipped = " + CARD.size() + ": no plate is lost");
    }
}
