// Java equivalent of TestDispatchers.kt. An executor that only keeps the tasks is the twin of the
// standard test dispatcher. A direct executor, which runs a task in submit, is the twin of the unconfined one.
package workbench.coroutines.l10;

import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.List;
import java.util.concurrent.Executor;
import java.util.function.Consumer;

public class TestDispatchersJava {
    /** Keeps each task until the test calls runCurrent(). */
    static final class QueueExecutor implements Executor {
        private final ArrayDeque<Runnable> queue = new ArrayDeque<>();
        public void execute(Runnable task) { queue.add(task); }
        void runCurrent() { while (!queue.isEmpty()) queue.poll().run(); }
    }

    /** A source of events with no replay: a listener gets only the events after its start. */
    static final class Orders {
        private final List<Consumer<String>> listeners = new ArrayList<>();
        void listen(Consumer<String> listener) { listeners.add(listener); }
        void emit(String order) { listeners.forEach(l -> l.accept(order)); }
    }

    public static void main(String[] args) {
        QueueExecutor queued = new QueueExecutor();
        Executor direct = Runnable::run;

        List<String> first = new ArrayList<>();
        queued.execute(() -> first.add("task ran"));
        first.add("after execute");
        queued.runCurrent();
        System.out.println("an executor with a queue: " + first);

        List<String> second = new ArrayList<>();
        direct.execute(() -> second.add("task ran"));
        second.add("after execute");
        System.out.println("a direct executor:        " + second);

        Orders orders = new Orders();
        List<String> late = new ArrayList<>();
        queued.execute(() -> orders.listen(late::add));
        orders.emit("soup");           // the listener is still in the queue
        queued.runCurrent();
        System.out.println("a listener through the queue got:           " + late);

        Orders again = new Orders();
        List<String> early = new ArrayList<>();
        direct.execute(() -> again.listen(early::add));
        again.emit("soup");
        System.out.println("a listener through the direct executor got: " + early);
    }
}
