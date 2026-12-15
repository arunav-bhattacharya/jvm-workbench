package workbench.functional.l08.demo;

import java.math.BigDecimal;
import java.math.RoundingMode;
import java.util.HashSet;
import java.util.List;

/** A record compares each component with equals, so it has the same trap. */
public class PriceEqualsJava {
    record PriceTag(String item, BigDecimal amount) {}

    /** Reads a price with two digits after the point. A third digit is an error, and not a silent rounding. */
    static PriceTag readPrice(String item, String text) {
        return new PriceTag(item, new BigDecimal(text).setScale(2, RoundingMode.UNNECESSARY));
    }

    public static void main(String[] args) {
        PriceTag lastWeek = new PriceTag("butter", new BigDecimal("2.50"));
        PriceTag today = new PriceTag("butter", new BigDecimal("2.5"));
        System.out.println("same price?        " + lastWeek.equals(today));
        System.out.println("compareTo:         " + lastWeek.amount().compareTo(today.amount()));
        System.out.println("in a set:          " + new HashSet<>(List.of(lastWeek, today)).size() + " prices");
        System.out.println("with readPrice:    " + readPrice("butter", "2.50").equals(readPrice("butter", "2.5")));
        System.out.println("  in a set:        " + new HashSet<>(List.of(readPrice("butter", "2.50"), readPrice("butter", "2.5"))).size() + " price");
        try {
            readPrice("butter", "2.505");
        } catch (ArithmeticException e) {
            System.out.println("readPrice(2.505):  ArithmeticException: " + e.getMessage());
        }
        BigDecimal discount = new BigDecimal("125.50").multiply(new BigDecimal("0.029"));
        System.out.println("125.50 * 0.029 =   " + discount + ", and in cents " + discount.setScale(2, RoundingMode.HALF_EVEN));
    }
}
