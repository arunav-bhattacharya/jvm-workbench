package workbench.jmm.l04;

/**
 * A loader thread makes a rate card and stores the reference in a field of a registry. A request thread waits
 * for the reference and reads the four fields of the card at once. Counts the cards that the request thread
 * got with a field that still had its default value.
 *
 * Three ways: plain fields behind a plain reference, plain fields behind a volatile reference, and final
 * fields behind a plain reference.
 */
public class HalfBuiltDemo {
    static final class PlainCard {
        String currency; long visaCents; long mcCents; long amexCents;
        PlainCard() { currency = "EUR"; visaCents = 120; mcCents = 135; amexCents = 300; }
    }

    static final class FinalCard {
        final String currency; final long visaCents; final long mcCents; final long amexCents;
        FinalCard() { currency = "EUR"; visaCents = 120; mcCents = 135; amexCents = 300; }
    }

    static final class Registry {
        PlainCard current;                 // 1. a plain reference to a card with plain fields
        volatile PlainCard currentSafe;    // 2. a volatile reference to a card with plain fields
        FinalCard currentFinal;            // 3. a plain reference to a card with final fields
    }

    static final int CARDS = 1 << 21;      // 2,097,152 cards in each round, one registry for each card
    static volatile String example;        // the first half-built card that a request thread got

    public static void main(String[] args) throws InterruptedException {
        for (int round = 1; round <= 5; round++) {
            System.out.printf("round %d: half-built cards  plain reference: %,5d   volatile reference: %d   final fields: %d%n",
                    round, round(1), round(2), round(3));
        }
        System.out.printf("each round: %,d cards%n", CARDS);
        System.out.println("one half-built card: " + (example == null ? "none in this launch" : example));
    }

    static int round(int way) throws InterruptedException {
        Registry[] registries = new Registry[CARDS];
        for (int i = 0; i < CARDS; i++) registries[i] = new Registry();
        int[] halfBuilt = new int[1];

        Thread loader = new Thread(() -> {
            for (Registry r : registries) {
                if (way == 1) r.current = new PlainCard();            // make, construct, publish
                else if (way == 2) r.currentSafe = new PlainCard();
                else r.currentFinal = new FinalCard();
            }
        }, "loader");

        Thread request = new Thread(() -> {
            int n = 0;
            for (Registry r : registries) {
                String currency; long visa, mc, amex;
                if (way == 1) {
                    PlainCard c;
                    while ((c = r.current) == null) Thread.onSpinWait();        // wait for the reference
                    amex = c.amexCents; mc = c.mcCents; visa = c.visaCents; currency = c.currency;
                } else if (way == 2) {
                    PlainCard c;
                    while ((c = r.currentSafe) == null) Thread.onSpinWait();
                    amex = c.amexCents; mc = c.mcCents; visa = c.visaCents; currency = c.currency;
                } else {
                    FinalCard c;
                    while ((c = r.currentFinal) == null) Thread.onSpinWait();
                    amex = c.amexCents; mc = c.mcCents; visa = c.visaCents; currency = c.currency;
                }
                if (currency == null || visa != 120 || mc != 135 || amex != 300) {
                    n++;
                    if (example == null) example = "currency=" + currency + " visa=" + visa + " mc=" + mc + " amex=" + amex;
                }
            }
            halfBuilt[0] = n;
        }, "request");
        request.setDaemon(true);   // so the JVM can exit if the request thread never sees a reference

        request.start(); loader.start();
        loader.join();
        request.join(10_000);
        if (request.isAlive()) throw new IllegalStateException("the request thread still waits for a reference");
        return halfBuilt[0];
    }
}
