package workbench.ledger.l02.demo;

import java.util.HashMap;
import java.util.Map;
import java.util.concurrent.locks.ReentrantLock;

/**
 * How long does one snapshot hold all the locks? No transfer runs in this demo: it measures the
 * locks and the copy only, for 50, 5,000 and 500,000 accounts.
 */
public class SnapshotCostDemo {
    static final class Account {
        final String id;
        final ReentrantLock lock = new ReentrantLock();
        long balance = 1_000;

        Account(String id) { this.id = id; }
    }

    record Snapshot(Map<String, Long> balances, long total) {
        Snapshot { balances = Map.copyOf(balances); }
    }

    public static void main(String[] args) {
        int[] sizes = {50, 5_000, 500_000};
        int[] rounds = {200_000, 2_000, 20};
        for (int k = 0; k < sizes.length; k++) {
            Account[] accounts = new Account[sizes[k]];
            for (int i = 0; i < accounts.length; i++) accounts[i] = new Account(String.format("acc-%06d", i));
            long total = 0;
            for (int i = 0; i < rounds[k]; i++) total += snapshot(accounts).total();   // a warm-up for the JIT compiler
            long t0 = System.nanoTime();
            for (int i = 0; i < rounds[k]; i++) total += snapshot(accounts).total();
            double micros = (System.nanoTime() - t0) / 1e3 / rounds[k];
            System.out.printf("%,7d accounts: one snapshot holds the locks for %,.1f microseconds%n", sizes[k], micros);
            if (total != 2L * rounds[k] * sizes[k] * 1_000) throw new AssertionError(total);
        }
    }

    static Snapshot snapshot(Account[] accounts) {
        for (Account a : accounts) a.lock.lock();
        try {
            Map<String, Long> copy = new HashMap<>();
            long total = 0;
            for (Account a : accounts) {
                copy.put(a.id, a.balance);
                total += a.balance;
            }
            return new Snapshot(copy, total);
        } finally {
            for (int i = accounts.length - 1; i >= 0; i--) accounts[i].lock.unlock();
        }
    }
}
