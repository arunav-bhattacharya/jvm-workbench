// Java twin of LateListener.kt with Reactor sinks: a multicast sink with no buffer gives a value to the
// subscribers of that moment, and a replay sink with a limit of 1 keeps the last value for a new subscriber.
package workbench.coroutines.l08;

import java.util.List;
import java.util.concurrent.CopyOnWriteArrayList;
import reactor.core.Disposable;
import reactor.core.publisher.Sinks;

public class LateListenerJava {
    public static void main(String[] args) throws InterruptedException {
        boolean replay = args.length > 0 && args[0].equals("replay");
        Sinks.Many<String> bell = replay ? Sinks.many().replay().limit(1) : Sinks.many().multicast().directBestEffort();
        System.out.println("the bell is " + (replay ? "a replay sink with a limit of 1" : "a multicast sink with no buffer"));

        Sinks.EmitResult result = bell.tryEmitNext("e0");
        System.out.println("ring e0: tryEmitNext returned " + result + ", subscribers = " + bell.currentSubscriberCount());

        List<String> early = new CopyOnWriteArrayList<>();
        List<String> late = new CopyOnWriteArrayList<>();
        Disposable first = bell.asFlux().subscribe(early::add);
        bell.tryEmitNext("e1");
        bell.tryEmitNext("e2");
        Disposable second = bell.asFlux().subscribe(late::add);
        bell.tryEmitNext("e3");
        Thread.sleep(100);

        System.out.println("the listener from ring e1 got     " + early);
        System.out.println("the listener who came after e2 got " + late);
        first.dispose();
        second.dispose();
    }
}
