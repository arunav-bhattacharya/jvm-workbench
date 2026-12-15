package workbench.reactive.l02;

import reactor.core.publisher.Flux;

/** One chain, three passes: subscribe goes up to the source, request goes up, and the items come down. */
public class ThreePassesDemo {
    public static void main(String[] args) {
        Flux<Integer> pricesInCents = Flux.range(1, 2)
                .doFirst(() -> System.out.println("subscribe reaches range"))
                .doOnRequest(n -> System.out.println("request reaches range"))
                .doOnNext(euros -> System.out.println("item " + euros + " leaves range"))
                .map(euros -> euros * 100)
                .doFirst(() -> System.out.println("subscribe reaches map"))
                .doOnRequest(n -> System.out.println("request reaches map"))
                .doOnNext(cents -> System.out.println("item " + cents + " leaves map"));
        System.out.println("assembly is done");

        pricesInCents.subscribe(cents -> System.out.println("subscriber got " + cents));
    }
}
