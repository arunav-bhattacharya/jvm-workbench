package workbench.reactive.l04;

import reactor.core.publisher.Mono;

import java.time.Duration;

/** A quote that cannot complete empty: each source says what "empty" means before the zip. */
public class SafeQuoteDemo {
    static Mono<String> quote(Mono<String> price, Mono<String> deliveryFee, Mono<String> taxRate) {
        return Mono.zip(
                        price.switchIfEmpty(missing("price")),
                        deliveryFee.switchIfEmpty(missing("delivery fee")),
                        taxRate.switchIfEmpty(missing("tax rate")))
                .map(t -> t.getT1() + " + " + t.getT2() + ", tax rate " + t.getT3());
    }

    static <T> Mono<T> missing(String what) {
        return Mono.error(() -> new IllegalStateException("missing " + what));   // made only for an empty source
    }

    static Mono<String> after(long millis, String value) {
        return Mono.delay(Duration.ofMillis(millis)).thenReturn(value);
    }

    public static void main(String[] args) {
        System.out.println("all three values: " + quote(after(100, "24.00"), after(300, "3.50"), after(200, "0.08")).block());
        try {
            quote(after(100, "24.00"), after(300, "3.50"), Mono.empty()).block();
        } catch (IllegalStateException e) {
            System.out.println("no tax rate:      error: " + e.getMessage());
        }
    }
}
