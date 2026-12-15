package workbench.jmm.l04;

import java.util.Map;

/**
 * A request thread waits for the first rate card. The card is immutable: each of its fields is final.
 * The reference to the card is in a plain field, or in a volatile field with the argument "volatile".
 * Does the request thread get the card?
 */
public class WaitForCardDemo {
    record RateCard(String currency, Map<String, Long> feesByScheme) {}   // final fields only

    static RateCard current;                // a plain reference
    static volatile RateCard currentSafe;   // a volatile reference

    public static void main(String[] args) throws InterruptedException {
        boolean safe = args.length > 0 && args[0].equals("volatile");
        Thread request = new Thread(safe ? WaitForCardDemo::waitOnVolatile : WaitForCardDemo::waitOnPlain, "request");
        request.setDaemon(true);   // so the JVM can exit even if the request thread never stops
        request.start();

        Thread.sleep(1_000);       // give the JIT time to compile the loop
        RateCard card = new RateCard("EUR", Map.of("VISA", 120L));
        current = card;            // a plain write
        currentSafe = card;        // a volatile write
        System.out.println("loader published a card for " + card.currency());

        request.join(3_000);
        System.out.println("request thread still waiting 3 s later? " + request.isAlive());
    }

    static void waitOnPlain() {
        long spins = 0;
        RateCard c;
        while ((c = current) == null) spins++;       // plain reads of the reference
        System.out.printf("request thread (plain reference) got %s after %,d spins%n", c, spins);
    }

    static void waitOnVolatile() {
        long spins = 0;
        RateCard c;
        while ((c = currentSafe) == null) spins++;   // a volatile read of the reference in each pass
        System.out.printf("request thread (volatile reference) got %s after %,d spins%n", c, spins);
    }
}
