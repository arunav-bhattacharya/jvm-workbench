"""Lesson conc-13, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/conc13.py

Each number in this lesson comes from a run on the test Mac (Apple M2 Max, 12 cores, macOS 27.0.1,
OpenJDK 25.0.5). The runs are listed in brief/retrofit/conc-13.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, sequence, compare, figure, tw

lab = "labs/concurrency/src"
P = "java/workbench/concurrency/l13"
K = "kotlin/workbench/concurrency/l13"
read = lambda p: (ROOT / p).read_text()
demo = lambda name: f"./gradlew :concurrency:demo -Pmain=workbench.concurrency.l13.{name}"
def kt(name):
    """The Kotlin twin of a Java demo: Foo.kt with a top-level main, class FooKt."""
    return {"lang": "kotlin", "title": f"{name}.kt", "src": read(f"{lab}/demo/{K}/{name}.kt"),
            "run": demo(f"{name}Kt"), "file": f"{lab}/demo/{K}/{name}.kt"}
def jv(name):
    return {"lang": "java", "title": f"{name}.java", "src": read(f"{lab}/demo/{P}/{name}.java"),
            "run": demo(name), "file": f"{lab}/demo/{P}/{name}.java", "alt": kt(name)}
def pair(java, kotlin):
    """A Java fence and its Kotlin twin, side by side, as the validator expects."""
    return f"```java\n{java}\n```\n\n```kotlin\n{kotlin}\n```"
def fill(text, *pairs):
    """Put the code pairs into the text at [[1]], [[2]] and so on. The text is a plain string, so braces stay as they are."""
    for i, (j, k) in enumerate(pairs, 1):
        assert f"[[{i}]]" in text
        text = text.replace(f"[[{i}]]", pair(j, k))
    assert "[[" not in text
    return text

def bars_phone(rows, top, label, accent, ref):
    """Phone bars with a mark that crosses only the bars. The kit draws one line through all rows, and that
    line runs over the names when the mark is near the left edge."""
    valw = max(tw(r[2], "lbl num") for r in rows)
    span = 340 - 20 - valw - 12
    s = Svg(340, 26 + len(rows) * 46 + 4, label)
    xr = 10 + span * ref[0] / top
    s.text(max(tw(ref[1], "cap sm") / 2 + 4, min(xr, 340 - tw(ref[1], "cap sm") / 2 - 4)), 13, ref[1], "cap sm mute")
    for i, (name, val, txt, hue) in enumerate(rows):
        y = 26 + i * 46
        s.text(10, y + 15, name, "lbl", "start")
        s.rect(10, y + 20, max(2, span * val / top), 18, "bar " + ("acc" if i == accent else hue), rx=3)
        s.line(xr, y + 21, xr, y + 42, "ln-r")
        s.text(330, y + 34, txt, "lbl num", "end")
    return s.svg()

JCS = "https://github.com/openjdk/jcstress"
MAN = "https://docs.oracle.com/en/java/javase/25/docs/specs/man"

# ------------------------------------------------------------------ part 1: the stress test (the video)
S0 = fill("""Start many threads together, give each thread much work, and repeat the round. Then a race shows in the test.

A counter with `count++` loses updates when two threads run it together, because `count++` is three steps: read, add, write. This is the test that most people write for it:

[[1]]

`NaiveVsStress` runs this test 20 times on a counter with that bug. Then it runs a stress test 20 times on the same counter. On the test Mac (Apple M2 Max, 12 cores, JDK 25), one run printed:

```text
naive test  (2 threads x 1,000, no start line): failed 2 of 20 runs
stress test (8 threads x 100,000, start latch): failed 20 of 20 runs
```

The code and the bug are the same. In three runs of the demo, the usual test failed 0, 6 and 2 times of 20. The stress test failed 20 times of 20 in each run.

The usual test has a simple problem: its two threads rarely meet. A loop of 1,000 additions is short. The first thread can end before the second thread starts, and then the test ran on one thread at a time.

A stress test is a test that runs code on many threads together, many times, to make a race show. Four habits make one:

1. Hold each thread at a start line, and let all threads go together. Use a `CountDownLatch` of 1.
2. Use many threads. Eight threads have 28 pairs that can collide, and two threads have one pair.
3. Give each thread many operations, so that the threads overlap for most of the run.
4. Run many rounds, each with new state. One round is one sample of the timings that are possible.

[[2]]

Next action: run the box below, and write the number of failed runs that you expect for each test.""",
('''Counter c = new Counter();
Thread a = new Thread(() -> { for (int i = 0; i < 1_000; i++) c.hit(); });
Thread b = new Thread(() -> { for (int i = 0; i < 1_000; i++) c.hit(); });
a.start(); b.start();
a.join(); b.join();
assertThat(c.count).isEqualTo(2_000);''',
 '''val c = Counter()
val a = thread { repeat(1_000) { c.hit() } }
val b = thread { repeat(1_000) { c.hit() } }
a.join(); b.join()
assertThat(c.count).isEqualTo(2_000)'''),
('''CountDownLatch go = new CountDownLatch(1);
for (int t = 0; t < 8; t++) {
    threads[t] = new Thread(() -> {
        try { go.await(); } catch (InterruptedException e) { return; }   // the start line
        for (int i = 0; i < 100_000; i++) c.hit();
    });
    threads[t].start();
}
go.countDown();                                // all threads go together
for (Thread t : threads) t.join();''',
 '''val go = CountDownLatch(1)
val threads = List(8) {
    thread {
        go.await()                             // the start line
        repeat(100_000) { c.hit() }
    }
}
go.countDown()                                 // all threads go together
threads.forEach { it.join() }'''))

def overlap(stress):
    """Threads as bars on a time line, from left to right. stress: all threads leave one start line."""
    def draw(s, x, y):
        ends = (286, 294, 282, 300, 290, 278, 296, 288)
        for r, (a, w) in enumerate([(20, w - 20) for w in ends] if stress else ((20, 96), (136, 96))):
            s.text(x + 2, y + 30 + r * 17, str(r + 1), "cap sm", "start")
            s.rect(x + a, y + 19 + r * 17, w, 13, "bar mint" if stress else "bar sky", rx=3)
        if stress:
            s.text(x + 14, y + 10, "start line", "cap", "start")
            s.rect(x + 13, y + 15, 6, 140, "bar acc", rx=2)
        s.text(x + 14, y + 176, "100,000 adds each" if stress else "1,000 adds each", "cap", "start")
        s.text(x + 320, y + 176, "failed 20 of 20" if stress else "failed 2 of 20", "lbl num", "end")
    return draw

aria0 = ("Two panels with threads as bars, and time from left to right. In the usual test, thread 1 ends before thread 2 starts, and the test failed in 2 of 20 runs. "
         "In the stress test, the 8 threads leave one start line together and overlap for the full time, and the test failed in 20 of 20 runs.")
FIG0 = figure("In the usual test the threads rarely meet, and in the stress test they overlap",
              "One numbered bar for each thread, with time from left to right.",
              compare(aria0, 182, ("Usual test: 2 threads", overlap(False)), ("Stress test: 8 threads", overlap(True))),
              compare(aria0, 182, ("Usual test: 2 threads", overlap(False)), ("Stress test: 8 threads", overlap(True)), wide=False),
              "One run of `NaiveVsStress` on the test Mac. The bars are not measured times. In three runs, the usual test failed 0, 6 and 2 times of 20. Your numbers will be different.")

# ------------------------------------------------------------------ part 2: the invariant and the time limit
S1 = fill("""After all threads ended, check an invariant. An invariant is a fact that must be true for each possible timing. Do not check how long the work took.

A shop has a refund desk. A customer can get the money for one sale back in parts. The invariant: the refunds for one sale do not add up to more than the sale. This ledger checks the total, and then writes it, in two steps:

[[1]]

`RefundRace` tests this ledger in two ways, 20 rounds each. Then it tests a ledger that checks and writes in one `compute()` call. On the test Mac, one run printed:

```text
check-then-act, usual test  (2 threads x 1 refund of 6,000 cents): failed 1 of 20 rounds, most refunded: 12,000 of 10,000 cents
check-then-act, stress test (8 threads x 2,000 refunds of 1 cent): failed 20 of 20 rounds, most refunded: 16,000 of 10,000 cents
one compute(),  stress test (8 threads x 2,000 refunds of 1 cent): failed 0 of 20 rounds, most refunded: 10,000 of 10,000 cents
```

In the stress test, each of the 16,000 refunds was approved. The shop paid 160.00 for a sale of 100.00. Three runs gave the same three lines.

The lab has a small tool for this form of test, `Stress`. You give it the rounds, the threads, the calls for each thread, and three functions:

[[2]]

`join()` does two jobs here. It waits for the threads, and it makes their writes visible to the thread that checks the invariant.

Two rules keep these tests safe to run:

- Give each concurrency test a time limit, with `@Timeout` of JUnit. Then a deadlock fails the test after some seconds, and the build does not stop.
- Read a pass correctly. A pass means: this run did not find a failure. It does not mean that no failure is possible.

A stress test can show that a race is there. It cannot show that no race is there. So the design rules of this track stay more important than a test.

Next action: run the box below, and compare the three lines with your guess.""",
('''boolean refund(long cents) {
    long already = refunded.getOrDefault("sale-1", 0L);     // read
    if (already + cents > 10_000) return false;             // check
    writeAuditLine();                                       // a slow step
    refunded.put("sale-1", already + cents);                // act
    return true;
}''',
 '''fun refund(cents: Long): Boolean {
    val already = refunded.getOrDefault("sale-1", 0L)       // read
    if (already + cents > 10_000) return false              // check
    writeAuditLine()                                        // a slow step
    refunded["sale-1"] = already + cents                    // act
    return true
}'''),
('''record Round(RefundLedger ledger, AtomicLong approved) {}

int failed = Stress.failingRounds(20, 8, 2_000,
        () -> new Round(new RefundLedger(Map.of("pay-1", 10_000L)), new AtomicLong()),   // new state for each round
        r -> { if (r.ledger().refund("pay-1", 1)) r.approved().incrementAndGet(); },      // each thread, 2,000 times
        r -> r.approved().get() == 10_000 && r.ledger().refunded("pay-1") == 10_000);     // the invariant, after join()
assertThat(failed).isZero();''',
 '''class Round(val ledger: RefundLedger, val approved: AtomicLong)

val failed = Stress.failingRounds(20, 8, 2_000,
    { Round(RefundLedger(mapOf("pay-1" to 10_000L)), AtomicLong()) },                 // new state for each round
    { r -> if (r.ledger.refund("pay-1", 1)) r.approved.incrementAndGet() },           // each thread, 2,000 times
    { r -> r.approved.get() == 10_000L && r.ledger.refunded("pay-1") == 10_000L })    // the invariant, after join()
assertThat(failed).isZero()'''))

rows1 = [("Check, then act", 16_000, "16,000 cents", "sky"), ("One compute() call", 10_000, "10,000 cents", "mint")]
aria1 = ("Bars: the cents that a ledger refunded for one sale of 10,000 cents, when 8 threads each asked for 2,000 refunds of 1 cent. "
         "The ledger that checks and then acts refunded 16,000 cents. The ledger with one compute call refunded 10,000 cents.")
FIG1 = figure("Under the stress test, the check-then-act ledger refunded 16,000 cents for a sale of 10,000",
              "The cents refunded for one sale of 10,000 cents. Eight threads each asked for 2,000 refunds of 1 cent.",
              bars(rows1, 16_000, aria1, accent=0, ref=(10_000, "the sale: 10,000 cents")),
              bars_phone(rows1, 16_000, aria1, 0, (10_000, "the sale: 10,000 cents")),
              "`RefundRace` on the test Mac. Three runs gave these numbers in each of the 20 rounds. The usual test with 2 threads failed 1 of 20 rounds.")

# ------------------------------------------------------------------ part 3: sleep or latch
S2 = fill("""In a test, wait for the event, and not for a time. A `Thread.sleep` before an assertion is a guess.

Some work runs in the background, such as the record of a refund after the customer left the desk. The test must wait until the work is done. The fast way to write that is a sleep:

[[1]]

The sleep is a guess of how long the work takes. A guess that is too short makes the test fail with correct code. A test that passes or fails with no change of the code is a flaky test. A guess that is too long makes each run slow.

`SleepVsLatch` shows the two costs. A background thread records a refund in about 2 ms. One busy thread for each core keeps the computer busy, as on a build server.

One test sleeps 3 ms and then looks. The other test waits on a latch, for 5 seconds at most. Each test runs 100 times. On the test Mac, one run printed:

```text
busy threads: 12
sleep(3 ms), then assert: failed 1 of 100, in 405 ms
latch.await(5 s):         failed 0 of 100, in 215 ms
```

In three runs, the sleep test failed 1, 1 and 0 times of 100. That is the bad kind of test: it is red about one time in a hundred, and nobody can repeat the failure. With `-Pargs=10`, the sleep was 10 ms. The test then failed 0 times, and it took 1,381 ms. The latch test took 212 to 221 ms in each run, with 0 failures.

The fix is to wait for the event. The time limit stays, as a limit far above each real time:

[[2]]

The latch test is as fast as the code. On a slow computer, it waits longer and still passes. When it fails, the cause is clear: the event did not come in 10 seconds.

Next action: run the box below, and then run it with `-Pargs=10` at the end.""",
('''worker.submit(refund);
Thread.sleep(50);                                 // a guess
assertThat(ledger.status(refund.id())).isEqualTo(RECORDED);''',
 '''worker.submit(refund)
Thread.sleep(50)                                  // a guess
assertThat(ledger.status(refund.id)).isEqualTo(RECORDED)'''),
('''CountDownLatch recorded = new CountDownLatch(1);
ledger.onRecorded(id -> recorded.countDown());    // the event
worker.submit(refund);
assertThat(recorded.await(10, TimeUnit.SECONDS)).isTrue();
assertThat(ledger.status(refund.id())).isEqualTo(RECORDED);''',
 '''val recorded = CountDownLatch(1)
ledger.onRecorded { recorded.countDown() }        // the event
worker.submit(refund)
assertThat(recorded.await(10, TimeUnit.SECONDS)).isTrue()
assertThat(ledger.status(refund.id)).isEqualTo(RECORDED)'''))

rows2 = [("sleep(3 ms): 1 failed", 405, "405 ms", "sky"), ("sleep(10 ms): 0 failed", 1381, "1,381 ms", "stone"),
         ("latch: 0 failed", 215, "215 ms", "mint")]
aria2 = ("Bars: the time for 100 runs of a test that waits for a background thread. With a sleep of 3 ms: 405 ms, and 1 run failed. "
         "With a sleep of 10 ms: 1,381 ms, and 0 runs failed. With a latch: 215 ms, and 0 runs failed.")
FIG2 = figure("The latch test ran 100 times in 215 ms with no failure, and the longer sleep needed 1,381 ms",
              "The time for 100 runs of one test in milliseconds, and the runs that failed.",
              bars(rows2, 1381, aria2, accent=1), bars(rows2, 1381, aria2, accent=1, wide=False),
              "`SleepVsLatch` on the test Mac, with 12 busy threads. In three runs, the sleep of 3 ms failed 1, 1 and 0 times of 100. Your numbers will be different.")

# ------------------------------------------------------------------ part 4: hold a thread at a known point
S3 = fill("""Hold a thread at a known point with a latch. Then the test gives the same result in each run.

A stress test needs luck in each round. For some bugs, you can take the luck out. Give the code under test a fake part that waits on a latch. This fake bank service holds its caller:

[[1]]

The test waits on `inCall`. After that, it knows that one thread is in the call. It can then start a second caller, check what that caller does, and open `release`.

Sometimes the code has no place for a latch. Then look at the state of the threads again and again, with a time limit:

[[2]]

`LoadsOnce` uses the two tools. Eight callers ask a cache for the price of bread together, and a correct cache loads the price one time. The demo has a racy cache, which calls `get`, then the loader, then `put`. It also has a correct cache with `computeIfAbsent`.

Each cache gets two tests, 20 runs each. The sleep test starts the callers, sleeps 100 ms, and counts the loads. The held test keeps the first load in the loader until all eight callers wait. On the test Mac, one run printed:

```text
get then put,    sleep test: passed 19 of 20 runs, most loads in one run: 2
get then put,    held test : passed 0 of 20 runs, most loads in one run: 8
computeIfAbsent, sleep test: passed 20 of 20 runs, most loads in one run: 1
computeIfAbsent, held test : passed 20 of 20 runs, most loads in one run: 1
```

The sleep test let the racy cache pass in 19 of 20 runs. In three runs of the demo, it passed 19, 18 and 19 times. The held test failed the racy cache in each of its 60 runs, with 8 loads each time. The correct cache passed the two tests each time.

Next action: run the box below, and find the three numbered steps in `heldTest`.""",
('''class SlowBank implements Bank {
    final CountDownLatch inCall = new CountDownLatch(1);
    final CountDownLatch release = new CountDownLatch(1);

    @Override
    public Approval check(Payment p) throws InterruptedException {
        inCall.countDown();          // 1. tell the test: a thread is in the call
        release.await();             // 2. stay here until the test opens the latch
        return Approval.YES;
    }
}''',
 '''class SlowBank : Bank {
    val inCall = CountDownLatch(1)
    val release = CountDownLatch(1)

    override fun check(p: Payment): Approval {
        inCall.countDown()           // 1. tell the test: a thread is in the call
        release.await()              // 2. stay here until the test opens the latch
        return Approval.YES
    }
}'''),
('''long deadline = System.nanoTime() + TimeUnit.SECONDS.toNanos(5);
while (callers.stream().filter(t -> t.getState() == Thread.State.BLOCKED
        || t.getState() == Thread.State.WAITING).count() < 8) {
    if (System.nanoTime() > deadline) throw new AssertionError("the callers did not all wait");
    Thread.sleep(5);                 // look again, with a time limit
}''',
 '''val deadline = System.nanoTime() + TimeUnit.SECONDS.toNanos(5)
while (callers.count { it.state == Thread.State.BLOCKED || it.state == Thread.State.WAITING } < 8) {
    check(System.nanoTime() < deadline) { "the callers did not all wait" }
    Thread.sleep(5)                  // look again, with a time limit
}'''))

def held(wide):
    label = ("Three parties: the test, the eight callers, and the fake loader with a latch. The test starts the callers. The first caller goes into the loader, "
             "and the loader holds it. The test looks until all eight callers wait. Then it opens the latch, and it counts 8 loads for the racy cache.")
    return sequence(label, [("Test", "sky"), (("Eight callers", "8 callers"), "mint"), (("Fake loader", "Loader"), "stone")], [
        ("call", 0, 1, "starts them"),
        ("call", 1, 2, "the first load"),
        ("note", 2, "holds the caller", "acc", "latch closed"),
        ("call", 0, 1, "looks: all eight wait"),
        ("call", 0, 2, "opens the latch"),
        ("reply", 2, 0, "8 loads: the test fails"),
    ], wide)

FIG3 = figure("The test holds the first load until all callers wait, so the race comes in each run",
              "The held test of `LoadsOnce` on the racy cache, from the top down.",
              held(True), held(False),
              "One run of `LoadsOnce` on the test Mac: the held test failed the racy cache in 20 of 20 runs. The sleep test failed it in 1 of 20. In three runs, the sleep test failed it 1, 2 and 1 times.")

# ------------------------------------------------------------------ part 5: jcstress
S4 = """Use jcstress when a race needs millions of tries. jcstress is a test tool of the OpenJDK project. It runs one small test many millions of times, and it counts each result.

A jcstress test is a class with shared state (`@State`) and two or more `@Actor` methods that run at the same time. The actors write what they saw into a result object. `II_Result` holds two `int` fields. This test has two actors that add 1 to one refund counter:

```java solo
import org.openjdk.jcstress.annotations.*;
import org.openjdk.jcstress.infra.results.II_Result;
import static org.openjdk.jcstress.annotations.Expect.*;

@JCStressTest
@Outcome(id = "1, 2", expect = ACCEPTABLE, desc = "actor1 was first")
@Outcome(id = "2, 1", expect = ACCEPTABLE, desc = "actor2 was first")
@Outcome(id = "1, 1", expect = ACCEPTABLE_INTERESTING, desc = "the two actors read 0: one refund is lost")
@State
public class RefundCounterRace {
    int refunds;                                  // shared state, new for each sample

    @Actor
    public void actor1(II_Result r) { r.r1 = ++refunds; }

    @Actor
    public void actor2(II_Result r) { r.r2 = ++refunds; }
}
```

jcstress tests are Java classes, and an annotation processor makes the test code at build time. So this block has no Kotlin twin.

Each `@Outcome` gives one result and a label:

- `ACCEPTABLE` is a correct result.
- `ACCEPTABLE_INTERESTING` is a result that the test permits and wants you to see. That is usually the race.
- `FORBIDDEN` is a result that must not occur. One sample with it fails the test.

On the test Mac, with jcstress 0.16 and JDK 25, the run took 37 seconds. Its last table was:

```text
  RESULT        SAMPLES     FREQ       EXPECT  DESCRIPTION
    1, 1  1,399,170,833   43.80%  Interesting  the two actors read 0: one refund is lost
    1, 2    884,840,942   27.70%   Acceptable  actor1 was first
    2, 1    910,799,239   28.51%   Acceptable  actor2 was first
```

That is 3,194,811,014 samples, and the refund was lost in 43.80% of them. The usual test of the first part found the same bug in 2 of 20 runs.

Two more runs showed the labels at work. With an `AtomicInteger` and `incrementAndGet()`, jcstress printed `Interesting tests: No matches`. With `1, 1` marked `FORBIDDEN` in the racy class, it printed `[FAILED]` and `Observed forbidden state: 1, 1`.

The results change with the processor and with the load. An interesting result is permitted. It is not sure to show on your computer.

Next action: if you have Maven, do the box below. If not, read its last step and go on."""

rows4 = [("1, 1: one refund lost", 43.80, "43.80%", "sky"), ("1, 2: actor1 was first", 27.70, "27.70%", "stone"),
         ("2, 1: actor2 was first", 28.51, "28.51%", "stone")]
aria4 = ("Bars: the share of each result in 3,194,811,014 samples of a jcstress test with two actors that add 1 to a counter. "
         "The result 1, 1, in which one refund is lost: 43.80%. The result 1, 2: 27.70%. The result 2, 1: 28.51%.")
FIG4 = figure("In 3.19 billion samples, jcstress saw the lost refund in 43.80% of them",
              "The share of each result of `RefundCounterRace`, in percent of all samples.",
              bars(rows4, 100, aria4, accent=0), bars(rows4, 100, aria4, accent=0, wide=False),
              "One run of jcstress 0.16 on the test Mac with JDK 25, in 37 seconds. A second run of the same code gave 42.14% for `1, 1`. Your shares will be different.")

JCS_BOX = """mvn archetype:generate -DinteractiveMode=false -DarchetypeGroupId=org.openjdk.jcstress \\
    -DarchetypeArtifactId=jcstress-java-test-archetype -DgroupId=org.sample -DartifactId=test -Dversion=1.0
cd test
# 1. put RefundCounterRace.java into src/main/java/org/sample, with the line: package org.sample;
# 2. on JDK 23 or later, add this line to the maven-compiler-plugin <configuration> in pom.xml:
#    <compilerArgs><arg>-proc:full</arg></compilerArgs>
mvn clean verify
java -jar target/jcstress.jar -t RefundCounterRace"""

# ------------------------------------------------------------------ part 6: the thread dump
S5 = """When a program hangs, take a thread dump. A thread dump is a list of each thread with its name, its state and its stack. It answers the question: where is each thread now, and what does it wait for?

`jcmd <pid> Thread.print -l` prints one. `jcmd` is in the JDK, and it sends a command to a JVM that runs. The PID is the number of the process. With `-l`, each thread also has a list of the `java.util.concurrent` locks that it owns. Read the state line first:

- `RUNNABLE`: the thread runs, or it is ready to run.
- `BLOCKED (on object monitor)`: the thread waits to enter a `synchronized` block that a second thread holds.
- `WAITING (parking)`: the thread waits for a lock, a latch or a queue of `java.util.concurrent`.
- `WAITING (on object monitor)`: the thread is in `Object.wait()`.
- `TIMED_WAITING`: the thread waits with a time limit, or it sleeps.

`StuckTills` has a thread in each of these states. Its thread `till-0` takes a `ReentrantLock` and then makes a slow call. Three other tills wait for the lock. This is a part of a dump on the test Mac, with some lines left out:

```text
"till-0" #22 [28163] prio=5 os_prio=31 cpu=0.12ms elapsed=3.22s ...
   java.lang.Thread.State: TIMED_WAITING (sleeping)
    at java.lang.Thread.sleep(java.base@25.0.5.0.3/Thread.java:540)
    at workbench.concurrency.l13.StuckTills.slowCall(StuckTills.java:18)
    ...
   Locked ownable synchronizers:
    - <0x000000702048bbe8> (a java.util.concurrent.locks.ReentrantLock$NonfairSync)

"till-1" #23 [32771] prio=5 os_prio=31 cpu=0.16ms elapsed=3.02s ...
   java.lang.Thread.State: WAITING (parking)
    - parking to wait for  <0x000000702048bbe8> (a java.util.concurrent.locks.ReentrantLock$NonfairSync)
    ...
    at java.util.concurrent.locks.ReentrantLock.lock(java.base@25.0.5.0.3/ReentrantLock.java:323)
    at workbench.concurrency.l13.StuckTills.lambda$main$1(StuckTills.java:31)
```

Read it from the thread that waits:

1. `till-1` waits for the lock with the address `...bbe8`.
2. The same address is under `Locked ownable synchronizers` of `till-0`. So `till-0` owns the lock.
3. The stack of `till-0` shows the cause: it sleeps in `slowCall`, with the lock in its hand.

One dump is one photo. Take three dumps, some seconds apart. In three dumps on the test Mac, `till-1` had `cpu=0.16ms` each time, and its `elapsed` went from 3.02 s to 11.27 s. That thread is alive, and it does no work. The `cpu` of `busy-0` went from 2,812 ms to 11,066 ms. That thread is busy.

If the threads are in a deadlock, the end of the dump names the threads of the circle.

Next action: run the box below, and take three dumps while the demo is alive."""

def dump(wide):
    label = ("Diagram of one thread dump. Three threads, till-1, till-2 and till-3, are in the state WAITING (parking). Each one waits "
             "for the lock with the address that ends in bbe8. The thread till-0 owns that lock. It is in the state TIMED_WAITING, and it sleeps in slowCall.")
    if wide:
        s = Svg(700, 190, label)
        for i in range(3):
            y = 14 + i * 58
            s.card(20, y, 190, 46, f"till-{i + 1}", "sky", sub="WAITING (parking)")
            s.line(210, y + 23, 262, 81 + i * 14, "ln", head=True)
        s.card(270, 68, 170, 54, "lock <...bbe8>", "lilac", sub="a ReentrantLock")
        s.line(440, 95, 482, 95, "ln-b", head=True)
        s.card(490, 64, 196, 62, "till-0 owns the lock", "acc", sub="sleeps in slowCall")
        s.text(350, 150, "parking to wait for", "cap mute")
        s.text(582, 150, "Locked ownable synchronizers", "cap mute")
        return s.svg()
    s = Svg(340, 300, label)
    for i in range(3):
        s.card(10 + i * 110, 10, 100, 46, f"till-{i + 1}", "sky", sub="WAITING")
        s.line(60 + i * 110, 56, 120 + i * 50, 104, "ln", head=True)
    s.card(70, 112, 200, 50, "lock <...bbe8>", "lilac", sub="a ReentrantLock")
    s.text(170, 184, "Locked ownable synchronizers", "cap sm mute")
    s.line(170, 190, 170, 212, "ln-b", head=True)
    s.card(50, 220, 240, 56, "till-0 owns the lock", "acc", sub="sleeps in slowCall")
    return s.svg()

FIG5 = figure("Three tills wait for one lock, and its owner sleeps in a slow call",
              "What one thread dump of `StuckTills` says: the thread that waits, the lock, and the thread that owns the lock.",
              dump(True), dump(False),
              "A dump with `jcmd <pid> Thread.print -l` on the test Mac, JDK 25. The address `<0x000000702048bbe8>` is in the stack of each till that waits, and in the lock list of `till-0`.")

# ------------------------------------------------------------------ part 7: JFR
S6 = """When a program is slow and not stuck, make a JFR recording. A dump shows one moment. A recording shows which threads waited in a period of time, and for how long.

Java Flight Recorder (JFR) is in the JDK. It records events of the JVM into a file, and the `jfr` tool reads the file. Three event types show the waits of threads:

- `jdk.JavaMonitorEnter`: a thread waited to enter a `synchronized` block.
- `jdk.JavaMonitorWait`: a thread was in `Object.wait()`.
- `jdk.ThreadPark`: a thread waited for a lock or a different tool of `java.util.concurrent`.

```bash
jcmd <pid> JFR.start duration=60s filename=locks.jfr   # record a JVM that runs
jfr summary locks.jfr                                  # the number of events of each type
jfr print --events jdk.JavaMonitorEnter locks.jfr      # each wait for a monitor
```

`JfrContention` starts a recording from its own code. Six threads then work for one second. Three of them share a `synchronized` block, and three share a `ReentrantLock`. Each thread holds its lock for 3 ms at a time. The demo records each wait of more than 1 ms. On the test Mac, one run printed:

```text
JavaMonitorEnter on java.lang.Object                                       3 events,   1996 ms waiting
ThreadPark on java.util.concurrent.locks.ReentrantLock$NonfairSync       332 events,   1680 ms waiting
```

The `ReentrantLock` gave 332 short waits. The monitor gave 3 waits, and they add up to almost 2 seconds. `jfr print` showed the longest one:

```text
jdk.JavaMonitorEnter {
  duration = 997 ms
  monitorClass = java.lang.Object (classLoader = bootstrap)
  previousOwner = "ledger-2" (javaThreadId = 27)
  eventThread = "ledger-4" (javaThreadId = 29)
  ...
}
```

`ledger-4` waited 997 ms of the one second. The owner before it was `ledger-2`. The third thread, `ledger-0`, waited 937 ms. So `ledger-2` gave the monitor back and took it again, for almost the full second. A `synchronized` block has no fair order. This is starvation, with numbers.

In three runs, the monitor had 2, 5 and 3 events with 1,995 to 1,997 ms. The lock had 332 or 333 events with 1,680 to 1,691 ms.

A single dump of this program shows two `BLOCKED` threads, and no more. The recording shows which thread waited, for how long, and after which thread.

One limit: the recording of the test Mac has no event type for a deadlock. For a deadlock, take a thread dump.

Next action: run the box below, and then read the file with the `jfr` tool."""

rows6 = [("ledger-4, monitor", 997, "997 ms", "sky"), ("ledger-0, monitor", 937, "937 ms", "sky"), ("ReentrantLock, mean wait", 5, "5 ms", "mint")]
aria6 = ("Bars on a scale of one second. At the monitor, the thread ledger-4 waited 997 milliseconds in one wait, and ledger-0 waited 937 milliseconds. "
         "A wait for the ReentrantLock took about 5 milliseconds.")
FIG6 = figure("Two threads waited for the monitor for almost the full second",
              "The time of one wait, in milliseconds. The dashed mark is the end of the recording.",
              bars(rows6, 1000, aria6, accent=0, ref=(1000, "one second")), bars(rows6, 1000, aria6, accent=0, wide=False, ref=(1000, "one second")),
              "One run of `JfrContention` on the test Mac. The monitor had 3 waits with a total of 1,996 ms. The `ReentrantLock` had 332 waits with a total of 1,680 ms: about 5 ms for each one. A busy computer can give more and shorter waits.")

# ------------------------------------------------------------------ code of the other blocks
J_W0 = """@Test
void loadsOnce() throws Exception {
    AtomicInteger loads = new AtomicInteger();
    PriceCache cache = new PriceCache(item -> { loads.incrementAndGet(); return 250L; });
    for (int i = 0; i < 8; i++) new Thread(() -> cache.priceOf("bread")).start();
    Thread.sleep(100);                                   // a guess: the callers ended
    assertThat(loads.get()).isEqualTo(1);
}"""
K_W0 = """@Test
fun `loads once`() {
    val loads = AtomicInteger()
    val cache = PriceCache { loads.incrementAndGet(); 250L }
    repeat(8) { thread { cache.priceOf("bread") } }
    Thread.sleep(100)                                    // a guess: the callers ended
    assertThat(loads.get()).isEqualTo(1)
}"""
J_W1 = """@Test
@Timeout(10)
void loadsOnceWhileTheOthersWait() throws Exception {
    AtomicInteger loads = new AtomicInteger();
    CountDownLatch inLoader = new CountDownLatch(1), release = new CountDownLatch(1);
    PriceCache cache = new PriceCache(item -> {
        loads.incrementAndGet();
        inLoader.countDown();                              // 1. a caller is in the loader
        try { release.await(); }                           //    and it stays there
        catch (InterruptedException e) { Thread.currentThread().interrupt(); }
        return 250L;
    });
    List<Thread> callers = new ArrayList<>();
    for (int i = 0; i < 8; i++) {
        Thread t = new Thread(() -> cache.priceOf("bread"));
        t.start();
        callers.add(t);
    }
    assertThat(inLoader.await(5, TimeUnit.SECONDS)).isTrue();
    awaitParked(callers, 8);                               // 2. all 8 callers wait
    release.countDown();                                   // 3. let the load end
    for (Thread t : callers) t.join();
    assertThat(loads.get()).isEqualTo(1);                  // 4. one load for eight callers
}"""
K_W1 = """@Test
@Timeout(10)
fun `loads once while the others wait`() {
    val loads = AtomicInteger()
    val inLoader = CountDownLatch(1)
    val release = CountDownLatch(1)
    val cache = PriceCache {
        loads.incrementAndGet()
        inLoader.countDown()                               // 1. a caller is in the loader
        release.await()                                    //    and it stays there
        250L
    }
    val callers = List(8) { thread { cache.priceOf("bread") } }
    assertThat(inLoader.await(5, TimeUnit.SECONDS)).isTrue()
    awaitParked(callers, 8)                                // 2. all 8 callers wait
    release.countDown()                                    // 3. let the load end
    callers.forEach { it.join() }
    assertThat(loads.get()).isEqualTo(1)                   // 4. one load for eight callers
}"""
J_CMP = """@RepeatedTest(5)                                   // a race test is a sample: take more than one
@Timeout(10)                                       // a deadlock fails the test after 10 seconds
void noRefundIsLost() throws Exception {
    RefundLedger ledger = new RefundLedger(Map.of("pay-1", 10_000L));
    AtomicLong approved = new AtomicLong();
    CountDownLatch go = new CountDownLatch(1);
    List<Thread> threads = new ArrayList<>();
    for (int t = 0; t < 8; t++) {
        Thread th = new Thread(() -> {
            try { go.await(); } catch (InterruptedException e) { return; }
            for (int i = 0; i < 2_000; i++) if (ledger.refund("pay-1", 1)) approved.incrementAndGet();
        });
        th.start();
        threads.add(th);
    }
    go.countDown();                                // all threads start together
    for (Thread th : threads) th.join();
    assertThat(approved.get()).isEqualTo(10_000);  // an invariant, not a time
    assertThat(ledger.refunded("pay-1")).isEqualTo(10_000);
}"""
K_CMP = """@RepeatedTest(5)                                   // a race test is a sample: take more than one
@Timeout(10)                                       // a deadlock fails the test after 10 seconds
fun `no refund is lost`() {
    val ledger = RefundLedger(mapOf("pay-1" to 10_000L))
    val approved = AtomicLong()
    val go = CountDownLatch(1)
    val threads = List(8) {
        thread {
            go.await()
            repeat(2_000) { if (ledger.refund("pay-1", 1)) approved.incrementAndGet() }
        }
    }
    go.countDown()                                 // all threads start together
    threads.forEach { it.join() }
    assertThat(approved.get()).isEqualTo(10_000L)  // an invariant, not a time
    assertThat(ledger.refunded("pay-1")).isEqualTo(10_000L)
}"""
J_DRILL = """@Test
@Timeout(10)
void countsEachIncrement() throws Exception {
    Counter counter = new Counter();
    CountDownLatch go = new CountDownLatch(1);
    List<Thread> threads = new ArrayList<>();
    for (int t = 0; t < 8; t++) {
        Thread th = new Thread(() -> {
            try { go.await(); } catch (InterruptedException e) { return; }
            for (int i = 0; i < 50_000; i++) counter.increment();
        });
        th.start();
        threads.add(th);
    }
    go.countDown();
    for (Thread th : threads) th.join();
    assertThat(counter.total()).isEqualTo(8 * 50_000);
}"""
K_DRILL = """@Test
@Timeout(10)
fun `counts each increment of 8 threads`() {
    val counter = Counter()
    val go = CountDownLatch(1)
    val threads = List(8) { thread { go.await(); repeat(50_000) { counter.increment() } } }
    go.countDown()
    threads.forEach { it.join() }
    assertThat(counter.total()).isEqualTo(8 * 50_000)
}"""

# ------------------------------------------------------------------ the record
L = {
 "id": "conc-13",
 "format": 2,
 "title": "Testing and debugging concurrent code",
 "minutes": 75,
 "goal": "By the end, you can write a stress test that finds a race in each run. You can replace a sleep in a test with a latch. You can read the results of jcstress. You can find a stuck thread with thread dumps, and a slow lock with a JFR recording.",
 "before": [
  {"id": "conc-03", "idea": "`count++` is three steps, and two threads that run it together lose updates."},
  {"id": "conc-10", "idea": "A `CountDownLatch` of 1 is a start gate, and `await` with a time limit returns `false` when the time is over."},
  {"id": "conc-06", "idea": "`jcmd <pid> Thread.print` prints the state and the stack of each thread."}
 ],
 "warmup": {
  "q": "A counter loses updates when two threads call `hit()` together. A test starts 2 threads, each calls `hit()` 1,000 times, and then the test checks the total. You run the test 20 times. In how many runs does it fail?",
  "options": ["In all 20 runs, because the bug is there", "In about 10 runs", "In 0 to 6 runs", "In no run of any series, because `join()` hides the bug"],
  "answer": 2,
  "why": "On the test Mac, `NaiveVsStress` ran this test 20 times in each of three runs, and it failed 0, 6 and 2 times. The two threads rarely overlap, because the first one can end before the second one starts. A stress test with 8 threads, 100,000 calls each and a start latch failed 20 times of 20."
 },
 "sections": [
  {"h": "A stress test makes the test threads collide", "body": S0, "figure": FIG0,
   "try": {"title": "One bug, two tests", "minutes": 3,
    "steps": ["Read `naiveRound` and `stressRound` in `NaiveVsStress`.",
              "Write the number of failed runs of 20 that you expect for each test.",
              "Run the command of the box from the `labs` folder, three times."],
    "code": jv("NaiveVsStress"),
    "expect": "The usual test fails in few runs, and the number changes: 0, 6 and 2 of 20 in three runs on the test Mac. The stress test fails 20 of 20 in each run. Your numbers for the usual test will be different."}},
  {"h": "Check an invariant after join(), and give the test a time limit", "body": S1, "figure": FIG1,
   "try": {"title": "Refund more than the sale", "minutes": 3,
    "steps": ["Read the classes `CheckThenAct` and `OneStep` in `RefundRace`.",
              "Write the largest refund total that you expect in each of the three tests.",
              "Run the command of the box."],
    "code": jv("RefundRace"),
    "expect": "The stress test fails the check-then-act ledger in 20 of 20 rounds, with 16,000 cents for a sale of 10,000. The ledger with one `compute()` call gives 10,000 in each round. The usual test fails 0 or 1 of 20 rounds: 1 in three Java runs and 0 in the Kotlin run on the test Mac."}},
  {"h": "Wait for the event, not for a time", "body": S2, "figure": FIG2,
   "try": {"title": "A sleep or a latch", "minutes": 3,
    "steps": ["Read the two loops in `SleepVsLatch`.",
              "Run the command of the box three times, and write the failures of the sleep test.",
              "Run it with `-Pargs=10` at the end, and compare the times."],
    "code": jv("SleepVsLatch"),
    "expect": "The sleep of 3 ms fails 0 or 1 times of 100 and takes about 400 to 520 ms. The sleep of 10 ms fails 0 times and takes about 1,380 ms. The latch fails 0 times and takes about 215 ms. These are the numbers of the test Mac with 12 busy threads. Your numbers will be different."}},
  {"h": "Hold a thread at a known point with a latch", "body": S3, "figure": FIG3,
   "try": {"title": "A test that cannot be lucky", "minutes": 4,
    "steps": ["Read `sleepTest` and `heldTest` in `LoadsOnce`.",
              "Write the number of loads that you expect from the held test for each cache.",
              "Run the command of the box."],
    "code": jv("LoadsOnce"),
    "expect": "The sleep test lets the racy cache pass in most runs: 19, 18 and 19 of 20 on the test Mac. The held test fails the racy cache in 20 of 20 runs, with 8 loads. The cache with `computeIfAbsent` passes the two tests in 20 of 20 runs, with 1 load."}},
  {"h": "Let jcstress run one small test millions of times", "body": S4, "figure": FIG4,
   "refs": [{"title": "jcstress (README: the archetype, how to run)", "url": JCS, "kind": "docs"},
            {"title": "jcstress samples", "url": f"{JCS}/tree/master/jcstress-samples", "kind": "read"}],
   "try": {"title": "Run a jcstress test (optional: needs Maven and a network)", "minutes": 8,
    "steps": ["In a folder outside the labs, run the first command of the box. Maven makes a project in the folder `test`.",
              "Do the two steps in the comments of the box. Without the `-proc:full` line, the run ends with a `NullPointerException` on JDK 25.",
              "Run the last two commands. The run keeps each core busy.",
              "Find the line for the result `1, 1` in the last table."],
    "code": {"lang": "bash", "title": "terminal", "src": JCS_BOX, "run": ""},
    "expect": "The last table gives `1, 2` and `2, 1` as `Acceptable` and `1, 1` as `Interesting`, with a large share of the samples. On the test Mac, the run took 37 seconds, and `1, 1` had 43.80% of 3,194,811,014 samples. Your share will be different."}},
  {"h": "A thread dump shows what each thread waits for", "body": S5, "figure": FIG5,
   "refs": [{"title": "The jcmd command (JDK 25)", "url": f"{MAN}/jcmd.html", "kind": "docs"}],
   "try": {"title": "Take three dumps", "minutes": 5,
    "steps": ["Run the command of the box. The demo prints its PID and stays alive for 60 seconds.",
              "In a second terminal, run `jcmd <pid> Thread.print -l` with that PID.",
              "Find `till-1`, and then find the address of its lock in the list of `till-0`.",
              "Take two more dumps, and compare `cpu=` and `elapsed=` of `till-1` and of `busy-0`."],
    "code": jv("StuckTills"),
    "expect": "`till-1`, `till-2` and `till-3` are `WAITING (parking)` for one address, and that address is under `Locked ownable synchronizers` of `till-0`. `clerk-1` is `BLOCKED (on object monitor)`, and `idle-0` is `WAITING (on object monitor)`. On the test Mac, the `cpu` of `till-1` stayed at 0.16 ms in three dumps. The `cpu` of `busy-0` grew from 2,812 ms to 11,066 ms."}},
  {"h": "A JFR recording shows who waited, and for how long", "body": S6, "figure": FIG6,
   "refs": [{"title": "The jfr command (JDK 25)", "url": f"{MAN}/jfr.html", "kind": "docs"}],
   "try": {"title": "Record the waits for two locks", "minutes": 4,
    "steps": ["Read `JfrContention`, and write the number of events that you expect for each lock.",
              "Run the command of the box. The last line gives the path of the recording.",
              "Run `jfr summary <file>` with that path.",
              "Run `jfr print --events jdk.JavaMonitorEnter <file>`, and find `duration` and `previousOwner`."],
    "code": jv("JfrContention"),
    "expect": "The `ReentrantLock` line has about 330 events with about 1,680 ms. The monitor line has few events, 2 to 5 on the test Mac, with almost 2,000 ms. `jfr print` shows one event for each wait, with `duration`, `monitorClass`, `previousOwner` and `eventThread`. A busy computer can give more and shorter events."}}
 ],
 "analogy": "A shop tests its refund desk on a quiet Tuesday. One customer comes at a time, and the clerk makes no mistake. The mistake needs the first morning of a sale, when a crowd waits at the door and all people run to the desk together. A stress test is that morning. The start latch is the door, the threads are the crowd, and the invariant is the till that must balance in the evening. The picture breaks at one point: a real crowd comes one time, and the test repeats its morning for each round.",
 "in_your_world": "Search your tests for `Thread.sleep(`. Each one is a guess about time: replace it with a latch, or with a loop that looks again until a time limit. Look at the concurrency tests that are green for months, and count their threads and their rounds. When a service hangs in production, take three thread dumps before a restart, because the restart deletes the evidence. When a service is slow under load, a JFR recording of one minute shows the locks that threads wait for.",
 "mistake": "The usual mistake is to read a green test as a proof. A test with two threads and little work can pass for a year, because its threads do not overlap. The sign is a bug that shows only under load, in code that has a passing concurrency test. Make the threads start together, use more threads and more work, repeat the round, and check an invariant. Then read a pass as: not found in this run.",
 "compare": {
  "title": "One stress test in Java and in Kotlin",
  "java": {"title": "Java (JUnit)", "src": J_CMP},
  "kotlin": {"title": "Kotlin (JUnit)", "src": K_CMP},
  "note": "JUnit, AssertJ and the latch are the same library calls in the two languages. Kotlin has less text around them. `thread { }` starts a thread in one line, and `List(8) { ... }` collects the threads. Kotlin has no checked exceptions, so `go.await()` needs no `try` block. A Kotlin test name in backticks can be a full sentence. The two tests ran on the test Mac against the solution of the lab, and they passed."
 },
 "worked": {
  "title": "Change a test with a sleep into a test with a known timing",
  "steps": [
   {"say": "A cache keeps the answer of a slow price service, so the service gets one call for each item. This test wants to show that `PriceCache` loads the price of bread one time when eight callers ask together. Before you read on: what does this test check?",
    "code": J_W0, "lang": "java", "alt_code": K_W0, "alt_lang": "kotlin"},
   {"say": "It checks the scheduler more than the cache. The loader is fast, so the callers rarely overlap, and a racy cache with `get` and then `put` passes too. In `LoadsOnce`, this test let the racy cache pass in 19 of 20 runs. The fix is to control the timing: hold the first load until all callers wait.", "code": "", "lang": ""},
   {"say": "This is the test with the four numbered steps. The loader waits on a latch. `awaitParked` is the loop of the part about known points. It looks at the thread states until all eight callers are `BLOCKED` or `WAITING`, for 5 seconds at most.",
    "code": J_W1, "lang": "java", "alt_code": K_W1, "alt_lang": "kotlin"},
   {"say": "Why does this test fail the racy cache in each run? With `get` and then `put`, each caller finds no price and enters the loader. All eight wait on `release`, so step 2 is true, and the count is 8. With `computeIfAbsent`, one caller is in the loader, and seven are `BLOCKED` at the map. The count is 1. In `LoadsOnce`, the result was 8 loads in 20 of 20 runs.", "code": "", "lang": ""}
  ]
 },
 "lab": {
  "title": "A stress tool that finds races, and a refund race to fix",
  "minutes": 15,
  "files": [f"{lab}/main/{P}/Stress.java", f"{lab}/main/{P}/RefundLedger.java"],
  "run": "./gradlew :concurrency:test --tests 'workbench.concurrency.l13.*'",
  "steps": [
   "Read `Stress` and `RefundLedger`, and run the tests. On the test Mac, six of the seven tests failed.",
   "Write the rounds of `Stress.failingRounds`. Each round calls `setup`, and starts the threads behind a `ready` latch and a `go` latch.",
   "In each round, wait on `ready`, open `go`, join each thread, and test the invariant. Return the number of failed rounds.",
   "Fix `RefundLedger.refund`: do the check and the write in one `refunded.compute(...)` call, and call `writeAuditLine()` after it.",
   "Run the tests three times, and write the result of each run."
  ],
  "hints": [
   "Each thread counts down `ready`, waits on `go`, and then calls the actor `perThread` times. Make the threads daemon threads, so that a stuck actor does not keep the JVM alive.",
   "The ledger test of the stub fails with `expected: 10000L but was: 16000L`. In `compute`, return `already` with no change to refuse a refund. It can be `null`.",
   "A lambda cannot write to a local variable. Keep the decision in a `boolean[1]` or in an `AtomicBoolean`, and write the audit line only for an approved refund."
  ],
  "done_when": "All seven tests in `ConcurrencyTestingTest` pass in three runs in sequence."
 },
 "drill": {
  "title": "Write a stress test from memory",
  "minutes": 5,
  "prompt": "Close this page. Write a JUnit test for a `Counter` with `increment()` and `total()`. The test checks that no count is lost when 8 threads each call `increment()` 50,000 times. Then compare with the answer: do the threads start together, does a deadlock fail the test, and is your assertion an invariant?",
  "answer": {"lang": "java", "src": J_DRILL, "alt": {"lang": "kotlin", "title": "Kotlin", "src": K_DRILL}}
 },
 "recap": [
  "A stress test makes threads overlap: a start latch, many threads, many operations, and many rounds with new state.",
  "Check an invariant after `join()`, and give each concurrency test a time limit. A pass means: not found in this run.",
  "Replace `Thread.sleep` in a test with a latch, or with a loop that looks again until a time limit.",
  "A fake part that waits on a latch holds a thread at a known point, and the test needs no luck.",
  "jcstress runs a small test millions of times. One sample with a `FORBIDDEN` result fails the test.",
  "Three thread dumps show a stuck thread. A JFR recording shows which thread waited, for how long, and after which thread."
 ],
 "quiz": [
  {"q": "Which change makes a test most probable to find a lost update in a counter?",
   "options": ["A `Thread.sleep(10)` before the assertion", "The option `-Xint`, so that the JIT compiler is off", "The first place in the test suite", "A start latch for 8 threads, many operations for each thread, and many rounds"],
   "answer": 3,
   "why": "A lost update needs threads that run the same code at the same moment. The latch starts them together, many operations keep them in overlap, and many rounds take many samples. In `NaiveVsStress`, such a test failed 20 of 20 runs, and the test with 2 threads failed 0 to 6."},
  {"q": "A test runs `worker.submit(r); Thread.sleep(50); assertTrue(ledger.isRecorded(r));`. On the build server, it fails about one time in 50 runs. What is the best fix?",
   "options": ["A sleep of 500 ms", "A latch for the recorded event with a time limit of 10 seconds, and then the assertion", "A rule that runs a failed test two more times", "No run of this test on the build server"],
   "answer": 1,
   "why": "The test guesses the time of the work. A latch waits for the event, so the test is as fast as the code and still passes on a slow computer. A longer sleep is slower and stays a guess. In `SleepVsLatch`, 100 runs with a sleep of 10 ms took 1,381 ms, and the latch took 215 ms."},
  {"q": "A jcstress run shows the result `1, 1` with the label `Interesting`, in 4% of the samples. What does that mean?",
   "options": ["The test permits the result and marks it for you, and it occurred in 4% of the samples", "The test failed", "jcstress was not able to decide", "The result occurs only on ARM processors"],
   "answer": 0,
   "why": "`ACCEPTABLE_INTERESTING` is a permitted result that the author wants you to see, usually the race. Only a `FORBIDDEN` result fails a test. On the test Mac, the same class with `FORBIDDEN` printed `[FAILED]`. The share changes with the computer and the load."},
  {"q": "Three thread dumps, 5 seconds apart, each show 30 threads in `WAITING (parking)`. Each one has the line `parking to wait for <0x...> (a java.util.concurrent.locks.ReentrantLock$NonfairSync)`. What do you look for next?",
   "options": ["The log of the garbage collector", "A restart, to see if it occurs again", "The thread that owns that lock: the address under `Locked ownable synchronizers` in a dump with `-l`", "No more: a `WAITING` thread does no harm"],
   "answer": 2,
   "why": "A thread that waits for a `ReentrantLock` is parked, so its state is `WAITING` and not `BLOCKED`. Three dumps with the same stacks show stuck threads. The stack of the owner gives the cause: a slow call with the lock, or a path with no `unlock()`. In `StuckTills`, the owner slept in `slowCall`.",
   "from": "conc-07"},
  {"q": "A service is slow under load, and it has no deadlock. Which tool shows the monitors that threads waited for, the time of each wait, and the owner before?",
   "options": ["One `jcmd <pid> Thread.print`", "`ThreadMXBean.findDeadlockedThreads()`", "The log of the garbage collector", "A JFR recording with `jdk.JavaMonitorEnter` events"],
   "answer": 3,
   "why": "A `jdk.JavaMonitorEnter` event has `monitorClass`, `duration` and `previousOwner`, for each wait in the full recording. In `JfrContention`, one event showed a wait of 997 ms after the owner `ledger-2`. A dump shows one moment, and the deadlock check finds only circles."}
 ],
 "flashcards": [
  {"front": "Why does a stress test hold its threads behind a start latch?", "back": "So that all threads start at the same moment and overlap. Without it, the first thread can end before the last one starts."},
  {"front": "Why does each concurrency test need `@Timeout`?", "back": "A deadlock then fails the test after some seconds, and the build does not hang."},
  {"front": "What is wrong with `Thread.sleep(50)` before an assertion?", "back": "It is a guess about time: sometimes too short, and slow in each run. Wait for the event with a latch and a time limit."},
  {"front": "What does a green stress test tell you?", "back": "This run found no failure. It does not tell you that no race is possible."},
  {"front": "jcstress: what do `ACCEPTABLE_INTERESTING` and `FORBIDDEN` mean?", "back": "Interesting: permitted, and marked for you to see. Forbidden: one sample with this result fails the test."},
  {"front": "How do thread dumps show a stuck thread?", "back": "Take three dumps, some seconds apart. A stuck thread has the same stack and the same `cpu=` value in each dump."},
  {"front": "Which JFR events show threads that wait for locks?", "back": "`jdk.JavaMonitorEnter` for `synchronized`, `jdk.JavaMonitorWait` for `Object.wait()`, and `jdk.ThreadPark` for `java.util.concurrent` locks."}
 ],
 "terms": [
  {"term": "Stress test", "plain": "A test that runs code on many threads together, many times, to make a race show."},
  {"term": "Invariant", "plain": "A fact that must be true for each timing, such as: the refunds do not add up to more than the sale."},
  {"term": "Flaky test", "plain": "A test that passes or fails with no change of the code, frequently because it guesses a time."},
  {"term": "jcstress", "plain": "The OpenJDK test tool that runs a small concurrent test millions of times and counts each result."},
  {"term": "Outcome", "plain": "One possible result of a jcstress test, with the label acceptable, interesting or forbidden."},
  {"term": "Thread dump", "plain": "A list of each thread with its state and its stack, from `jcmd <pid> Thread.print`."},
  {"term": "JFR", "plain": "Java Flight Recorder: a recorder of JVM events in the JDK. The `jfr` tool reads its files."}
 ],
 "explain_back": {
  "prompt": "A friend says: \"Our concurrency test is green for months, so the class is thread-safe.\" Explain what a green stress test tells you and what it does not tell you. Say what you check in the test.",
  "answer": "A green run tells me that this run found no bad timing. It does not tell me that no bad timing is possible, because a race changes with the timing, the computer and the load. I check that the test makes threads collide: a start latch, many threads, much work for each thread, and many rounds with new state. I check that it asserts an invariant and not a time, and that it has a time limit for a deadlock. Then I read the class again with the rules of this track: which state is shared, and which lock or atomic guards each action of two steps."
 },
 "deeper": {
  "minutes": 10,
  "body": f"jcstress has more annotations than actors and outcomes. Its jar has `@Arbiter`, `@Signal` and `Mode`. The [samples]({JCS}/tree/master/jcstress-samples) show their use: each sample is one small class, and its comments give the results that its authors saw.\n\nThe archetype of this lesson made a project for jcstress 0.16 and Java 8. On JDK 23 and later, `javac` does not run an annotation processor from the class path by default. So the first build on the test Mac made a jar with no test list, and the run ended with a `NullPointerException` in `TestList.getTests`. The compiler option `-proc:full` fixed it.\n\nA thread dump also comes as data. `jcmd <pid> Thread.dump_to_file -format=json <file>` writes JSON. On the JDK 25 of the test Mac, the entry of `till-1` had the state `WAITING` and a `parkBlocker`. The `parkBlocker` gave the lock and its `owner`, which was the id of `till-0`. The entry of `clerk-1` had `blockedOn`. A script can find the owner of a lock from these fields.\n\nJFR can also send events to your code while the program runs. [JEP 349](https://openjdk.org/jeps/349) added `jdk.jfr.consumer.RecordingStream` in JDK 14. A service can read `jdk.JavaMonitorEnter` events from the stream and report long waits.\n\n`jcmd <pid> help` lists the commands of one JVM. On the test Mac, the list had `Thread.print`, `Thread.dump_to_file`, `JFR.start`, `JFR.dump` and `JFR.view`."
 },
 "sources": [
  {"title": "jcstress: the README and the samples", "url": JCS},
  {"title": "The jcmd command (JDK 25)", "url": f"{MAN}/jcmd.html"},
  {"title": "The jfr command (JDK 25)", "url": f"{MAN}/jfr.html"},
  {"title": "Thread.State (Java SE 25 API)", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/lang/Thread.State.html"},
  {"title": "JEP 349: JFR Event Streaming", "url": "https://openjdk.org/jeps/349"}
 ]
}
# the stage: the lesson in seven steps, at the top of the page (brief/gen/conc13_stage.py)
from conc13_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/conc-13.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
