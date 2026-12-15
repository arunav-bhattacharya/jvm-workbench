package workbench.reactive.l01;

import org.reactivestreams.Subscriber;
import org.reactivestreams.Subscription;
import reactor.core.publisher.Flux;

/** One conversation: an oven with 3 loaves ready, and a packer that asks for 2 loaves at a time. */
public class DemandDemo {
    public static void main(String[] args) {
        Flux<String> oven = Flux.just("loaf-1", "loaf-2", "loaf-3");
        Packer packer = new Packer();

        System.out.println("packer: subscribe");
        oven.subscribe(packer);
        System.out.println("        (3 loaves are ready, and no loaf moves)");
        packer.ask(2);
        System.out.println("        (loaf-3 is ready, and it does not come)");
        packer.ask(2);
    }

    static final class Packer implements Subscriber<String> {
        private Subscription subscription;

        void ask(long n) {
            System.out.println("packer: request(" + n + ")");
            subscription.request(n);
        }

        @Override public void onSubscribe(Subscription s) { subscription = s; System.out.println("oven:   onSubscribe"); }
        @Override public void onNext(String loaf) { System.out.println("oven:   onNext(" + loaf + ")"); }
        @Override public void onError(Throwable t) { System.out.println("oven:   onError(" + t + ")"); }
        @Override public void onComplete() { System.out.println("oven:   onComplete"); }
    }
}
