"""Lesson co-03, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/co03.py

Each number and each output in this lesson comes from a run on the test Mac (Apple M2 Max, 12 cores,
macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21, kotlinx.coroutines 1.11.0). The runs are listed in
brief/retrofit/co-03.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, sequence, figure, tw

lab = "labs/coroutines/src"
P = "kotlin/workbench/coroutines/l03"
J = "java/workbench/coroutines/l03"
read = lambda p: (ROOT / p).read_text()
run = lambda cls: f"./gradlew :coroutines:demo -Pmain=workbench.coroutines.l03.{cls}"
def demo(name, twin=True):
    """A Kotlin demo Foo.kt (class FooKt) and, when it has one, its Java twin FooJava.java, read from the lab files."""
    code = {"lang": "kotlin", "title": f"{name}.kt", "src": read(f"{lab}/demo/{P}/{name}.kt"), "run": run(name + "Kt"),
            "file": f"{lab}/demo/{P}/{name}.kt"}
    if twin:
        code["alt"] = {"lang": "java", "title": f"{name}Java.java", "src": read(f"{lab}/demo/{J}/{name}Java.java"),
                       "run": run(name + "Java"), "file": f"{lab}/demo/{J}/{name}Java.java"}
    else:
        code["solo"] = True
    return code
def pair(kotlin, java):
    """A Kotlin fence and its Java twin, side by side, as the validator expects."""
    return f"```kotlin\n{kotlin}\n```\n\n```java\n{java}\n```"

# Two helpers that the kit (fig2.py) does not have.
def pbars(rows, top, label, accent, ref):
    """Phone bars with a mark. The kit draws the mark as one line through the names of the rows when the
    mark is near the left edge, so this helper draws a short mark next to each bar only."""
    valw = max(tw(r[2], "lbl num") for r in rows)
    span = 340 - 20 - valw - 12
    s = Svg(340, 26 + len(rows) * 46 + 4, label)
    xr = 10 + span * ref[0] / top
    s.text(max(tw(ref[1], "cap sm") / 2 + 4, xr), 13, ref[1], "cap sm mute")
    for i, (name, val, txt, hue) in enumerate(rows):
        y = 26 + i * 46
        s.text(10, y + 15, name, "lbl", "start")
        s.rect(10, y + 20, max(2, span * val / top), 18, "bar " + ("acc" if i == accent else hue), rx=3)
        s.line(xr, y + 19, xr, y + 42, "ln-r")
        s.text(330, y + 34, txt, "lbl num", "end")
    return s.svg()

def spans(rows, top, label, wide, ref):
    """A timeline: each bar starts and ends at its times. rows: (name, start, end, text, hue). ref: (time, text)
    draws a dashed mark. From brief/gen/conc05.py."""
    valw = max(tw(r[3], "lbl num") for r in rows)
    n = len(rows)
    if wide:
        left = 10 + max(tw(r[0]) for r in rows) + 6
        span = 700 - left - valw - 22
        s = Svg(700, 30 + n * 34 + 8, label)
        xr = left + span * ref[0] / top
        s.line(xr, 22, xr, 30 + n * 34, "ln-r")
        s.text(max(min(xr, 700 - tw(ref[1], "cap") / 2 - 4), tw(ref[1], "cap") / 2 + 4), 14, ref[1], "cap mute")
        s.line(left, 30, left, 30 + n * 34, "axis")
        for i, (name, a, b, txt, hue) in enumerate(rows):
            y = 35 + i * 34
            s.text(10, y + 16, name, "lbl", "start")
            s.rect(left + span * a / top, y, max(2, span * (b - a) / top), 24, "bar " + hue, rx=3)
            s.text(690, y + 16, txt, "lbl num", "end")
        return s.svg()
    span = 340 - 20 - valw - 12
    s = Svg(340, 26 + n * 46 + 4, label)
    xr = 10 + span * ref[0] / top
    s.text(min(max(tw(ref[1], "cap sm") / 2 + 4, xr), 340 - tw(ref[1], "cap sm") / 2 - 4), 13, ref[1], "cap sm mute")
    for i, (name, a, b, txt, hue) in enumerate(rows):
        y = 26 + i * 46
        s.text(10, y + 15, name, "lbl", "start")
        s.rect(10 + span * a / top, y + 20, max(2, span * (b - a) / top), 18, "bar " + hue, rx=3)
        s.line(xr, y + 19, xr, y + 42, "ln-r")
        s.text(330, y + 34, txt, "lbl num", "end")
    return s.svg()

# ------------------------------------------------------------------ part 1
K_TREE = """runBlocking(CoroutineName("dinner")) {                 // the root
    launch(CoroutineName("main-course")) {              // a child of the dinner
        coroutineScope {                                // a node of its own
            async(CoroutineName("roast")) { /* ... */ }
            async(CoroutineName("potatoes")) { /* ... */ }
            launch(CoroutineName("gravy")) { /* ... */ }
        }
    }
}"""
J_TREE = """// Java equivalent: StructuredTaskScope, a preview API in JDK 25 (JEP 505, run with --enable-preview)
try (var mainCourse = StructuredTaskScope.open()) {    // a node, as coroutineScope is
    mainCourse.fork(() -> roast());
    mainCourse.fork(() -> potatoes());
    mainCourse.fork(() -> gravy());
    mainCourse.join();                                  // waits for all three subtasks
}"""

S0 = """`launch` and `async` make each new coroutine a child of the scope in which they run. The children make a tree, and a parent ends only after each child ends.

""" + pair(K_TREE, J_TREE) + """

Two terms from this code:

- A scope is a coroutine context with a job in it.
- The context is a small set of values that go with a coroutine: its job, its name and its dispatcher.

`launch` reads the job from the context of the scope. It makes the job of the new coroutine a child of that job. `coroutineScope` adds a node of its own between its caller and the children that start in it.

This shape has a name. Structured concurrency is the rule that work at the same time has the same nested shape as the code that started it.

`JobTree` prints the tree at 100 ms, when the three dishes still cook. On the test Mac (Apple M2 Max, 12 cores, JDK 25, kotlinx.coroutines 1.11.0), three runs printed the same lines:

```text
tree at 100 ms, seen from the dinner coroutine:
dinner  active=true  children=1
    main-course  active=true  children=1
        main-course  active=true  children=3
            roast  active=true  children=0
            potatoes  active=true  children=0
            gravy  active=true  children=0
after join: dinner has 0 children
```

Why is `main-course` there two times? The second line is the `coroutineScope`. It copies the context of its parent, and the name is in that context. The three dishes are its children.

After `join`, the dinner had 0 children. A child that ends leaves the tree, so `job.children` lists only the work in progress.

When the block of a coroutine ends before its children, its job waits in a state with the name Completing. That is why `coroutineScope` returns only after its slowest child.

The documentation of `Job` gives three rules for the tree. A parent waits for its children. A cancel of a parent cancels its children. A failure of a child cancels its parent. The next two parts measure the second rule and the third rule.

Next action: do the box below, and draw the tree on paper before you run the demo."""

def tree(wide):
    label = ("A tree of six jobs. The dinner, from runBlocking, has one child: main-course, from launch. That job has one child: "
             "a second main-course node, from coroutineScope. That node has three children: roast, potatoes and gravy.")
    if wide:
        s = Svg(700, 170, label)
        s.card(10, 62, 130, 46, "dinner", "stone", sub="runBlocking")
        s.card(170, 62, 140, 46, "main-course", "sky", sub="launch")
        s.card(340, 62, 150, 46, "main-course", "acc", sub="coroutineScope")
        s.line(140, 85, 166, 85, "ln", head=True).line(310, 85, 336, 85, "ln", head=True)
        for i, (name, sub) in enumerate((("roast", "async"), ("potatoes", "async"), ("gravy", "launch"))):
            y = 8 + i * 54
            s.card(550, y, 140, 46, name, "mint", sub=sub)
            s.line(490, 85, 546, y + 23, "ln", head=True)
        return s.svg()
    s = Svg(340, 262, label)
    s.card(100, 6, 140, 44, "dinner", "stone", sub="runBlocking")
    s.card(100, 72, 140, 44, "main-course", "sky", sub="launch")
    s.card(100, 138, 140, 44, "main-course", "acc", sub="coroutineScope")
    s.line(170, 50, 170, 68, "ln", head=True).line(170, 116, 170, 134, "ln", head=True)
    for i, (name, sub) in enumerate((("roast", "async"), ("potatoes", "async"), ("gravy", "launch"))):
        x = 10 + i * 110
        s.card(x, 212, 100, 44, name, "mint", sub=sub)
        s.line(170, 182, x + 50, 208, "ln", head=True)
    return s.svg()

FIG0 = figure("At 100 ms, the dinner had one child, and the coroutineScope node had three",
              "The job tree that `JobTree` printed. Each card is one job, and an arrow goes from a parent to its child.",
              tree(True), tree(False),
              "From the output of `JobTree` on the test Mac, the same in three runs. The name `main-course` shows two times, because `coroutineScope` copies the name of its parent.")

# ------------------------------------------------------------------ part 2
K_FAIL = """coroutineScope {
    launch { delay(100); throw BurnedException("the roast burned") }
    launch { delay(1_000); log("potatoes: done") }
}   // throws BurnedException after about 100 ms; the potatoes are cancelled"""
J_FAIL = """// Java equivalent: an executor has no tree, so the code cancels the other task
try (ExecutorService children = Executors.newVirtualThreadPerTaskExecutor()) {
    Future<?> roast = children.submit(() -> roast());
    Future<?> potatoes = children.submit(() -> potatoes());
    try { roast.get(); }
    catch (ExecutionException e) { potatoes.cancel(true); }   // with no cancel, close() waits one second
}"""

S1 = """A child that fails cancels its parent scope, and the scope cancels the other children. Then the caller gets one exception.

""" + pair(K_FAIL, J_FAIL) + """

`FailureSpreads` runs this code. The roast throws `BurnedException`, an exception class of the demo, after 100 ms. The potatoes need one second. The tree does four steps:

1. The roast fails, and it gives the exception to its parent, the scope.
2. The scope cancels its job, and that cancels each other child. The `finally` block of the potatoes runs.
3. The scope waits until the children stop.
4. `coroutineScope` throws the `BurnedException` to its caller.

One run on the test Mac printed:

```text
[   2 ms] scope body finished; the scope now waits for its children
[ 127 ms] roast: burned, throwing BurnedException
[ 128 ms] potatoes: finally block runs
[ 130 ms] caller caught: the roast burned
```

`potatoes: done` did not print. In three runs, the caller had the exception 2 to 3 ms after the failure. No work was left in progress.

The Java twin shows the difference. On an executor, the failure of the roast stops nothing. In three runs, the potatoes printed `potatoes: done` at 1,025 to 1,027 ms, and `close()` waited for them. With `potatoes.cancel(true)` in the `catch` block, the executor closed at 138 to 154 ms.

A cancel goes in the other direction: down. A cancel of the dinner cancels each coroutine below it. A cancel of one child does not cancel its parent, and the next part measures this.

Why is this the default? If one dish of a course is ruined, the course is off, and more work on the other dishes has no use. Some work needs the other rule: a reminder goes out by text message and by email, and one of the two is sufficient. A supervisor gives that rule, and the lesson on exceptions explains it.

Next action: run the box below, and write the lines that you expect before each run."""

LABEL1 = ("Four parties: the roast, the coroutineScope, the potatoes and the caller. The roast fails at 127 milliseconds and gives its "
          "BurnedException to the scope. The scope cancels the potatoes. The finally block of the potatoes runs at 128 milliseconds. Then the "
          "scope throws the BurnedException to the caller at 130 milliseconds.")
PARTIES1 = [("Roast", "peach"), (("coroutineScope", "Scope"), "sky"), ("Potatoes", "mint"), ("Caller", "stone")]
ROWS1 = [("call", 0, 1, ("fails at 127 ms", "fails: 127 ms")),
         ("call*", 1, 2, "cancel"),
         ("reply", 2, 1, ("finally ran: 128 ms", "ends: 128 ms")),
         ("call", 1, 3, "BurnedException: 130 ms")]
FIG1 = figure("The failure of the roast went up to the scope, the scope cancelled the potatoes, and then the caller got the exception",
              "The four steps of the tree, from the top to the bottom. An arrow to the scope goes up the tree, and an arrow to the potatoes goes across to the sibling.",
              sequence(LABEL1, PARTIES1, ROWS1), sequence(LABEL1, PARTIES1, ROWS1, wide=False),
              "One run of `FailureSpreads` on the test Mac. Three runs ended at 126 to 130 ms. The Java executor ended at 1,026 to 1,029 ms with no cancel, and at 138 to 154 ms with `potatoes.cancel(true)`.")

# ------------------------------------------------------------------ part 3
K_DOWN = """val gravy = launch { cook("gravy") }
delay(100)
gravy.cancel()   // stops the gravy and the jobs below it, and no job above it"""
J_DOWN = """// Java equivalent: cancel(true) interrupts the thread of this one task
Future<?> gravy = course.submit(() -> cook("gravy"));
Thread.sleep(100);
gravy.cancel(true);"""

S2 = """A cancel stops one job and each job below it. It stops no parent and no sibling.

`CancelGoesDown` has one course with three dishes of 300 ms. At 100 ms, the code cancels the gravy:

""" + pair(K_DOWN, J_DOWN) + """

One run on the test Mac printed:

```text
[ 114 ms] cancel sent to the gravy only
[ 133 ms] gravy: cancelled
[ 315 ms] roast: done
[ 315 ms] potatoes: done
[ 315 ms] course: all dishes ended, the course goes on
[ 317 ms] course.isCancelled=false
```

In three runs, the roast and the potatoes ended at 313 to 316 ms, and the course was not cancelled.

With the argument `course`, the code cancels the course at 100 ms. All three dishes then printed `cancelled`, at 126 to 132 ms in three runs. The last line was `course.isCancelled=true`.

How does a cancelled coroutine stop? Its `delay` throws `CancellationException`. The parent reads this exception as "cancelled", and not as "failed". That is why the gravy did not stop the course.

The parent reads the type of the exception, and not its cause. With the argument `throw`, the code of the gravy throws `CancellationException` itself at 100 ms:

```text
[ 109 ms] gravy: throws CancellationException
[ 317 ms] roast: done
[ 317 ms] potatoes: done
[ 317 ms] course: all dishes ended, the course goes on
[ 318 ms] course.isCancelled=false
```

No parent learned about it. So never use `CancellationException` for a real failure, because the tree ignores it.

A cancel is also not immediate. With the argument `busy`, the potatoes of `FailureSpreads` calculate for 300 ms with no pause. The roast failed at 122 to 125 ms, and the caller got the exception at 306 to 307 ms, after the calculation ended. A coroutine learns about a cancel only at a suspension point, and the lesson on cancellation shows how to cooperate.

Next action: run the box below in its three modes."""

rows2 = [("roast", 0, 315, "done: 315 ms", "mint"), ("potatoes", 0, 315, "done: 315 ms", "mint"), ("gravy", 0, 133, "cancelled: 133 ms", "acc")]
aria2 = ("Timeline: three dishes start at zero. The code cancels the gravy at 114 milliseconds, and the gravy stops at 133 milliseconds. "
         "The roast and the potatoes are not cancelled, and they end at 315 milliseconds.")
FIG2 = figure("The cancel of the gravy stopped only the gravy, and the two other dishes ended at 315 ms",
              "The three children of the course on one time scale, in milliseconds. The dashed mark is the call of `gravy.cancel()`.",
              spans(rows2, 340, aria2, True, (114, "gravy.cancel(): 114 ms")),
              spans(rows2, 340, aria2, False, (114, "gravy.cancel(): 114 ms")),
              "One run of `CancelGoesDown` with no argument on the test Mac. Three runs: the two other dishes ended at 313 to 316 ms.")

# ------------------------------------------------------------------ part 4
K_LEAK = """suspend fun startStock(pot: String) {
    GlobalScope.launch { simmerStock(pot) }   // returns at once, and the stock has no parent
}"""
J_LEAK = """// Java equivalent: a task on a shared pool of the program, with no link to the dinner
void startStock(String pot) {
    SHARED_POOL.submit(() -> simmerStock(pot));   // returns at once, and the stock has no owner
}"""

S3 = """A coroutine that starts in `GlobalScope` has no parent. No cancel reaches it, and no code waits for it.

""" + pair(K_LEAK, J_LEAK) + """

`GlobalScope` is a scope with no job: the first line of the demo prints `GlobalScope has a Job: false`. The caller of `startStock` thinks that the stock is a part of its dinner. It is not.

`LeakedWork` cancels the dinner at 250 ms. One run on the test Mac printed:

```text
  [114 ms] stock pot: still simmering, step 0
  [228 ms] stock pot: still simmering, step 1
[260 ms] dinner cancelled (the guests called it off)
  [335 ms] stock pot: still simmering, step 2
  [445 ms] stock pot: still simmering, step 3
  [555 ms] stock pot: still simmering, step 4
  [665 ms] stock pot: still simmering, step 5
[765 ms] main done
```

Four more steps printed after the cancel, in each of three runs. This is a leaked coroutine: work that goes on after each owner of it is gone. With the argument `fixed`, the stock is a child of the dinner, and no step printed after the cancel.

A failure in `GlobalScope` has no parent too. With the argument `fail`, the stock throws an exception at its third step. The JVM printed `Exception in thread "DefaultDispatcher-worker-1"` with the stack trace, and `main` went on. No caller got the exception.

The library marks `GlobalScope` with `@DelicateCoroutinesApi`, so the code must opt in with an annotation. A new scope in a function has the same problem, and it asks for no annotation. With the argument `newscope`, the function calls `CoroutineScope(Dispatchers.IO).launch`. Its stock also printed four more steps after the cancel, in each of three runs.

The documentation of `GlobalScope` names one correct use: a coroutine that lives as long as the full program.

What do you write in the place of `GlobalScope`?

- The caller must wait for the work: use `coroutineScope { launch { ... } }`.
- The work must go on after the call: give it to an object with a longer life. The next part builds one.
- The work must survive a stop of the program: write it to a database, and let a worker read it there.

Next action: do the box below, and write the number of steps before you run it."""

rows3 = [("dinner", 0, 260, "cancelled: 260 ms", "sky"), ("stock in GlobalScope", 0, 665, "last step: 665 ms", "acc"),
         ("stock as a child", 0, 228, "last step: 228 ms", "mint")]
aria3 = ("Timeline: the dinner is cancelled at 260 milliseconds. The stock in GlobalScope prints its last step at 665 milliseconds, "
         "four steps after the cancel. The stock that is a child of the dinner prints its last step at 228 milliseconds, before the cancel.")
FIG3 = figure("After the cancel at 260 ms, the stock in GlobalScope printed four more steps, to 665 ms",
              "The dinner and its stock pot on one time scale, in milliseconds. The dashed mark is the cancel of the dinner.",
              spans(rows3, 760, aria3, True, (260, "the dinner is cancelled: 260 ms")),
              spans(rows3, 760, aria3, False, (260, "the dinner is cancelled: 260 ms")),
              "Two runs of `LeakedWork` on the test Mac: one with no argument, and one with `fixed` (its cancel came at 258 ms). The stock prints one step each 100 ms.")

# ------------------------------------------------------------------ part 5
K_OVEN = """class Oven(context: CoroutineContext, private val bake: suspend (String) -> Unit) {
    private val scope = CoroutineScope(context + Job())      // 1. the root that the class owns

    fun put(tray: String): Job =
        scope.launch { bake(tray) }                           // 2. each tray is a child

    suspend fun switchOff() =
        scope.coroutineContext.job.cancelAndJoin()            // 3. cancel all, and wait
}"""
J_OVEN = """// Java equivalent: the class owns an executor and shuts it down
class Oven implements AutoCloseable {
    private final ExecutorService pool = Executors.newVirtualThreadPerTaskExecutor();   // 1. the pool that the class owns
    private final Consumer<String> bake;

    Oven(Consumer<String> bake) { this.bake = bake; }

    Future<?> put(String tray) {
        return pool.submit(() -> bake.accept(tray));                                    // 2. each tray is a task
    }

    @Override public void close() throws InterruptedException {
        pool.shutdownNow();                                                             // 3. interrupt all,
        pool.awaitTermination(30, TimeUnit.SECONDS);                                   //    and wait
    }
}"""

S4 = """Work that goes on after a call needs an owner: a class with a scope of its own. The class starts each coroutine in that scope, and it cancels the scope when its own life ends.

""" + pair(K_OVEN, J_OVEN) + """

1. The class makes its scope from the context that it gets and a new `Job()`. That job is the parent of each tray.
2. `put` starts a tray in the scope and returns at once.
3. `switchOff` cancels the parent job, and waits until each tray stops.

The tree is still there. Its root is now an object, and not one call.

Choose between `cancel()` and `cancelAndJoin()` with a purpose. `OwnedScope` has three trays, and the `finally` block of each tray takes 50 ms. One run with `cancel()` printed:

```text
[ 116 ms] in the oven: 3
[ 129 ms] switch-off returned, in the oven: 3
[ 186 ms] tray2: out of the oven
[ 189 ms] tray3: out of the oven
[ 189 ms] tray1: out of the oven
[ 339 ms] main done, in the oven: 0
```

`cancel()` returned when all three trays were still in the oven. In three runs, the trays printed their lines 56 to 61 ms after the return. With `cancelAndJoin()`, the line `switch-off returned, in the oven: 0` came after the three tray lines in each run. Use `cancelAndJoin()` before you close a thing that the children still use.

Three rules keep such a class correct:

- Make the scope one time, as a field. A scope that a method makes is the leak of the part before this one.
- Cancel the scope at a real end of life: the shutdown of the program, or the end of a test.
- Get the dispatcher or the context as a parameter. Then a test can give a test dispatcher.

With a plain `Job`, one tray that fails cancels the full oven. With the argument `burn`, one tray throws an exception. After that, the demo printed `the oven is on: false`, and a later tray printed `isCancelled=true`. A `SupervisorJob` changes this, and the lesson on exceptions explains it.

Next action: run the box below in its two modes, and find the line `switch-off returned` in each output."""

rows4 = [("cancel() returned", 129, "129 ms", "sky"), ("its last tray stopped", 189, "189 ms", "stone"),
         ("cancelAndJoin() returned", 186, "186 ms", "mint"), ("the last tray of that run stopped", 185, "185 ms", "stone")]
aria4 = ("Bars: with cancel, the switch-off returned at 129 milliseconds, and its last tray stopped at 189 milliseconds. "
         "With cancelAndJoin, the last tray stopped at 185 milliseconds, and the switch-off returned at 186 milliseconds.")
FIG4 = figure("cancel() returned 60 ms before the last tray stopped, and cancelAndJoin() returned after it",
              "The time on the clock of the demo, in milliseconds. The dashed mark is the start of the switch-off.",
              bars(rows4, 260, aria4, accent=0, ref=(116, "the switch-off starts: about 116 ms")),
              pbars(rows4, 260, aria4, 0, (116, "the switch-off starts: about 116 ms")),
              "One run of each mode of `OwnedScope` on the test Mac. The cleanup of a tray takes 50 ms. Three runs with `cancel()`: the trays stopped 56 to 61 ms after the return.")

# ------------------------------------------------------------------ the record
L = {
 "id": "co-03",
 "format": 2,
 "title": "Structured concurrency: scopes, jobs and the tree",
 "minutes": 60,
 "goal": "By the end, you can draw the job tree for a piece of coroutine code. You can say what a failure or a cancel does to that tree. You can find leaked work, and give a class a scope that it owns and closes.",
 "before": [
  {"id": "co-02", "idea": "`coroutineScope` returns only after each child ends, and `launch` returns a `Job` at once."},
  {"id": "exec-04", "idea": "`Future.cancel(true)` interrupts the thread of one task, and the task must react to the interrupt."}
 ],
 "warmup": {
  "q": "A dinner coroutine calls `GlobalScope.launch { simmerStock() }`. The stock prints one step each 100 ms, six steps in all. The code cancels the dinner at 250 ms. How many steps print after the cancel?",
  "options": ["None: the cancel of the dinner stops the stock", "One: the step in progress ends, and then the stock stops", "Four: all the steps that are left", "None, and the JVM throws `IllegalStateException`"],
  "answer": 2,
  "why": "On the test Mac, `LeakedWork` printed steps 2 to 5 after the cancel, in each of three runs. A cancel goes down a tree of parent and child jobs. `GlobalScope` has no job, so the stock has no parent, and the cancel of the dinner does not reach it. As a child of the dinner, the stock printed no step after the cancel."
 },
 "sections": [
  {"h": "Each coroutine has a parent, and a parent waits for its children", "body": S0, "figure": FIG0,
   "refs": [{"title": "Job (kotlinx.coroutines API)", "url": "https://kotlinlang.org/api/kotlinx.coroutines/kotlinx-coroutines-core/kotlinx.coroutines/-job/", "kind": "docs"}],
   "try": {"title": "Draw the tree, then print it", "minutes": 4,
    "steps": ["Read `JobTree.kt`, and draw the tree that you expect at 100 ms, with the names.",
              "Run the command of the box from the `labs` folder, and compare.",
              "Add `-Pargs=short` to the command: the gravy then takes 50 ms. Count the children of the second `main-course`."],
    "code": demo("JobTree", twin=False),
    "expect": "`dinner` has one child, `main-course`. Below it is a second node with the name `main-course`: the `coroutineScope`, which copies the name of its parent. It has three children: `roast`, `potatoes` and `gravy`. After `join`, the dinner has 0 children. With `short`, the gravy ends before 100 ms. The second `main-course` then printed `children=2` in three runs on the test Mac, because a child that ends leaves the tree."}},
  {"h": "A failure goes up and stops the siblings, and a cancel goes down", "body": S1, "figure": FIG1,
   "try": {"title": "See one failed dish stop a course", "minutes": 4,
    "steps": ["Read `FailureSpreads.kt`, and write the lines that you expect, with their times.",
              "Run the command of the box.",
              "Add `-Pargs=ok` to the command, so the roast does not fail. Write the time of the return, and then run it.",
              "Run the Java twin. Then run it with `-Pargs=cancel`, and compare the lines of the potatoes."],
    "code": demo("FailureSpreads"),
    "expect": "On the test Mac, the roast threw at 124 to 127 ms, and the caller caught the exception 2 to 3 ms later. `potatoes: done` does not print. With `ok`, `coroutineScope` returned at 1,029 to 1,030 ms, after its slowest child.\n\nIn the Java twin, the potatoes print `potatoes: done` at about 1,026 ms, and `close()` waits for them. With `cancel`, their `finally` block ran at 138 to 154 ms. Your times will be different."}},
  {"h": "A cancel stops only the jobs below it", "body": S2, "figure": FIG2,
   "refs": [{"title": "Cancellation and timeouts (Kotlin documentation)", "url": "https://kotlinlang.org/docs/cancellation-and-timeouts.html", "kind": "docs"}],
   "try": {"title": "Cancel a dish, a course, and a dish from the inside", "minutes": 4,
    "steps": ["Read `CancelGoesDown.kt`, and write which dishes print `done` when the gravy is cancelled.",
              "Run the command of the box.",
              "Run it with `-Pargs=course`, and count the lines with `cancelled`.",
              "Run it with `-Pargs=throw`, and read the last line."],
    "code": demo("CancelGoesDown"),
    "expect": "With no argument, only the gravy prints `cancelled`. The roast and the potatoes print `done` at 313 to 316 ms on the test Mac, and the last line is `course.isCancelled=false`. With `course`, all three dishes print `cancelled`, and the last line is `course.isCancelled=true`. With `throw`, the two other dishes end as usual, and the course is not cancelled. The Java twin has two modes: `cancel(true)` on one `Future` stops one task, and `shutdownNow()` stops all three."}},
  {"h": "`GlobalScope` takes work out of the tree", "body": S3, "figure": FIG3,
   "refs": [{"title": "GlobalScope (kotlinx.coroutines API)", "url": "https://kotlinlang.org/api/kotlinx.coroutines/kotlinx-coroutines-core/kotlinx.coroutines/-global-scope/", "kind": "docs"}],
   "try": {"title": "Cancel the dinner, and count the steps of the stock", "minutes": 4,
    "steps": ["Read `LeakedWork.kt`. The code cancels the dinner at 250 ms. Write the number of stock steps that print after that.",
              "Run the command of the box.",
              "Run it with `-Pargs=fixed`, the version with `coroutineScope`. Write your guess first.",
              "Run it with `-Pargs=newscope`, and then with `-Pargs=fail`. Compare each output with the first one."],
    "code": demo("LeakedWork"),
    "expect": "With `GlobalScope`, steps 2 to 5 print after `dinner cancelled`: four steps in each of three runs on the test Mac. With `fixed`, the stock is a child of the dinner, and only `main done` prints after the cancel. With `newscope`, four steps print after the cancel again. With `fail`, the JVM prints the exception of the stock, and `main done` still prints.\n\nThe Java twin leaks in the same way: an interrupt of the dinner thread does not reach a task on a shared pool. Its `fail` mode prints no exception at all, because `submit()` keeps it in a `Future` that no code reads."}},
  {"h": "A class that starts background work owns a scope", "body": S4, "figure": FIG4,
   "refs": [{"title": "CoroutineScope (kotlinx.coroutines API)", "url": "https://kotlinlang.org/api/kotlinx.coroutines/kotlinx-coroutines-core/kotlinx.coroutines/-coroutine-scope/", "kind": "docs"}],
   "try": {"title": "Switch off an oven in two ways", "minutes": 4,
    "steps": ["Read `OwnedScope.kt`, and find the three numbered lines of `SmallOven`.",
              "Run the command of the box, and find the line `switch-off returned`.",
              "Run it with `-Pargs=cancel`, and compare the position of that line.",
              "Run it with `-Pargs=burn`, and read the last two lines."],
    "code": demo("OwnedScope"),
    "expect": "With no argument, `cancelAndJoin()` waits: the three trays print `out of the oven`, and then the line `switch-off returned, in the oven: 0` prints. With `cancel`, the line `switch-off returned, in the oven: 3` prints first. On the test Mac, the trays printed their lines 56 to 61 ms later. With `burn`, one failed tray switches the oven off: `the oven is on: false`, and `late tray: isCancelled=true`.\n\nThe Java twin shows the same order for `shutdownNow()` with and without `awaitTermination()`. With `burn`, its pool goes on: `the oven is on: true`."}}
 ],
 "analogy": "A large dinner has a shape: the dinner has courses, and each course has dishes. A course goes out only when all its dishes are ready. If the roast burns, the cook takes the potatoes and the gravy off the heat, and tells the family. If the guests call the dinner off, each pan of each course comes off the stove.\n\n`GlobalScope` is a pan on the stove of a neighbour: no person in this kitchen watches it. The picture breaks at the timing. A cook takes a pan off the heat at once, but a coroutine learns about a cancel only at its next suspension point.",
 "in_your_world": "You meet the tree in each request handler. When the client closes the connection, the framework cancels the coroutine of the handler, and each child call stops with it. You meet the leak in code that does one more thing \"in the background\": an audit record, an email, a cache refresh. In `GlobalScope`, that work continues after a test ends, and it writes to a database that the program closed. Give such work to a class with a scope, and cancel the scope at shutdown.",
 "mistake": "The usual mistake is `GlobalScope.launch { ... }` in a function, to make the function return sooner. The second form is `CoroutineScope(Dispatchers.IO).launch { ... }` in a function, which compiles with no warning. The two forms cut the work out of the tree. No code waits for it, no cancel stops it, and its failure goes to the log of the thread. Use `coroutineScope` when the caller must wait, and an owned scope when the work must go on.",
 "compare": {
  "title": "Work that cannot leak: StructuredTaskScope and coroutineScope",
  "java": {"title": "MainCourse.java (a preview API in JDK 25, JEP 505: compile and run with --enable-preview)", "src": "Plate mainCourse() throws InterruptedException {\n    try (var scope = StructuredTaskScope.open()) {          // default: fail on the first failure\n        Subtask<Roast> roast = scope.fork(() -> kitchen.roast());\n        Subtask<Potatoes> potatoes = scope.fork(() -> kitchen.potatoes());\n        scope.join();         // waits; throws StructuredTaskScope.FailedException if a subtask failed\n        return new Plate(roast.get(), potatoes.get());\n    }                         // close() cancels the subtasks that still run, and waits for them\n}"},
  "kotlin": {"title": "MainCourse.kt", "src": "suspend fun mainCourse(): Plate = coroutineScope {\n    val roast = async { kitchen.roast() }\n    val potatoes = async { kitchen.potatoes() }\n    Plate(roast.await(), potatoes.await())\n}   // returns only when the two children end; a failure cancels the other child"},
  "note": "The idea is the same. A subtask cannot go on after the block that started it, the first failure cancels the siblings, and the caller gets one exception. The lesson on structured concurrency and scoped values measures the Java side.\n\nIn Java, each subtask is a virtual thread with blocking code, and a cancel is an interrupt. In Kotlin, each child is a coroutine, and a cancel reaches it at its next suspension point.\n\nThe second difference is the status of the API. In JDK 25, `StructuredTaskScope` is a preview API. It needs `--enable-preview`, and JEP 505 lists how the API changed from the earlier previews. In Kotlin, each `launch` and each `async` goes into the tree with no extra code."
 },
 "worked": {
  "title": "Give a pantry check a scope that its class owns",
  "steps": [
   {"say": "A small app checks the pantry each 30 seconds and updates the shopping list. The code uses `GlobalScope`. The demo `PantryWatch` runs this class with a period of 30 ms. On the test Mac, the loop did two or three more checks in the 100 ms after the app closed its database.",
    "code": "class PantryWatcher(private val pantry: Pantry) {\n    @OptIn(DelicateCoroutinesApi::class)\n    fun start() {\n        GlobalScope.launch {\n            while (true) { pantry.refresh(); delay(30.seconds) }\n        }\n    }\n}", "lang": "kotlin",
    "alt_code": "// Java equivalent of the bug: a static scheduler with no shutdown\nclass PantryWatcher {\n    private static final ScheduledExecutorService SHARED = Executors.newScheduledThreadPool(1);\n    private final Pantry pantry;\n\n    void start() {\n        SHARED.scheduleWithFixedDelay(pantry::refresh, 0, 30, TimeUnit.SECONDS);\n    }\n}", "alt_lang": "java"},
   {"say": "Give the class a scope of its own, made one time as a field. The dispatcher is a parameter, so a test can give a test dispatcher. A `CoroutineName` helps you find the loop in debug output.",
    "code": "class PantryWatcher(\n    private val pantry: Pantry,\n    dispatcher: CoroutineDispatcher = Dispatchers.IO,\n) : AutoCloseable {\n    // 1. one scope for each instance; its Job is the parent of all that the class starts\n    private val scope = CoroutineScope(dispatcher + Job() + CoroutineName(\"pantry-watcher\"))", "lang": "kotlin",
    "alt_code": "// Java equivalent: one scheduler for each instance, with a thread name\nclass PantryWatcher implements AutoCloseable {\n    private final Pantry pantry;\n    // 1. the instance owns its scheduler\n    private final ScheduledExecutorService scheduler =\n        Executors.newSingleThreadScheduledExecutor(Thread.ofPlatform().name(\"pantry-watcher\").factory());", "alt_lang": "java"},
   {"say": "Start the loop in that scope. Catch the failure of one check inside the loop. If it leaves the loop, it cancels the scope, because the scope has a plain `Job`. Throw `CancellationException` again, so a cancel still stops the loop. In `PantryWatch` with the argument `owned`, the second check failed, the loop printed a warning, and the third check ran.",
    "code": "    // 2. the loop is a child of the scope\n    fun start(): Job = scope.launch {\n        while (true) {\n            try { pantry.refresh() }\n            catch (e: CancellationException) { throw e }\n            catch (e: Exception) { log.warn(\"pantry check failed\", e) }\n            delay(30.seconds)\n        }\n    }", "lang": "kotlin",
    "alt_code": "    // 2. the check is a task of the scheduler of this instance\n    ScheduledFuture<?> start() {\n        return scheduler.scheduleWithFixedDelay(() -> {\n            try { pantry.refresh(); }\n            catch (Exception e) { log.warn(\"pantry check failed\", e); }   // an exception that leaves the task stops the schedule\n        }, 0, 30, TimeUnit.SECONDS);\n    }", "alt_lang": "java"},
   {"say": "Cancel the scope when the life of the owner ends: at the shutdown of the app, and in `@AfterEach` in a test. In the same runs, the demo printed `checks in the 100 ms after that: 0` after `close()`. `cancel()` returns at once. Use `cancelAndJoin()` in suspend code when the caller must wait for the loop.",
    "code": "    // 3. cancel the scope at a real end of life\n    override fun close() = scope.cancel()\n}\n\n// in a test\n@AfterEach fun stopWatcher() = watcher.close()", "lang": "kotlin",
    "alt_code": "    // 3. stop the scheduler at a real end of life\n    @Override public void close() { scheduler.shutdownNow(); }\n}\n\n// in a test\n@AfterEach void stopWatcher() { watcher.close(); }", "alt_lang": "java"}
  ]
 },
 "lab": {
  "title": "Stop the leaks of a dinner",
  "minutes": 15,
  "files": [f"{lab}/main/{P}/CookCourse.kt", f"{lab}/main/{P}/Oven.kt"],
  "run": "./gradlew :coroutines:test --tests 'workbench.coroutines.l03.*'",
  "steps": [
   "Read `CookCourse.kt` and `Oven.kt`. The two files start their work in `GlobalScope`.",
   "Run the tests, and read the messages. On the test Mac, five of seven tests failed: `cookCourse` returned before a dish was done.",
   "In `cookCourse`, replace `GlobalScope` with `coroutineScope`, so each dish is a child of the call.",
   "In `Oven`, add a private scope from `context + Job()`. Write `put`, `inOven` and `switchOff` with that scope.",
   "Run the tests two times, and write the result of each run."
  ],
  "hints": [
   "`coroutineScope { for (dish in dishes) launch { cook(dish) } }` is the full correction of `cookCourse`.",
   "`inOven` is `scope.coroutineContext.job.children.count()`. `switchOff` is `scope.coroutineContext.job.cancelAndJoin()`. Import `kotlinx.coroutines.job`.",
   "`put` must refuse a tray after `switchOff`: `check(scope.isActive) { \"the oven is switched off\" }` throws `IllegalStateException`. The tests give a test dispatcher as the context, so the scope runs on a virtual clock."
  ],
  "done_when": "All seven tests in `StructuredConcurrencyTest` pass in two runs in sequence."
 },
 "drill": {
  "title": "Write an owned scope from memory",
  "minutes": 4,
  "prompt": "Close this page. Write a class `Dishwasher(dispatcher: CoroutineDispatcher)`. `fun wash(load: String): Job` washes a load in the background. `suspend fun close()` cancels each load in progress and waits until all of them stop. A suspend function `runCycle(load)` is there for you. Compare your code with the answer.",
  "answer": {"lang": "kotlin", "src": "class Dishwasher(dispatcher: CoroutineDispatcher) {\n    private val scope = CoroutineScope(dispatcher + Job())\n\n    fun wash(load: String): Job =\n        scope.launch { runCycle(load) }\n\n    suspend fun close() {\n        scope.coroutineContext.job.cancelAndJoin()\n    }\n}",
             "alt": {"lang": "java", "title": "Java equivalent", "src": "// Java equivalent: the dishwasher owns an executor and shuts it down\nclass Dishwasher implements AutoCloseable {\n    private final ExecutorService pool = Executors.newVirtualThreadPerTaskExecutor();\n\n    Future<?> wash(String load) {\n        return pool.submit(() -> runCycle(load));\n    }\n\n    @Override public void close() throws InterruptedException {\n        pool.shutdownNow();                          // interrupt the loads in progress\n        pool.awaitTermination(30, TimeUnit.SECONDS); // wait until all of them stop\n    }\n}"}}
 },
 "recap": [
  "`launch` and `async` make a child of the job of the scope. The jobs make a tree with the shape of the code.",
  "A parent ends only after each child ends. `coroutineScope` returns after its slowest child.",
  "A failure of a child cancels the parent and the siblings. The scope then throws one exception to its caller.",
  "A cancel goes down only. A child that ends with `CancellationException` does not stop its parent.",
  "`GlobalScope`, or a new `CoroutineScope(...)` in a function, makes work with no parent: no code waits for it or cancels it.",
  "Work that goes on after a call belongs to a class with a scope. The class cancels the scope when its life ends."
 ],
 "quiz": [
  {"q": "What does this code do?\n\n```kotlin\ncoroutineScope {\n    launch { delay(100); throw IOException(\"down\") }\n    launch { delay(1_000); println(\"done\") }\n}\n```",
   "options": ["It prints `done` after one second, and then the scope throws `IOException`", "The thread prints the `IOException`, and the scope returns normally", "After about 100 ms, the scope cancels the second child and throws `IOException`", "The scope returns normally after one second"],
   "answer": 2,
   "why": "The child that fails cancels the job of the scope, and that cancels its sibling. The scope waits until the sibling stops, and then throws the exception to its caller. `FailureSpreads` has the same shape. On the test Mac, its caller caught the exception 2 to 3 ms after the failure, and the second child did not print `done`."},
  {"q": "A child coroutine ends with `CancellationException`. What does its parent do?",
   "options": ["It goes on: the child counts as cancelled, not as failed", "It cancels itself and all the siblings", "It throws the `CancellationException` to its caller", "It cancels the siblings, and then it goes on"],
   "answer": 0,
   "why": "A `CancellationException` tells the parent that the child was cancelled. Only other exceptions go up the tree. In `CancelGoesDown` with `throw`, the gravy threw this exception at about 110 ms. The two other dishes ended at 307 to 317 ms, and the course printed `isCancelled=false`."},
  {"q": "An oven class calls `scope.cancel()`, and closes its log file in the next line. Each tray writes \"tray out\" to that log in its `finally` block. What can go wrong?",
   "options": ["Nothing: `cancel()` waits for each `finally` block", "A `finally` block can write to the closed file, because `cancel()` returns before the trays stop", "The `finally` blocks never run after `cancel()`", "`cancel()` throws `IllegalStateException` when a tray is in progress"],
   "answer": 1,
   "why": "`cancel()` only sends the cancel, and returns. In `OwnedScope` on the test Mac, the three trays ended their `finally` blocks 56 to 61 ms after `cancel()` returned. `cancelAndJoin()` waits for them, so call it before you close the file."},
  {"q": "A function calls `CoroutineScope(Dispatchers.IO).launch { copyPhotos(album) }` and returns. Then the caller of the function is cancelled. What occurs with the copy?",
   "options": ["It stops, because the caller started it", "It stops at its next suspension point", "It goes on: the new scope has no link to the caller", "It does not compile without `@OptIn(DelicateCoroutinesApi::class)`"],
   "answer": 2,
   "why": "`CoroutineScope(...)` makes a new root job with no parent. A cancel of the caller does not reach it, and no code keeps the scope to cancel it later. In `LeakedWork` with `newscope` on the test Mac, such work printed four more steps after the cancel of its caller. It leaks as `GlobalScope` does, and it asks for no annotation."},
  {"q": "What does this code return, and when?\n\n```kotlin\ncoroutineScope {\n    launch { delay(200) }\n    42\n}\n```",
   "options": ["42, at once, because `launch` returns at once", "42, after about 200 ms, when the child ends", "`Unit`, after about 200 ms", "It never returns, because no code joins the child"],
   "answer": 1,
   "why": "The value of the block is 42, but `coroutineScope` returns only after each child ends. The code needs no `join`. In `ScopeWaits` on the test Mac, `callAhead` returned after its slowest child for the same reason.",
   "from": "co-02"}
 ],
 "flashcards": [
  {"front": "When does a parent coroutine end?", "back": "Only after its own block and each of its children end."},
  {"front": "In `coroutineScope`, one child throws an exception. What occurs?", "back": "The scope cancels the other children and waits until they stop. Then it throws the exception to its caller."},
  {"front": "A child ends with `CancellationException`. Is its parent cancelled?", "back": "No. The child counts as cancelled, not as failed, so the parent goes on."},
  {"front": "In which direction does a cancel go in the job tree?", "back": "Down only. A cancel of a parent cancels all its children. A cancel of a child does not stop the parent or the siblings."},
  {"front": "Why is `GlobalScope.launch` in a function a leak?", "back": "The coroutine has no parent. No code waits for it, no cancel of the caller stops it, and its failure goes to the uncaught exception handler of the thread."},
  {"front": "How do you write a class that starts background coroutines?", "back": "It owns one `CoroutineScope(context + Job())` as a field, starts each coroutine in it, and calls `cancel()` or `cancelAndJoin()` when its life ends."},
  {"front": "`scope.cancel()` or `job.cancelAndJoin()`?", "back": "`cancel()` returns at once, and the children can still be in their `finally` blocks. `cancelAndJoin()` returns after they stop."}
 ],
 "terms": [
  {"term": "Structured concurrency", "plain": "Work at the same time has the nested shape of the code that started it. A child ends before its parent, and failures and cancels go along the tree."},
  {"term": "Parent job", "plain": "The job that a new coroutine connects to. It waits for its children, and a cancel of it cancels them."},
  {"term": "Child", "plain": "A coroutine that starts in a scope. Its failure cancels its parent, unless the parent is a supervisor."},
  {"term": "Scope", "plain": "A coroutine context with a job in it. A coroutine that starts in the scope is a child of that job."},
  {"term": "Context", "plain": "The small set of values that go with a coroutine: its job, its name and its dispatcher."},
  {"term": "GlobalScope", "plain": "A scope with no job. A coroutine that starts there has no parent and is in no tree."},
  {"term": "Leaked coroutine", "plain": "A coroutine that goes on after each owner of it is gone."}
 ],
 "explain_back": {
  "prompt": "A friend wants to start the stock with `GlobalScope.launch` in `cookDinner()`, \"so the dinner returns sooner\". Tell the friend what the code loses, and what you write in its place.",
  "answer": "A coroutine in `GlobalScope` has no parent, so it is not in the job tree. No code waits for it. A cancel of the dinner or a shutdown of the program does not stop it. If it fails, the exception goes to the handler of the thread, and no caller can react. If the dinner must not wait for the stock, the stock needs an owner: an object with its own scope, which the program cancels and joins when the kitchen closes. If the dinner must wait, `coroutineScope { launch { ... } }` keeps the stock a child. If the work must survive a stop of the program, a coroutine is the wrong place: write a record to a database first."
 },
 "deeper": {
  "minutes": 10,
  "body": "An owned scope can be a part of a larger tree. `Job(parent)` makes a job that is a child of a different job, so `CoroutineScope(dispatcher + Job(appJob))` gives a scope for one part of the program. The demo `ScopeFacts` shows the two directions. After a cancel of the parent job, it printed `part.isActive=false`. The link also goes up: a coroutine in that scope failed, and the demo printed `app2.isCancelled=true`. This is one reason why a long-lived part of a program uses `SupervisorJob(parent)`, which the lesson on exceptions explains.\n\nThe tree also collects failures. In block 4 of `ScopeFacts`, one child of a `coroutineScope` threw an `IOException`. During the cancel, the `finally` block of its sibling threw an `IllegalArgumentException`. The caller caught the `IOException`, and the second exception was in its `suppressed` list. Read that list before you decide that only one thing failed.\n\n`CoroutineScope(context)` adds a `Job` when the context has none: block 1 of `ScopeFacts` printed `true` for `CoroutineScope(Dispatchers.Default)`. Run it with `./gradlew :coroutines:demo -Pmain=workbench.coroutines.l03.ScopeFactsKt`. Write `+ Job()` in your code all the same, so a reader sees the parent.\n\nThe module [kotlinx-coroutines-debug](https://kotlinlang.org/api/kotlinx.coroutines/kotlinx-coroutines-debug/) can print the coroutines of a JVM with their states (`DebugProbes.dumpCoroutines()`). The lab does not have this module. Without it, `job.children` from a known root tells you how much work an object still has in progress, as `inOven` does in the task."
 },
 "sources": [
  {"title": "Coroutines basics: structured concurrency (Kotlin documentation)", "url": "https://kotlinlang.org/docs/coroutines-basics.html"},
  {"title": "Job (kotlinx.coroutines API)", "url": "https://kotlinlang.org/api/kotlinx.coroutines/kotlinx-coroutines-core/kotlinx.coroutines/-job/"},
  {"title": "CoroutineScope (kotlinx.coroutines API)", "url": "https://kotlinlang.org/api/kotlinx.coroutines/kotlinx-coroutines-core/kotlinx.coroutines/-coroutine-scope/"},
  {"title": "GlobalScope (kotlinx.coroutines API)", "url": "https://kotlinlang.org/api/kotlinx.coroutines/kotlinx-coroutines-core/kotlinx.coroutines/-global-scope/"},
  {"title": "JEP 505: Structured Concurrency (Fifth Preview)", "url": "https://openjdk.org/jeps/505"}
 ]
}
# the stage: the lesson in five steps, at the top of the page (brief/gen/co03_stage.py)
from co03_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/co-03.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
