package workbench.ledger.l02.demo;

import java.util.ArrayList;
import java.util.List;
import java.util.concurrent.Executors;
import java.util.concurrent.ScheduledExecutorService;
import java.util.concurrent.ThreadLocalRandom;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.locks.ReentrantLock;

/**
 * Four threads make 8,000,000 transfers between 50 accounts. One job takes a snapshot under all the
 * locks each 10 ms and publishes it in a volatile field, and the reader only reads that field.
 * Pass "each" to make the reader take its own snapshot for each read.
 */
public class SnapshotJobDemo {
    static final class Account {
        final int id;
        final ReentrantLock lock = new ReentrantLock();
        long balance = 1_000;                                 // guarded by lock: 50,000 in total

        Account(int id) { this.id = id; }
    }

    record Snapshot(List<Long> balances, long total, long version) { }   // List.copyOf: no code can change it

    static final Account[] accounts = new Account[50];
    static long version;                                      // guarded by: all account locks held
    static volatile Snapshot latest;                          // the newest published snapshot

    public static void main(String[] args) throws InterruptedException {
        boolean each = args.length > 0 && args[0].equals("each");
        for (int i = 0; i < accounts.length; i++) accounts[i] = new Account(i);
        snapshot();                                           // version 1: the opening balances
        ScheduledExecutorService job = Executors.newSingleThreadScheduledExecutor(
                Thread.ofPlatform().name("ledger-snapshot").factory());   // its own thread, not a ledger pool thread
        if (!each) job.scheduleWithFixedDelay(SnapshotJobDemo::snapshot, 10, 10, TimeUnit.MILLISECONDS);
        List<Thread> writers = new ArrayList<>();
        for (int w = 0; w < 4; w++) {
            writers.add(Thread.ofPlatform().start(() -> {
                ThreadLocalRandom rnd = ThreadLocalRandom.current();
                for (int n = 0; n < 2_000_000; n++) {
                    int a = rnd.nextInt(50), b = rnd.nextInt(49);
                    if (b >= a) b++;
                    move(accounts[a], accounts[b], 1 + rnd.nextLong(500));
                }
            }));
        }
        long reads = 0, torn = 0, wentBack = 0, last = 0;
        long t0 = System.nanoTime();
        while (writers.stream().anyMatch(Thread::isAlive)) {
            Snapshot s = each ? snapshot() : latest;          // the page: its own snapshot, or the shared one
            reads++;
            long sum = 0;
            for (long b : s.balances()) sum += b;
            if (sum != 50_000 || s.total() != 50_000) torn++;
            if (s.version() < last) wentBack++;
            last = s.version();
        }
        long ms = (System.nanoTime() - t0) / 1_000_000;       // the time that the 8,000,000 transfers took
        job.shutdownNow();
        System.out.printf("%s: %,d versions, %,d reads, %,d torn, %,d with an older version than the read before%n",
                each ? "a snapshot for each read" : "one snapshot each 10 ms", latest.version(), reads, torn, wentBack);
        System.out.printf("8,000,000 transfers in %,d ms%n", ms);
    }

    // every lock, in id order: no transfer runs while we copy, so the copy is one instant
    static Snapshot snapshot() {
        for (Account a : accounts) a.lock.lock();
        try {
            List<Long> copy = new ArrayList<>();
            long total = 0;
            for (Account a : accounts) {
                copy.add(a.balance);
                total += a.balance;
            }
            Snapshot s = new Snapshot(List.copyOf(copy), total, ++version);
            latest = s;                                       // one volatile write publishes all of it
            return s;
        } finally {
            for (int i = accounts.length - 1; i >= 0; i--) accounts[i].lock.unlock();
        }
    }

    static void move(Account from, Account to, long cents) {
        Account first = from.id < to.id ? from : to, second = first == from ? to : from;
        first.lock.lock();
        try {
            second.lock.lock();
            try {
                if (from.balance >= cents) { from.balance -= cents; to.balance += cents; }
            } finally {
                second.lock.unlock();
            }
        } finally {
            first.lock.unlock();
        }
    }
}
