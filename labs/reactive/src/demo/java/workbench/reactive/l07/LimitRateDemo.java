package workbench.reactive.l07;

import reactor.core.publisher.Flux;

import java.util.List;
import java.util.concurrent.CopyOnWriteArrayList;
import java.util.function.Function;

/** limitRate changes one request with no limit into small requests. Each row still arrives. */
public class LimitRateDemo {
    static void show(String title, Function<Flux<Integer>, Flux<Integer>> operator) {
        List<Long> requests = new CopyOnWriteArrayList<>();
        Flux<Integer> rows = Flux.range(1, 1_000).doOnRequest(requests::add);     // 1,000 order rows of a database
        long arrived = operator.apply(rows).count().block();                       // count() asks for all rows
        long largest = requests.stream().mapToLong(Long::longValue).max().orElse(0);
        System.out.printf("%-22s %4d rows arrived, %2d requests, the largest: %d%n", title, arrived, requests.size(), largest);
        System.out.printf("%-22s the first requests: %s%n", "", requests.subList(0, Math.min(5, requests.size())));
    }

    public static void main(String[] args) {
        show("1. no limitRate", f -> f);
        show("2. limitRate(100)", f -> f.limitRate(100));
        show("3. limitRate(100, 0)", f -> f.limitRate(100, 0));
        show("4. take(100)", f -> f.take(100));
    }
}
