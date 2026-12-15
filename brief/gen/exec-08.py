"""Lesson exec-08, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/exec-08.py

Each number in this lesson comes from a run of a demo in labs/executors on the test Mac (Apple M2 Max,
12 cores, macOS 27.0.1, OpenJDK 25.0.5). The runs are listed in brief/retrofit/exec-08.md.
"""
import json, pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import fig2
from fig2 import Svg, bars, figure, tw

lab = "labs/executors/src"
P = "java/workbench/executors/l08"
K = "kotlin/workbench/executors/l08"
read = lambda p: (ROOT / p).read_text()
demo = lambda name: f"./gradlew :executors:demo -Pmain=workbench.executors.l08.{name}"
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
def body(text, **pairs):
    """Put each code pair in its place: the text has a line @NAME@ for the pair NAME."""
    for k, v in pairs.items():
        assert f"@{k}@" in text, k
        text = text.replace(f"@{k}@", v)
    assert not re.search(r"@[A-Z]+@", text), "a pair has no place"
    return text
def cut(path, first, stop):
    """The lines of a lab file from the line that starts with `first` to the line before `stop`."""
    lines = read(path).split("\n")
    a = next(i for i, l in enumerate(lines) if l.startswith(first))
    b = next(i for i, l in enumerate(lines) if i > a and l.startswith(stop))
    return "\n".join(lines[a:b]).rstrip() + "\n"

def grid(wide, label, heads, rows, acc, xs, ws, hues):
    """A grid of cards with a head for each column. acc: the (row, column) that has the accent."""
    s = Svg(700 if wide else 340, 30 + len(rows) * 50 - 2, label)
    for x, w, t in zip(xs, ws, heads):
        s.text(x + w / 2, 18, t, "cap mute" if wide else "cap sm mute")
    for i, cells in enumerate(rows):
        for c, (x, w) in enumerate(zip(xs, ws)):
            s.card(x, 30 + i * 50, w, 38, cells[c], "acc" if (i, c) == acc else hues[c], "lbl num")
    return s.svg()

# ------------------------------------------------------------------ part 1
S0 = body("""A `RecursiveTask` splits its job in two halves until a piece is small, and then it adds that piece up in a loop. A `ForkJoinPool` runs the pieces on its workers.

The restaurant has the 2,000,000 card payments of one year, and the owner wants the total of the card fees. `WorkStealingDemo` works out each fee with about 100 steps of arithmetic. Its task has one method, `compute`:

@COMPUTE@

Three words from this code:

- The threshold is the size at which a task stops the split.
- A leaf is a piece that a task adds up in a loop.
- `fork()` gives a task to the pool, and `join()` returns the result of that task.

The demo has a threshold of 50,000. A piece of 62,500 payments is above it, so it splits one more time. After six splits, the pile is 64 leaves of 31,250 payments.

The demo adds the fees up on one thread first, and then on a `ForkJoinPool` with 4 workers. On the test Mac (Apple M2 Max, 12 cores, JDK 25), one run printed:

```text
one thread:  824 ms
ForkJoinPool-1-worker-1    16 leaves
ForkJoinPool-1-worker-2    16 leaves
ForkJoinPool-1-worker-3    16 leaves
ForkJoinPool-1-worker-4    16 leaves
right order, threshold 50,000: 210 ms, same total: true
tasks that a thief took: 8, the largest: 1,000,000, 500,000, 500,000, 250,000, 250,000 payments
most leaves at the same time: 4
```

One thread took 819 to 824 ms in three runs, and the pool took 210 to 211 ms. The total was the same. The times change with the load of the computer.

Each worker ran 16 of the 64 leaves, and nobody gave them out. A `ThreadPoolExecutor` has one queue for all of its threads. A `ForkJoinPool` has no such queue for the pieces, and the next part shows how the leaves got to the workers.

Use this pool for work that only computes on data in memory. The last part shows what a call that waits does to it.

Next action: run the box below, and count the leaves of each worker.""",
 COMPUTE=pair('''@Override
protected Long compute() {
    if (to - from <= threshold) {                    // a leaf: add it up in a loop
        long sum = 0;
        for (int i = from; i < to; i++) sum += fee(amounts[i]);
        return sum;
    }
    int mid = (from + to) >>> 1;                     // split at the middle
    Fees left = new Fees(amounts, from, mid, threshold, order);
    Fees right = new Fees(amounts, mid, to, threshold, order);
    left.fork();                                     // the left half goes to the pool
    long rightFees = right.compute();                // this thread does the right half
    return left.join() + rightFees;                  // the result of the left half
}''',
              '''override fun compute(): Long {
    if (to - from <= threshold) {                    // a leaf: add it up in a loop
        var sum = 0L
        for (i in from until to) sum += fee(amounts[i])
        return sum
    }
    val mid = (from + to) ushr 1                     // split at the middle
    val left = Fees(amounts, from, mid, threshold, order)
    val right = Fees(amounts, mid, to, threshold, order)
    left.fork()                                      // the left half goes to the pool
    val rightFees = right.compute()                  // this thread does the right half
    return left.join() + rightFees                   // the result of the left half
}'''))

def fig_split(wide):
    label = ("A tree of tasks. One task of 2,000,000 payments splits in two tasks of 1,000,000, and each of these splits in two "
             "tasks of 500,000. After six splits, the pile is 64 leaves of 31,250 payments.")
    if wide:
        s = Svg(700, 252, label)
        w, rows = 140, ((350,), (190, 510), (110, 270, 430, 590))
        leaf = (40, 202, 620)
    else:
        s = Svg(340, 252, label)
        w, rows = 76, ((170,), (90, 250), (50, 130, 210, 290))
        leaf = (12, 202, 316)
    texts = ("2,000,000", "1,000,000", "500,000")
    for r, cs in enumerate(rows):
        y = 6 + r * 64
        cw = w if (wide or r == 2) else 94
        for c in cs:
            s.card(c - cw / 2, y, cw, 36, texts[r], "stone", "lbl num")
        if r < 2:
            for i, c in enumerate(cs):
                for child in rows[r + 1][2 * i:2 * i + 2]:
                    s.line(c + (child - c) * 0.18, y + 40, child, y + 60, "ln", head=True)
    for c in rows[2]:
        s.line(c, 178, c, 198, "ln-b")
    s.card(leaf[0], leaf[1], leaf[2], 44, "64 leaves of 31,250 payments", "acc", sub="after 6 splits")
    return s.svg()

FIG0 = figure("Six splits turn 2,000,000 payments into 64 leaves of 31,250 payments",
              "The first two splits of the pile, and the leaves at the end. Each card is one task, with its number of payments.",
              fig_split(True), fig_split(False),
              "From `WorkStealingDemo` with its threshold of 50,000: each run on the test Mac printed 64 leaves. The dotted lines stand for four more splits.")

# ------------------------------------------------------------------ part 2 (the video is here)
S1 = """An idle worker takes a task from another worker, and it takes the oldest one. The oldest task is the largest piece, so a small number of steals spreads the work over the pool.

Each worker has its own deque, a queue with two ends. `fork()` puts a task on the top of the deque of the worker that calls it. That worker takes its next task from the same top, so it gets the newest and smallest piece. A worker with no work takes from the bottom of the deque of another worker. This is work stealing.

Follow worker 1 at the start of the demo. It gets the full pile, forks the left half of 1,000,000 payments, and goes on with the right half. It splits again and forks 500,000, then 250,000, 125,000, 62,500 and 31,250. Its deque then holds six tasks, with the largest one at the bottom.

The demo records each task that ran on a worker that did not make it. This is the line of one run on the test Mac:

```text
tasks that a thief took: 8, the largest: 1,000,000, 500,000, 500,000, 250,000, 250,000 payments
```

A thief took the half with 1,000,000 payments, and split it on its own deque. Other thieves took the pieces of 500,000 and 250,000. In three runs, thieves took 5 to 8 tasks, and the five largest sizes were the same.

Now count the forks. 64 leaves need 63 splits, so the tasks forked 63 times. Thieves took 5 to 8 of these tasks. The worker that forked ran the other 55 to 58 tasks itself, in its call of `join()`. So `join()` does not only wait: when the task is still on the deque, the worker takes it back and runs it.

In the video, the workers are four cooks, and each deque is a stack of payment slips.

Next action: run the box below three times, and compare the line of the thieves."""

def fig_deque(wide):
    label = ("The deque of worker 1 after six forks. It holds six tasks: 1,000,000 payments at the bottom, then 500,000, 250,000, "
             "125,000, 62,500, and 31,250 at the top. Worker 1 forks and takes at the top. A thief takes the task at the bottom, "
             "which is the oldest and the largest.")
    sizes = ("1,000,000", "500,000", "250,000", "125,000", "62,500", "31,250")
    if wide:
        s = Svg(700, 134, label)
        s.text(35, 18, "A thief takes from this end", "cap", "start")
        s.text(665, 18, "Worker 1 forks and takes at this end", "cap", "end")
        for i, t in enumerate(sizes):
            s.card(35 + i * 106, 58, 100, 44, t, "acc" if i == 0 else "sky", "lbl num")
        s.line(85, 54, 85, 28, "ln", head=True)
        s.line(600, 28, 600, 54, "ln", head=True)
        s.line(630, 54, 630, 28, "ln", head=True)
        s.text(35, 124, "The bottom: the oldest task", "cap mute", "start")
        s.text(665, 124, "The top: the newest task", "cap mute", "end")
        return s.svg()
    s = Svg(340, 352, label)
    s.text(170, 16, "The top: worker 1 forks and takes here", "cap sm")
    s.line(150, 24, 150, 46, "ln", head=True)
    s.line(190, 46, 190, 24, "ln", head=True)
    for i, t in enumerate(reversed(sizes)):
        s.card(90, 50 + i * 42, 160, 36, t, "acc" if i == 5 else "sky", "lbl num")
    s.line(170, 300, 170, 322, "ln", head=True)
    s.text(170, 342, "The bottom: a thief takes the oldest task", "cap sm")
    return s.svg()

FIG1 = figure("A thief took the oldest task of the deque, and that was the largest: 1,000,000 payments",
              "The deque of worker 1 after its first six forks. Each card is one task, with its number of payments.",
              fig_deque(True), fig_deque(False),
              "The sizes are the splits of the demo. The line of the thieves on the test Mac started with 1,000,000, 500,000, 500,000 in each of three runs.")

# ------------------------------------------------------------------ part 3
S2 = body("""Fork one half, compute the other half on this thread, and only then join. With `join` directly after `fork`, the two halves run one after the other.

@ORDER@

The two orders compile, and the two give the right total. The demo counts the leaves that run at the same time. With `-Pargs=wrong`, it uses the second order. One run on the test Mac:

```text
one thread:  842 ms
ForkJoinPool-1-worker-1    48 leaves
ForkJoinPool-1-worker-2    14 leaves
ForkJoinPool-1-worker-3     2 leaves
wrong order, threshold 50,000: 825 ms, same total: true
tasks that a thief took: 2, the largest: 500,000, 62,500 payments
most leaves at the same time: 1
```

The pool of 4 workers took 824 to 836 ms in three runs, and one thread took 821 to 842 ms. One leaf ran at a time.

Why? The worker forks the left half and calls `join` at once. At that time, the right half is only an object, and no thread works on it. A thief can take the left half, and then the worker waits for the thief. The right half starts when the left half is complete. This occurs at each split, so one leaf runs at a time.

So a right total does not show that the work ran in parallel. Measure the time, or count as the demo does.

The demo has three more orders. On the test Mac, three runs of each gave these results:

- `late` computes the right half before the fork: 823 to 831 ms, and one leaf at a time.
- `nofork` calls `compute` on the two halves: 826 to 895 ms, and one leaf at a time.
- `invokeall` calls `invokeAll(left, right)`: 213 to 229 ms, and four leaves at a time.

`invokeAll` is a method of `ForkJoinTask` that runs the two tasks and returns when the two are done. With it, you cannot write the wrong order.

Next action: run the box below with `wrong`, and read the last line.""",
 ORDER=pair('''// right: fork, compute, join
left.fork();
long rightFees = right.compute();     // this thread works, and a thief can take the left half
return left.join() + rightFees;

// wrong: fork, join, compute
left.fork();
long leftFees = left.join();          // this thread waits, and the right half did not start
return leftFees + right.compute();''',
            '''// right: fork, compute, join
left.fork()
val rightFees = right.compute()       // this thread works, and a thief can take the left half
return left.join() + rightFees

// wrong: fork, join, compute
left.fork()
val leftFees = left.join()            // this thread waits, and the right half did not start
return leftFees + right.compute()'''))

rows2 = [("One thread", 842, "842 ms", "stone"), ("Fork, join, compute", 825, "825 ms", "sky"), ("Fork, compute, join", 210, "210 ms", "mint")]
aria2 = ("Three bars. One thread took 842 milliseconds. The pool of 4 workers with the order fork, join, compute took 825 milliseconds. "
         "The pool with the order fork, compute, join took 210 milliseconds.")
FIG2 = figure("With `join` before `compute`, the pool of 4 workers took 825 ms, and one thread took 842 ms",
              "The time for the fees of 2,000,000 payments, in milliseconds. The two lower bars are the pool of 4 workers.",
              bars(rows2, 900, aria2, 1, True), bars(rows2, 900, aria2, 1, False),
              "One run of `WorkStealingDemo` with `wrong` on the test Mac (842 and 825 ms), and one run with no argument (210 ms). Three runs of each: 824 to 836 ms, and 210 to 211 ms.")

# ------------------------------------------------------------------ part 4
S3 = """Choose a threshold that gives each worker many leaves, and keeps each leaf much larger than the cost of one task. Then measure.

The second argument of the demo is the threshold. On the test Mac, three runs of each threshold gave these times on the pool of 4 workers:

- 1,000,000: 2 leaves, and 420 to 451 ms.
- 50,000: 64 leaves, and 210 to 211 ms.
- 500: 4,096 leaves, and 217 to 229 ms.
- 1: 2,000,000 leaves, and 378 to 396 ms.

One thread took 819 to 850 ms in these runs.

A threshold of 1,000,000 is too large. The pile splits one time, and two leaves are work for only two workers. The last line of the run says `most leaves at the same time: 2`.

A threshold of 1 is too small. Each leaf is one fee, which is about 100 steps of arithmetic. For 2,000,000 leaves, the code makes about 4,000,000 task objects, and it forks about 2,000,000 of them. The time was almost twice the time of 64 leaves.

Between 500 and 50,000, the time was the same within the load of the computer. So the exact value is not important. Two limits are important: many more leaves than workers, and leaves that are much larger than one task object.

The Javadoc of `ForkJoinTask` gives a rough rule for the size of a task: more than 100 and fewer than 10,000 basic steps of computation. A leaf of 500 payments has about 50,000 steps, and a leaf of 31,250 payments has about 3 million. The two were as fast in this demo, where each payment costs the same. Start from the rule, and then measure with your data.

Next action: run the box below with three thresholds, and write the time of each run."""

rows3 = [("1,000,000: 2 leaves", 433, "433 ms", "stone"), ("50,000: 64 leaves", 210, "210 ms", "mint"),
         ("500: 4,096 leaves", 217, "217 ms", "mint"), ("1: 2,000,000 leaves", 378, "378 ms", "stone")]
aria3 = ("Four bars, one for each threshold. A threshold of 1,000,000 gives 2 leaves and 433 milliseconds. 50,000 gives 64 leaves and "
         "210 milliseconds. 500 gives 4,096 leaves and 217 milliseconds. A threshold of 1 gives 2,000,000 leaves and 378 milliseconds.")
FIG3 = figure("A threshold of 1 gave 2,000,000 leaves and 378 ms; a threshold of 500 gave 4,096 leaves and 217 ms",
              "The time of the pool of 4 workers for each threshold, in milliseconds. Each row gives the threshold and the number of leaves.",
              bars(rows3, 480, aria3, 3, True), bars(rows3, 480, aria3, 3, False),
              "The first run of each threshold on the test Mac. Three runs of each: 420 to 451 ms, 210 to 211 ms, 217 to 229 ms and 378 to 396 ms.")

# ------------------------------------------------------------------ part 5
S4 = """A parallel stream splits its data in the same way. It runs the pieces on `ForkJoinPool.commonPool()` and on the thread that started the stream.

The common pool is one `ForkJoinPool` that the JVM makes for the full program. The Javadoc of `ForkJoinPool` gives its default size: the number of processors minus one. The test Mac has 12 cores, so its common pool has a parallelism of 11.

`StreamThreadsDemo` sends 2,000 items of arithmetic through `IntStream.range(0, 2_000).parallel()`, and counts the items of each thread. One run on the test Mac:

```text
cores: 12, parallelism of the common pool: 11
the parallel stream ran on 12 threads
  main: 125 of 2,000 items
  11 workers of the common pool: 1,875 of 2,000 items
supplyAsync with no pool ran on ForkJoinPool.commonPool-worker-11
```

The stream ran on 12 threads in each of three runs: the 11 workers and `main`. The thread `main` started the stream, and it did 125 to 188 of the items. The caller works too, and that is the reason for the "minus one" of the default size.

The last line is from `CompletableFuture.supplyAsync` with no pool. Its task ran on a worker of the same common pool. So each parallel stream and each async step with no pool share these 11 workers.

A stream has no parameter for its pool. The size of the common pool is a system property of the JVM, and the pool reads it one time. With `-Pargs=3`, the demo sets the property before the first use of the pool. These are the first three lines of that run:

```text
cores: 12, parallelism of the common pool: 3
the parallel stream ran on 4 threads
  main: 500 of 2,000 items
```

For a real program, give the property to the `java` command: `-Djava.util.concurrent.ForkJoinPool.common.parallelism=3`. In a test on the test Mac, the demo printed the same three lines with this option.

Next action: run the box below, and count the threads of the stream."""

def fig_common(wide):
    label = ("Two users and the threads that ran their work. A parallel stream ran on main, the thread of the caller, which did 125 of "
             "2,000 items, and on the 11 workers of the common pool, which did 1,875 items. A supplyAsync with no pool also ran on "
             "a worker of the common pool.")
    if wide:
        s = Svg(700, 150, label)
        s.card(20, 8, 270, 50, "A parallel stream", "sky")
        s.card(20, 92, 270, 50, "supplyAsync with no pool", "sky")
        s.card(410, 8, 270, 50, "main, the caller", "stone", sub="125 of 2,000 items")
        s.card(410, 92, 270, 50, "11 workers of the common pool", "acc", sub="1,875 of 2,000 items")
        s.line(294, 28, 406, 28, "ln", head=True)
        s.line(294, 46, 406, 104, "ln", head=True)
        s.line(294, 122, 406, 122, "ln", head=True)
        return s.svg()
    s = Svg(340, 182, label)
    s.card(3, 6, 163, 50, "A parallel stream", "sky")
    s.card(174, 6, 163, 50, "supplyAsync", "sky", sub="with no pool")
    s.card(3, 126, 163, 50, "main, the caller", "stone", sub="125 items")
    s.card(174, 126, 163, 50, "11 workers", "acc", sub="1,875 items")
    s.line(60, 60, 60, 122, "ln", head=True)
    s.line(120, 60, 215, 122, "ln", head=True)
    s.line(285, 60, 285, 122, "ln", head=True)
    return s.svg()

FIG4 = figure("The stream ran on 12 threads: the 11 workers of the common pool and `main`",
              "Two users of the common pool on the left or at the top, and the threads that ran their work. An arrow goes from a user to a thread that ran its work.",
              fig_common(True), fig_common(False),
              "One run of `StreamThreadsDemo` on the test Mac. In three runs, `main` did 125 to 188 of the 2,000 items. On a phone, the common pool is the card `11 workers`.")

# ------------------------------------------------------------------ part 6
S5 = """A parallel stream is faster only when the work is large. Measure the two forms with data of the real size before you keep `parallel()`.

`WorthItDemo` adds up an array of numbers with `Arrays.stream(numbers).sum()`, and then with `parallel()` before the `sum()`. It prints the mean time of one sum in microseconds (`us`), after two rounds with no measure. One run on the test Mac:

```text
     numbers      sequential        parallel
       1,000          0.3 us         25.5 us
     100,000         30.2 us         39.9 us
  10,000,000      3,190.5 us        682.6 us
```

For 1,000 numbers, the parallel stream took 25.2 to 28.8 us in three runs, and the sequential stream took 0.3 us. The split and the join of the pieces cost about 25 us, and the sum of 1,000 numbers is not worth that cost. For 100,000 numbers, the parallel stream was still slower: 39.9 to 50.6 us against 30.2 to 33.3 us. For 10,000,000 numbers, it was about 4.5 times faster, on 12 threads.

The source of the stream also counts. With `-Pargs=list`, the demo adds up 1,000,000 numbers from an `ArrayList` and from a `LinkedList`:

```text
1,000,000 in      sequential        parallel
   ArrayList        600.2 us        302.8 us
  LinkedList      2,210.5 us      3,055.6 us
```

In three runs, the parallel stream over the `ArrayList` took about half the time of the sequential one. Over the `LinkedList`, it was slower: 3,035 to 3,085 us against 2,184 to 2,235 us. An `ArrayList` splits at the middle of its array in one step. A `LinkedList` has no middle to jump to, so the stream walks the list to cut each piece off.

This demo is a rough measure with `System.nanoTime()`, and its times change with the load of the computer. For a number that you report, use JMH, the benchmark tool of the OpenJDK project.

Next action: run the box below, and find the size where the parallel stream wins."""

def fig_worth(wide):
    label = ("A grid with the mean time of one sum. For 1,000 numbers: sequential 0.3 microseconds, parallel 25.5 microseconds. "
             "For 100,000 numbers: sequential 30.2, parallel 39.9. For 10,000,000 numbers: sequential 3,190.5, parallel 682.6.")
    rows = (("1,000", "0.3 us", "25.5 us"), ("100,000", "30.2 us", "39.9 us"), ("10,000,000", "3,190.5 us", "682.6 us"))
    if wide:
        return grid(True, label, ("Numbers in the array", "Sequential stream", "Parallel stream"), rows, (0, 2),
                    (20, 250, 480), (200, 200, 200), ("stone", "sky", "sky"))
    return grid(False, label, ("Numbers", "Sequential", "Parallel"), rows, (0, 2), (5, 119, 233), (102, 102, 102), ("stone", "sky", "sky"))

FIG5 = figure("For 1,000 numbers, the parallel stream took 25.5 us against 0.3 us; for 10,000,000, it took 682.6 us against 3,190.5 us",
              "The mean time of one sum in microseconds (us), for three sizes of the array. A smaller number is better.",
              fig_worth(True), fig_worth(False),
              "One run of `WorthItDemo` on the test Mac. In three runs, the parallel sum of 1,000 numbers took 25.2 to 28.8 us.")

# ------------------------------------------------------------------ part 7
S6 = body("""In a parallel stream, write to no object that the threads share. Let `toList()`, `collect`, `sum` or `reduce` build the result.

`SharedStateDemo` puts 100,000 ids in a list in four ways. The first way is the mistake, and the last way is the fix:

@SHARED@

One run on the test Mac:

```text
shared ArrayList:   14,970 of 100,000 ids, in order: false
synchronized list:  100,000 of 100,000 ids, in order: false
forEachOrdered:     100,000 of 100,000 ids, in order: true
toList():           100,000 of 100,000 ids, in order: true
shared long[] sum:  1,613,199,617
mapToLong().sum():  4,999,950,000
```

The shared `ArrayList` kept 14,970 to 22,791 of the 100,000 ids in three runs, with no error and no warning. `ArrayList.add` reads the size, writes the element and writes the new size. Twelve threads do these steps at the same time, and one write replaces another. The shared sum has the same fault: `total[0] += id` is a read, an add and a write. It gave 840,835,061 to 1,613,199,617 in place of 4,999,950,000.

The result changes from run to run. With `-Pargs=loop`, the demo fills the shared list 300 times in one JVM. In three runs, 38 to 54 of the 300 rounds threw an `ArrayIndexOutOfBoundsException`, and 2 to 4 rounds kept all 100,000 ids. So a test of this code can pass.

A synchronized list kept each id, but not the order. `forEach` on a parallel stream runs in the order in which the threads arrive. `forEachOrdered` kept the order, and it takes one id at a time. `toList()` is the fix. Each thread collects its piece on its own, and the stream joins the pieces in the order of the source.

Next action: run the box below three times, and write the first line of each run.""",
 SHARED=pair('''List<Integer> shared = new ArrayList<>();
ids.parallelStream().forEach(id -> shared.add(id));                      // many threads, one ArrayList

List<Integer> collected = ids.parallelStream().map(id -> id).toList();   // the stream builds the list''',
             '''val shared = ArrayList<Int>()
ids.parallelStream().forEach { id -> shared.add(id) }                    // many threads, one ArrayList

val collected = ids.parallelStream().map { it }.toList()                 // the stream builds the list'''))

rows6 = [("Shared ArrayList", 14970, "14,970 ids", "stone"), ("toList()", 100000, "100,000 ids", "mint")]
aria6 = ("Two bars. The shared ArrayList kept 14,970 of 100,000 ids. The list from toList kept all 100,000 ids.")
FIG6 = figure("The shared `ArrayList` kept 14,970 of the 100,000 ids, and `toList()` kept all of them",
              "The number of ids in the list after a parallel stream over 100,000 ids. The dashed line is the full number.",
              bars(rows6, 100000, aria6, 0, True, ref=(100000, "100,000 ids")), bars(rows6, 100000, aria6, 0, False, ref=(100000, "100,000 ids")),
              "One run of `SharedStateDemo` on the test Mac. In three runs, the shared list kept 14,970 to 22,791 ids, and `toList()` kept 100,000 ids in their order.")

# ------------------------------------------------------------------ part 8
S7 = """Keep each call that waits out of a parallel stream. Such a call holds a worker of the common pool, and each other task of the program waits for a worker.

`StarvationDemo` makes 48 lookups at a stock service in one parallel stream. Each lookup waits 300 ms in `Thread.sleep`. When 12 lookups run, a second thread gives the common pool a tiny task with `supplyAsync` and no pool. The tiny task returns the name of its thread. One run on the test Mac:

```text
   14 ms  blocking: common pool parallelism 11, 48 lookups of 300 ms
  959 ms  tiny task waited 920 ms, then ran on ForkJoinPool.commonPool-worker-11
 1267 ms  all lookups done
the common pool had 11 threads at the most
```

The tiny task waited 918 to 922 ms in three runs. Each of the 11 workers was in a lookup, and the pool started no new thread. A `ForkJoinPool` does not know that a worker waits. For the pool, that worker is busy.

In a real program, the tiny task is a request of another part of the code, which knows nothing about the stock service.

The fix is a pool of its own for the calls that wait. With `-Pargs=io`, the demo starts each lookup with `CompletableFuture.runAsync(lookup, io)` on a fixed pool of 48 threads. These are the first three lines of one run:

```text
   14 ms  io: common pool parallelism 11, 48 lookups of 300 ms
   38 ms  tiny task waited 0 ms, then ran on ForkJoinPool.commonPool-worker-1
  346 ms  all lookups done
```

The tiny task waited 0 to 1 ms. The 48 lookups waited at the same time, and they were done at 345 to 347 ms in place of 1,267 to 1,268 ms. The lesson "Sizing a pool" gives the number of threads for such a pool.

The JDK also has `ForkJoinPool.managedBlock`. It tells the pool that a worker starts to wait, and the pool can start a spare thread. With `-Pargs=managed`, the tiny task waited 1 ms, and the common pool grew to 48 threads. Use it for code that you cannot move to another pool. For your own calls, a pool with a size that you chose is easier to control.

Next action: run the box below in the three modes, and write how long the tiny task waited."""

rows7 = [("Lookups in a parallel stream", 920, "920 ms", "stone"), ("Lookups on a pool of their own", 0, "0 ms", "mint"),
         ("Lookups with managedBlock", 1, "1 ms", "mint")]
aria7 = ("Three bars for the wait of the tiny task. With the lookups in a parallel stream, it waited 920 milliseconds. With the lookups "
         "on a pool of their own, it waited 0 milliseconds. With managedBlock, it waited 1 millisecond.")
FIG7 = figure("With the lookups in a parallel stream, a tiny task waited 920 ms for a worker of the common pool",
              "How long the tiny task waited for a thread of the common pool, in milliseconds, for three places of the 48 lookups.",
              bars(rows7, 1000, aria7, 0, True), bars(rows7, 1000, aria7, 0, False),
              "The first run of each mode of `StarvationDemo` on the test Mac. In three runs: 918 to 922 ms, 0 to 1 ms, and 1 ms.")

# ------------------------------------------------------------------ the record
DOCS = "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/"
L = {
 "id": "exec-08",
 "format": 2,
 "title": "ForkJoinPool, work stealing and parallel streams",
 "minutes": 75,
 "goal": "By the end, you can write a `RecursiveTask` that splits a job with fork, compute and join, and explain how idle workers steal tasks. You can say which threads run a parallel stream, and keep shared state and calls that wait out of it.",
 "before": [
  {"id": "exec-03", "idea": "Work that only computes needs about one thread for each core."},
  {"id": "exec-06", "idea": "With no pool, a `supplyAsync` task runs on the common pool that the whole JVM shares."},
  {"id": "exec-02", "idea": "A `ThreadPoolExecutor` has one queue, and each of its threads takes tasks from that queue."}
 ],
 "warmup": {
  "q": "A `RecursiveTask` splits 2,000,000 payments into 64 leaves on a pool of 4 workers. In `compute()`, it calls `left.fork()`, then `left.join()`, and then `right.compute()`. How many leaves run at the same time?",
  "options": ["4, because each worker takes leaves from the pool",
              "2, because the left half and the right half run together",
              "1",
              "None: a worker that joins its own task waits for all time"],
  "answer": 2,
  "why": "In three runs of `WorkStealingDemo` with `wrong` on the test Mac, the line said `most leaves at the same time: 1`. The pool of 4 workers took 824 to 836 ms, and one thread took 821 to 842 ms. The total was right in each run. With `right.compute()` between the fork and the join, 4 leaves ran at the same time, and the pool took 210 to 211 ms."
 },
 "sections": [
  {"h": "Split a job in half until a piece is small", "body": S0, "figure": FIG0,
   "refs": [{"title": "RecursiveTask (Java SE 25 API)", "url": DOCS + "concurrent/RecursiveTask.html", "kind": "docs"}],
   "try": {"title": "Count the leaves", "minutes": 3,
    "steps": ["Read the class `Fees` in `WorkStealingDemo`, and find the fork, the compute and the join.",
              "Run the command of the box from the `labs` folder.",
              "Write the time of one thread, the time of the pool, and the leaves of each worker."],
    "code": jv("WorkStealingDemo"),
    "expect": "The run prints `same total: true`, 16 leaves for each of the 4 workers, and `most leaves at the same time: 4`. On the test Mac, one thread took 819 to 824 ms in three runs, and the pool took 210 to 211 ms. Your times are different, and they change with the load of the computer."}},
  {"h": "An idle worker steals the oldest task, and that task is the largest", "body": S1, "figure": FIG1,
   "refs": [{"title": "ForkJoinPool (Java SE 25 API)", "url": DOCS + "concurrent/ForkJoinPool.html", "kind": "docs"}],
   "try": {"title": "Read the line of the thieves", "minutes": 3,
    "steps": ["Find the field `madeBy` in `WorkStealingDemo`, and read the first line of `compute`.",
              "Run the command of the box three times.",
              "Write the number of tasks that a thief took in each run, and the largest size."],
    "code": jv("WorkStealingDemo"),
    "expect": "The largest task that a thief took has 1,000,000 payments, and the next ones have 500,000 and 250,000. On the test Mac, thieves took 5 to 8 of the 63 forked tasks in three runs. Your count can be different in each run."}},
  {"h": "Fork, compute, then join: the other order runs one leaf at a time", "body": S2, "figure": FIG2,
   "refs": [{"title": "ForkJoinTask (Java SE 25 API): fork, join, invokeAll", "url": DOCS + "concurrent/ForkJoinTask.html", "kind": "docs"}],
   "try": {"title": "Run the wrong order", "minutes": 4,
    "steps": ["Add `-Pargs=wrong` to the command of the box, and run it.",
              "Compare the time of the pool with the time of one thread, and read the last line.",
              "Run it again with `-Pargs=invokeall`."],
    "code": jv("WorkStealingDemo"),
    "expect": "With `wrong`, the last line is `most leaves at the same time: 1`, and the pool is about as slow as one thread. With `invokeall`, the last line says 4. On the test Mac, three runs gave 824 to 836 ms with `wrong`, and 213 to 229 ms with `invokeall`. The total is right in each run."}},
  {"h": "Choose a threshold that gives each worker many leaves", "body": S3, "figure": FIG3,
   "try": {"title": "Three thresholds", "minutes": 4,
    "steps": ["Run the command of the box with `-Pargs=\"right 1000000\"`, and read the last line.",
              "Run it with `-Pargs=\"right 500\"`.",
              "Run it with `-Pargs=\"right 1\"`, and compare the three times."],
    "code": jv("WorkStealingDemo"),
    "expect": "With 1,000,000, the run has 2 leaves, and the last line says 2. With 500, it has 4,096 leaves and about the time of the default. With 1, it has 2,000,000 leaves and almost twice that time. On the test Mac, three runs gave 420 to 451 ms, 217 to 229 ms and 378 to 396 ms."}},
  {"h": "A parallel stream runs on the common pool and on the thread of the caller", "body": S4, "figure": FIG4,
   "refs": [{"title": "ForkJoinPool (Java SE 25 API): the common pool and its properties", "url": DOCS + "concurrent/ForkJoinPool.html", "kind": "docs"}],
   "try": {"title": "Count the threads of a stream", "minutes": 3,
    "steps": ["Write the number of threads that you expect for a parallel stream on your computer.",
              "Run `StreamThreadsDemo` with the command of the box.",
              "Add `-Pargs=3` to the command, and run it again."],
    "code": jv("StreamThreadsDemo"),
    "expect": "The stream runs on one thread for each core: the workers of the common pool, and `main`. On the test Mac with 12 cores, that was 12 threads in three runs, and `main` did 125 to 188 of the 2,000 items. With `3`, the stream ran on 4 threads, and `main` did 500 items."}},
  {"h": "Measure a parallel stream before you keep it", "body": S5, "figure": FIG5,
   "refs": [{"title": "JMH, the Java Microbenchmark Harness (OpenJDK)", "url": "https://github.com/openjdk/jmh", "kind": "read"}],
   "try": {"title": "Find the size where parallel wins", "minutes": 3,
    "steps": ["Write which of the three sizes you expect to be faster with `parallel()`.",
              "Run `WorthItDemo` with the command of the box.",
              "Add `-Pargs=list` to the command, and run it again."],
    "code": jv("WorthItDemo"),
    "expect": "On the test Mac, the parallel stream was slower for 1,000 numbers (25.2 to 28.8 us against 0.3 us) and for 100,000 numbers. It was about 4.5 times faster for 10,000,000 numbers. With `list`, it took about half the time over the `ArrayList`, and it was slower over the `LinkedList`. Your sizes and times can be different."}},
  {"h": "Let the stream build the result, and share no state", "body": S6, "figure": FIG6,
   "refs": [{"title": "java.util.stream (Java SE 25 API): side effects and mutable reduction", "url": DOCS + "stream/package-summary.html", "kind": "docs"}],
   "try": {"title": "Lose ids with no error", "minutes": 3,
    "steps": ["Read `SharedStateDemo`, and write the number of ids that you expect in the shared `ArrayList`.",
              "Run the command of the box three times.",
              "Add `-Pargs=loop` to the command, and run it one time."],
    "code": jv("SharedStateDemo"),
    "expect": "The shared `ArrayList` has a different number of ids in each run, and `toList()` has 100,000 ids in their order. On the test Mac, the shared list kept 14,970 to 22,791 ids in three runs. With `loop`, 38 to 54 of 300 rounds threw an `ArrayIndexOutOfBoundsException`."}},
  {"h": "A call that waits holds a worker of the common pool", "body": S7, "figure": FIG7,
   "try": {"title": "Make a tiny task wait", "minutes": 4,
    "steps": ["Run `StarvationDemo` with the command of the box, and read how long the tiny task waited.",
              "Add `-Pargs=io` to the command, and run it again.",
              "Run it with `-Pargs=managed`, and read the last line."],
    "code": jv("StarvationDemo"),
    "expect": "With no argument, the tiny task waits for most of the run. With `io` and with `managed`, it waits about 1 ms. On the test Mac with 11 workers, three runs gave 918 to 922 ms, 0 to 1 ms, and 1 ms. With `managed`, the last line was `the common pool had 48 threads at the most`."}}
 ],
 "analogy": "Four cooks add up a pile of payment slips after the restaurant closes. Each cook has a stack. A cook halves the pile, puts one half on top of the stack, and halves the other half again. When a bundle is small, the cook adds it up. A cook with no slips takes the bundle at the bottom of the stack of another cook, and that bundle is the largest one. Nobody gives out work.\n\nThe picture breaks at a call that waits. In a real kitchen, each person sees a cook on the phone, and a colleague takes the pile of that cook. The pool does not see that a worker waits.",
 "in_your_world": "You meet this pool each time back-end code says `parallelStream()` or `parallel()`, and each time a `CompletableFuture` step names no pool. The JVM has one common pool for all of them. Search your code for `parallelStream()` and `.parallel()`. For each place, ask two questions. Does the code inside write to shared state? Does it wait for a network, a disk or a lock?",
 "mistake": "The usual mistake is a call that waits inside a parallel stream, such as `ids.parallelStream().map(client::load)`. On a test computer, it looks like a fast way to make calls in parallel. In production, the calls hold the workers of the common pool, and each other parallel stream and async step waits. In `StarvationDemo`, a tiny task waited 918 to 922 ms on the test Mac. Start such calls with `supplyAsync(call, io)` on a pool of their own, and join the futures.",
 "compare": {
  "title": "The task of the demo in Java and Kotlin",
  "java": {"title": "WorkStealingDemo.java (the class Fees)", "src": cut(f"{lab}/demo/{P}/WorkStealingDemo.java", "    static final class Fees", "    public static void main")},
  "kotlin": {"title": "WorkStealingDemo.kt (the class Fees)", "src": cut(f"{lab}/demo/{K}/WorkStealingDemo.kt", "private class Fees(", "/**")},
  "note": "The two versions ran on the test Mac, and the two printed 64 leaves, the same total and 4 leaves at the same time. The Java version took 210 to 211 ms in three runs. The Kotlin version took 291 ms in one run, at a time when the computer had more load.\n\nThree details are different in Kotlin. The class calls the constructor of its parent: `RecursiveTask<Long>()`. The shift `>>>` is the function `ushr`. And `switch` is `when`, with `ForkJoinTask.invokeAll(left, right)` in place of the plain `invokeAll`."
 },
 "worked": {
  "title": "Make the tip report parallel, and keep it right",
  "steps": [
   {"say": "The report adds up the tips of each waiter over the 400,000 sales of one year. There are 40 waiters. A teammate made the loop parallel. Before you read on, find what breaks.",
    "code": "Map<String, Long> shared = new HashMap<>();\nsales.parallelStream().forEach(s -> shared.merge(s.waiter(), s.tipCents(), Long::sum));   // one HashMap, many threads", "lang": "java",
    "alt_lang": "kotlin", "alt_code": "val shared = HashMap<String, Long>()\nsales.parallelStream().forEach { s -> shared.merge(s.waiter, s.tipCents, Long::plus) }   // one HashMap, many threads"},
   {"say": "Many threads call `merge` on one `HashMap`. `TipReportDemo` runs this code five times. In three runs on the test Mac, 8 of the 15 rounds lost tips: the map had 57.5% to 71.4% of them. The other 7 rounds threw a `ConcurrentModificationException`. Let the stream build the map. With `groupingBy`, the map had 100.0% of the tips in each run.",
    "code": "Map<String, Long> tipsByWaiter = sales.parallelStream()\n        .collect(Collectors.groupingBy(Sale::waiter, Collectors.summingLong(Sale::tipCents)));   // the stream builds the map", "lang": "java",
    "alt_lang": "kotlin", "alt_code": "val tipsByWaiter: Map<String, Long> = sales.parallelStream()\n    .collect(Collectors.groupingBy({ s: Sale -> s.waiter }, Collectors.summingLong { s: Sale -> s.tipCents }))   // the stream builds the map"},
   {"say": "The report also needs the name of each waiter, and the staff service takes 20 ms for one name. Do not call it in the parallel stream of the sales. There are only 40 waiters, so ask one time for each waiter, after the totals, on a pool for calls that wait. In the demo, the 40 calls took 27 to 33 ms on a pool of 40 threads. They took 101 to 107 ms in a parallel stream, where they also held the common pool.",
    "code": "Map<String, CompletableFuture<String>> calls = waiters.stream()\n        .collect(Collectors.toMap(id -> id, id -> CompletableFuture.supplyAsync(() -> staffName(id), io)));\nMap<String, String> names = new HashMap<>();\ncalls.forEach((id, name) -> names.put(id, name.join()));          // the thread of the report waits", "lang": "java",
    "alt_lang": "kotlin", "alt_code": "val calls = waiters.associateWith { id -> CompletableFuture.supplyAsync({ staffName(id) }, io) }\nval names = calls.mapValues { (_, name) -> name.join() }           // the thread of the report waits"},
   {"say": "Last question: is `parallelStream()` worth it for the totals? Do not guess. The demo runs the two forms 100 times, after two rounds with no measure. On the test Mac, the sequential form took 6.94 to 7.53 ms, and the parallel form took 1.01 to 1.15 ms. So `parallelStream()` stays here. For 1,000 sales, measure again.", "code": "", "lang": ""}
  ]
 },
 "lab": {
  "title": "Fork the card fees of the year, then fix two parallel streams",
  "minutes": 15,
  "files": [f"{lab}/main/{P}/LedgerFees.java", f"{lab}/main/{P}/ParallelPitfalls.java", f"{lab}/main/{P}/FeeModel.java", f"{lab}/main/{P}/StockLookup.java"],
  "run": "./gradlew :executors:test --tests 'workbench.executors.l08.*'",
  "steps": [
   "Run the tests, and read the Javadoc of `LedgerFees` and of `ParallelPitfalls`. On the test Mac, all six tests failed before the work.",
   "Write the leaf of `LedgerFees.compute`. For a range of `threshold` entries or fewer, add up `fees.feeCents(amounts[i])` in a loop.",
   "Write the split. Make two `LedgerFees` with the private constructor, fork one half, compute the other half, and then join.",
   "Fix `flaggedIds`. Keep `parallelStream()`, remove the shared list, and end the stream with `.map(Payment::id).toList()`.",
   "Fix `stockLevels`. Start one `supplyAsync(() -> stock.level(product), io)` for each product, and join the futures after that. Then run the tests three times."
  ],
  "hints": [
   "`runsHalvesInParallel` fails with `the two halves did not run at the same time` when `join` comes before `compute`. The test waits 5 seconds before it fails.",
   "`(from + to) >>> 1` gives the middle of the range, also for a very large array.",
   "In `stockLevels`, make all the futures before you join one of them. One stream that maps to `supplyAsync` and then to `join` runs one lookup at a time, and `stockLevelsRunsAllAtOnce` fails."
  ],
  "done_when": "All six tests in `ForkJoinTest` pass in three runs in sequence."
 },
 "drill": {
  "title": "A RecursiveTask from memory",
  "minutes": 5,
  "prompt": "Close this page. Write a `RecursiveTask<Long>` that finds the largest payment in a `long[]`, with a threshold of 10,000. Add the line that runs it on the common pool. Then compare your code with the answer. Is your `compute()` between the `fork()` and the `join()`?",
  "answer": {"lang": "java", "title": "MaxAmount.java", "src": "class MaxAmount extends RecursiveTask<Long> {\n    final long[] a;\n    final int from, to;\n\n    MaxAmount(long[] a, int from, int to) { this.a = a; this.from = from; this.to = to; }\n\n    @Override\n    protected Long compute() {\n        if (to - from <= 10_000) {                       // a leaf\n            long max = Long.MIN_VALUE;\n            for (int i = from; i < to; i++) max = Math.max(max, a[i]);\n            return max;\n        }\n        int mid = (from + to) >>> 1;\n        MaxAmount left = new MaxAmount(a, from, mid);\n        MaxAmount right = new MaxAmount(a, mid, to);\n        left.fork();\n        long r = right.compute();                        // between the fork and the join\n        return Math.max(left.join(), r);\n    }\n}\n\nlong max = ForkJoinPool.commonPool().invoke(new MaxAmount(amounts, 0, amounts.length));",
   "alt": {"lang": "kotlin", "title": "MaxAmount.kt", "src": "class MaxAmount(val a: LongArray, val from: Int, val to: Int) : RecursiveTask<Long>() {\n    override fun compute(): Long {\n        if (to - from <= 10_000) {                       // a leaf\n            var max = Long.MIN_VALUE\n            for (i in from until to) max = maxOf(max, a[i])\n            return max\n        }\n        val mid = (from + to) ushr 1\n        val left = MaxAmount(a, from, mid)\n        val right = MaxAmount(a, mid, to)\n        left.fork()\n        val r = right.compute()                          // between the fork and the join\n        return maxOf(left.join(), r)\n    }\n}\n\nval max = ForkJoinPool.commonPool().invoke(MaxAmount(amounts, 0, amounts.size))"}}
 },
 "recap": [
  "A `RecursiveTask` splits its range until a piece is at the threshold or below it, and then it adds that leaf up in a loop.",
  "Each worker forks to the top of its own deque. An idle worker steals the oldest task of another deque, which is the largest.",
  "Fork one half, compute the other, then join. With `join` before `compute`, one leaf ran at a time, and the total was still right.",
  "A threshold must give many more leaves than workers, and leaves that are much larger than one task object.",
  "A parallel stream runs on the common pool and on its caller. Measure it before you keep it, and let the stream build the result.",
  "A call that waits holds a worker of the common pool. Run such calls on a pool of their own."
 ],
 "quiz": [
  {"q": "Which body of `compute()` lets the two halves run at the same time?",
   "options": ["`left.fork(); long l = left.join(); return l + right.compute();`",
               "`return left.compute() + right.compute();`",
               "`left.fork(); long r = right.compute(); return left.join() + r;`",
               "`long r = right.compute(); left.fork(); long l = left.join(); return l + r;`"],
   "answer": 2,
   "why": "Only the third body gives the left half to the pool and then keeps this thread at work on the right half. In `WorkStealingDemo` on the test Mac, that order ran 4 leaves at the same time. The modes `wrong`, `nofork` and `late` are the other three bodies, and each ran 1 leaf at a time. All four gave the right total."},
  {"q": "On the test Mac, a parallel stream makes 48 stock lookups, and each lookup waits 300 ms. At the same time, another thread calls `supplyAsync` with no pool for a tiny task. What occurs with the tiny task?",
   "options": ["It runs at once on a spare thread that the common pool starts",
               "It waits until a lookup gives a worker back",
               "It fails with a `RejectedExecutionException`",
               "It runs at once on the thread that called `supplyAsync`"],
   "answer": 1,
   "why": "The lookups held the 11 workers of the common pool, and the pool started no new thread. In three runs of `StarvationDemo`, the tiny task waited 918 to 922 ms. With the lookups on a pool of their own, it waited 0 to 1 ms."},
  {"q": "`List<String> ids = new ArrayList<>(); payments.parallelStream().forEach(p -> ids.add(p.id()));` runs over 100,000 payments. What did this code give in most runs on the test Mac?",
   "options": ["Fewer than 100,000 ids, with no error",
               "All 100,000 ids, in the order of the source",
               "All 100,000 ids, in a different order in each run",
               "A `ConcurrentModificationException` in each run"],
   "answer": 0,
   "why": "Many threads call `add` on one `ArrayList`, and one write replaces another. `SharedStateDemo` kept 14,970 to 22,791 ids in three runs. In its `loop` mode, 38 to 54 of 300 rounds threw an `ArrayIndexOutOfBoundsException`, and 2 to 4 rounds kept all ids. `payments.parallelStream().map(Payment::id).toList()` keeps each id and the order."},
  {"q": "Which pair of tools fits the two jobs? Job 1: the total of the card fees of 20 million payments in memory. Job 2: 300 calls to the stock service.",
   "options": ["Job 1: a pool of 300 threads. Job 2: a parallel stream",
               "One parallel stream that does the two jobs",
               "Job 1: a single thread executor. Job 2: `supplyAsync` with no pool",
               "Job 1: a parallel stream. Job 2: a pool for calls that wait"],
   "answer": 3,
   "why": "Work that computes on data in memory splits well, and the common pool has about one thread for each core. Calls that wait need a pool of their own. `supplyAsync` with no pool puts the calls on the common pool again, where they hold the workers."},
  {"q": "One part of a program calls `supplyAsync(task)` with no pool, and another part runs a `parallelStream()`. On JDK 25, which threads run the two?",
   "options": ["A new thread for each `supplyAsync` task, and the common pool for the stream",
               "The pool of the caller for `supplyAsync`, and the common pool for the stream",
               "The workers of `ForkJoinPool.commonPool()` for the two",
               "Virtual threads for the two"],
   "answer": 2,
   "why": "In `StreamThreadsDemo` on the test Mac, the stream ran on the 11 workers of the common pool and on `main`. The `supplyAsync` task ran on `ForkJoinPool.commonPool-worker-11`. So a task that waits in one of them slows the other.",
   "from": "exec-06"}
 ],
 "flashcards": [
  {"front": "In `compute()`, what is the right order of fork, compute and join?", "back": "Fork one half, compute the other half on this thread, then join the forked half. With `join` first, one leaf runs at a time."},
  {"front": "Where does a `ForkJoinPool` worker take its own tasks, and where does a thief take?", "back": "The worker forks and takes at the top of its deque (the newest task). A thief takes from the bottom (the oldest and largest task)."},
  {"front": "What is the default parallelism of the common pool?", "back": "The number of processors minus one: 11 on the test Mac with 12 cores. The property `java.util.concurrent.ForkJoinPool.common.parallelism` changes it."},
  {"front": "Which threads run a parallel stream?", "back": "The workers of the common pool, and the thread that started the stream."},
  {"front": "Why is a call that waits in a parallel stream a problem for the full program?", "back": "It holds a worker of the common pool. Each parallel stream and each async step with no pool share those workers."},
  {"front": "What does `ForkJoinPool.managedBlock` do?", "back": "It tells the pool that a worker starts to wait, and the pool can start a spare thread. In the demo, the common pool grew to 48 threads."},
  {"front": "When is a parallel stream slower than a sequential one?", "back": "When the work is small. On the test Mac, the sum of 1,000 numbers took about 25 us in parallel and 0.3 us in sequence."}
 ],
 "terms": [
  {"term": "ForkJoinPool", "plain": "A pool in which each worker has its own deque, and an idle worker steals tasks from another worker."},
  {"term": "RecursiveTask", "plain": "A fork/join task that returns a value. A `RecursiveAction` returns nothing."},
  {"term": "Work stealing", "plain": "An idle worker takes the oldest task from the deque of another worker."},
  {"term": "Deque", "plain": "A queue with two ends. Its worker uses the top, and thieves use the bottom."},
  {"term": "Threshold", "plain": "The size at which a task stops the split and adds its piece up in a loop."},
  {"term": "Leaf", "plain": "A piece at the threshold or below it, which one task adds up in a loop."},
  {"term": "Common pool", "plain": "The one `ForkJoinPool` of the JVM, for parallel streams and for async steps with no pool."},
  {"term": "ManagedBlocker", "plain": "The interface that tells a `ForkJoinPool` that a worker starts to wait, so the pool can add a spare thread."}
 ],
 "explain_back": {
  "prompt": "Explain to a teammate how four workers share one `RecursiveTask` over 2,000,000 payments, with nobody who gives out the work. Then explain why `left.fork(); left.join(); right.compute()` gives the right total and no speed.",
  "answer": "Each worker has its own deque. A task that splits forks one half to the top of the deque of its worker, and the worker goes on with the other half. An idle worker steals from the bottom of another deque. The task there is the oldest and the largest, so the thief splits it on its own deque, and a small number of steals spreads the work. `join` runs the forked task on this worker if no thief took it. With `join` directly after `fork`, the worker waits for the left half before the right half starts. A thief can take the left half, but the two halves of a split never run together. So one leaf runs at a time, and the time is about the time of one thread."
 },
 "deeper": {
  "minutes": 8,
  "body": "`PoolFactsDemo` in the lab prints four more facts. Run it with `./gradlew :executors:demo -Pmain=workbench.executors.l08.PoolFactsDemo`. On the test Mac, three runs printed the same lines, and each fact below is from them.\n\nA parallel stream that starts in a task of your own `ForkJoinPool` runs on that pool. A stream in a task of `new ForkJoinPool(3)` ran on `ForkJoinPool-1-worker-1`, `ForkJoinPool-1-worker-2` and `ForkJoinPool-1-worker-3`. The Javadoc of `ForkJoinTask.fork` gives the reason: a task forks into the pool that it runs in. So one heavy stream can get its own workers. Test this on your JDK before you depend on it.\n\nThe common pool does not shut down. After `shutdown()` and `shutdownNow()`, `isShutdown()` was `false`, and a parallel stream still gave its sum. The Javadoc of `ForkJoinPool` says the same. So a library cannot stop the pool for the full program.\n\nA parallel stream does not use `RecursiveTask`. The stack of a worker in the stream showed `ForEachOps$ForEachTask.compute`, called from `CountedCompleter.exec`. A `CountedCompleter` is a `ForkJoinTask` that counts its open subtasks, and runs an action when the count is zero. No thread waits in `join()` for it.\n\nThe scheduler of the virtual threads is also a `ForkJoinPool`, and it is not the common pool. A virtual thread printed itself as `VirtualThread[#37]/runnable@ForkJoinPool-2-worker-1`. JEP 444 describes that pool: it works in FIFO mode, so each worker takes its oldest task first. For your own pool, the constructor of `ForkJoinPool` has the parameter `asyncMode` for this mode.\n\nThe common pool has three more system properties, which the Javadoc of `ForkJoinPool` lists: `threadFactory`, `exceptionHandler` and `maximumSpares`. The last one limits the spare threads that `managedBlock` can add, and its default is 256."
 },
 "sources": [
  {"title": "ForkJoinPool (Java SE 25 API): work stealing, the common pool, its properties, managedBlock", "url": DOCS + "concurrent/ForkJoinPool.html"},
  {"title": "ForkJoinTask (Java SE 25 API): fork, join, invokeAll, the size of a task", "url": DOCS + "concurrent/ForkJoinTask.html"},
  {"title": "RecursiveTask (Java SE 25 API)", "url": DOCS + "concurrent/RecursiveTask.html"},
  {"title": "java.util.stream (Java SE 25 API): parallelism, side effects, ordering", "url": DOCS + "stream/package-summary.html"},
  {"title": "JEP 444: Virtual Threads", "url": "https://openjdk.org/jeps/444"}
 ]
}
out = ROOT / "content/lessons/exec-08.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
