package workbench.concurrency.l11;

import java.util.List;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.function.Function;

/**
 * Six requests run on a pool of one thread. The handler sets the user only when the request has one.
 * First with no remove(), then with remove() in a finally block. The last lines compare set(null) and remove().
 */
public class ThreadLocalBleed {
    static final ThreadLocal<String> USER = new ThreadLocal<>();

    static String leaky(String user) {
        if (user != null) USER.set(user);
        return "request(" + user + ") on " + Thread.currentThread().getName() + " ran as " + USER.get();
    }

    static String clean(String user) {
        if (user != null) USER.set(user);
        try {
            return "request(" + user + ") on " + Thread.currentThread().getName() + " ran as " + USER.get();
        } finally {
            USER.remove();                                   // the thread goes back with no value
        }
    }

    public static void main(String[] args) throws Exception {
        String[] requests = {"alice", null, "bob", null, null, "carol"};
        List<Function<String, String>> handlers = List.of(ThreadLocalBleed::leaky, ThreadLocalBleed::clean);
        for (int h = 0; h < 2; h++) {
            Function<String, String> handler = handlers.get(h);
            ExecutorService pool = Executors.newSingleThreadExecutor();
            System.out.println(h == 0 ? "no remove():" : "remove() in finally:");
            for (String user : requests) System.out.println("  " + pool.submit(() -> handler.apply(user)).get());
            pool.shutdown();
        }

        ThreadLocal<String> withDefault = ThreadLocal.withInitial(() -> "guest");
        withDefault.set("alice");
        withDefault.set(null);
        System.out.println("after set(null): " + withDefault.get());     // the thread keeps an entry with null
        withDefault.remove();
        System.out.println("after remove():  " + withDefault.get());     // no entry: the initial value again
    }
}
