"""Lesson conc-01, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/conc01.py

Each number in this lesson comes from a run on the test Mac (Apple M2 Max, 12 cores, macOS 27.0.1,
OpenJDK 25.0.5). The runs are listed in brief/retrofit/conc-01.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, compare, figure

lab = "labs/concurrency/src"
P = "java/workbench/concurrency/l01"
K = "kotlin/workbench/concurrency/l01"
read = lambda p: (ROOT / p).read_text()
demo = lambda name: f"./gradlew :concurrency:demo -Pmain=workbench.concurrency.l01.{name}"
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
def body(*blocks):
    return "\n\n".join(blocks)

# ------------------------------------------------------------------ part 1: what a thread is
S0 = body(
"Run `HelloThreads`, and the JVM lists six threads before your code starts one. The JVM (Java Virtual Machine) is the program that runs your compiled Java and Kotlin code. On the test Mac (Apple M2 Max, 12 cores, JDK 25), the list was:",
"""```text
Common-Cleaner (daemon)
main
Signal Dispatcher (daemon)
Notification Thread (daemon)
Finalizer (daemon)
Reference Handler (daemon)
```""",
"`main` is the thread that runs your `main` method. The other five belong to the JVM. They do background work, such as the cleanup after objects that the program no longer uses.",
"What is a thread? A thread is one path of work in a program. It runs one statement after another, and it always knows its place in the code. A process is one program that runs, with its own memory. One JVM is one process, and all its threads live in the memory of that process.",
"The threads divide that memory in two parts:",
"""- The stack belongs to one thread. It holds the local variables of that thread, and the method calls that the thread is in.
- The heap belongs to all threads. It holds each object that you make with `new`, and each `static` field.""",
"Think of clerks in the back room of a shop. Each clerk keeps a total on a notepad of that clerk: the notepad is the stack. All clerks take the receipts from one filing cabinet: the cabinet is the heap.",
"Why does the division matter? The shared heap makes threads useful, because one thread can read the data of a second thread with no copy. The shared heap also makes threads dangerous, because two threads can change one object at the same moment. So the first question about code with threads is: which of its values are on the heap?",
"The limit of this list: it shows only the Java threads. \"Go deeper\" shows the other threads of the JVM.",
"Next action: run the box below, and count the daemon threads in your list.")

def anatomy(wide):
    label = ("One heap at the top, shared by all threads. Below it, three stacks: one for main, one for worker-a and one for "
             "worker-b. An arrow goes from each stack up to the heap, because each thread can reach the heap.")
    if wide:
        s = Svg(700, 170, label)
        s.card(100, 14, 500, 50, "Heap: all threads share it", "acc", sub="each object and each static field")
        for i, name in enumerate(("main", "worker-a", "worker-b")):
            x = 70 + i * 190
            s.card(x, 110, 180, 50, "Stack of " + name, "sky", sub="its locals and calls")
            s.line(x + 90, 108, x + 90, 72, "ln", head=True)
        return s.svg()
    s = Svg(340, 160, label)
    s.card(10, 8, 320, 50, "Heap: all threads share it", "acc", sub="objects and static fields")
    for i, name in enumerate(("main", "worker-a", "worker-b")):
        x = 10 + i * 110
        s.card(x, 102, 100, 50, name, "sky", sub="own stack")
        s.line(x + 50, 100, x + 50, 66, "ln", head=True)
    return s.svg()

FIG0 = figure("Each thread has its own stack, and all threads share one heap",
              "Three threads of one process. An arrow means: this thread can read and write there.",
              anatomy(True), anatomy(False),
              "A local variable is on the stack of one thread. An object that you make with `new` is on the heap, and each thread with a reference can reach it.")

# ------------------------------------------------------------------ part 2: run() and start()
S1 = body(
"Call `start()` to make a thread. `run()` makes no thread: it is a plain method call, and the work runs on the caller.",
"The shop wants the total of 1,000,000 sales, and the plan is four threads that each add one slice of the list. A `Thread` gets two things: the work, as a `Runnable`, and a name. `Runnable` has one method, `void run()`, so a lambda fits. This is the usual first version:",
pair('''long[] partial = new long[4];
for (int w = 0; w < 4; w++) {
    int slot = w;
    Thread t = new Thread(() -> partial[slot] = sumSlice(slot), "sales-worker-" + w);
    t.run();                 // looks like four threads
}''', '''val partial = LongArray(4)
for (w in 0 until 4) {
    val t = Thread({ partial[w] = sumSlice(w) }, "sales-worker-$w")
    t.run()                  // looks like four threads
}'''),
"Which thread adds each slice? `SalesTotal` prints the name of the thread from the lambda. On the test Mac, with `run()`, it printed:",
"""```text
  slice 0 summed on main
  slice 1 summed on main
  slice 2 summed on main
  slice 3 summed on main
run 1: total 50,500,000 of 50,500,000
```""",
"The total is correct, and that hides the bug. The program made four `Thread` objects, and no new thread ran. `main` added the four slices, one after the other.",
"`start()` is the call that makes a thread. The JVM asks the operating system for a new thread, and the new thread calls `run()`. With `start()`, the same demo printed the names `sales-worker-0` to `sales-worker-3`, in a different order in each run.",
"A thread runs one time. On the test Mac, a second `start()` on the same thread threw `IllegalThreadStateException`.",
"Why the names? A name such as `sales-worker-2` in a list of threads tells you whose work it was. With no name, the test Mac gave a thread the name `Thread-0`.",
"Kotlin has a helper. `thread { }` from `kotlin.concurrent` makes a `java.lang.Thread` and calls `start()` for you, so the `run()` mistake is rare in Kotlin.",
"Next action: run the box below with `-Pargs=run`, and read the four thread names.")

def runstart(wide):
    label = ("Two columns. Left, t.run(): main calls run, and main does the work. No new thread exists. "
             "Right, t.start(): main calls start, and the new thread sales-worker-0 does the work.")
    if wide:
        s = Svg(700, 176, label)
        for x, call, who, sub, hue in ((50, "run()", "main does the work", "no new thread", "stone"),
                                        (380, "start()", "sales-worker-0 does the work", "a new thread", "acc")):
            s.text(x + 135, 16, "t." + call, "cap mute")
            s.card(x, 26, 270, 42, "main calls " + call, "sky")
            s.line(x + 135, 70, x + 135, 108, "ln", head=True)
            s.card(x, 116, 270, 50, who, hue, sub=sub)
        return s.svg()
    s = Svg(340, 176, label)
    for x, call, who, hue in ((10, "run()", "main", "stone"), (180, "start()", "sales-worker-0", "acc")):
        s.text(x + 75, 16, "t." + call, "cap mute")
        s.card(x, 26, 150, 42, "main calls it", "sky")
        s.line(x + 75, 70, x + 75, 108, "ln", head=True)
        s.card(x, 116, 150, 50, who, hue, sub="does the work")
    return s.svg()

FIG1 = figure("run() does the work on main, and only start() gives it to a new thread",
              "One `Thread` object with the name `sales-worker-0`, and two different calls on it.",
              runstart(True), runstart(False),
              "Measured with `SalesTotal` on the test Mac. With `run()`, each of the four slices printed the thread name `main`.")

# ------------------------------------------------------------------ part 3: join()
S2 = body(
"Call `join()` on each worker before you read a result. Without the joins, `main` reads the result while the workers still add.",
"Each worker writes its sum to its own slot of the array `partial`, and `main` adds the slots. Change `run()` to `start()`, and keep the rest:",
pair('''for (int w = 0; w < 4; w++) {
    int slot = w;
    workers[w] = new Thread(() -> partial[slot] = sumSlice(slot), "sales-worker-" + w);
    workers[w].start();
}
long total = 0;
for (long p : partial) total += p;      // too early''', '''val workers = List(4) { w ->
    thread(name = "sales-worker-$w") { partial[w] = sumSlice(w) }
}
val total = partial.sum()               // too early'''),
"On the test Mac, one launch of `SalesTotal` in this form printed:",
"""```text
run 1: total 0 of 50,500,000
run 2: total 0 of 50,500,000
run 3: total 0 of 50,500,000
run 4: total 0 of 50,500,000
run 5: total 12,625,000 of 50,500,000
```""",
"Three launches gave 15 totals. 14 totals were 0, and one was 12,625,000, the sum of one slice. `start()` returns at once, so `main` added the slots before the workers wrote them. The program printed no error. Your totals can be different.",
"Is `Thread.sleep(100)` a fix? No. `sleep` lets time pass, and it does not know when the workers end. A sleep of 100 ms is a guess about the speed of the computer.",
"`join()` is the call that waits. `t.join()` blocks the caller until thread `t` ends: the caller waits and does no other work. The Java Language Specification adds a guarantee. After `join()` returns, the caller sees each value that the thread wrote.",
pair('''for (Thread t : workers) t.join();      // wait for each worker
long total = 0;
for (long p : partial) total += p;      // now each slot is complete''', '''workers.forEach { it.join() }           // wait for each worker
val total = partial.sum()               // now each slot is complete'''),
"With the joins, 15 runs of 15 printed 50,500,000.",
"Use two loops: start all workers, then join all workers. A `join()` in the first loop waits for worker 0 before worker 1 starts. Then only one worker adds at a time.",
"Next action: run the box below, and write the five totals of each form.")

def join_panel(wait):
    """main and the workers on one time line, from left to right. wait: main calls join() before it reads."""
    def draw(s, x, y):
        s.text(x, y + 12, "main", "cap mute", "start").text(x, y + 88, "four workers", "cap mute", "start")
        s.card(x, y + 18, 62, 44, "start", "sky")
        if wait:
            s.card(x + 70, y + 18, 134, 44, "join(): waits", "stone")
            s.card(x + 212, y + 18, 108, 44, "50,500,000", "sky", sub="full total")
        else:
            s.card(x + 70, y + 18, 108, 44, "reads 0", "acc", sub="too early")
        s.card(x + 70, y + 94, 70, 34, "add", "mint").card(x + 144, y + 94, 60, 34, "write", "mint")
        s.line(x + 8, y + 150, x + 270, y + 150, "ln", True).text(x + 320, y + 154, "time", "cap mute", "end")
    return draw

aria2 = ("Two panels with main and four workers, and time from left to right. With no join, main starts the workers and then reads a total of 0, "
         "while the workers still add. The workers write their sums later. With join, main waits until the workers wrote their sums, "
         "and then it reads the full total of 50,500,000.")
FIG2 = figure("Without join(), main reads the total before the workers write it",
              "The steps of `main` and of the four workers, with time from left to right.",
              compare(aria2, 160, ("No join()", join_panel(False)), ("With join()", join_panel(True))),
              compare(aria2, 160, ("No join()", join_panel(False)), ("With join()", join_panel(True)), wide=False),
              "Three launches of `SalesTotal` for each form, on the test Mac. With no `join()`, 14 totals of 15 were 0. With the joins, 15 of 15 were 50,500,000. Your totals can be different.")

# ------------------------------------------------------------------ part 4: cores
S3 = body(
"Give busy work about one thread for each core. More threads than cores add no speed.",
"A core is the part of the processor that runs instructions, and one core runs one thread at a time. `Runtime.getRuntime().availableProcessors()` gives the number of cores that the JVM can use. On the test Mac, the number is 12: 8 fast cores and 4 slow cores.",
"`ParallelSum` does 400,000,000 small additions. It divides them between 1, 2, 4, 8, 16 and 32 threads, and it measures each case. Before the measured rounds, it does three rounds with no clock, so that the JVM compiles the loop to fast machine code. On the test Mac, one run printed:",
"""```text
 1 thread(s):  324 ms  (checksum 1199999997)
 2 thread(s):  164 ms  (checksum 1199999997)
 4 thread(s):   82 ms  (checksum 1199999997)
 8 thread(s):   46 ms  (checksum 1199999997)
16 thread(s):   46 ms  (checksum 1199999997)
32 thread(s):   42 ms  (checksum 1199999997)
```""",
"Each line has the same checksum, so the division of the work lost nothing. From 1 to 8 threads, twice the threads took about half the time. From 8 to 32 threads, the time stayed between 42 and 57 ms in three runs.",
"Why does the gain stop? A program can have more threads than cores. The scheduler is the part of the operating system that decides which thread runs next. It lets one thread run for a short period, stores the state of that thread, and gives the core to the next thread. This change is a context switch. With 32 busy threads, the threads take turns on the same cores, so the full job does not end sooner.",
"On the test Mac, the gain stopped at 8 threads, not at 12. A probable cause: the 4 slow cores add little to this job. On your computer, expect the gain to stop near your number of cores.",
"These times include the load of the other programs on the computer, so they change between runs.",
"Next action: run the box below, and find the number of threads where the time stops its fall.")

PS = [(1, 324), (2, 164), (4, 82), (8, 46), (16, 46), (32, 42)]
rows3 = [(f"{n} thread" + ("" if n == 1 else "s"), v, f"{v} ms", "sky") for n, v in PS]
aria3 = ("Bars: 400,000,000 additions took 324 milliseconds on 1 thread, 164 on 2 threads, 82 on 4 threads, 46 on 8 threads, "
         "46 on 16 threads and 42 on 32 threads.")
FIG3 = figure("From 8 threads up, more threads gave no more speed on the test Mac",
              "The time for 400,000,000 additions, in milliseconds, for each number of threads.",
              bars(rows3, 324, aria3, accent=3), bars(rows3, 324, aria3, accent=3, wide=False),
              "One run of `ParallelSum` on the test Mac (12 cores: 8 fast and 4 slow). In three runs, the cases with 8 to 32 threads took 42 to 57 ms.")

# ------------------------------------------------------------------ part 5: threads that wait
S4 = body(
"Use many threads when the work waits. A thread that waits uses no core.",
"Much real work is a wait: for the reply of a web service, for a disk, for a database. `WaitingThreads` puts `Thread.sleep(120)` in the place of a slow service that replies after 120 ms. It starts the threads, joins them, and prints the total time. On the test Mac, with 12 cores:",
"""- 12 threads took 125 to 131 ms.
- 100 threads took 129 to 134 ms.
- 1,000 threads took 159 to 161 ms.""",
"One thread that makes 100 calls in sequence waits 100 times 120 ms, which is 12 seconds. With 100 threads, the 100 waits overlap, and the job ends after about one wait.",
"Two words name the difference from the busy job of `ParallelSum`:",
"""- Concurrency: several tasks are in progress in the same period. The tasks can take turns on one core.
- Parallelism: several tasks run at the same instant, on different cores.""",
"The 1,000 threads that wait are concurrent, and 12 cores are enough for them. The 8 busy threads of `ParallelSum` ran in parallel, and each thread needed a core.",
"So the rule for the number of threads has two parts. Work that keeps a core busy gets about one thread for each core. Work that waits can use many more threads than cores.",
"The limit: each thread has a cost in time and in memory, so 1,000,000 threads of this type are not the answer. The lessons on virtual threads give a cheaper thread for work that waits.",
"Next action: run the box below with 100 threads, and then with 1,000 threads.")

rows4 = [("12 threads", 131, "131 ms", "sky"), ("100 threads", 134, "134 ms", "sky"), ("1,000 threads", 161, "161 ms", "sky")]
aria4 = ("Bars: 12 threads that each wait 120 milliseconds took 131 milliseconds in total, 100 threads took 134, "
         "and 1,000 threads took 161. A dashed mark shows one wait: 120 milliseconds.")
FIG4 = figure("1,000 threads that wait took 161 ms, and 12 threads took 131 ms",
              "The total time in milliseconds, when each thread waits 120 ms. The dashed mark is one wait.",
              bars(rows4, 180, aria4, accent=2, ref=(120, "one wait: 120 ms")),
              bars(rows4, 180, aria4, accent=2, wide=False, ref=(120, "one wait: 120 ms")),
              "The longest of three rounds of `WaitingThreads` for each case, on the test Mac with 12 cores.")

# ------------------------------------------------------------------ part 6: the cost of a thread
S5 = body(
"Do not start a new thread for each small task. On the test Mac, one start and one join of a thread took 37 to 50 microseconds.",
"Each `Thread` of this lesson is a platform thread: one Java thread on one thread of the operating system. So each `start()` is a request to the operating system.",
"`ThreadCost` adds 10,000 sales in two ways: in one loop on `main`, and with a new thread for each sale. One round on the test Mac printed:",
"""```text
round 2: one loop 99 microseconds; one thread for each sale 401 ms, about 40 microseconds for each thread
```""",
"In nine rounds, the loop took 95 to 101 microseconds, about 0.1 ms, and the threads took 377 to 507 ms. That is about 4,000 times as long for the same total. For the 1,000,000 sales of the shop, 40 microseconds for each thread is 40 seconds of starts and joins.",
"Is 40 microseconds always too much? No. A call that waits 120 ms for a web service is 3,000 times as long as the start of its thread. The cost matters when the task is small.",
"A thread also costs memory. The JVM reserves address space for the stack of each platform thread. On the test Mac, the default is 2,048 KB:",
"""```text
$ java -XX:+PrintFlagsFinal -version | grep ThreadStackSize
     intx ThreadStackSize        = 2048        {pd product} {default}
```""",
"The operating system gives real memory only when the stack grows. On the test Mac, 1,000 threads that sleep reserved 2.1 GB of address space. They used 90 to 98 MB of real memory. The default depends on the system: the page of the `java` command gives 1,024 KB for Linux on x64.",
"For many small tasks, start a small number of threads and give each thread many tasks. The lessons on executors do this with a thread pool.",
"Next action: run the box below, and compare the two times of each round.")

# ------------------------------------------------------------------ part 7: who the JVM waits for
S6 = body(
"A return from `main` ends one thread, and the program can go on. The JVM exits when the last thread that is not a daemon ends.",
"`MainEndsFirst` shows it. `main` starts a worker that prints a sales report of five pages, with a sleep of 300 ms after each page. Then `main` returns at once. On the test Mac, the output was:",
"""```text
main: returning from main()
worker: printing page 1 of the sales report
worker: printing page 2 of the sales report
worker: printing page 3 of the sales report
worker: printing page 4 of the sales report
worker: printing page 5 of the sales report
worker: report printed
```""",
"The process ran for 1.55 seconds, and `main` was gone after the first line. The JVM waited for the worker.",
"A daemon thread is a background thread that the JVM does not wait for. A thread that `main` makes is not a daemon, unless you call `setDaemon(true)` before `start()`. With `worker.setDaemon(true)`, three runs on the test Mac printed only the line of `main`. The JVM exited, and the worker printed no page.",
"The five JVM threads in the list of `HelloThreads` are daemons. So a `main` that starts no thread ends the program when it returns.",
"A plain thread has two limits:",
"""- A worker that fails ends alone. On the test Mac, a worker threw an `IllegalStateException`. The JVM printed the stack trace, `join()` returned, and `main` went on with no error.
- `join()` waits for a thread, and it cannot stop a thread. The lesson on the life of a thread shows how to ask a thread to stop.""",
"Next action: run the box below, and count the pages that print after the line of `main`.")

def exits(wide):
    label = ("Timeline. The thread main returns at the start. The worker prints page 1 to page 5, with 300 milliseconds for each page. "
             "The JVM exits after page 5, about 1,500 milliseconds after main returned.")
    if wide:
        s = Svg(700, 158, label)
        s.card(20, 14, 150, 38, "main returns", "sky")
        for i in range(5):
            s.card(20 + i * 108, 64, 100, 38, f"page {i + 1}", "stone")
        s.card(560, 14, 120, 88, "JVM exits", "acc", sub="after page 5")
        s.line(20, 122, 680, 122, "ln", head=True)
        s.text(40, 144, "0 ms", "cap sm mute")
        s.text(350, 144, "the worker: 300 ms for each page", "cap mute")
        s.text(560, 144, "1,500 ms", "cap sm mute")
        return s.svg()
    s = Svg(340, 190, label)
    s.card(10, 6, 320, 36, "main returns", "sky", sub=None)
    s.text(170, 64, "the worker: pages 1 to 5, 300 ms each", "cap sm mute")
    for i in range(5):
        s.card(10 + i * 65, 74, 60, 36, str(i + 1), "stone")
    s.card(10, 122, 320, 46, "JVM exits", "acc", sub="1,500 ms after main returned")
    return s.svg()

FIG6 = figure("The JVM exits after the worker ends, 1.5 seconds after main returned",
              "Each card is one step, in the order of time. The worker sleeps 300 ms after each page.",
              exits(True), exits(False),
              "Measured with `MainEndsFirst` on the test Mac: the process ran for 1.55 seconds. With a daemon worker, three runs of three printed no page.")

# ------------------------------------------------------------------ the record
CMD = "./gradlew :concurrency:demo -Pmain=workbench.concurrency.l01."
L = {
 "id": "conc-01",
 "format": 2,
 "title": "Threads from zero",
 "minutes": 70,
 "goal": "By the end, you can divide a job between threads with `start()` and `join()`. You can say what threads share, what a thread costs, and how many threads a job needs.",
 "warmup": {
  "q": "`main` starts four threads. Each thread adds one slice of 1,000,000 sales and writes its sum to an array. Directly after the fourth `start()`, `main` adds the four sums. The program does this 15 times on a Mac with 12 cores. How many of the 15 totals are correct?",
  "options": ["All 15, because four threads on 12 cores are fast", "About half of the totals", "Only the first total of each launch", "No total"],
  "answer": 3,
  "why": "On the test Mac, no total of 15 was correct. 14 totals were 0, and one was the sum of one slice. `start()` returns at once, so `main` read the array before the workers wrote to it. `join()` is the call that waits for a worker. Your totals can be different."
 },
 "sections": [
  {"h": "The threads you already have", "body": S0, "figure": FIG0,
   "try": {"title": "List the threads of an empty program", "minutes": 3,
    "steps": ["Run `HelloThreads` with the command of the box, from the `labs` folder.",
              "Count the threads in the list, and mark each daemon thread.",
              "Run the demo three more times, and watch the order of the two `hello` lines."],
    "code": jv("HelloThreads"),
    "expect": "The first line gives the number of cores: 12 on the test Mac. The list has `main` and five daemon threads, and your list can have a different order. In three runs on the test Mac, `worker-b` printed its line first in one run. No line of the demo sets the order of the two workers. A daemon thread is a background thread that the JVM does not wait for."}},
  {"h": "run() is a plain call, and start() makes a thread", "body": S1, "figure": FIG1,
   "try": {"title": "Find the thread that does the work", "minutes": 4,
    "steps": ["Add `-Pargs=run` to the command of the box, and run it from the `labs` folder. Write the thread name of each slice.",
              "Run the command with no argument, and compare the names.",
              "In `HelloThreads`, add a second `a.start();` after the first one. Run that demo, and read the error."],
    "code": jv("SalesTotal"),
    "expect": "With `run`, each of the four slices is summed on `main`. With no argument, the names are `sales-worker-0` to `sales-worker-3`, and their order changes between runs. The total is 50,500,000 in the two cases. The second `start()` throws `IllegalThreadStateException` in `main`, and `worker-a` still prints its line."}},
  {"h": "join() waits for a thread", "body": S2, "figure": FIG2,
   "refs": [{"title": "Java Language Specification, section 17.4.5: Happens-before Order", "url": "https://docs.oracle.com/javase/specs/jls/se25/html/jls-17.html#jls-17.4.5", "kind": "docs"}],
   "try": {"title": "Read the total too early, then wait", "minutes": 4,
    "steps": ["Run the first command of the box from the `labs` folder, and write the five totals.",
              "Run the second command, and write the five totals. This form joins the workers before `main` adds the slots.",
              "Find the two `join` lines in `SalesTotal`. Say why the second line is too late."],
    "code": {"lang": "bash", "title": "SalesTotal, with no join and with join", "src": CMD + "SalesTotal -Pargs=start\n" + CMD + "SalesTotal\n"},
    "expect": "With `start`, most totals are 0. On the test Mac, 14 totals of 15 were 0, and one was 12,625,000. With no argument, each total is 50,500,000. The second `join` line runs after `main` printed the total, so it only makes sure that the workers end before the next run."}},
  {"h": "Busy work gains speed up to the number of cores", "body": S3, "figure": FIG3,
   "try": {"title": "Find the limit of your cores", "minutes": 4,
    "steps": ["Read the first line of the output of `HelloThreads`: the number of cores of your computer.",
              "Write the time that you expect for 1, 8 and 32 threads.",
              "Run `ParallelSum` with the command of the box, three times."],
    "code": jv("ParallelSum"),
    "expect": "The time falls to about half with each step to twice the threads, until the cores are all busy. On the test Mac, one thread took 324 to 332 ms, and 8 to 32 threads took 42 to 57 ms. Each line has the same checksum. Your times will be different, and they change with the load of your computer."}},
  {"h": "Threads that wait need no core", "body": S4, "figure": FIG4,
   "try": {"title": "Start 1,000 threads that wait", "minutes": 3,
    "steps": ["Run `WaitingThreads` with the command of the box. It starts 100 threads that each wait 120 ms.",
              "Write the time that you expect for 1,000 threads.",
              "Add `-Pargs=1000` to the command, and run it again."],
    "code": jv("WaitingThreads"),
    "expect": "On the test Mac, 100 threads took 129 to 134 ms in total, and 1,000 threads took 159 to 161 ms. The time stays near one wait of 120 ms, because the threads wait at the same time. Your times will be different."}},
  {"h": "What a thread costs", "body": S5, "no_figure": "The part has two times to compare, and the output line in the text gives the two.",
   "refs": [{"title": "The java command: the option -Xss and its defaults", "url": "https://docs.oracle.com/en/java/javase/25/docs/specs/man/java.html", "kind": "docs"}],
   "try": {"title": "Measure the cost of a thread", "minutes": 3,
    "steps": ["Run `ThreadCost` with the command of the box, and read the three rounds.",
              "Divide the time of the threads by the time of the loop.",
              "Run `java -XX:+PrintFlagsFinal -version | grep ThreadStackSize`, and read the default stack size."],
    "code": jv("ThreadCost"),
    "expect": "On the test Mac, the loop took 95 to 101 microseconds, and the threads took 377 to 507 ms: about 4,000 times as long. One thread cost 37 to 50 microseconds. The stack size was 2,048 KB. Your numbers will be different, and they grow with the load of your computer."}},
  {"h": "The JVM waits for each thread that is not a daemon", "body": S6, "figure": FIG6,
   "try": {"title": "Let main return first", "minutes": 3,
    "steps": ["Read `MainEndsFirst`, and write the number of pages that you expect.",
              "Run the command of the box from the `labs` folder.",
              "Add `worker.setDaemon(true);` before `worker.start();`, and run the demo again. In Kotlin, write `thread(isDaemon = true, name = \"report-worker\")`."],
    "code": jv("MainEndsFirst"),
    "expect": "The first run prints the line of `main`, then five pages, then `worker: report printed`. With the daemon worker, three runs on the test Mac printed only the line of `main`. The JVM does not wait for a daemon thread."}}
 ],
 "analogy": "Four clerks add the receipts of a year in the back room of a shop. Each clerk writes a total on a notepad of that clerk, and all clerks take the receipts from one filing cabinet. The notepad is the stack, and the cabinet is the heap. The owner waits until each clerk gives a total: that is `join()`. The picture breaks at the work itself: a clerk always has hands to work with, and a thread works only while a core runs it.",
 "in_your_world": "You meet threads in each program that serves many users. A web service is a program that answers requests from browsers and phone apps. Its framework starts a group of threads, and each request runs on one of them. A request waits for a database or for a second service most of the time, so such a program has many more threads than cores. All those threads share one heap. So each object that two requests can reach is shared data.",
 "mistake": "The usual mistake is `t.run()` in the place of `t.start()`. The result is correct and each test passes, so nothing shows the bug: the work is only slow. Print `Thread.currentThread().getName()` in the work, and you see `main`. The second mistake is a result that the code reads before `join()`. Start all workers, join all workers, and read the result after the last join.",
 "compare": {
  "title": "Start and join four workers in Java and Kotlin",
  "java": {"title": "Java", "src": "long[] partial = new long[4];\nList<Thread> workers = new ArrayList<>();\nfor (int w = 0; w < 4; w++) {\n    int slot = w;\n    Thread t = new Thread(() -> partial[slot] = sumSlice(slot), \"sales-worker-\" + w);\n    t.start();                      // nothing runs before start()\n    workers.add(t);\n}\nfor (Thread t : workers) t.join();  // join() throws the checked InterruptedException"},
  "kotlin": {"title": "KotlinThreads.kt", "src": read(f"{lab}/demo/{K}/KotlinThreads.kt")},
  "note": "The two versions start four workers with names, and join them in a second loop. Kotlin is different in three places. `thread { }` makes a `java.lang.Thread` and calls `start()`, unless you write `start = false`. Kotlin has no checked exceptions, so `join()` needs no `throws InterruptedException`. A Java lambda can use only local variables that do not change, so the Java code copies `w` to `slot`. The Kotlin lambda uses the parameter `w` directly."
 },
 "worked": {
  "title": "Divide the sales of a year between four threads",
  "steps": [
   {"say": "The shop has 1,000,000 amounts in cents in a `List<Long>`, and four workers. First calculate the slices. Each worker gets one range of the list, and the sizes of the ranges differ by one at most.",
    "code": "int slices = Math.min(workers, amounts.size());   // no thread without work\nint base = amounts.size() / slices;\nint extra = amounts.size() % slices;               // the first `extra` slices get one more",
    "lang": "java",
    "alt_code": "val slices = minOf(workers, amounts.size)   // no thread without work\nval base = amounts.size / slices\nval extra = amounts.size % slices             // the first `extra` slices get one more",
    "alt_lang": "kotlin"},
   {"say": "Give each worker one slot. Worker 2 writes only `partial[2]`, so no two threads write to the same place.",
    "code": "long[] partial = new long[slices];\nThread[] threads = new Thread[slices];",
    "lang": "java",
    "alt_code": "val partial = LongArray(slices)\nval threads = ArrayList<Thread>(slices)",
    "alt_lang": "kotlin"},
   {"say": "Start each thread. Before you read the next step, answer this question: what occurs if `join()` is in this loop, directly after `start()`?",
    "code": "int from = 0;\nfor (int w = 0; w < slices; w++) {\n    int start = from, end = start + base + (w < extra ? 1 : 0), slot = w;\n    // 1. each worker adds its own slice and writes to its own slot\n    threads[w] = new Thread(() -> {\n        long sum = 0;\n        for (int i = start; i < end; i++) sum += amounts.get(i);\n        partial[slot] = sum;\n    }, \"sales-worker-\" + w);\n    threads[w].start();\n    from = end;\n}",
    "lang": "java",
    "alt_code": "var from = 0\nfor (w in 0 until slices) {\n    val start = from\n    val end = start + base + if (w < extra) 1 else 0\n    // 1. each worker adds its own slice and writes to its own slot\n    threads += thread(name = \"sales-worker-$w\") {   // thread {} also starts it\n        var sum = 0L\n        for (i in start until end) sum += amounts[i]\n        partial[w] = sum\n    }\n    from = end\n}",
    "alt_lang": "kotlin"},
   {"say": "A `join()` in that loop waits for worker 0 before worker 1 starts, so one thread works at a time. Start all workers, then join all workers. After the last join, `main` sees each slot, and it can add them.",
    "code": "// 2. wait for each worker\nfor (Thread t : threads) t.join();\n// 3. add the slots on the caller\nlong total = 0;\nfor (long p : partial) total += p;",
    "lang": "java",
    "alt_code": "// 2. wait for each worker\nthreads.forEach { it.join() }\n// 3. add the slots on the caller\nval total = partial.sum()",
    "alt_lang": "kotlin"}
  ]
 },
 "lab": {
  "title": "Add a list of sales on N threads",
  "minutes": 15,
  "files": [f"{lab}/main/{P}/LedgerTotals.java"],
  "run": "./gradlew :concurrency:test --tests 'workbench.concurrency.l01.*'",
  "steps": [
   "Read `LedgerTotals`, and run the tests. On the test Mac, all six tests failed with `UnsupportedOperationException`.",
   "In `total`, throw an `IllegalArgumentException` if `workers` is less than 1.",
   "Calculate the slices: `Math.min(workers, size)` ranges in sequence, with sizes that differ by one at most.",
   "Start one thread with a name for each slice. Each thread adds its slice and writes the sum to its own slot of a `long[]`.",
   "Join each thread, then add the slots and return the total. Run the tests two times."
  ],
  "hints": [
   "One test records which threads call `get` on the list. It fails if the caller reads an amount, or if the number of threads is not the number of slices.",
   "A Java lambda can use only local variables that do not change. Copy the loop variable to a new local (`int slot = w;`) before the lambda.",
   "For an empty list, start no thread and return 0. A division by zero slices throws `ArithmeticException`."
  ],
  "done_when": "All six tests in `LedgerTotalsTest` pass in two runs in sequence."
 },
 "drill": {
  "title": "Write start and join from memory",
  "minutes": 4,
  "prompt": "Close this page. In an empty file, write a `main` that starts three threads with the names `helper-0`, `helper-1` and `helper-2`. Each thread prints its own name. `main` waits for the three threads, and then prints `all done`. Then compare your code with the answer: does it start all three threads before it joins one?",
  "answer": {"lang": "java", "src": "public static void main(String[] args) throws InterruptedException {\n    List<Thread> threads = new ArrayList<>();\n    for (int i = 0; i < 3; i++) {\n        Thread t = new Thread(() -> System.out.println(Thread.currentThread().getName()), \"helper-\" + i);\n        t.start();\n        threads.add(t);\n    }\n    for (Thread t : threads) t.join();\n    System.out.println(\"all done\");\n}",
   "alt": {"lang": "kotlin", "title": "Kotlin", "src": "fun main() {\n    val threads = List(3) { i ->\n        thread(name = \"helper-$i\") { println(Thread.currentThread().name) }   // made and started\n    }\n    threads.forEach { it.join() }\n    println(\"all done\")\n}"}}
 },
 "recap": [
  "A thread is one path of work with its own stack, and all threads of a process share one heap.",
  "`start()` makes a thread that calls `run()`. A call to `run()` does the work on the caller.",
  "`join()` waits for a thread to end, and then the caller sees each value that the thread wrote.",
  "Busy work gains speed up to about one thread for each core. Work that waits can use many more threads.",
  "A platform thread costs a request to the operating system and a reserved stack, so do not start one for each small task.",
  "The JVM exits when the last thread that is not a daemon ends, and a return from `main` ends only `main`."
 ],
 "quiz": [
  {"q": "What does this code print?\n\n" + pair('''Thread t = new Thread(() -> System.out.println(Thread.currentThread().getName()), "helper");
t.run();''', '''val t = Thread({ println(Thread.currentThread().name) }, "helper")
t.run()'''),
   "options": ["`helper`", "`main`", "`Thread-0`", "Nothing, because the thread did not start"],
   "answer": 1,
   "why": "`run()` is a plain method call, so the lambda runs on the caller, and the caller is `main`. No new thread exists. Only `t.start()` prints `helper`."},
  {"q": "A program changes the size of 10,000 photos. The work keeps the processor busy, with no wait for a disk or a network. The computer has 4 cores. Which number of threads ends the job about the fastest?",
   "options": ["1 thread", "4 threads", "64 threads", "400 threads"],
   "answer": 1,
   "why": "One core runs one thread at a time, so four busy threads use the four cores. More threads take turns on the same cores. On the test Mac, the time of `ParallelSum` did not fall from 8 to 32 threads."},
  {"q": "A worker thread throws a `NullPointerException` out of `run()`. `main` started the worker, and then called `join()` on it. What occurs in `main`?",
   "options": ["`main` gets the exception from `join()`", "The JVM stops the full program", "`join()` returns, and `main` goes on", "`main` gets the exception at its next line"],
   "answer": 2,
   "why": "An exception that nothing catches ends only its own thread. The JVM prints the stack trace, and `join()` returns as usual. On the test Mac, `main` printed its next line with no error."},
  {"q": "What is wrong with this loop?\n\n" + pair('''for (Runnable job : jobs) {
    Thread t = new Thread(job);
    t.start();
    t.join();
}''', '''for (job in jobs) {
    val t = Thread(job)
    t.start()
    t.join()
}'''),
   "options": ["Nothing: the jobs run at the same time", "The second `start()` throws an exception", "`join()` must come before `start()`", "The jobs run one at a time"],
   "answer": 3,
   "why": "Each `join()` blocks until its thread ends, so the next thread starts after that. The loop pays for one thread for each job and still does one job at a time. Start all threads in one loop, and join them in a second loop."},
  {"q": "A program asks a slow service for 100 prices, with one thread for each price. Each reply comes after 120 ms. The computer has 12 cores. About how long does the full job take?",
   "options": ["About 130 ms", "About 1 second, because 12 cores serve 100 threads in groups", "About 12 seconds", "It fails, because the threads outnumber the cores"],
   "answer": 0,
   "why": "A thread that waits uses no core, so the 100 waits overlap. On the test Mac, 100 threads that each waited 120 ms took 129 to 134 ms in total. The rule of one thread for each core is for busy work."}
 ],
 "flashcards": [
  {"front": "What do the threads of one process share, and what does each thread own?", "back": "They share the heap: objects and static fields. Each thread owns its stack: its local variables and its method calls."},
  {"front": "What occurs if you call `t.run()` in the place of `t.start()`?", "back": "The work runs on the caller, as with each plain method call. No new thread exists, and nothing warns you."},
  {"front": "What does `t.join()` do?", "back": "It blocks the caller until thread `t` ends. After it returns, the caller sees each value that `t` wrote."},
  {"front": "When does the JVM exit?", "back": "When the last thread that is not a daemon ends. A return from `main` ends only the `main` thread."},
  {"front": "What occurs on a second `start()` of the same Thread?", "back": "It throws `IllegalThreadStateException`. A thread runs one time."},
  {"front": "How many threads for busy work, and how many for work that waits?", "back": "Busy work: about one thread for each core. Work that waits: many more threads than cores, because a thread that waits uses no core."},
  {"front": "A worker thread throws an exception that nothing catches. Who gets it?", "back": "Only that thread ends, and the JVM prints the stack trace. The thread that started it gets no exception, and `join()` returns as usual."}
 ],
 "terms": [
  {"term": "Process", "plain": "One program that runs, with its own memory. One JVM is one process."},
  {"term": "Thread", "plain": "One path of work in a process. It has its own stack and shares the heap."},
  {"term": "Stack", "plain": "The memory of one thread: its local variables and its method calls."},
  {"term": "Heap", "plain": "The memory for objects and static fields. Each thread can reach it."},
  {"term": "Core", "plain": "The part of the processor that runs instructions. One core runs one thread at a time."},
  {"term": "Concurrency", "plain": "Several tasks are in progress in the same period. They can take turns on one core."},
  {"term": "Parallelism", "plain": "Several tasks run at the same instant, on different cores."},
  {"term": "Daemon thread", "plain": "A background thread that the JVM does not wait for when it exits."}
 ],
 "explain_back": {
  "prompt": "A friend moved a slow report to \"four threads\" with `new Thread(job).run()`, four times. Each test passes, and the report is as slow as before. Explain what occurred, and how to fix it.",
  "answer": "`run()` is a plain method call, so each job ran on the caller, one after the other. No new thread existed, so nothing was faster and nothing failed. `start()` is the call that makes a thread, and the new thread calls `run()`. Call `start()` on the four threads first, and then `join()` on each of them before you read the results."
 },
 "deeper": {
  "minutes": 8,
  "body": body(
   "The JVM has more threads than the six in the list. `jcmd` is a tool of the JDK. `jcmd` with no argument lists each Java process with its process id, and `jcmd <pid> Thread.print` prints the threads of one process. On the test Mac, the output for an idle program also had `VM Thread`, `GC Thread#0`, `C1 CompilerThread0` and `C2 CompilerThread0`. The garbage collector frees the memory of objects that nothing uses. The compiler threads make machine code from the code that runs most.",
   "Since JDK 21, a builder makes threads with numbered names. The lessons on virtual threads use the same form.",
   pair('''Thread.Builder builder = Thread.ofPlatform().name("sales-worker-", 0);
Thread a = builder.start(task);     // sales-worker-0
Thread b = builder.start(task);     // sales-worker-1''', '''val builder = Thread.ofPlatform().name("sales-worker-", 0)
val a = builder.start(task)         // sales-worker-0
val b = builder.start(task)         // sales-worker-1'''),
   "For a plain sum, the JDK has one line that divides the work for you:",
   pair('''long total = amounts.parallelStream().mapToLong(Long::longValue).sum();''', '''val total = amounts.parallelStream().mapToLong { it }.sum()'''),
   "On the test Mac, this line gave 50,500,000 for the 1,000,000 sales. The work ran on `main` and on 11 threads of the common pool, a group of threads that the full JVM shares. You do the division by hand one time in this lesson, so that you know what the one line does.")
 },
 "sources": [
  {"title": "Thread (Java SE 25 API)", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/lang/Thread.html"},
  {"title": "Java Language Specification, chapter 17: Threads and Locks", "url": "https://docs.oracle.com/javase/specs/jls/se25/html/jls-17.html"},
  {"title": "The java command (Java SE 25): the option -Xss", "url": "https://docs.oracle.com/en/java/javase/25/docs/specs/man/java.html"},
  {"title": "kotlin.concurrent.thread (Kotlin standard library)", "url": "https://kotlinlang.org/api/core/kotlin-stdlib/kotlin.concurrent/thread.html"},
  {"title": "Defining and starting a thread (The Java Tutorials)", "url": "https://docs.oracle.com/javase/tutorial/essential/concurrency/runthread.html"}
 ]
}
# the stage: the lesson in seven steps, at the top of the page (brief/gen/conc01_stage.py)
from conc01_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/conc-01.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
