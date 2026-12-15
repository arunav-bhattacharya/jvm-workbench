package workbench.patterns.l11;

import java.time.Clock;
import java.time.Duration;
import java.time.Instant;
import java.time.ZoneId;
import java.time.ZoneOffset;
import java.util.function.Supplier;

/** The three states of a circuit breaker, for one thread. The clock is in the hand of the demo, so nobody waits. */
public class BreakerStatesDemo {
    sealed interface State permits Closed, Open, HalfOpen {}
    record Closed(int failures) implements State {}
    record Open(Instant until) implements State {}
    record HalfOpen() implements State {}

    static final class NotPermitted extends RuntimeException { NotPermitted() { super("the breaker is open"); } }

    static final class Breaker {
        State state = new Closed(0);
        final int limit; final Duration openFor; final Clock clock;
        Breaker(int limit, Duration openFor, Clock clock) { this.limit = limit; this.openFor = openFor; this.clock = clock; }

        <T> T call(Supplier<T> op) {                                 // not safe for many threads: the lab makes it safe
            if (state instanceof Open(var until)) {
                if (clock.instant().isBefore(until)) throw new NotPermitted();   // no call at all
                state = new HalfOpen();                              // this call is the probe
            }
            try {
                T result = op.get();
                state = new Closed(0);
                return result;
            } catch (RuntimeException e) {
                state = afterFailure(state);
                throw e;
            }
        }

        State afterFailure(State s) {
            return switch (s) {
                case Closed(var n) when n + 1 < limit -> new Closed(n + 1);
                case Closed c -> new Open(clock.instant().plus(openFor));     // one failure too many
                case HalfOpen h -> new Open(clock.instant().plus(openFor));   // the probe failed
                case Open o -> o;
            };
        }
    }

    static final class HandClock extends Clock {
        Instant now = Instant.parse("2026-01-10T10:00:00Z");
        void forward(int seconds) { now = now.plusSeconds(seconds); System.out.println("-- " + seconds + " seconds later"); }
        @Override public Instant instant() { return now; }
        @Override public ZoneId getZone() { return ZoneOffset.UTC; }
        @Override public Clock withZone(ZoneId zone) { return this; }
    }

    static int calls;

    static void book(Breaker breaker, boolean lineWorks) {
        String answer;
        try {
            answer = breaker.call(() -> { calls++; if (!lineWorks) throw new IllegalStateException("line is down"); return "booked"; });
        } catch (RuntimeException e) { answer = e.getMessage(); }
        System.out.println(answer + ", calls to the vans: " + calls + ", " + breaker.state);
    }

    public static void main(String[] args) {
        HandClock clock = new HandClock();
        Breaker breaker = new Breaker(3, Duration.ofSeconds(30), clock);
        for (int i = 0; i < 3; i++) book(breaker, false);
        book(breaker, false);                                        // open: the vans get no call
        clock.forward(31);
        book(breaker, false);                                        // the probe fails
        clock.forward(31);
        book(breaker, true);                                         // the probe works
    }
}
