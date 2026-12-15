## conc-09 Concurrent collections

**Changed.** Six parts in place of four. The old section on `compute` is two parts: "The function in
compute runs with a lock on one bin" (with a new demo that measures the wait) and "Do not change the
map in the function". The old section on `ConcurrentModificationException` is two parts:
"ConcurrentModificationException is a check of the iterator" (now with a real race that stays silent)
and "A copy-on-write list for many loops and few writes" (with the cost of the copy; this part has no
box). The opening, the closing and the aside (`SynchronousQueue`) are gone. New: "Before you start",
six figures (the old lesson had one, drawn by hand), one demo, `analogy`, `in_your_world`, `mistake`.
The video stays at section index 0, and that part keeps its subject (three maps, the gap between
`get` and `put`, `merge`, the list of calls for one key).

**Validator.** `validate.py`: OK, 0 errors. `figshot.cjs`: 6 figures, 0 problems; light and dark PNG
files looked at. No helper for the kit.

**Lab and demo code.**

- New demo `SlowCompute` (Java and Kotlin): one thread runs a `compute` function of 120 ms for
  `acct-1`; four threads start 20 ms later (a read, a write to a different bin, a write to a different
  key in the same bin, a write to the same key) and print their times. The demo finds the key of the
  same bin with the hash formula of the JDK 25 source for a table of 16 bins.
- `FailFast` (Java and Kotlin): new case 5, two threads add 100,000 numbers each to one `ArrayList`;
  the line prints the size and the exception.
- `MapShootout`, `RecursiveUpdate`, `QueueMethods`, `BinCache`, `WebhookRegistry`, `Batcher` (stub
  and solution), `ConcurrentCollectionsTest`: not changed.
- Lab: the stub fails 6 of 8 (8 loader calls for one key, `ConcurrentModificationException`,
  `UnsupportedOperationException`); `solutionTest` passes 8 of 8 in two runs with `--rerun-tasks`.

**Measured** (test Mac, JDK 25.0.5).

- `MapShootout`, 3 runs: `HashMap.merge` kept 100,009, 100,027 and 99,900 of 800,000, with 1,000,
  1,002 and 1,761 keys, and threw `ConcurrentModificationException`; `get` then `put` kept 752,939,
  752,638 and 768,509; `merge` kept 800,000. Kotlin: 100,006 / 756,122 / 800,000. The old lesson gave
  100,008 to 200,410 and a loss of 2,232. This agrees with conc-03 (`put(get() + 1)` loses, `merge`
  keeps all).
- `SlowCompute`, 3 runs: read 0 ms (returned 500); write to a different bin 0 ms; write to `acct-60`
  in the same bin 101, 89, 94 ms; write to `acct-1` 101, 88, 94 ms; 550 at the end. Kotlin: 0, 2, 94,
  93 ms.
- `RecursiveUpdate`, 3 runs and Kotlin: `IllegalStateException: Recursive update`,
  `ConcurrentModificationException`, `fib(30) = 832040`.
- `FailFast`, 3 runs and Kotlin: the first four lines as in the lesson. Case 5, 6 runs: size 100,097
  to 117,846 of 200,000; five runs with no exception and one with `ArrayIndexOutOfBoundsException`.
  Kotlin: 116,210, none.
- `QueueMethods`, 3 runs: `offer(300 ms)` false after 311, 311, 302 ms; the other lines the same;
  capacity 2147483647. The Kotlin twin has no `offer(null)` line.
- Scratch `S9.java`, 3 runs: `put(k, null)` and `put(null, 1)` throw `NullPointerException`; a
  function that throws or returns `null` stores nothing; `putIfAbsent` null then 0; `replace` and
  `remove` with an expected value; `synchronizedMap` with `get` then `put` kept 797,294 to 797,595 of
  800,000; the table of futures: 1 lookup for 8 threads, done after 127 to 132 ms, a failed load
  leaves no key and the next call loads again; `DepositCounter` 80,000; 10,000 adds:
  `CopyOnWriteArrayList` 20 to 22 ms, `ArrayList` 0 ms; 100,000 adds: 975 to 993 ms and 2 to 3 ms;
  `size()` during 2,000,000 puts: 393,216, 1,219,366, 1,587,675, 2,000,000; `new
  LinkedBlockingQueue<>()` with a consumer of one ticket each millisecond grew to 41.2, 33.7 and 31.4
  million tickets in 1 s; `new ArrayBlockingQueue<>(1000)` held 1,000 at most (about 1,658 puts).
- Kotlin (scratch `K9.kt`, 3 runs): `getOrPut` on a `ConcurrentHashMap` with 8 threads and one new
  key ran the lookup 8 times; `computeIfAbsent` 1 time; the snippets compile and run.
- Sources read: `ConcurrentHashMap` (reads take no lock, iterators, `size` for estimation, no `null`,
  `compute` atomic and short, "must not modify", `IllegalStateException` if detectable), `ArrayList`
  (fail-fast, best-effort), `CopyOnWriteArrayList` (fresh copy, snapshot iterator), `BlockingQueue`
  (the table, `null` as the sign of `poll`), Kotlin `getOrPut` for `ConcurrentMap`.

**Removed (not measured or not needed).** "A write to an empty bin uses compare-and-set" and the two
locks of `LinkedBlockingQueue` (from the JDK source, not read again); `PriorityBlockingQueue`,
`DelayQueue`, `ConcurrentSkipListMap`, `CopyOnWriteArraySet`; the claim on the heap that fills;
"Kotlin picks the general `getOrPut` for a `MutableMap`"; the reference to a book section; the
`Examine` row of the queue table.

**Video lines now wrong** (`Conc09Chm.vtt`): "The plain HashMap kept about a quarter of the deposits"
(now about one eighth: 99,900 to 100,027 of 800,000); "It found 1,019 accounts" and "Nineteen accounts
that nobody opened" (now 1,000, 1,002 and 1,761); "lost 2,232 deposits" (now 31,491 to 47,362).

**Not tested.** Memory use of the queue with no capacity (the test ran 1 second). The copy-on-write
list under many threads. The tests of the copy cost and of the queue growth are scratch files, not
lab demos, so the learner cannot run them from the page. The lab was not done by a learner; 55
minutes is an estimate (1,560 words in the parts, five boxes of 3 minutes, lab 15, drill 4, six
questions, video 5).

**Parts and figures.**

1. One call of ConcurrentHashMap is atomic for its key. "A ConcurrentHashMap with get and then put
   kept 752,939 of 800,000 deposits, and merge kept all of them"
2. The function in compute runs with a lock on one bin. "A write to a different account in the same
   bin waited 101 ms, and a read waited 0 ms"
3. Do not change the map in the function. "The function calls computeIfAbsent on the same map, and
   the map throws"
4. ConcurrentModificationException is a check of the iterator. "Two threads lost 91,463 of 200,000
   adds, and no ConcurrentModificationException came"
5. A copy-on-write list for many loops and few writes (no box). "100,000 adds took 992 ms with a
   CopyOnWriteArrayList, and 3 ms with an ArrayList"
6. A BlockingQueue with a capacity moves work between threads. "In 1 second, the queue with no
   capacity grew to 41,155,688 tickets, and the queue with a capacity held 1,000"

## Figures, second pass

- Part 4, ConcurrentModificationException: chart to sequence. The part is about the check of the iterator in one thread. The race stays in the text and in the caption.
- Part 5, A copy-on-write list: chart to compare. The idea is the old array and the new array, and the table has the times.
- Part 6, A BlockingQueue with a capacity: chart to compare. The producer waits or does not wait.
