// Java twin of CurrentValue.kt with Reactor: a sink that keeps its latest value gives it to
// each new subscriber first. A sink has no `value` to read, so the twin keeps the value in a field of its own.
package workbench.coroutines.l08;

import reactor.core.Disposable;
import reactor.core.publisher.Sinks;

public class CurrentValueJava {
    public static void main(String[] args) throws InterruptedException {
        Sinks.Many<String> board = Sinks.many().replay().latestOrDefault("tomato");
        System.out.println("no subscriber yet: subscribers = " + board.currentSubscriberCount());
        board.tryEmitNext("leek");
        board.tryEmitNext("pea");
        System.out.println("two changes with no subscriber");

        Disposable hall = board.asFlux().subscribe(
            soup -> System.out.println("   the hall gets " + soup),
            error -> { },
            () -> System.out.println("   the hall: the flux completed"));   // does not print: the sink does not complete
        board.tryEmitNext("onion");
        Thread.sleep(50);

        Disposable kitchen = board.asFlux().subscribe(soup -> System.out.println("   the kitchen gets " + soup));
        Thread.sleep(50);
        System.out.println("subscribers = " + board.currentSubscriberCount());
        Thread.sleep(200);
        System.out.println("200 ms later: the hall is disposed = " + hall.isDisposed() + ", the kitchen is disposed = " + kitchen.isDisposed());
        hall.dispose();
        kitchen.dispose();
    }
}
