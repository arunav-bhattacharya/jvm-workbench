package workbench.patterns.l07;

import java.time.Duration;
import java.util.List;

/** The wait before a retry: first an if/else chain, and then one strategy that the program selects at the start. */
public class BackoffDemo {
    // the old code decides again for each attempt
    static Duration old(String policy, int attempt) {
        if (policy.equals("fixed")) {
            return Duration.ofMillis(200);
        } else if (policy.equals("doubling")) {
            long ms = 100L << (attempt - 1);                      // 100, 200, 400, ...
            return Duration.ofMillis(Math.min(ms, 5_000));
        } else if (policy.equals("none")) {
            return Duration.ZERO;
        }
        return Duration.ofMillis(200);                            // a wrong name means "fixed", and nobody hears it
    }

    @FunctionalInterface
    interface Backoff {
        Duration delay(int attempt);                              // one decision, one method

        static Backoff fixed(Duration d) { return attempt -> d; }
        static Backoff doubling(Duration base, Duration max) {
            return attempt -> {
                Duration d = base.multipliedBy(1L << (attempt - 1));
                return d.compareTo(max) > 0 ? max : d;
            };
        }
    }

    static Backoff fromSettings(String name) {
        return switch (name) {
            case "fixed" -> Backoff.fixed(Duration.ofMillis(200));
            case "doubling" -> Backoff.doubling(Duration.ofMillis(100), Duration.ofSeconds(5));
            case "none" -> attempt -> Duration.ZERO;
            default -> throw new IllegalArgumentException("unknown courier.backoff: " + name);
        };
    }

    public static void main(String[] args) {
        int same = 0, all = 0;
        for (String policy : List.of("fixed", "doubling", "none")) {
            Backoff backoff = fromSettings(policy);               // one time, at the start
            for (int attempt = 1; attempt <= 9; attempt++) {
                all++;
                if (backoff.delay(attempt).equals(old(policy, attempt))) same++;
            }
        }
        System.out.println("same wait: " + same + " of " + all);
        System.out.println("doubling, attempt 9: " + fromSettings("doubling").delay(9).toMillis() + " ms");
        System.out.println("old code, 'doubeling', attempt 9: " + old("doubeling", 9).toMillis() + " ms");
        try {
            fromSettings("doubeling");
        } catch (IllegalArgumentException e) {
            System.out.println("new code: " + e.getMessage());
        }
    }
}
