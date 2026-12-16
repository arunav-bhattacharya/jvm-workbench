"""Lesson conc-12, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/conc12.py

Each number in this lesson comes from a run on the test Mac (Apple M2 Max, 12 cores, macOS 27.0.1,
OpenJDK 25.0.5). The runs are listed in brief/retrofit/conc-12.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, compare, figure

lab = "labs/concurrency/src"
P = "java/workbench/concurrency/l12"
K = "kotlin/workbench/concurrency/l12"
read = lambda p: (ROOT / p).read_text()
demo = lambda name: f"./gradlew :concurrency:demo -Pmain=workbench.concurrency.l12.{name}"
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

API = "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/concurrent"

# ------------------------------------------------------------------ part 1: one pill for each cook (the video)
S0 = fill("""Put one poison pill on the queue for each consumer. A consumer that takes a pill stops.

A thread that puts work into a queue is a producer. A thread that takes work out is a consumer. In the kitchen, two waiters are the producers, and three cooks are the consumers. The rail between them is a `BlockingQueue` with room for 4 tickets:

[[1]]

The limit has a purpose. When the rail is full, `put` waits, so a fast waiter slows down to the speed of the cooks. This is backpressure. A queue with no limit grows until the memory is full.

The hard part is the end of the evening. An empty rail does not tell a cook that the work is over, because the next ticket can be late. A cook in `take()` waits until a `put` wakes it. After the last waiter left, no `put` comes.

A poison pill is a special item that means: no more work. It goes on the rail as a ticket does:

[[2]]

`PoisonPills` runs two waiters with 1,000 orders each, and three cooks. With `-Pargs=onepill`, `main` puts one pill for the three cooks. On the test Mac (Apple M2 Max, 12 cores, JDK 25), one run printed:

```text
cook-1 got its pill after 975 orders
orders cooked: 2,000 of 2,000
cooks still waiting: 2 (WAITING in take)
waiters still waiting: 0
```

A pill is an item. The cook that takes it removes it from the rail. The other two cooks find an empty rail, and they wait in `take()` with no end. Code that joins these cooks waits with them.

With one pill for each cook, the demo printed:

```text
cook-0 got its pill after 1065 orders
cook-1 got its pill after 357 orders
cook-2 got its pill after 578 orders
orders cooked: 2,000 of 2,000
cooks still waiting: 0
waiters still waiting: 0
```

Each cook stopped at its own pill, and no order was lost. The number of orders for each cook changes from run to run, because a free cook takes the next ticket.

Next action: run the box below, and write the number of cooks that still wait with one pill.""",
('''BlockingQueue<String> rail = new ArrayBlockingQueue<>(4);

rail.put(ticket);                 // a waiter: waits while the rail is full
String ticket = rail.take();      // a cook: waits while the rail is empty''',
 '''val rail = ArrayBlockingQueue<String>(4)

rail.put(ticket)                  // a waiter: waits while the rail is full
val ticket = rail.take()          // a cook: waits while the rail is empty'''),
('''while (true) {
    String ticket = rail.take();
    if (ticket == PILL) break;    // this cook stops
    cook(ticket);
}''',
 '''while (true) {
    val ticket = rail.take()
    if (ticket === PILL) break    // this cook stops
    cook(ticket)
}'''))

def pills(n):
    """The rail, the pills and three cooks. n: the number of pills that main put on the rail."""
    def draw(s, x, y):
        s.card(x, y, 320, 36, "rail: 3 pills" if n == 3 else "rail: empty", "lilac" if n == 3 else "acc")
        for i in range(3):
            m = x + 50 + i * 110
            gets = n == 3 or i == 1
            if gets:
                s.line(m, y + 39, m, y + 55, "ln")
                s.card(m - 28, y + 58, 56, 28, "pill", "peach")
                s.line(m, y + 89, m, y + 109, "ln", True)
            else:
                s.line(m, y + 111, m, y + 42, "ln", True)
            s.card(m - 50, y + 114, 100, 46, f"cook-{i}", "mint" if gets else "stone", sub="stopped" if gets else "in take()")
    return draw

aria0 = ("Two panels with a rail and three cooks. With one pill, cook 1 takes the pill and stops, the rail is empty, and cooks 0 and 2 wait in take. "
         "With one pill for each cook, each cook takes its own pill and stops.")
FIG0 = figure("One pill stops one cook, and the other two wait at an empty rail",
              "A pill goes down to the cook that takes it. An arrow up is a cook that asks the rail for a ticket.",
              compare(aria0, 164, ("One pill", pills(1)), ("One pill for each cook", pills(3))),
              compare(aria0, 164, ("One pill", pills(1)), ("One pill for each cook", pills(3)), wide=False),
              "`PoisonPills` on the test Mac, in three runs of each mode. All 2,000 orders were cooked in the two modes.")

# ------------------------------------------------------------------ part 2: three rules
S1 = fill("""Put the pills only after each producer ended. A pill that comes early stops a cook while orders still come.

Three rules make the pills work:

1. Put the pills after the last producer ended. Then each pill is behind each real ticket.
2. Put one pill for each consumer, because each pill is taken one time.
3. Compare a ticket with the pill by identity: `==` in Java, `===` in Kotlin.

The part before this one broke rule 2. This part breaks rule 1. With `-Pargs=early`, `PoisonPills` puts the three pills while the waiters start their work. On the test Mac, three runs printed these lines, with the cooks in a different sequence:

```text
cook-2 got its pill after 0 orders
cook-1 got its pill after 0 orders
cook-0 got its pill after 0 orders
orders cooked: 0 of 2,000
cooks still waiting: 0
waiters still waiting: 2 (WAITING in put)
```

Each cook took a pill and stopped before the first order. The waiters then put 4 orders on the rail. The rail was full, and the two waiters wait in `put` with no end. Backpressure with no consumer is a wait that does not stop. So join each producer first:

[[1]]

Rule 3 is about the data. A ticket is text that a person types, and a person can type the text of your pill. So the pill is an object that no real ticket can be:

[[2]]

`new String("PILL")` makes an object of its own. A real ticket with the text `PILL` is equal to the pill for `equals`, and it is a different object for `==`. So the cook cooks that order. One test of the lab sends a record with the text `PILL` through your pipeline, and the record must come out.

Next action: run the box below, and write the number of orders that you expect.""",
('''for (Thread w : waiters) w.join();                        // 1. each order is on the rail
for (int i = 0; i < cooks.size(); i++) rail.put(PILL);    // 2. one pill for each cook
for (Thread c : cooks) c.join();                          // 3. each cook stopped''',
 '''waiters.forEach { it.join() }                 // 1. each order is on the rail
repeat(cooks.size) { rail.put(PILL) }         // 2. one pill for each cook
cooks.forEach { it.join() }                   // 3. each cook stopped'''),
('''static final String PILL = new String("PILL");   // a new object, not the literal

if (ticket == PILL) break;                       // identity: the same object''',
 '''val PILL = String(charArrayOf('P', 'I', 'L', 'L'))   // a new object, not the literal

if (ticket === PILL) break                           // identity: the same object'''))

def rails(wide):
    label = ("Two sequences in which the cooks take items from the rail. Pills after the last waiter: the cooks take 2,000 orders, "
             "and then three pills, and each cook stops. Pills too early: the cooks take three pills and stop. Then 4 orders fill "
             "the rail, no cook takes them, and two waiters wait in put.")
    if wide:
        s = Svg(700, 176, label)
        s.text(20, 20, "Pills after the last waiter: the cooks take, from left to right", "cap mute", "start")
        for i, (t, hue) in enumerate([("2,000 orders", "sky"), ("pill", "lilac"), ("pill", "lilac"), ("pill", "lilac")]):
            s.card(18 + i * 168, 30, 162, 40, t, hue)
        s.text(20, 106, "Pills too early: the cooks take, from left to right", "cap mute", "start")
        for i, (t, hue) in enumerate([("pill", "lilac"), ("pill", "lilac"), ("pill", "lilac"), ("4 orders, no cook", "acc")]):
            s.card(18 + i * 168, 116, 162, 40, t, hue)
        return s.svg()
    s = Svg(340, 252, label)
    s.text(10, 18, "Pills after the last waiter", "cap sm mute", "start")
    s.card(10, 26, 320, 36, "2,000 orders", "sky")
    for i in range(3):
        s.card(10 + i * 110, 68, 100, 36, "pill", "lilac")
    s.text(10, 142, "Pills too early", "cap sm mute", "start")
    for i in range(3):
        s.card(10 + i * 110, 150, 100, 36, "pill", "lilac")
    s.card(10, 192, 320, 36, "4 orders, no cook", "acc")
    return s.svg()

FIG1 = figure("Pills that came too early stopped the three cooks before the first order",
              "The items in the sequence in which the cooks take them from the rail, for two moments of the pills.",
              rails(True), rails(False),
              "`PoisonPills` with `-Pargs=early` on the test Mac: 0 of 2,000 orders cooked, and the two waiters stayed `WAITING` in `put`. Three runs gave the same numbers.")

# ------------------------------------------------------------------ part 3: interrupt and poll
S2 = fill("""Use pills when each order on the rail must be cooked. Two other ways to stop a cook are shorter to write, and each one has a cost.

The first way is an interrupt. `cook.interrupt()` ends the wait in `take()` with an `InterruptedException`. The source of `ArrayBlockingQueue.take()` gets its lock with `lockInterruptibly()`. So a cook with the interrupt flag set throws before it looks at the rail, also when tickets are there.

The second way is a wait with a time limit and a flag. `poll(1, TimeUnit.SECONDS)` returns `null` when no ticket came for one second. The cook then reads a `volatile` flag:

[[1]]

`ClosingTime` measures the three ways. Two waiters put 100 orders each on a rail with room for 50, and a cook needs 2 ms for one order. After the last waiter ended, `main` stops the three cooks. On the test Mac, one run printed:

```text
interrupt the cooks   : 147 of 200 orders cooked, 50 tickets left on the rail, cooks ended after 0 ms
poll(1 s) and a flag  : 200 of 200 orders cooked, 0 tickets left on the rail, cooks ended after 1,060 ms
one pill for each cook: 200 of 200 orders cooked, 0 tickets left on the rail, cooks ended after 50 ms
```

- The interrupt was the fastest, and it lost 53 orders: 50 tickets on the rail, and 3 orders that the cooks had in work. No exception told the customers.
- The poll loop cooked each order, and then each cook waited one full second for a ticket that did not come.
- The pills cooked each order, and the cooks ended after the time for the last 50 tickets.

Three runs gave the same order counts. The poll loop took 1,058 to 1,061 ms, and the pills took 49 to 50 ms.

An interrupt is still the correct tool for a stop that cannot wait. A thread pool uses it: `shutdownNow()` of a `ThreadPoolExecutor` interrupts its worker threads. In your own shutdown, make it the last step, after the pills and a time limit.

Next action: run the box below, and compare the three lines with your guess.""",
('''while (true) {
    String ticket = rail.poll(1, TimeUnit.SECONDS);
    if (ticket == null) {             // no ticket for 1 second
        if (closed) break;            // a volatile flag
        continue;
    }
    cook(ticket);
}''',
 '''while (true) {
    val ticket = rail.poll(1, TimeUnit.SECONDS)
    if (ticket == null) {             // no ticket for 1 second
        if (closed) break             // a @Volatile flag
        continue
    }
    cook(ticket)
}'''))

def stops(wide):
    label = ("Two groups of bars for three ways to stop the cooks. Orders cooked of 200: interrupt 147, poll loop 200, pills 200. "
             "Time until the last cook ended: interrupt 0 milliseconds, poll loop 1,060, pills 50.")
    names = ("interrupt", "poll and a flag", "pills")
    groups = (("Orders cooked, of 200", (147, 200, 200), 200, ("147", "200", "200")),
              ("Time until the cooks ended", (0, 1060, 50), 1060, ("0 ms", "1,060 ms", "50 ms")))
    def bar(s, g, i, x, y, span, h):
        _, vals, top, _ = groups[g]
        if g == 0 and vals[i] < top:
            s.rect(x, y, span, h, "ghost", rx=3)                        # the orders that were lost
        hue = "acc" if g == 0 and i == 0 else ("mint", "stone")[g]
        s.rect(x, y, max(2, span * vals[i] / top), h, "bar " + hue, rx=3)
    if wide:
        s = Svg(700, 144, label)
        for g, (head, _, _, txt) in enumerate(groups):
            x, span = (150, 190) if g == 0 else (410, 200)
            s.text(x, 18, head, "cap mute", "start").line(x, 30, x, 136, "axis")
            for i, t in enumerate(txt):
                y = 34 + i * 34
                if g == 0:
                    s.text(10, y + 17, names[i], "lbl", "start")
                bar(s, g, i, x, y, span, 24)
                s.text(x + span + (40 if g == 0 else 80), y + 17, t, "lbl num", "end")
        return s.svg()
    s = Svg(340, 344, label)
    for g, (head, _, _, txt) in enumerate(groups):
        y0 = g * 176
        s.text(10, y0 + 16, head, "cap mute", "start")
        for i, t in enumerate(txt):
            y = y0 + 26 + i * 46
            s.text(10, y + 13, names[i], "lbl", "start")
            bar(s, g, i, 10, y + 19, 236, 18)
            s.text(330, y + 33, t, "lbl num", "end")
    return s.svg()

FIG2 = figure("The interrupt was the fastest way to stop the cooks, and it lost 53 of 200 orders",
              "Three ways to stop three cooks after the last waiter ended. The dashed part of the first bar is the orders that were lost.",
              stops(True), stops(False),
              "One run of `ClosingTime` on the test Mac. Three runs gave the same order counts, 1,058 to 1,061 ms for the poll loop, and 49 to 50 ms for the pills.")

# ------------------------------------------------------------------ part 4: the philosophers freeze (the simulator)
S3 = fill("""Threads that each hold one lock and wait for the next lock in a circle stop with no end. This is the deadlock of the two bank transfers, with more locks.

Five philosophers sit at a round table. One fork is between each pair of neighbours, so the table has five forks. To eat, a philosopher needs the two forks next to its plate. Each philosopher takes the left fork first, and then the right fork.

In code, each philosopher is a thread, and each fork is a `ReentrantLock`:

[[1]]

Most of the time, this works. The bad case is easy to see with three philosophers:

1. Philosopher 0 takes fork 0, philosopher 1 takes fork 1, and philosopher 2 takes fork 2.
2. Philosopher 0 waits for fork 1, and philosopher 1 waits for fork 2.
3. Philosopher 2 waits for fork 0. Each fork is in a hand, and no philosopher can eat.

The simulator below has these three philosophers. The four conditions of a deadlock all hold:

- Each fork has one owner at a time.
- Each philosopher holds one fork while it waits for a second one.
- No philosopher takes a fork out of the hand of a neighbour.
- The waiting goes around the table in a circle.

`Philosophers` runs five philosophers with 200 meals each. A pause of 1 ms between the two forks makes the bad case probable. The demo waits 3 seconds, and then it asks the JVM with `findDeadlockedThreads()`. On the test Mac, one run printed:

```text
naive: 0 of 1,000 meals in 3,040 ms, deadlocked philosophers: 5
```

Four runs gave 0 meals and 5 deadlocked threads. A `ReentrantLock` has an owner, so the JVM can follow the circle and name the five threads.

Next action: in the simulator, let the three philosophers eat, then click Reset and stop the table.""",
('''forks[left].lock();                // the left fork
try {
    forks[right].lock();           // the right fork
    try {
        eat();
    } finally {
        forks[right].unlock();
    }
} finally {
    forks[left].unlock();
}''',
 '''forks[left].withLock {             // the left fork
    forks[right].withLock {        // the right fork
        eat()
    }
}'''))

def phil(i):
    left, right = f"f{i}", f"f{(i + 1) % 3}"
    return {"name": f"P{i}", "steps": [
        {"op": "lock", "lock": left, "code": f"left.lock();     // fork {i}"},
        {"op": "lock", "lock": right, "code": f"right.lock();    // fork {(i + 1) % 3}"},
        {"op": "read", "var": "meals", "reg": "r", "code": "int r = meals;"},
        {"op": "add", "reg": "r", "n": 1, "code": "r = r + 1;       // eat"},
        {"op": "write", "var": "meals", "reg": "r", "code": "meals = r;"},
        {"op": "unlock", "lock": right, "code": "right.unlock();"},
        {"op": "unlock", "lock": left, "code": "left.unlock();"}]}

SIM = {
 "title": "Three philosophers who each take the left fork first can stop each other",
 "intro": "You are the scheduler. Each philosopher takes the left fork, and then the right fork. Click a thread to run its next line. First let the three philosophers eat. Then click Reset, and find the order that stops the table.",
 "vars": {"meals": 0},
 "locks": ["f0", "f1", "f2"],
 "threads": [phil(0), phil(1), phil(2)],
 "goal": {"var": "meals", "eq": 3, "say": "The three philosophers ate. Click Reset. Then give each philosopher its left fork before a philosopher takes its right fork."}
}

# ------------------------------------------------------------------ part 5: two fixes
S4 = fill("""Take the forks in one order, and the circle cannot close. Give each lock a number, and always take the lower number first. This is resource ordering.

[[1]]

Philosophers 0 to 3 still take the left fork first. Philosopher 4 sits between fork 4 and fork 0, so it now takes fork 0 first. Philosopher 0 also takes fork 0 first. One of the two gets it, and the other one waits with no fork in its hand.

A philosopher that holds a fork now always waits for a fork with a higher number. A circle needs one philosopher that waits for a lower number. So no circle can close, with 5 locks or with 5,000. It is the lock order of the bank transfers.

The second fix is a waiter who lets only four of the five philosophers sit down. Four philosophers at five forks cannot all wait: one of them can get two forks. A `Semaphore` with one permit less than the seats is the waiter:

[[2]]

On the test Mac, the two fixes printed:

```text
ordered: 1,000 of 1,000 meals in 1,474 ms, deadlocked philosophers: 0
waiter: 1,000 of 1,000 meals in 1,399 ms, deadlocked philosophers: 0
```

In seven runs of each mode, all 1,000 meals were eaten. The fork order took 1,469 to 2,078 ms, and the waiter took 1,358 to 1,905 ms.

Each fix removes a different condition. The fork order removes the circle. The waiter removes the moment in which each philosopher holds one fork. Use the order when you can give your locks a number, such as an account number. Use the semaphore when you cannot.

A third fix is `tryLock` for the second fork: a philosopher that fails puts the first fork down, and tries again. Without a random pause, the philosophers can repeat the same moves and eat nothing. That is a livelock.

Next action: run the box below with `-Pargs=ordered`, and then with `-Pargs=waiter`.""",
('''int left = seat, right = (seat + 1) % forks.length;
ReentrantLock first = forks[Math.min(left, right)];     // philosopher 4: fork 0 first
ReentrantLock second = forks[Math.max(left, right)];''',
 '''val left = seat
val right = (seat + 1) % forks.size
val first = forks[minOf(left, right)]                   // philosopher 4: fork 0 first
val second = forks[maxOf(left, right)]'''),
('''Semaphore seats = new Semaphore(forks.length - 1);      // 4 permits for 5 seats

seats.acquire();
try {
    eatWithTwoForks();
} finally {
    seats.release();
}''',
 '''val seats = Semaphore(forks.size - 1)                   // 4 permits for 5 seats

seats.acquire()
try {
    eatWithTwoForks()
} finally {
    seats.release()
}'''))

def ring(ordered):
    """Five forks in a ring. Each arrow is one philosopher: from the first fork that it takes to the second fork."""
    def draw(s, x, y):
        for i, (fx, fy) in enumerate(((270, 50), (286, 118), (160, 180), (34, 118), (50, 50))):
            s.card(x + fx - 34, y + fy - 15, 68, 30, f"fork {i}", "stone")
        for a, b, c, d in ((273, 68, 281, 97), (276, 136, 200, 173), (120, 173, 44, 139), (39, 100, 47, 71)):
            s.line(x + a, y + b, x + c, y + d, "ln", True)
        if ordered:
            s.line(x + 233, y + 50, x + 90, y + 50, "ln", True)
        else:
            s.line(x + 87, y + 50, x + 230, y + 50, "ln", True)
        if ordered:
            s.card(x + 93, y + 2, 134, 30, "philosopher 4", "acc")
        else:
            s.card(x + 93, y + 2, 134, 30, "philosopher 4", "sky")
        s.text(x + 160, y + 116, "the circle has a gap" if ordered else "the circle is closed", "cap")
    return draw

aria4 = ("Two panels with forks 0 to 4 in a ring. Each arrow is one philosopher, from the first fork to the second fork. With the left fork first, "
         "the arrow of philosopher 4 goes from fork 4 to fork 0 and closes the circle. With the lower number first, its arrow goes from fork 0 to fork 4, "
         "so no arrow goes to a lower number, and the circle has a gap.")
FIG4 = figure("With the lower fork first, the arrow of philosopher 4 turns around, and the circle has a gap",
              "Each arrow is one philosopher: from the first fork that it takes to the second fork.",
              compare(aria4, 200, ("Left fork first", ring(False)), ("Lower number first", ring(True))),
              compare(aria4, 200, ("Left fork first", ring(False)), ("Lower number first", ring(True)), wide=False),
              "In `Philosophers` on the test Mac, left fork first gave 0 of 1,000 meals. This order gave 1,000 of 1,000 meals in 1,469 to 2,078 ms, in seven runs.")

# ------------------------------------------------------------------ part 6: readers and writers
S5 = fill("""Do not let new readers pass a writer that waits. A lock that does this can keep the writer out for as long as readers come.

The shop has a price board. Many till threads read it, and readers can share, because a read changes nothing. Now and then, the owner writes new prices. The writer needs the board alone, so that no reader sees half of a change. The question is: who waits when readers and a writer want the board? Three policies answer it.

- Readers first: a new reader enters when no writer is inside. If the readers overlap, the count of readers does not get to 0, and the writer stays out.
- Writers first: a new reader waits as soon as a writer waits. With a stream of writers, the readers stay out.
- Fair order: threads enter in the order of their arrival. Readers that are able to share now wait behind a writer.

A thread that stays out while the program works is in starvation.

`ReadersWriters` shows the first policy. Four readers hold the read side for 2 ms at a time, and they overlap for 1.5 seconds. After 100 ms, the owner asks for the write side. On the test Mac, one run printed:

```text
readers-first lock:           writer waited 1376 ms
ReentrantReadWriteLock:       writer waited 3 ms
ReentrantReadWriteLock(true): writer waited 2 ms
```

With the readers-first lock, the owner got in only when the readers stopped. With the lock of the JDK, the owner waited 0 to 3 ms in three runs.

[[1]]

The [API page]([[API]]/locks/ReentrantReadWriteLock.html) says that the default mode gives no order of entry. The source of the JDK has one rule against this starvation: a new reader waits if the first thread in the queue is a writer. The fair mode gives an order near the order of arrival. The API page also says that the default mode normally does more work in a second.

Before you select a policy, ask if the readers need a lock. If the writer replaces the full board, use an immutable snapshot in a `volatile` field. Then readers take no lock, and no thread starves.

The limit of this lesson: each tool fixes one shape of problem. No tool here shows that your code is correct under load. That needs a test that makes threads collide.

Next action: run the box below, and write the three waits that you expect.""".replace("[[API]]", API),
('''new ReentrantReadWriteLock();        // default: a new reader waits if a writer is first in the queue
new ReentrantReadWriteLock(true);    // fair: near the order of arrival''',
 '''ReentrantReadWriteLock()             // default: a new reader waits if a writer is first in the queue
ReentrantReadWriteLock(true)         // fair: near the order of arrival'''))

rows5 = [("Readers-first lock", 1376, "1,376 ms", "sky"), ("ReentrantReadWriteLock", 3, "3 ms", "mint"),
         ("ReentrantReadWriteLock(true)", 2, "2 ms", "mint")]
aria5 = ("Bars: the time that one writer waited for the lock while four readers overlapped. Readers-first lock: 1,376 ms. "
         "ReentrantReadWriteLock in its default mode: 3 ms. ReentrantReadWriteLock in fair mode: 2 ms.")
FIG5 = figure("With the readers-first lock the writer waited 1,376 ms, and with the lock of the JDK 3 ms",
              "The wait of one writer in milliseconds, while four readers hold the read side for 2 ms at a time.",
              bars(rows5, 1376, aria5, accent=0), bars(rows5, 1376, aria5, accent=0, wide=False),
              "One run of `ReadersWriters` on the test Mac. Three runs gave 1,370 to 1,377 ms, 0 to 3 ms and 2 to 3 ms. The readers stop after 1.5 seconds.")

# ------------------------------------------------------------------ code of the other blocks
J_W0 = """void closeKitchen() {
    for (Thread c : cooks) c.interrupt();
    for (Thread w : waiters) w.interrupt();
}"""
K_W0 = """fun closeKitchen() {
    cooks.forEach { it.interrupt() }
    waiters.forEach { it.interrupt() }
}"""
J_W1 = """void closeKitchen() throws InterruptedException {
    open = false;                                      // 1. the waiters take no new order
    for (Thread w : waiters) w.join();                 // 2. no waiter can put again
    for (int i = 0; i < cooks.size(); i++) {
        rail.put(PILL);                                // 3. one pill for each cook, after the last ticket
    }
    long deadline = System.nanoTime() + TimeUnit.SECONDS.toNanos(30);
    for (Thread c : cooks) {
        c.join(Math.max(1, TimeUnit.NANOSECONDS.toMillis(deadline - System.nanoTime())));   // 4. one time limit
    }
    for (Thread c : cooks) if (c.isAlive()) c.interrupt();   // 5. a cook that is still busy
}"""
K_W1 = """fun closeKitchen() {
    open = false                                       // 1. the waiters take no new order
    waiters.forEach { it.join() }                      // 2. no waiter can put again
    repeat(cooks.size) { rail.put(PILL) }              // 3. one pill for each cook, after the last ticket
    val deadline = System.nanoTime() + TimeUnit.SECONDS.toNanos(30)
    for (c in cooks) {
        c.join(maxOf(1L, TimeUnit.NANOSECONDS.toMillis(deadline - System.nanoTime())))   // 4. one time limit
    }
    cooks.filter { it.isAlive }.forEach { it.interrupt() }   // 5. a cook that is still busy
}"""
J_CMP = """for (int i = 0; i < 4; i++) {
    cooks.add(start(() -> {
        while (true) {
            String ticket = rail.take();
            if (ticket == PILL) return;        // each cook needs its own pill
            cook(ticket);
        }
    }));
}
for (Thread w : waiters) w.join();
for (int i = 0; i < 4; i++) rail.put(PILL);   // 4 cooks, 4 pills
for (Thread c : cooks) c.join();"""
K_CMP = """// a Channel can be closed, so it needs no pill
coroutineScope {
    val rail = Channel<String>(capacity = 8)
    val waiters = tables.map { table -> launch { for (t in table) rail.send(t) } }
    repeat(4) { launch { for (t in rail) cook(t) } }   // each loop ends when the channel is closed and empty
    waiters.joinAll()
    rail.close()                                        // no more tickets: the cooks empty the rail, then stop
}"""
J_DRILL = """static final String PILL = new String("PILL");   // a new object, compared by identity

static void runPipeline(List<Thread> producers, List<Thread> consumers, BlockingQueue<String> queue)
        throws InterruptedException {
    for (Thread c : consumers) c.start();
    for (Thread p : producers) p.start();
    for (Thread p : producers) p.join();          // each item is in the queue
    for (Thread c : consumers) queue.put(PILL);   // one pill for each consumer, after the items
    for (Thread c : consumers) c.join();
}

// the loop of each consumer:
// while (true) { String item = queue.take(); if (item == PILL) return; process(item); }"""
K_DRILL = """val PILL = String(charArrayOf('P', 'I', 'L', 'L'))   // a new object, compared by identity

fun runPipeline(producers: List<Thread>, consumers: List<Thread>, queue: BlockingQueue<String>) {
    consumers.forEach { it.start() }
    producers.forEach { it.start() }
    producers.forEach { it.join() }               // each item is in the queue
    consumers.forEach { _ -> queue.put(PILL) }    // one pill for each consumer, after the items
    consumers.forEach { it.join() }
}

// the loop of each consumer:
// while (true) { val item = queue.take(); if (item === PILL) break; process(item) }"""

# ------------------------------------------------------------------ the record
L = {
 "id": "conc-12",
 "format": 2,
 "title": "Classic problems: producer-consumer, philosophers, readers-writers",
 "minutes": 60,
 "goal": "By the end, you can stop the consumers of a queue with poison pills and lose no item. You can remove the deadlock of the dining philosophers in two ways. You can say which thread starves with each policy for readers and writers.",
 "before": [
  {"id": "conc-09", "idea": "A `BlockingQueue` with a capacity moves work between threads: `put` waits while it is full, and `take` waits while it is empty."},
  {"id": "conc-06", "idea": "A deadlock needs four conditions, and one lock order for all threads removes the circle."},
  {"id": "conc-07", "idea": "Many threads can hold the read lock of a `ReentrantReadWriteLock` together, and the write lock is for one thread."}
 ],
 "warmup": {
  "q": "Three cook threads take orders from a `BlockingQueue`. `take()` waits while the queue is empty. After the last order, `main` puts one special item into the queue, and a cook that takes this item stops. One second later, what do the three cooks do?",
  "options": ["The three cooks stopped, because each cook saw the item", "One cook stopped, and two cooks wait in `take()`", "The queue threw an exception, because three threads wanted one item", "No cook stopped, because the item stays in the queue"],
  "answer": 1,
  "why": "On the test Mac, `PoisonPills` with `-Pargs=onepill` printed `cooks still waiting: 2 (WAITING in take)`. The special item is an element of the queue. The first cook that takes it removes it, and the other two find an empty queue. Put one such item for each cook."
 },
 "sections": [
  {"h": "One poison pill for each cook closes the kitchen", "body": S0, "figure": FIG0,
   "refs": [{"title": "BlockingQueue (Java SE 25 API)", "url": f"{API}/BlockingQueue.html", "kind": "docs"}],
   "try": {"title": "One pill for three cooks", "minutes": 3,
    "steps": ["Read `PoisonPills`, and find the line that puts the pills.",
              "Run the command of the box from the `labs` folder, and add the orders of the three cooks.",
              "Run it with `-Pargs=onepill` at the end, and read the line `cooks still waiting`."],
    "code": jv("PoisonPills"),
    "expect": "With one pill for each cook, the three counts add up to 2,000, and no cook waits. With `onepill`, one cook gets the pill, and the demo prints `cooks still waiting: 2 (WAITING in take)`. On the test Mac, three runs of each mode gave these results. The orders of each cook change from run to run."}},
  {"h": "Three rules for the pills", "body": S1, "figure": FIG1,
   "try": {"title": "Put the pills too early", "minutes": 3,
    "steps": ["Find the `early` branch in `PoisonPills`, in the box of the part before this one.",
              "Write the number of orders that you expect, and the threads that still wait.",
              "Run that demo with `-Pargs=early` at the end."],
    "expect": "The demo prints `orders cooked: 0 of 2,000`, `cooks still waiting: 0` and `waiters still waiting: 2 (WAITING in put)`. On the test Mac, three runs gave these lines. If a cook is faster than `main` on your computer, some orders are cooked, and the two waiters still wait."}},
  {"h": "An interrupt and a poll loop also stop the cooks, at a cost", "body": S2, "figure": FIG2,
   "refs": [{"title": "ThreadPoolExecutor.shutdownNow (Java SE 25 API)", "url": f"{API}/ThreadPoolExecutor.html#shutdownNow()", "kind": "docs"}],
   "try": {"title": "Stop the cooks in three ways", "minutes": 3,
    "steps": ["Read `run` in `ClosingTime`, and find the three ways to stop the cooks.",
              "For each way, write the orders cooked and the time that you expect.",
              "Run the command of the box."],
    "code": jv("ClosingTime"),
    "expect": "The interrupt gives about 147 of 200 orders with 50 tickets on the rail, in 0 ms. The poll loop gives 200 of 200 in a little more than 1,000 ms. The pills give 200 of 200 in about 50 ms. On the test Mac, three runs gave 147, 200 and 200 orders."}},
  {"h": "Five philosophers freeze in a circle", "body": S3, "sim": SIM,
   "try": {"title": "Stop the table", "minutes": 3,
    "steps": ["Read `Philosophers`, and find the pause between the two forks.",
              "Write the number of meals that you expect of 1,000.",
              "Run the command of the box. It takes 3 seconds."],
    "code": jv("Philosophers"),
    "expect": "The demo prints `naive: 0 of 1,000 meals` and `deadlocked philosophers: 5`, after about 3,040 ms. On the test Mac, four runs gave this result."}},
  {"h": "Two fixes: one fork order, or one seat less", "body": S4, "figure": FIG4,
   "try": {"title": "Fix the table in two ways", "minutes": 3,
    "steps": ["In `Philosophers`, find the lines that use the mode `ordered` and the mode `waiter`.",
              "Run that demo with `-Pargs=ordered` at the end.",
              "Run it with `-Pargs=waiter`, and compare the meals and the times."],
    "expect": "The two modes print `1,000 of 1,000 meals` and `deadlocked philosophers: 0`. On the test Mac, the fork order took 1,469 to 2,078 ms, and the waiter took 1,358 to 1,905 ms, in seven runs each. Your times will be different."}},
  {"h": "Readers and one writer: who waits at the price board", "body": S5, "figure": FIG5,
   "refs": [{"title": "ReentrantReadWriteLock (Java SE 25 API)", "url": f"{API}/locks/ReentrantReadWriteLock.html", "kind": "docs"}],
   "try": {"title": "Starve a writer", "minutes": 4,
    "steps": ["Read the class `ReadersFirst` in `ReadersWriters`, and find the condition of `writeLock`.",
              "Write the wait of the writer that you expect for each of the three locks.",
              "Run the command of the box. It takes about 5 seconds."],
    "code": jv("ReadersWriters"),
    "expect": "The readers-first lock makes the writer wait until the readers stop: 1,370 to 1,377 ms in three runs on the test Mac. The two forms of `ReentrantReadWriteLock` let the writer in after 0 to 3 ms. Your numbers will be different by some milliseconds."}}
 ],
 "analogy": "At the end of the evening, the head chef clips a card with the words KITCHEN CLOSED to the rail, behind the last ticket. A cook that takes the card goes home. Three cooks need three cards, because each cook takes its card off the rail. The picture breaks at the wording. A cook reads the words on a card. The code does not read the text of the pill: it tests if the item is that one object.",
 "in_your_world": "Search your code for loops around `take()`, and ask how each loop ends. A log writer, a mail sender and a batch job that reads from a queue are consumers. If the loop ends with an interrupt, find out what becomes of the items in the queue. Your code has the philosophers too: each operation that locks two rows, two accounts or two files in the order of its arguments. A cache that many threads read and one job refreshes is the price board.",
 "mistake": "The usual mistake is to count the pills wrongly, or to put them too early. With fewer pills than consumers, some consumers wait in `take()` with no end, and the shutdown of the program waits with them. With pills before the last `put`, the consumers stop and the producers wait in `put`. Join each producer first. Then put one pill for each consumer, and join the consumers with a time limit.",
 "compare": {
  "title": "Stop the consumers: pills in Java, a closed channel in Kotlin coroutines",
  "java": {"title": "Java, BlockingQueue", "src": J_CMP},
  "kotlin": {"title": "Kotlin, a Channel of kotlinx.coroutines", "src": K_CMP},
  "note": "With threads and a `BlockingQueue`, Kotlin code has the same form as the Java code. The queue has no closed state, so you put one pill for each consumer and compare with `===`. Coroutines are the tasks of Kotlin that the coroutines track of this course teaches. A `Channel` is a queue for coroutines, and it has a closed state. After `close()`, each `for (t in rail)` loop ends when the channel is empty, for each number of consumers. `coroutineScope` also waits for each coroutine that it started, so the code needs no join loop."
 },
 "worked": {
  "title": "Close the kitchen and lose no order",
  "steps": [
   {"say": "The kitchen has two waiter threads and four cook threads, with a rail of 8 tickets between them. For the end of the evening, a person wrote this method. Before you read on: what becomes of the tickets on the rail, and of the order that a cook has in work?",
    "code": J_W0, "lang": "java", "alt_code": K_W0, "alt_lang": "kotlin"},
   {"say": "A cook that waits in `take()` stops at once, so each ticket on the rail stays there. A cook in the middle of an order stops too. A waiter in `put` loses the order in its hand. In `ClosingTime`, the interrupt lost 53 of 200 orders, and no exception told the customers.", "code": "", "lang": ""},
   {"say": "This is the version with five steps. `open` is a `volatile` flag, and each waiter reads it before it takes a new order.",
    "code": J_W1, "lang": "java", "alt_code": K_W1, "alt_lang": "kotlin"},
   {"say": "Step 2 must end before step 3 starts. A pill that goes on the rail while a waiter still works can be in front of the last tickets of that waiter. The cooks then stop early, the rail fills, and the waiter waits in `put`. In `PoisonPills` with `early`, the two waiters stayed `WAITING` in `put`.", "code": "", "lang": ""},
   {"say": "Step 5 is for the bad evening. If the cooks cannot empty the rail in 30 seconds, an interrupt is the correct last step. The orders that were not cooked were not marked as served. A program that records each cooked order knows which orders to do again after a restart.", "code": "", "lang": ""}
  ]
 },
 "lab": {
  "title": "A pipeline that stops, and a table with no deadlock",
  "minutes": 15,
  "files": [f"{lab}/main/{P}/SettlementPipeline.java", f"{lab}/main/{P}/DiningTable.java"],
  "run": "./gradlew :concurrency:test --tests 'workbench.concurrency.l12.*'",
  "steps": [
   "Read `SettlementPipeline` and `DiningTable`, and run the tests. On the test Mac, all six tests failed, after 48 seconds.",
   "Write the consumers of `SettlementPipeline.run`: each one takes records, stops at the pill, and calls `process` for each other record.",
   "Start one producer thread for each inner list. Join the producers, put one pill for each consumer, join the consumers, and return the count.",
   "Fix `DiningTable.dine`, so that each philosopher takes the fork with the lower number first.",
   "Run the tests three times, and write the result of each run."
  ],
  "hints": [
   "The pipeline moves records, which are plain strings, from producer threads to consumer threads through one `ArrayBlockingQueue` of `capacity`. Make the pill with `new String(\"PILL\")`, and compare with `==`.",
   "Count the records with an `AtomicInteger`, because many consumers add to the count. If the second pipeline test fails, `run` returns before it joined each consumer.",
   "For the table, use `a = seat` and `b = (seat + 1) % seats`. Lock `forks[min(a, b)]` first, and then `forks[max(a, b)]`. Keep `reachForTheOtherFork()` between the two locks."
  ],
  "done_when": "All six tests in `ClassicProblemsTest` pass in three runs in sequence."
 },
 "drill": {
  "title": "Write a shutdown with poison pills from memory",
  "minutes": 4,
  "prompt": "Close this page. You have a list of producer threads and a list of consumer threads that did not start yet, and their `BlockingQueue<String>`. Write the method that runs them to the end with poison pills, and the loop of a consumer. Then compare with the answer: when do the pills go in, how many, and how does a consumer know a pill?",
  "answer": {"lang": "java", "src": J_DRILL, "alt": {"lang": "kotlin", "title": "Kotlin", "src": K_DRILL}}
 },
 "recap": [
  "A producer puts work into a queue, and a consumer takes it out. A queue with a capacity makes a fast producer wait: backpressure.",
  "Put the pills after the last producer ended, one for each consumer, and compare them by identity.",
  "An interrupt stops the consumers at once and leaves the items in the queue. A poll loop with a flag waits one more time limit.",
  "The dining philosophers are a circle of threads that each hold one lock. One order for all locks removes the circle.",
  "A `Semaphore` with one permit less than the seats also removes the deadlock.",
  "A readers-first lock starves the writer. `ReentrantReadWriteLock` makes a new reader wait behind a writer that is first in the queue."
 ],
 "quiz": [
  {"q": "The head chef puts the pills for 4 cooks on the rail directly after the waiters start. The rail has a capacity. What is the result?",
   "options": ["No problem: the pills wait at the end of the queue", "The queue refuses the pills, because orders come later", "The cooks take the pills and stop, the rail fills, and the waiters wait in `put`", "Each cook cooks one order, and then stops"],
   "answer": 2,
   "why": "A pill is an element, and the cooks take the elements in the sequence of their arrival. In `PoisonPills` with `early`, 0 of 2,000 orders were cooked, and the two waiters stayed `WAITING` in `put`. Join the producers first."},
  {"q": "Five philosophers each take the left fork, and then the right fork. Sometimes all five stop. Which change removes the deadlock?",
   "options": ["Each philosopher takes the fork with the lower number first", "Each fork is a fair `ReentrantLock`", "Each philosopher sleeps for a random time before the left fork", "Each fork is a `synchronized` block and not a `ReentrantLock`"],
   "answer": 0,
   "why": "With one order for all locks, no circle of waiting threads can close. A fair lock changes which thread gets a free fork next, not the circle. A random sleep makes the bad case less frequent. A `synchronized` block deadlocks in the same way."},
  {"q": "A readers-first lock guards the price table of a shop. Readers come all the time, and they overlap. The owner calls `writeLock()`. What is the result?",
   "options": ["The owner gets in after one read ends", "The call throws `IllegalStateException`", "Readers and the writer take turns", "The owner waits until the readers stop, and that can be never"],
   "answer": 3,
   "why": "A readers-first lock lets a new reader in while no writer is inside. With readers that overlap, the count of readers does not get to 0. In `ReadersWriters`, the writer waited 1,376 ms, until the readers stopped. `ReentrantReadWriteLock` let the writer in after 3 ms."},
  {"q": "The waiter fix for five philosophers uses a `Semaphore`. Why does it have 4 permits, and not 5?",
   "options": ["A semaphore cannot have as many permits as threads", "With 4 philosophers at 5 forks, one of them can get two forks", "It saves one thread", "A fair order needs one permit less than the threads"],
   "answer": 1,
   "why": "With 5 permits, all five philosophers sit down, each one takes a left fork, and the table stops as before. With 4 permits, four philosophers hold four forks at most. One fork is free, and a philosopher next to it can eat. The permits limit the number of threads in the block.",
   "from": "conc-10"},
  {"q": "A cook tests `if (ticket.equals(\"POISON\")) break;`, and the pill is the string literal `\"POISON\"`. What is the risk?",
   "options": ["`equals` is too slow for this loop", "The garbage collector can remove the pill", "A real ticket with that text stops a cook, and the order is not cooked", "No risk: a ticket does not have that text"],
   "answer": 2,
   "why": "The text of a ticket comes from a person, and it can be the text of the pill. With `equals`, that ticket stops a cook. Make the pill an object of its own with `new String(\"POISON\")`, and compare with `==` in Java or `===` in Kotlin."}
 ],
 "flashcards": [
  {"front": "Poison pills: how many, and when?", "back": "One for each consumer, and only after each producer ended."},
  {"front": "Why do you compare a poison pill with `==`, and not with `equals`?", "back": "A real item can have the same text. The pill is an object of its own, such as `new String(\"PILL\")`."},
  {"front": "Why does the queue between producers and consumers have a capacity?", "back": "`put` waits when the queue is full. A fast producer slows down, and the memory does not fill. This is backpressure."},
  {"front": "What does an interrupt of the consumers cost?", "back": "The items in the queue stay there, and an item in work is lost. In `ClosingTime`, 53 of 200 orders were not cooked."},
  {"front": "Which condition of a deadlock does one lock order remove?", "back": "The circle of waiting threads. A thread that holds a lock waits only for a lock with a higher number."},
  {"front": "How does a `Semaphore` with n - 1 permits stop the deadlock of n philosophers?", "back": "Only n - 1 philosophers go for n forks, so one of them can get two forks."},
  {"front": "Readers-first lock: which thread starves?", "back": "The writer. If the readers overlap, the count of readers does not get to 0."}
 ],
 "terms": [
  {"term": "Producer-consumer", "plain": "Threads that make work give it through a queue to threads that do the work."},
  {"term": "Poison pill", "plain": "A special item in a queue that tells one consumer to stop."},
  {"term": "Backpressure", "plain": "A full queue makes the producers wait, so they slow down to the speed of the consumers."},
  {"term": "Dining philosophers", "plain": "The usual example of a deadlock in a circle: each thread holds one lock and waits for the lock of its neighbour."},
  {"term": "Resource ordering", "plain": "To take locks in one order in all threads, so that no circle of waiting threads can close."},
  {"term": "Readers-writers", "plain": "Data that many threads read and few threads change, with a rule for which thread waits."},
  {"term": "Starvation", "plain": "One thread gets no turn while the program still does work."}
 ],
 "explain_back": {
  "prompt": "Explain to a friend how you close a kitchen with 2 waiter threads and 4 cook threads. No order on the rail is lost, and no thread waits with no end.",
  "answer": "First the waiters stop to take new orders, and I join them, so each real ticket is on the rail. Then I put four poison pills, one for each cook, behind those tickets. Each cook takes tickets until it takes a pill, so the rail gets empty and each cook stops one time. The pill is an object of its own, and the cook compares with `==`, so no real ticket is a pill. Last, I join the cooks with one time limit, and I interrupt a cook that is still busy after it."
 },
 "deeper": {
  "minutes": 10,
  "body": f"Other tools have the end of the work in their design. A Kotlin `Channel` has `close()`, as the compare block shows. A thread pool has two calls. [`shutdown()`]({API}/ExecutorService.html) lets the tasks in the queue run. `shutdownNow()` gives them back as a list and interrupts the workers. They are the pills and the interrupt of this lesson, for tasks.\n\nThe non-fair rule of `ReentrantReadWriteLock` is a comment in the source of the JDK. The method `readerShouldBlock` of the non-fair lock calls it a heuristic against writer starvation. The comment also gives the limit: a new reader does not wait if the writer is behind other readers in the queue. So the default mode makes writer starvation improbable, and it does not make it impossible. The fair mode gives the guarantee, and the API page describes its cost.\n\nReaders and writers are a daily problem of databases. The [PostgreSQL manual](https://www.postgresql.org/docs/current/mvcc-intro.html) describes multiversion concurrency control. A query sees a snapshot of the data, so a read does not block a write, and a write does not block a read. That is the immutable snapshot of this track, in storage.\n\nThe [jcstress samples](https://github.com/openjdk/jcstress/tree/master/jcstress-samples) have `Classic_01_DiningPhilosophers` and `Classic_02_ProducerConsumerProblem`, which run these problems in a stress harness."
 },
 "sources": [
  {"title": "BlockingQueue (Java SE 25 API)", "url": f"{API}/BlockingQueue.html"},
  {"title": "ReentrantReadWriteLock (Java SE 25 API)", "url": f"{API}/locks/ReentrantReadWriteLock.html"},
  {"title": "ThreadPoolExecutor (Java SE 25 API)", "url": f"{API}/ThreadPoolExecutor.html"},
  {"title": "jcstress samples (classic problems)", "url": "https://github.com/openjdk/jcstress/tree/master/jcstress-samples"}
 ]
}
# the stage: the lesson in six steps, at the top of the page (brief/gen/conc12_stage.py)
from conc12_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/conc-12.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
