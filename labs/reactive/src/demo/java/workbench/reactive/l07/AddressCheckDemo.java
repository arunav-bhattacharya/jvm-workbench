package workbench.reactive.l07;

import reactor.core.publisher.Flux;
import reactor.core.publisher.Mono;

import java.time.Duration;
import java.util.concurrent.atomic.AtomicInteger;

/** Orders from a source that cannot slow down: a buffer with a size, and a check with a limit of open calls. */
public class AddressCheckDemo {
    // the address service: one check takes 30 ms
    static Mono<Long> check(long order) {
        return Mono.delay(Duration.ofMillis(30)).map(tick -> order);
    }

    static Flux<Long> checkedOrders(Flux<Long> orders, int openCalls) {
        return orders
                .onBackpressureBuffer(1_000,                               // at most 1,000 orders wait
                        order -> System.out.println("  the buffer is full at order " + order))
                .flatMap(AddressCheckDemo::check, openCalls);              // at most this number of open calls
    }

    static void run(int openCalls) {
        AtomicInteger checked = new AtomicInteger();
        String end = "no error";
        long t0 = System.nanoTime();
        try {
            checkedOrders(Flux.interval(Duration.ofMillis(1)), openCalls)  // 1,000 orders in each second
                    .doOnNext(order -> checked.incrementAndGet())
                    .take(Duration.ofSeconds(5))
                    .blockLast();
        } catch (RuntimeException e) {
            end = "error: " + e.getMessage();
        }
        System.out.printf("  %d orders checked in %d ms, %s%n", checked.get(), (System.nanoTime() - t0) / 1_000_000, end);
    }

    public static void main(String[] args) {
        System.out.println("1. at most 20 open calls");
        run(20);
        System.out.println("2. at most 40 open calls");
        run(40);
    }
}
