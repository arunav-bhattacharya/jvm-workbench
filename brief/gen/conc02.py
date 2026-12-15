"""Lesson conc-02, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/conc02.py

Each number in this lesson comes from a run on the test Mac (Apple M2 Max, 12 cores, macOS 27.0.1,
OpenJDK 25.0.5). The runs are listed in brief/retrofit/conc-02.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, compare, figure, tw

lab = "labs/concurrency/src"
P = "java/workbench/concurrency/l02"
K = "kotlin/workbench/concurrency/l02"
read = lambda p: (ROOT / p).read_text()
demo = lambda name: f"./gradlew :concurrency:demo -Pmain=workbench.concurrency.l02.{name}"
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

def bars_phone(rows, top, label, accent, ref):
    """Phone bars with a mark that crosses only the bars. The kit draws one line through all rows, and that
    line runs over the names when the mark is near the left edge."""
    from fig2 import tw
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

# ------------------------------------------------------------------ part 1: the six states
S0 = body(
"Call `t.getState()`, and a thread tells you which of six states it is in. The states are the six values of the enum `Thread.State`.",
"The example of this lesson is a mail room. A helper thread, the relay, takes messages from an out tray and sends them. If the tray is empty, the relay sleeps for 200 ms and looks again. The relay goes through these states:",
"""- `NEW`: `new Thread(...)` made an object. No thread of the operating system exists.
- `RUNNABLE`: `start()` made the thread. It runs on a core, or it is ready and waits for a free core.
- `TIMED_WAITING`: the relay is in `Thread.sleep(200)`. It waits with a time limit.
- `WAITING`: the thread waits with no time limit, until a second thread acts. `join()` and `wait()` lead here.
- `BLOCKED`: the thread waits to enter a `synchronized` block that a second thread is in.""",
"The sixth state is `TERMINATED`: `run()` returned or threw an exception. This state is final.",
"A `synchronized` block is a door with one key. The key is a lock: only the thread that holds the lock is in the block. The lesson on `synchronized` gives the rules.",
"`ThreadStates` puts four small threads in these states, and it prints `getState()` at each stop. On the test Mac (Apple M2 Max, 12 cores, JDK 25), it printed:",
"""```text
before start():         NEW
inside sleep(2000):     TIMED_WAITING
in a busy loop:         RUNNABLE
inside wait():          WAITING
entering a held lock:   BLOCKED
waiter interrupted, flag now false
after join():           TERMINATED
```""",
"The three states that wait differ in the thing that ends the wait. A free lock ends `BLOCKED`. A second thread ends `WAITING`. A second thread or the clock ends `TIMED_WAITING`.",
"The limit: a state is a snapshot. One microsecond later, the thread can be in a different state.",
"Next action: run the box below, and find the card of the figure for each line of the output.")

def states(wide):
    label = ("State map. A thread starts in NEW. start() moves it to RUNNABLE, in the centre. From RUNNABLE it goes to BLOCKED "
             "to wait for a lock, to WAITING to wait for a thread, or to TIMED_WAITING to wait with a time limit, and it comes "
             "back to RUNNABLE each time. When run() ends, the thread is TERMINATED.")
    waits = (("BLOCKED", "waits for a lock"), ("WAITING", "waits for a thread"), ("TIMED_WAITING", "waits with a time limit"))
    if wide:
        s = Svg(700, 214, label)
        s.card(40, 10, 200, 44, "NEW", "stone", sub="before start()")
        s.card(460, 10, 200, 44, "TERMINATED", "stone", sub="run() ended")
        s.card(40, 80, 620, 46, "RUNNABLE", "acc", sub="runs, or is ready to run")
        s.line(140, 57, 140, 74, "ln", head=True)
        s.line(560, 77, 560, 60, "ln", head=True)
        for i, (name, sub) in enumerate(waits):
            cx = 140 + i * 210
            s.card(cx - 100, 158, 200, 46, name, "sky", sub=sub)
            s.line(cx - 7, 129, cx - 7, 152, "ln", head=True)
            s.line(cx + 7, 155, cx + 7, 132, "ln-r", head=True)
        return s.svg()
    s = Svg(340, 312, label)
    s.card(10, 6, 150, 44, "NEW", "stone", sub="before start()")
    s.card(180, 6, 150, 44, "TERMINATED", "stone", sub="run() ended")
    s.card(10, 78, 320, 46, "RUNNABLE", "acc", sub="runs, or is ready to run")
    s.line(85, 53, 85, 72, "ln", head=True)
    s.line(255, 75, 255, 56, "ln", head=True)
    s.line(163, 127, 163, 146, "ln", head=True)
    s.line(177, 149, 177, 130, "ln-r", head=True)
    s.rect(4, 152, 332, 156, "ghost", rx=8)
    for i, (name, sub) in enumerate(waits):
        s.card(10, 158 + i * 50, 320, 44, name, "sky", sub=sub)
    return s.svg()

FIG0 = figure("A thread comes back to RUNNABLE after each wait, and only TERMINATED is final",
              "The six states of `Thread.State`. A solid arrow starts a move, and a dashed arrow is the way back.",
              states(True), states(False),
              "`ThreadStates` printed each of the six states on the test Mac, with JDK 25.")

# ------------------------------------------------------------------ part 2: the thread dump
S1 = body(
"Run `jcmd <pid> Thread.print`, and you get the state and the stack of each thread. This list is a thread dump.",
"`jcmd` is a tool of the JDK. `<pid>` is the process id: the number that the operating system gives to each program that runs. `jcmd` with no argument lists the Java programs with their numbers.",
"One day the mail room does not stop. `main` interrupts the relay, to ask it to stop, and waits. On the test Mac, the relay of the lab was still alive 5 seconds later. Its entry in the dump was:",
"""```text
"outbox-relay" #28 ... waiting on condition
   java.lang.Thread.State: TIMED_WAITING (sleeping)
	at java.lang.Thread.sleepNanos0(java.base@25.0.5.0.3/Native Method)
	at java.lang.Thread.sleepNanos(java.base@25.0.5.0.3/Thread.java:509)
	at java.lang.Thread.sleep(java.base@25.0.5.0.3/Thread.java:540)
	at workbench.concurrency.l02.OutboxRelay.run(OutboxRelay.java:39)
```""",
"Read two things. The state line says `TIMED_WAITING (sleeping)`. The stack says where: in `Thread.sleep`, from line 39 of `OutboxRelay.run`. So the relay got the request and went to sleep again.",
"Two states need care in a dump.",
"`RUNNABLE` is not always work. The Javadoc of `Thread.State` says that a runnable thread can wait for resources of the operating system, such as a processor. On the test Mac, a thread that waited for a network connection in `ServerSocket.accept()` showed `RUNNABLE`.",
"`BLOCKED` is only for `synchronized`. `ReentrantLock` is the second type of lock in the JDK, and the lesson on explicit locks explains it. `ThreadDump` lets one thread wait at each type of lock. On the test Mac, the thread at `synchronized` showed `BLOCKED (on object monitor)`. The thread at the `ReentrantLock` showed `WAITING (parking)`. A search for `BLOCKED` in a dump does not find the second thread.",
"A state is a hint, and the stack is the evidence. Take two or three dumps with 5 seconds between them. A thread at the same line in each dump is stuck there.",
"Next action: run the box below, and read the state line of each of the three threads.")

def dump(wide):
    label = ("Three threads in one thread dump. The thread in Thread.sleep shows TIMED_WAITING (sleeping). The thread that waits "
             "at a synchronized block shows BLOCKED (on object monitor). The thread that waits at a ReentrantLock shows WAITING (parking).")
    rows = (("in Thread.sleep()", "TIMED_WAITING", "(sleeping)", "stone"),
            ("at a synchronized block", "BLOCKED", "(on object monitor)", "stone"),
            ("at a ReentrantLock", "WAITING", "(parking)", "acc"))
    if wide:
        s = Svg(700, 172, label)
        for i, (where, state, note, hue) in enumerate(rows):
            x = 14 + i * 228
            s.card(x, 10, 216, 42, where, "sky")
            s.line(x + 108, 55, x + 108, 96, "ln", head=True)
            s.card(x, 104, 216, 52, state, hue, sub=note)
        return s.svg()
    s = Svg(340, 190, label)
    s.text(87, 16, "The thread waits", "cap sm mute").text(253, 16, "The dump shows", "cap sm mute")
    short = ("in sleep()", "at synchronized", "at ReentrantLock")
    for i, (where, state, note, hue) in enumerate(rows):
        y = 26 + i * 54
        s.card(10, y, 154, 46, short[i], "sky")
        s.line(166, y + 23, 174, y + 23, "ln")
        s.card(176, y, 154, 46, state, hue, sub=note.replace("(on object", "(object"))
    return s.svg()

FIG1 = figure("A thread that waits at a ReentrantLock shows WAITING, not BLOCKED",
              "Three threads of `ThreadDump`: the place where each thread waits, and its state line in the dump.",
              dump(True), dump(False),
              "Measured with `ThreadDump` on the test Mac, with JDK 25, in three runs of three.")

# ------------------------------------------------------------------ part 3: interrupt()
S2 = body(
"Call `t.interrupt()` to ask thread `t` to stop. Java has no call that stops a thread by force.",
"The old call was `Thread.stop()`. It ended a thread at any line, in the middle of an update. On the test Mac, with JDK 25, `stop()` threw `UnsupportedOperationException`. The API page of `Thread` for JDK 26 no longer lists the method.",
"`interrupt()` sets a flag in the thread: the interrupt flag. The effect depends on the thing that the thread does at that time:",
"""- A thread in `sleep`, `wait` or `join` wakes at once, and the call throws `InterruptedException`.
- A busy thread gets only the flag. Nothing occurs until the code of the thread reads the flag.""",
"`StopRequest` shows the two cases with three threads. `sleeper` sleeps for 10 seconds. `looks` does short batches of work, and it reads the flag after each batch. `deaf` does 20,000 batches, and it does not read the flag. `main` interrupts the three threads after 200 ms. On the test Mac, one run printed:",
"""```text
  219 ms  main:    interrupt() on the three threads
  237 ms  sleeper: sleep() threw InterruptedException
  237 ms  looks:   saw the flag after 3,052 batches, and stopped
 1478 ms  deaf:    ended after 20,000 of 20,000 batches, flag is true
```""",
"`sleeper` and `looks` stopped 18 ms after the request. `deaf` had the flag for 1.26 seconds, and it did all its work. In three runs, `deaf` ended at 1,475 to 1,478 ms.",
"So a stop in Java is cooperation. The interrupt asks. The thread reads the flag at a point where its data is complete, and returns.",
"The relay reads the flag one time for each batch, after the batch is complete:",
pair('''while (!Thread.currentThread().isInterrupted()) {
    List<String> batch = outbox.get();
    for (String message : batch) publisher.accept(message);   // the full batch
}''', '''while (!Thread.currentThread().isInterrupted) {
    val batch = outbox.get()
    for (message in batch) publisher.accept(message)          // the full batch
}'''),
"Next action: run the box below, and find the time between the request and the last line.")

rows2 = [("sleeper: in sleep()", 237, "237 ms", "sky"), ("looks: reads the flag", 237, "237 ms", "sky"), ("deaf: does not read it", 1478, "1,478 ms", "sky")]
aria2 = ("Bars: main interrupted three threads at 219 milliseconds. The thread in sleep stopped at 237 milliseconds, and the thread "
         "that reads the flag stopped at 237 milliseconds. The thread that does not read the flag ended at 1,478 milliseconds.")
FIG2 = figure("The thread that did not read the flag ran for 1.26 seconds after the interrupt",
              "The time at which each thread ended, in milliseconds from the start. The dashed mark is the interrupt.",
              bars(rows2, 1478, aria2, accent=2, ref=(219, "interrupt: 219 ms")),
              bars_phone(rows2, 1478, aria2, accent=2, ref=(219, "interrupt: 219 ms")),
              "One run of `StopRequest` on the test Mac. In three runs, `deaf` ended at 1,475 to 1,478 ms. Your times will be different.")

# ------------------------------------------------------------------ part 4: the flag is cleared
S3 = body(
"After you catch `InterruptedException`, call `Thread.currentThread().interrupt()` and stop the work. The exception clears the flag, so your catch block holds the only copy of the request.",
"This is the bug of the relay in the lab:",
pair('''try {
    Thread.sleep(idleMillis);
} catch (InterruptedException e) {
    System.err.println("relay interrupted, carrying on");   // the request is gone
}''', '''try {
    Thread.sleep(idleMillis)
} catch (e: InterruptedException) {
    System.err.println("relay interrupted, carrying on")    // the request is gone
}'''),
"A method that throws `InterruptedException` clears the interrupt flag before it throws. The relay prints its line, goes around the loop, and calls `sleep` again. Nothing in the program still knows about the request. On the test Mac, the relay printed the line one time, and it was in `TIMED_WAITING` 5 seconds later.",
"`InterruptFlag` prints the flag at each step. On the test Mac:",
"""```text
1. caught InterruptedException, flag is now false
2. after interrupt(), flag is true
3. isInterrupted() only reads it:  true
4. Thread.interrupted() reads AND clears: true
5. so now the flag is false
```""",
"You have two correct ways to handle the exception. Let it go up to your caller, with `throws InterruptedException` on the method. Or set the flag again, and stop:",
pair('''try {
    Thread.sleep(idleMillis);
} catch (InterruptedException e) {
    Thread.currentThread().interrupt();   // set the flag again
    return;                               // and stop
}''', '''try {
    Thread.sleep(idleMillis)              // Kotlin does not make you write this try
} catch (e: InterruptedException) {
    Thread.currentThread().interrupt()    // set the flag again
    return                                // and stop
}'''),
"Two calls read the flag, and they are different. `isInterrupted()` only reads it. The static `Thread.interrupted()` reads the flag and clears it, as lines 4 and 5 show. Use `isInterrupted()` in a loop condition.",
"Next action: run the box below, and write the five values before you read the output.")

def flag(wide):
    label = ("Four steps in order. After interrupt(), the flag is true. When sleep() throws InterruptedException, the flag is false. "
             "After the catch block calls interrupt() again, the flag is true. After Thread.interrupted(), the flag is false.")
    steps = (("t.interrupt()", "flag: true", "stone"), ("sleep() throws", "flag: false", "acc"),
             ("me.interrupt()", "flag: true", "stone"), ("interrupted()", "flag: false", "stone"))
    if wide:
        s = Svg(700, 86, label)
        for i, (call, val, hue) in enumerate(steps):
            x = 8 + i * 176
            s.card(x, 16, 156, 52, call, hue, sub=val)
            if i:
                s.line(x - 17, 42, x - 5, 42, "ln", head=True)
        return s.svg()
    s = Svg(340, 226, label)
    for i, (call, val, hue) in enumerate(steps):
        y = 6 + i * 58
        s.card(10, y, 320, 42, call, hue, sub=val)
        if i:
            s.line(170, y - 14, 170, y - 5, "ln", head=True)
    return s.svg()

FIG3 = figure("sleep() clears the flag before it throws, so the catch block reads false",
              "The interrupt flag of one thread after each of four calls, in the order of time. `interrupted()` is the static `Thread.interrupted()`.",
              flag(True), flag(False),
              "Lines 1, 2, 4 and 5 of `InterruptFlag` on the test Mac. With no `me.interrupt()` in the catch block, all five lines printed `false`.")

# ------------------------------------------------------------------ part 5: join with a limit
S4 = body(
"After `interrupt()`, wait for the thread with `join()` and a time limit. Do not wait with `sleep`.",
"`main` must wait for the relay before it closes the connection that the relay sends through. This is the usual first idea:",
pair('''relay.interrupt();
Thread.sleep(2_000);     // a guess
mailer.close();''', '''relay.interrupt()
Thread.sleep(2_000)      // a guess
mailer.close()'''),
"`Thread.sleep(2_000)` always costs 2 seconds, and it makes no promise about the relay. `join()` waits for the thread itself, and it returns when the thread ends. After `join()` returns, the caller also sees each value that the thread wrote.",
"A plain `join()` has one weak point: it waits without limit. The relay with the bug never ends, so `main` waits until you press Ctrl+C. Give the wait a limit:",
pair('''relay.interrupt();
boolean stopped = relay.join(Duration.ofSeconds(5));   // JDK 19 and later: true if the thread ended
if (!stopped) System.err.println("the relay still runs after 5 s");
mailer.close();''', '''relay.interrupt()
val stopped = relay.join(Duration.ofSeconds(5))        // JDK 19 and later: true if the thread ended
if (!stopped) System.err.println("the relay still runs after 5 s")
mailer.close()'''),
"Does a limit make the wait longer? No. In `JoinWithTimeout`, a worker gets a price from a slow service after 500 ms. On the test Mac:",
"""- `join` with a limit of 100 ms returned after 113 to 118 ms, with `ended=false` and `price=0`.
- `join` with a limit of 2,000 ms returned after 509 to 520 ms, with `ended=true` and `price=10842`.""",
"The second call did not use its 2 seconds. It returned when the worker ended.",
"Keep `sleep` for a pause, such as the sleep of the relay between two looks at the tray.",
"Next action: run the box below with the two limits, and compare the two first lines.")

rows4 = [("Limit: 100 ms", 115, "115 ms, ended=false", "sky"), ("Limit: 2,000 ms", 512, "512 ms, ended=true", "sky")]
aria4 = ("Bars on a scale of 2,000 milliseconds. A join with a limit of 100 milliseconds returned after 115 milliseconds, and the "
         "thread was still alive. A join with a limit of 2,000 milliseconds returned after 512 milliseconds, when the worker ended.")
FIG4 = figure("A join with a limit of 2 seconds returned after 512 ms, when the worker ended",
              "The time until `join` returned, in milliseconds. The dashed mark is the end of the worker: 500 ms.",
              bars(rows4, 2000, aria4, accent=1, ref=(500, "the worker ends: 500 ms")),
              bars_phone([(n, v, t.split(",")[0], h) for n, v, t, h in rows4], 2000, aria4, accent=1, ref=(500, "the worker ends: 500 ms")),
              "One run of `JoinWithTimeout` for each limit, on the test Mac. A full bar is 2,000 ms. In three runs: 113 to 118 ms, and 509 to 520 ms.")

# ------------------------------------------------------------------ part 6: daemon threads
S5 = body(
"Do not make a thread a daemon to stop it. The JVM does not stop a daemon thread: it leaves the thread in the middle of its work.",
"A daemon thread is a thread that the JVM does not wait for. When the last thread that is not a daemon ends, the JVM exits. You set the property before `start()`:",
pair('''Thread metrics = new Thread(flusher, "metrics-flusher");
metrics.setDaemon(true);   // after start(), this call throws IllegalThreadStateException
metrics.start();''', '''val metrics = Thread(flusher, "metrics-flusher")
metrics.isDaemon = true    // after start(), this line throws IllegalThreadStateException
metrics.start()'''),
"In `DaemonDemo`, the thread `metrics-flusher` prints one line each 200 ms, and it has a `finally` block that prints `metrics: finally block ran`. `main` returns after 700 ms. On the test Mac, three runs printed:",
"""```text
metrics: flush 1
metrics: flush 2
metrics: flush 3
metrics: flush 4
main: done, returning
```""",
"The line of the `finally` block is not there. The JVM exited, and the daemon thread did not get to its cleanup.",
"The clean way is a request and a wait. With `setDaemon(false)`, and with `metrics.interrupt(); metrics.join();` before the last line of `main`, three runs printed:",
"""```text
metrics: flush 4
metrics: finally block ran
main: done, returning
```""",
"So when is a daemon thread correct? Use one for work that the program can lose at any line. The relay must not stop between \"sent\" and \"marked as sent\", so the relay is not a daemon.",
"Next action: run the box below, and look for the line of the `finally` block.")

def daemon(joined):
    """Two lanes on one time scale: 230 units are the 700 ms of main."""
    def draw(s, x, y):
        s.text(x, y + 10, "main", "cap mute", "start").text(x, y + 72, "metrics", "cap mute", "start")
        s.card(x, y + 18, 230, 32, "700 ms", "sky")
        for i in range(4):
            s.card(x + i * 66, y + 80, 32, 32, str(i + 1), "mint")
        if joined:
            s.card(x + 236, y + 18, 70, 32, "join()", "sky", "lbl sm").card(x + 236, y + 80, 70, 32, "finally", "mint", "lbl sm")
            s.rect(x + 312, y + 18, 8, 94, "bar stone", 3).text(x + 320, y + 10, "JVM exits", "cap", "end")
        else:
            s.rect(x + 236, y + 18, 8, 94, "bar acc", 3).text(x + 240, y + 10, "JVM exits", "cap")
            s.card(x + 250, y + 80, 70, 32, "finally", "ghost", "cap sm mute")
    return draw

L5 = ("Two timelines of main and the thread metrics. The daemon thread prints lines 1 to 4. After 700 milliseconds main returns and the JVM exits, "
      "so the finally block is after the exit and does not run. With interrupt and join, main waits, the finally block runs, and then the JVM exits.")
V5 = [("A daemon thread", daemon(False)), ("interrupt(), then join()", daemon(True))]
FIG5 = figure("The JVM exits before the finally block of the daemon thread",
              "The threads `main` and `metrics-flusher`, with time from left to right. The numbers are the flush lines.",
              compare(L5, 116, *V5), compare(L5, 116, *V5, wide=False),
              "`DaemonDemo` on the test Mac, three runs of each form. The time of `join()` is not to scale. The thread on the right side was not a daemon.")

# ------------------------------------------------------------------ the record
L = {
 "id": "conc-02",
 "format": 2,
 "title": "A thread's life: start, join, sleep, interrupt",
 "minutes": 65,
 "goal": "By the end, you can read the state of a thread in a thread dump. You can write a worker that stops when a second thread interrupts it, and wait for that worker with a time limit.",
 "before": [
  {"id": "conc-01", "idea": "`start()` makes a thread, and the thread ends when its `run()` returns."},
  {"id": "conc-01", "idea": "`join()` waits for a thread to end. After `join()` returns, the caller sees each value that the thread wrote."},
  {"id": "conc-01", "idea": "The JVM exits when the last thread that is not a daemon ends."}
 ],
 "warmup": {
  "q": "A worker thread is in `Thread.sleep(10_000)`. A second thread calls `worker.interrupt()`. The worker catches the `InterruptedException`. In the catch block, what does `Thread.currentThread().isInterrupted()` return?",
  "options": ["`true`, because the thread got an interrupt", "`false`: the exception cleared the flag", "It throws a second `InterruptedException`", "`true` on the first read, then `false`"],
  "answer": 1,
  "why": "On the test Mac, `InterruptFlag` printed `false` in the catch block in three runs of three. A method that throws `InterruptedException` clears the interrupt flag before it throws. If the catch block only prints a line, the request to stop is gone."
 },
 "sections": [
  {"h": "The six states a thread lives through", "body": S0, "figure": FIG0,
   "try": {"title": "Put a thread in each state", "minutes": 4,
    "steps": ["Read `ThreadStates`. Each call of `show(...)` sends a thread to one state and prints `getState()`.",
              "Run the command of the box from the `labs` folder, and compare the lines with the figure.",
              "Change `monitor.wait()` to `monitor.wait(5_000)`. Write the state that you expect for the waiter, and run the demo again."],
    "code": jv("ThreadStates"),
    "expect": "The first run prints `NEW`, `TIMED_WAITING`, `RUNNABLE`, `WAITING`, `BLOCKED` and `TERMINATED`, as on the test Mac. With `wait(5_000)`, the line of the waiter says `TIMED_WAITING`, after a pause of about 2 seconds. The demo looks for `WAITING` for 2 seconds, and then prints the state that it sees. The same call with a time limit gives the state with a time limit."}},
  {"h": "Read the states in a thread dump", "body": S1, "figure": FIG1,
   "refs": [{"title": "Thread.State (Java SE 25 API)", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/lang/Thread.State.html", "kind": "docs"}],
   "try": {"title": "Take a thread dump", "minutes": 5,
    "steps": ["Run `ThreadDump` with the command of the box. It runs `jcmd` on its own process and prints three entries.",
              "Find the state line of each thread, and the line of the stack that names the lock.",
              "Add `-Pargs=30` to the command, and run it again. In a second terminal, run the `jcmd` command that the demo prints.",
              "In the full dump, find the entry of `main`, and read its state."],
    "code": jv("ThreadDump"),
    "expect": "The three state lines are `TIMED_WAITING (sleeping)`, `BLOCKED (on object monitor)` and `WAITING (parking)`. The stack of the blocked thread has a line `waiting to lock`, and the stack of the third thread has a line `parking to wait for` with `ReentrantLock`. In the full dump, `main` is `TIMED_WAITING (sleeping)`, because it sleeps for the 30 seconds. The numbers after `0x` are different in each run."}},
  {"h": "Ask a thread to stop with interrupt()", "body": S2, "figure": FIG2,
   "refs": [{"title": "Thread (Java SE 26 API): the section \"Thread Interruption\"", "url": "https://docs.oracle.com/en/java/javase/26/docs/api/java.base/java/lang/Thread.html", "kind": "docs"}],
   "try": {"title": "Interrupt three threads", "minutes": 4,
    "steps": ["Run `StopRequest` with the command of the box, and write the time of each line.",
              "In the loop of `deaf`, change the condition to `done < 20_000 && !Thread.currentThread().isInterrupted()`. In Kotlin, write `isInterrupted` with no parentheses.",
              "Run the demo again, and read the last line."],
    "code": jv("StopRequest"),
    "expect": "In the first run, `sleeper` and `looks` stop directly after the request, and `deaf` ends about 1.3 seconds later. On the test Mac, the request came at 219 ms, and `deaf` ended at 1,478 ms. After the change, `deaf` ended at 220 to 225 ms, after about 2,900 of its 20,000 batches. Your times and your numbers of batches will be different."}},
  {"h": "The exception clears the flag", "body": S3, "figure": FIG3,
   "refs": [{"title": "Interrupts (The Java Tutorials)", "url": "https://docs.oracle.com/javase/tutorial/essential/concurrency/interrupt.html", "kind": "read"}],
   "try": {"title": "See the flag go away", "minutes": 4,
    "steps": ["Run `InterruptFlag` with the command of the box, and read the five lines.",
              "Put `//` before the line `me.interrupt()` in the catch block. Write the values that you expect for lines 2 to 5.",
              "Run the demo again, and compare."],
    "code": jv("InterruptFlag"),
    "expect": "The first run prints `false`, `true`, `true`, `true`, `false`. Line 1 is `false` because `sleep` cleared the flag, and line 4 clears the flag again. Without `me.interrupt()`, each of the five lines printed `false` on the test Mac. The request was gone when the catch block started."}},
  {"h": "Wait with join() and a time limit", "body": S4, "figure": FIG4,
   "try": {"title": "Wait with two limits", "minutes": 3,
    "steps": ["Read `JoinWithTimeout`, and write the two lines that you expect.",
              "Run the command of the box from the `labs` folder.",
              "Add `-Pargs=2000` to the command, and run it again. Read the time of the first line."],
    "code": jv("JoinWithTimeout"),
    "expect": "With the limit of 100 ms, the first line says `ended=false, alive=true, price=0`, and the second line has `price=10842`. With the limit of 2,000 ms, the first line says `ended=true` after about 510 ms. On the test Mac, the times were 113 to 118 ms and 509 to 520 ms. Your times will be different."}},
  {"h": "A daemon thread is left, not stopped", "body": S5, "figure": FIG5,
   "try": {"title": "Lose a finally block", "minutes": 4,
    "steps": ["Run `DaemonDemo` with the command of the box. Count the flush lines, and look for the line of the `finally` block.",
              "Change `setDaemon(true)` to `setDaemon(false)`. In Kotlin, change `isDaemon = true` to `false`.",
              "Add `metrics.interrupt(); metrics.join();` before the last `println` of `main`. Run the demo again."],
    "code": jv("DaemonDemo"),
    "expect": "The daemon form prints four flush lines and `main: done, returning`, with no line of the `finally` block. The second form prints `metrics: finally block ran` before the line of `main`. On the test Mac, each form gave the same output in three runs. If you skip step 3, the thread never ends: stop the program with Ctrl+C."}}
 ],
 "analogy": "The relay is a clerk in a mail room, and an interrupt is a note on the desk of the clerk: \"stop after this batch\". A note wakes a clerk who sleeps, and a busy clerk sees the note at the next look at the desk. The alarm that wakes the clerk also removes the note, so the clerk must put it back. The picture breaks at the look. A person sees a note without effort, and a thread sees the flag only at a line of code that reads it.",
 "in_your_world": "You meet interrupts each time a program stops. A thread pool is a group of threads that run tasks, and its method `shutdownNow()` asks the tasks to stop. The Javadoc of `ExecutorService` says that typical pools do this with `Thread.interrupt()`. A task that ignores the interrupt keeps the program alive after the request. You meet thread dumps when a service does not answer: the dump shows the line where each thread waits.",
 "mistake": "The usual mistake is a catch block for `InterruptedException` that only prints a line. The exception cleared the flag, so the loop goes on, and `join()` in the owner never returns. In Kotlin, the same bug has no `try` at all: the exception leaves the lambda, and the thread ends with a stack trace. Search the code for `catch (InterruptedException`. Each block must throw again, or call `Thread.currentThread().interrupt()` and stop the work.",
 "compare": {
  "title": "A loop that stops on an interrupt, in Java and Kotlin",
  "java": {"title": "Java", "src": "Thread relay = new Thread(() -> {\n    Thread me = Thread.currentThread();\n    while (!me.isInterrupted()) {\n        // take a batch from the tray and send it here\n        try {\n            Thread.sleep(50);        // the compiler makes you handle the checked exception\n        } catch (InterruptedException e) {\n            me.interrupt();          // set the flag again, so the loop condition sees it\n        }\n    }\n    System.out.println(\"relay stopped, flag = \" + me.isInterrupted());\n}, \"outbox-relay\");\nrelay.start();"},
  "kotlin": {"title": "KotlinRelay.kt", "src": read(f"{lab}/demo/{K}/KotlinRelay.kt")},
  "note": "The two versions use the same steps: loop until the flag is set, sleep, and set the flag again in the catch block. On the test Mac, each version printed `relay stopped, flag = true`. Kotlin has no checked exceptions, so `Thread.sleep(50)` compiles with no `try`. In Kotlin, the usual bug is a missing catch block. In Java, the usual bug is a catch block that only prints. `isInterrupted` is a property in Kotlin."
 },
 "worked": {
  "title": "Make a send with retries stop on an interrupt",
  "steps": [
   {"say": "This loop gives a letter to a mail server. If the server is slow and the call ends with a timeout, the loop sleeps and tries again. Find the line where a request to stop goes away.",
    "code": "Receipt send(Letter letter) {\n    for (int attempt = 1; ; attempt++) {\n        try {\n            return mailServer.send(letter);\n        } catch (MailTimeoutException e) {\n            try {\n                Thread.sleep(200L * attempt);\n            } catch (InterruptedException ie) {\n                System.err.println(\"interrupted while waiting to retry\");   // and loop again\n            }\n        }\n    }\n}",
    "lang": "java",
    "alt_code": "fun send(letter: Letter): Receipt {\n    var attempt = 1\n    while (true) {\n        try {\n            return mailServer.send(letter)\n        } catch (e: MailTimeoutException) {\n            try {\n                Thread.sleep(200L * attempt)\n            } catch (ie: InterruptedException) {\n                System.err.println(\"interrupted while waiting to retry\")   // and loop again\n            }\n        }\n        attempt++\n    }\n}",
    "alt_lang": "kotlin"},
   {"say": "The line is the inner catch block. `sleep` cleared the flag before it threw, so nothing knows about the request after the line prints. The loop also has no limit. If the mail server is down, this thread tries again until you press Ctrl+C. Before you read the next step, decide what the method must do after an interrupt.", "code": "", "lang": ""},
   {"say": "Set the flag again first. Then stop the retries, and tell the caller the reason with an exception. Give the retries a limit also.",
    "code": "Receipt send(Letter letter) {\n    for (int attempt = 1; ; attempt++) {\n        try {\n            return mailServer.send(letter);\n        } catch (MailTimeoutException e) {\n            if (attempt == 3) throw e;                            // 1. a limit for the retries\n            try {\n                Thread.sleep(200L * attempt);\n            } catch (InterruptedException ie) {\n                Thread.currentThread().interrupt();               // 2. set the flag again\n                throw new SendCancelledException(letter.id(), ie); // 3. stop, and give the reason\n            }\n        }\n    }\n}",
    "lang": "java",
    "alt_code": "fun send(letter: Letter): Receipt {\n    var attempt = 1\n    while (true) {\n        try {\n            return mailServer.send(letter)\n        } catch (e: MailTimeoutException) {\n            if (attempt == 3) throw e                            // 1. a limit for the retries\n            try {\n                Thread.sleep(200L * attempt)\n            } catch (ie: InterruptedException) {\n                Thread.currentThread().interrupt()               // 2. set the flag again\n                throw SendCancelledException(letter.id, ie)      // 3. stop, and give the reason\n            }\n        }\n        attempt++\n    }\n}",
    "alt_lang": "kotlin"},
   {"say": "Now the caller finds the interrupt flag set on its thread, and the letter is reported as cancelled. If `send` can declare `throws InterruptedException`, that is the shorter way: the method has no flag to set again.", "code": "", "lang": ""}
  ]
 },
 "lab": {
  "title": "Make the relay of the mail room stop on an interrupt",
  "minutes": 15,
  "files": [f"{lab}/main/{P}/OutboxRelay.java"],
  "run": "./gradlew :concurrency:test --tests 'workbench.concurrency.l02.*'",
  "steps": [
   "Read `OutboxRelay`: `outbox` returns the next batch, `publisher` sends one message, and `idleMillis` is the sleep for an empty batch.",
   "Run the tests. On the test Mac, all five tests failed, and the run took 26 seconds.",
   "Change the loop condition, so that the relay reads `Thread.currentThread().isInterrupted()` one time for each batch.",
   "Handle the `InterruptedException` of `sleep`: set the flag again, and leave the loop.",
   "Run the tests two times, and write the result of each run."
  ],
  "hints": [
   "Put the `try` around the full `while` loop. Then the catch block runs one time, sets the flag again, and `run()` returns.",
   "If the loop ends because `isInterrupted()` returned `true`, the flag is still set. Set it again only after an `InterruptedException`.",
   "One test counts the messages: the total must be a multiple of the batch size. Do not read the flag in the `for` loop of a batch."
  ],
  "done_when": "All five tests in `OutboxRelayTest` pass in two runs in sequence."
 },
 "drill": {
  "title": "Write a loop that stops on an interrupt, from memory",
  "minutes": 4,
  "prompt": "Close this page. In an empty file, write a `Runnable` that asks a `Supplier<List<String>>` for work in a loop, and prints each item. If the list is empty, it sleeps for 100 ms. It must stop on an interrupt in the sleep and in the busy case, and the flag must be set when it returns. Then compare your code with the answer.",
  "answer": {"lang": "java", "src": "Runnable poller = () -> {\n    try {\n        while (!Thread.currentThread().isInterrupted()) {\n            List<String> batch = source.get();\n            batch.forEach(System.out::println);\n            if (batch.isEmpty()) Thread.sleep(100);\n        }\n    } catch (InterruptedException e) {\n        Thread.currentThread().interrupt();   // sleep cleared the flag: set it again\n    }\n};",
   "alt": {"lang": "kotlin", "title": "Kotlin", "src": "val poller = Runnable {\n    try {\n        while (!Thread.currentThread().isInterrupted) {\n            val batch = source.get()\n            batch.forEach(::println)\n            if (batch.isEmpty()) Thread.sleep(100)\n        }\n    } catch (e: InterruptedException) {\n        Thread.currentThread().interrupt()   // sleep cleared the flag: set it again\n    }\n}"}}
 },
 "recap": [
  "A thread is in one of six states, and it leaves `RUNNABLE` only to wait for a lock, for a thread or for the clock.",
  "In a thread dump, read the state line and the stack. A thread at a `ReentrantLock` shows `WAITING`, not `BLOCKED`.",
  "`interrupt()` asks a thread to stop. It wakes a thread that sleeps, and a busy thread must read the flag.",
  "A method that throws `InterruptedException` clears the flag, so throw again or call `Thread.currentThread().interrupt()`.",
  "Wait for a thread with `join()` and a time limit, not with `sleep`.",
  "The JVM leaves a daemon thread in the middle of its work, and its `finally` block does not run."
 ],
 "quiz": [
  {"q": "A thread waits in `ReentrantLock.lock()` for a lock that a second thread holds. Which state does a thread dump show for it?",
   "options": ["`BLOCKED`", "`WAITING`", "`RUNNABLE`", "`TIMED_WAITING`"],
   "answer": 1,
   "why": "On the test Mac, `ThreadDump` showed `WAITING (parking)` for this thread. `BLOCKED` is only for a thread at a `synchronized` block. A search for `BLOCKED` in a dump does not find threads that wait for a `ReentrantLock`."},
  {"q": "What does this code print?\n\n" + pair('''Thread t = new Thread(() -> {
    try { Thread.sleep(5_000); }
    catch (InterruptedException e) {
        System.out.println(Thread.currentThread().isInterrupted());
    }
});
t.start();
t.interrupt();''', '''val t = thread {
    try { Thread.sleep(5_000) }
    catch (e: InterruptedException) {
        println(Thread.currentThread().isInterrupted)
    }
}
t.interrupt()'''),
   "options": ["`true`", "Nothing: the thread sleeps for 5 seconds and ends", "`false`", "`true` or `false`: it depends on which call runs first"],
   "answer": 2,
   "why": "On the test Mac, this code printed `false`. If the interrupt comes before the sleep starts, `sleep` sees the flag, clears it and throws at once. If the interrupt comes in the sleep, `sleep` also clears the flag and throws. The order changes only the time of the exception."},
  {"q": "A printer thread takes print jobs from a queue. Between two jobs it runs `try { Thread.sleep(500); } catch (InterruptedException e) { System.err.println(\"interrupted\"); }`, and then it loops. To stop, the program calls `printer.interrupt()` and then `printer.join()`. What occurs?",
   "options": ["The printer stops, because the catch block ran", "The printer stops after its next job", "The JVM stops the printer after `join()` waits for 5 seconds", "The printer goes on, and `join()` does not return"],
   "answer": 3,
   "why": "The exception cleared the flag, and the catch block did not set it again. The loop has no sign of the request, so the thread does not end, and `join()` waits without limit. On the test Mac, the relay with this bug was still alive 5 seconds after the interrupt."},
  {"q": "A daemon thread writes lines to a log file, and it closes the file in a `finally` block. The last thread that is not a daemon ends. What occurs to the daemon thread?",
   "options": ["The JVM waits until it writes the current line", "The JVM exits, and the `finally` block does not run", "The JVM interrupts it and waits for the `finally` block", "It keeps the JVM alive until its loop ends"],
   "answer": 1,
   "why": "The JVM does not wait for a daemon thread. On the test Mac, `DaemonDemo` printed no line from the `finally` block in three runs of three. For work that must end cleanly, use a thread that is not a daemon, interrupt it, and join it."},
  {"q": "A loop starts each of four threads and joins it in the same pass: `t.start(); t.join();`. While the loop runs, how many of the four threads are alive at the same time?",
   "options": ["One at most", "All four", "Two: the current thread and the next one", "None, because `join()` stops a thread"],
   "answer": 0,
   "why": "Each `join()` blocks the loop until that thread ends, and only then the next pass starts a new thread. Start the four threads in one loop, and join them in a second loop.",
   "from": "conc-01"}
 ],
 "flashcards": [
  {"front": "A thread waits to enter a `synchronized` block that a second thread is in. Which state?", "back": "`BLOCKED`."},
  {"front": "A thread waits in `ReentrantLock.lock()`. Which state?", "back": "`WAITING`. A `ReentrantLock` parks the thread. `BLOCKED` is only for `synchronized`."},
  {"front": "What does `t.interrupt()` do to a thread in `sleep`, and to a busy thread?", "back": "The thread in `sleep` wakes, and `sleep` throws `InterruptedException`. The busy thread gets only the interrupt flag, and its code must read the flag."},
  {"front": "What is the value of the interrupt flag in a catch block for `InterruptedException`?", "back": "`false`. The method cleared the flag before it threw the exception."},
  {"front": "What are the two correct ways to handle `InterruptedException`?", "back": "Throw it to the caller (`throws InterruptedException`). Or call `Thread.currentThread().interrupt()` and stop the work."},
  {"front": "`isInterrupted()` and `Thread.interrupted()`: what is the difference?", "back": "`isInterrupted()` only reads the flag. The static `Thread.interrupted()` reads the flag and clears it."},
  {"front": "What does `t.join(Duration.ofSeconds(5))` return?", "back": "`true` if thread `t` ended in the 5 seconds. It returns when the thread ends, and it does not wait for the full limit."}
 ],
 "terms": [
  {"term": "Thread state", "plain": "One of the six values of `Thread.State`. It says what the thread does at this time."},
  {"term": "Thread dump", "plain": "A list of all threads of a JVM, with the state and the stack of each thread."},
  {"term": "Lock", "plain": "A key that one thread at a time can hold. A `synchronized` block waits for it."},
  {"term": "Interrupt flag", "plain": "A true or false value in each thread. `interrupt()` sets it to ask the thread to stop."},
  {"term": "InterruptedException", "plain": "The exception that `sleep`, `wait` and `join` throw after an interrupt. The flag is cleared first."},
  {"term": "Daemon thread", "plain": "A thread that the JVM does not wait for when it exits."}
 ],
 "explain_back": {
  "prompt": "A friend asks: \"Why can I not catch `InterruptedException` and print it? The thread goes on with its work.\" Answer in your own words.",
  "answer": "An interrupt is the way that the program asks your thread to stop. When `sleep` or `wait` throws `InterruptedException`, it clears the interrupt flag first. If you only print the exception, the request is gone, and the loop goes on. Then the code that stops the program waits in `join()` without end. Throw the exception to your caller, or call `Thread.currentThread().interrupt()` and stop the work."
 },
 "deeper": {
  "minutes": 6,
  "body": body(
   "Not each wait answers an interrupt.",
   "A thread in `BLOCKED` does not. On the test Mac, a thread waited at a `synchronized` block, and a second thread interrupted it. The thread was still `BLOCKED` 500 ms later, with its flag set. It got the lock only when the holder left the block. For a wait at a lock that must answer an interrupt, the lesson on explicit locks gives `lockInterruptibly()`.",
   "A thread in a channel of `java.nio` answers in a different way. The Javadoc of `Thread.interrupt()` says that the channel is closed, the flag is set, and the thread gets a `ClosedByInterruptException`. So an interrupt of a thread that writes to a `FileChannel` closes the file for each thread that shares the channel.",
   "The API page of `Thread` for JDK 26 has a new section, \"Thread Interruption\". It gives the rule of this lesson. A method that throws `InterruptedException` clears the flag first. Code that catches the exception must throw it again, or set the flag again.")
 },
 "sources": [
  {"title": "Thread (Java SE 25 API)", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/lang/Thread.html"},
  {"title": "Thread (Java SE 26 API): the section \"Thread Interruption\"; the page has no stop()", "url": "https://docs.oracle.com/en/java/javase/26/docs/api/java.base/java/lang/Thread.html"},
  {"title": "Thread.State (Java SE 25 API)", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/lang/Thread.State.html"},
  {"title": "ExecutorService (Java SE 25 API): shutdownNow()", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/concurrent/ExecutorService.html"},
  {"title": "Java Language Specification, chapter 17: Threads and Locks", "url": "https://docs.oracle.com/javase/specs/jls/se25/html/jls-17.html"}
 ]
}
# the stage: the lesson in six steps, at the top of the page (brief/gen/conc02_stage.py)
from conc02_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/conc-02.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
