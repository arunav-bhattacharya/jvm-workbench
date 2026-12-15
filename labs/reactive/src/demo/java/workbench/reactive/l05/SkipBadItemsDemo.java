package workbench.reactive.l05;

import reactor.core.publisher.Flux;
import reactor.core.publisher.Mono;

/** To skip a bad item, handle the error in the Mono of that item, and not on the full stream. */
public class SkipBadItemsDemo {
    public static void main(String[] args) {
        Flux<Integer> boxCounts = Flux.just(1, 2, 0, 4);

        var onStream = boxCounts.map(i -> 8 / i).onErrorResume(e -> Mono.empty()).collectList().block();
        System.out.println("onErrorResume on the stream:   " + onStream);

        var forEachItem = boxCounts
                .concatMap(i -> Mono.fromCallable(() -> 8 / i)
                        .doOnError(e -> System.out.println("  skipping " + i + ": " + e.getMessage()))
                        .onErrorResume(e -> Mono.empty()))                    // only the Mono of this item ends
                .collectList().block();
        System.out.println("onErrorResume for each item:   " + forEachItem);

        var continued = boxCounts.map(i -> 8 / i)
                .onErrorContinue((e, item) -> System.out.println("  onErrorContinue dropped " + item))
                .collectList().block();
        System.out.println("onErrorContinue:               " + continued);

        // a night job: 10,000 order lines, and line 4312 asks for zero boxes
        Flux<Integer> lines = Flux.range(1, 10_000);
        long jobOnStream = lines.map(SkipBadItemsDemo::loavesInBox)
                .onErrorResume(e -> Mono.empty()).count().block();
        long jobForEachLine = lines.concatMap(line -> Mono.fromCallable(() -> loavesInBox(line))
                        .onErrorResume(e -> Mono.empty()))
                .count().block();
        System.out.println("10,000 lines, on the stream:   " + jobOnStream + " results");
        System.out.println("10,000 lines, for each line:   " + jobForEachLine + " results");
    }

    static int loavesInBox(int line) {
        int boxes = line == 4312 ? 0 : 2;
        return 8 / boxes;
    }
}
