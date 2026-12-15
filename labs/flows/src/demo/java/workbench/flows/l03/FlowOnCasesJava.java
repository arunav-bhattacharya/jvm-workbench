// Java equivalent of FlowOnCases.kt with Reactor. Two subscribeOn calls in sequence: the call nearest to the source
// moves the source, as with two flowOn calls. Two publishOn calls in sequence: each one moves the steps below it.
package workbench.flows.l03;

import reactor.core.publisher.Flux;
import reactor.core.scheduler.Scheduler;
import reactor.core.scheduler.Schedulers;

public class FlowOnCasesJava {
    static void log(String stage, Object v) {
        System.out.printf("  %-8s %-3s thread=%s%n", stage, v, Thread.currentThread().getName());
    }

    public static void main(String[] args) {
        Scheduler io = Schedulers.newSingle("io-thread");
        Scheduler cpu = Schedulers.newSingle("cpu-thread");

        System.out.println("=== subscribeOn(io).subscribeOn(cpu)");
        Flux.range(1, 2)
            .doOnNext(i -> log("emit", i))
            .subscribeOn(io)
            .subscribeOn(cpu)
            .blockLast();

        System.out.println("=== publishOn(io).publishOn(cpu)");
        Flux.range(1, 2)
            .doOnNext(i -> log("emit", i))
            .publishOn(io)
            .publishOn(cpu)
            .doOnNext(i -> log("after", i))
            .blockLast();

        io.dispose();
        cpu.dispose();
    }
}
