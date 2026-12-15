package workbench.patterns.l01;

import java.util.HashMap;
import java.util.Map;

/** Two tests and one price list. The first test changes a price. What does the second test get? */
public class PassItIn {
    // A global singleton with a helper for tests
    static final class PriceList {
        static final PriceList INSTANCE = new PriceList();
        private final Map<String, Long> prices = new HashMap<>(Map.of("BREAD", 450L));
        private PriceList() { }
        long priceOf(String code) { return prices.get(code); }
        void override(String code, long cents) { prices.put(code, cents); }
    }

    static final class GlobalPricer {
        long totalCents(Map<String, Integer> basket) {          // product code -> how many
            long total = 0;
            for (var line : basket.entrySet())
                total += PriceList.INSTANCE.priceOf(line.getKey()) * line.getValue();   // hidden, global
            return total;
        }
    }

    interface Prices { long priceOf(String code); }

    static final class OrderPricer {
        private final Prices prices;
        OrderPricer(Prices prices) { this.prices = prices; }    // the constructor says what it needs

        long totalCents(Map<String, Integer> basket) {
            long total = 0;
            for (var line : basket.entrySet()) total += prices.priceOf(line.getKey()) * line.getValue();
            return total;
        }
    }

    static final Map<String, Integer> TWO_LOAVES = Map.of("BREAD", 2);

    static void saleTest() {                                    // sets a sale price, and does not set it back
        PriceList.INSTANCE.override("BREAD", 1);
        System.out.println("  sale test, 1 cent a loaf: " + new GlobalPricer().totalCents(TWO_LOAVES));
    }

    static void basketTest() {                                  // expects 900
        System.out.println("  basket test, expects 900: " + new GlobalPricer().totalCents(TWO_LOAVES));
    }

    public static void main(String[] args) {
        System.out.println("global list");
        basketTest();
        saleTest();
        System.out.println("global list, the basket test again");
        basketTest();

        System.out.println("list passed in");
        System.out.println("  sale test, 1 cent a loaf: " + new OrderPricer(code -> 1).totalCents(TWO_LOAVES));
        System.out.println("  basket test, expects 900: " + new OrderPricer(code -> 450).totalCents(TWO_LOAVES));
    }
}
