package workbench.patterns.l08;

import java.util.Map;
import java.util.TreeMap;
import java.util.concurrent.ArrayBlockingQueue;
import java.util.concurrent.BlockingQueue;

/** Commands in a queue, and one worker that does them. Only the worker touches the shelves. */
public class StockWorkerDemo {
    sealed interface Command permits Restock, Sell, Stop {}
    record Restock(String item, int units) implements Command {}
    record Sell(String item, int units) implements Command {}
    record Stop() implements Command {}                           // a Java queue has no end, so a command says it

    static final class StockWorker implements Runnable {
        private final BlockingQueue<Command> queue = new ArrayBlockingQueue<>(100);   // full: put() waits
        private final Map<String, Integer> shelves = new TreeMap<>();                 // only run() uses it

        void submit(Command c) throws InterruptedException { queue.put(c); }

        @Override public void run() {
            try {
                while (true) {
                    switch (queue.take()) {
                        case Restock r -> shelves.merge(r.item(), r.units(), Integer::sum);
                        case Sell s -> shelves.merge(s.item(), -s.units(), Integer::sum);
                        case Stop s -> {
                            System.out.println("shelves " + shelves);
                            return;
                        }
                    }
                }
            } catch (InterruptedException e) {
                Thread.currentThread().interrupt();
            }
        }
    }

    public static void main(String[] args) throws InterruptedException {
        StockWorker worker = new StockWorker();
        Thread thread = Thread.ofVirtual().start(worker);
        worker.submit(new Restock("rye bread", 12));
        worker.submit(new Restock("jam", 6));
        worker.submit(new Sell("rye bread", 5));
        worker.submit(new Stop());
        thread.join();
    }
}
