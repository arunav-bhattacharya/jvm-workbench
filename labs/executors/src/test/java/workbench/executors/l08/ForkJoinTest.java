package workbench.executors.l08;

import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;

import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.concurrent.BrokenBarrierException;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.CyclicBarrier;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.ForkJoinPool;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.TimeoutException;
import java.util.concurrent.atomic.AtomicInteger;
import java.util.function.Function;
import java.util.stream.Collectors;
import java.util.stream.IntStream;

import static org.assertj.core.api.Assertions.assertThat;

class ForkJoinTest {
    /** 2.9% plus 30 cents, rounded down: cheap CPU work. */
    private static final FeeModel CARD_FEE = amount -> amount * 29 / 1_000 + 30;

    /** More lookups than a parallel stream has threads: the workers of the common pool, and the caller. */
    private static final int LOOKUPS = ForkJoinPool.getCommonPoolParallelism() + 5;

    private final ForkJoinPool pool = new ForkJoinPool(4);
    private final AtomicInteger ids = new AtomicInteger();
    private final ExecutorService io = Executors.newFixedThreadPool(LOOKUPS, r -> {
        Thread t = new Thread(r, "stock-io-" + ids.incrementAndGet());
        t.setDaemon(true);
        return t;
    });

    @AfterEach
    void stop() {
        pool.shutdownNow();
        io.shutdownNow();
    }

    private static long[] ledger(int n) {
        long[] amounts = new long[n];
        for (int i = 0; i < n; i++) amounts[i] = 100 + (i * 7919L) % 250_000;   // 1.00 to 2,501.00
        return amounts;
    }

    private static long sequentialFees(long[] amounts) {
        long sum = 0;
        for (long a : amounts) sum += CARD_FEE.feeCents(a);
        return sum;
    }

    @Test
    @DisplayName("LedgerFees totals the fees of 2,000,000 entries exactly")
    void totalsALargeLedger() {
        long[] amounts = ledger(2_000_000);
        assertThat(pool.invoke(new LedgerFees(amounts, CARD_FEE, 10_000))).isEqualTo(sequentialFees(amounts));
    }

    @Test
    @DisplayName("LedgerFees handles empty, tiny and threshold-sized ledgers")
    void handlesEdgeSizes() {
        for (int n : new int[] {0, 1, 2, 999, 1_000, 1_001, 4_097}) {
            long[] amounts = ledger(n);
            assertThat(pool.invoke(new LedgerFees(amounts, CARD_FEE, 1_000))).as("n = " + n).isEqualTo(sequentialFees(amounts));
        }
    }

    @Test
    @DisplayName("LedgerFees runs its two halves at the same time")
    void runsHalvesInParallel() {
        // exactly two leaves of 1,000 entries; the first fee on each thread waits for a second thread to arrive.
        // That only works if one half is forked and the other is computed while it runs.
        CyclicBarrier twoHalves = new CyclicBarrier(2);
        Set<Thread> arrived = ConcurrentHashMap.newKeySet();
        FeeModel meeting = amount -> {
            if (arrived.add(Thread.currentThread())) {
                try {
                    twoHalves.await(5, TimeUnit.SECONDS);
                } catch (InterruptedException | BrokenBarrierException | TimeoutException e) {
                    throw new IllegalStateException("the two halves did not run at the same time", e);
                }
            }
            return CARD_FEE.feeCents(amount);
        };
        long[] amounts = ledger(2_000);
        assertThat(pool.invoke(new LedgerFees(amounts, meeting, 1_000))).isEqualTo(sequentialFees(amounts));
    }

    @Test
    @DisplayName("flaggedIds returns every flagged id, in the original order")
    void flaggedIdsKeepsEverythingInOrder() {
        List<Payment> payments = IntStream.range(0, 200_000)
                .mapToObj(i -> new Payment("pay-" + i, i % 7 == 0 ? 900_000 : 1_000))
                .toList();
        List<String> expected = payments.stream().filter(p -> p.amountCents() > 500_000).map(Payment::id).toList();
        for (int run = 0; run < 3; run++) {
            assertThat(ParallelPitfalls.flaggedIds(payments, 500_000)).as("run " + run).isEqualTo(expected);
        }
    }

    @Test
    @DisplayName("stockLevels runs the blocking lookups on the io executor, not the common pool")
    void stockLevelsUsesIo() {
        Set<String> threads = ConcurrentHashMap.newKeySet();
        StockLookup stock = product -> {
            threads.add(Thread.currentThread().getName());
            return product.length();
        };
        List<String> products = List.of("flour", "eggs", "butter", "milk", "sugar", "salt");

        Map<String, Integer> result = ParallelPitfalls.stockLevels(products, stock, io);

        assertThat(result).isEqualTo(products.stream().collect(Collectors.toMap(Function.identity(), String::length)));
        assertThat(threads).isNotEmpty().allMatch(name -> name.startsWith("stock-io-"), "runs on stock-io-* threads");
    }

    @Test
    @DisplayName("stockLevels runs all lookups at the same time, more than the common pool can run")
    void stockLevelsRunsAllAtOnce() {
        // each lookup waits until all of them run. A parallel stream has only the workers of the common pool
        // and the caller, which is 4 threads fewer than LOOKUPS, so it cannot pass this test on any machine.
        CyclicBarrier all = new CyclicBarrier(LOOKUPS);
        StockLookup stock = product -> {
            try {
                all.await(5, TimeUnit.SECONDS);
            } catch (InterruptedException | BrokenBarrierException | TimeoutException e) {
                throw new IllegalStateException("the lookups did not run at the same time", e);
            }
            return 12;
        };
        List<String> products = IntStream.range(0, LOOKUPS).mapToObj(i -> "product-" + i).toList();
        assertThat(ParallelPitfalls.stockLevels(products, stock, io)).hasSize(LOOKUPS).containsEntry("product-0", 12);
    }
}
