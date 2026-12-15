package workbench.reactive.l06;

import reactor.core.publisher.Mono;
import reactor.core.scheduler.Schedulers;

import java.util.List;

/** One chain with the two operators: a blocking read on boundedElastic, and then a calculation on parallel. */
public class ReportDemo {
    static void where(String step) {
        System.out.printf("  %-22s on %s%n", step, Thread.currentThread().getName());
    }

    // a blocking call to the old stock database: it holds its thread for 100 ms
    static List<Integer> loavesFor(String shop) {
        where("read the stock lines");
        try {
            Thread.sleep(100);
        } catch (InterruptedException e) {
            Thread.currentThread().interrupt();
        }
        return List.of(12, 30, 7);
    }

    // a calculation: it uses the processor and does not wait
    static String render(List<Integer> loaves) {
        where("build the report");
        return loaves.size() + " lines, " + loaves.stream().mapToInt(Integer::intValue).sum() + " loaves";
    }

    static Mono<String> stockReport(String shop) {
        return Mono.fromCallable(() -> loavesFor(shop))        // lazy: the call runs at the subscription
                .subscribeOn(Schedulers.boundedElastic())       // the source runs on a thread that can wait
                .publishOn(Schedulers.parallel())               // the steps below run on a thread of parallel
                .map(ReportDemo::render);
    }

    public static void main(String[] args) {
        System.out.println("stockReport(\"shop-7\")");
        System.out.println("  -> " + stockReport("shop-7").block());
    }
}
