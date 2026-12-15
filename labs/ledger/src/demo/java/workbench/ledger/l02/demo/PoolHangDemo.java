package workbench.ledger.l02.demo;

import java.util.List;
import java.util.concurrent.ArrayBlockingQueue;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Future;
import java.util.concurrent.ThreadPoolExecutor;
import java.util.concurrent.TimeUnit;

/**
 * Month-end statements on the ledger pool: each statement task asks the same 2-thread pool for a
 * balance and waits for the answer. Run it, then take a thread dump while it hangs.
 * Args: how many seconds to stay hung (default 4), then "inline" to read the balance with no second task.
 */
public class PoolHangDemo {
    public static void main(String[] args) throws InterruptedException {
        int seconds = args.length > 0 ? Integer.parseInt(args[0]) : 4;
        boolean inline = args.length > 1 && args[1].equals("inline");
        ThreadPoolExecutor pool = new ThreadPoolExecutor(2, 2, 0, TimeUnit.MILLISECONDS,
                new ArrayBlockingQueue<>(100), Thread.ofPlatform().name("ledger-", 0).factory());
        for (String account : List.of("acc-01", "acc-02", "acc-03")) {
            pool.submit(() -> inline ? statementInline(account) : statement(pool, account));
        }
        long pid = ProcessHandle.current().pid();
        System.out.printf("pid %d, hanging for %d s. In another terminal: jcmd %d Thread.print -l%n", pid, seconds, pid);
        Thread.sleep(seconds * 1_000L);
        System.out.printf("after %d s: active=%d, queued=%d, completed=%d%n",
                seconds, pool.getActiveCount(), pool.getQueue().size(), pool.getCompletedTaskCount());
        pool.shutdownNow();                                   // interrupts the two get() calls that will never return
    }

    static String statement(ExecutorService pool, String account) throws Exception {
        Future<Long> balance = pool.submit(() -> balanceOf(account));   // queued behind the other statements
        return account + ": " + balance.get();                          // waits for a thread that is never free
    }

    static String statementInline(String account) {
        return account + ": " + balanceOf(account);                     // the fix: no second task, no wait
    }

    static long balanceOf(String account) {
        return 4_200;                                         // fast: the problem is not speed
    }
}
