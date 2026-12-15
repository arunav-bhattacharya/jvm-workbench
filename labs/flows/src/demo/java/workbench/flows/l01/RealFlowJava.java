// Java equivalent of RealFlow.kt: Java has java.util.concurrent.Flow, the Reactive Streams interfaces of the JDK.
// A Publisher sends a dish only after the Subscriber asks for it with request(n).
package workbench.flows.l01;

import java.util.List;
import java.util.concurrent.Flow;

public class RealFlowJava {
    /** A publisher written by hand, for one subscriber and one thread. It cooks only what a request asks for. */
    static Flow.Publisher<String> dinner(List<String> card) {
        return subscriber -> subscriber.onSubscribe(new Flow.Subscription() {
            int next = 0;

            @Override public void request(long n) {
                System.out.println("request(" + n + ")");
                for (long i = 0; i < n && next < card.size(); i++) {
                    String dish = card.get(next++);
                    System.out.println("cook    " + dish);
                    subscriber.onNext(dish);
                    System.out.println("onNext(" + dish + ") returned");
                    if (next == card.size()) subscriber.onComplete();
                }
            }

            @Override public void cancel() { next = card.size(); }
        });
    }

    static Flow.Subscription table;

    public static void main(String[] args) {
        dinner(List.of("soup", "salad", "roast")).subscribe(new Flow.Subscriber<>() {
            @Override public void onSubscribe(Flow.Subscription subscription) { table = subscription; }
            @Override public void onNext(String dish) { System.out.println("eat     " + dish); }
            @Override public void onError(Throwable e) { System.out.println("failed: " + e); }
            @Override public void onComplete() { System.out.println("dinner is over"); }
        });
        System.out.println("subscribed, and no dish is cooked");
        table.request(1);
        table.request(5);
    }
}
