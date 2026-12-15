"""Lesson co-06, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/co06.py

Each number and each output in this lesson comes from a run of a lab demo on the test Mac (Apple M2 Max,
12 cores, macOS 27.0, OpenJDK 25.0.5, Kotlin 2.4.21, kotlinx.coroutines 1.11.0). The runs are listed in
brief/retrofit/co-06.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, compare, figure, tw

lab = "labs/coroutines/src"
P = "kotlin/workbench/coroutines/l06"
J = "java/workbench/coroutines/l06"
read = lambda p: (ROOT / p).read_text()
run = lambda cls: f"./gradlew :coroutines:demo -Pmain=workbench.coroutines.l06.{cls}"
def demo(name):
    """A Kotlin demo Foo.kt (class FooKt) and its Java twin FooJava.java, read from the lab files."""
    return {"lang": "kotlin", "title": f"{name}.kt", "src": read(f"{lab}/demo/{P}/{name}.kt"), "run": run(name + "Kt"),
            "file": f"{lab}/demo/{P}/{name}.kt",
            "alt": {"lang": "java", "title": f"{name}Java.java", "src": read(f"{lab}/demo/{J}/{name}Java.java"),
                    "run": run(name + "Java"), "file": f"{lab}/demo/{J}/{name}Java.java"}}
def pair(kotlin, java):
    """A Kotlin fence and its Java twin, side by side, as the validator expects."""
    return f"```kotlin\n{kotlin}\n```\n\n```java\n{java}\n```"

# Helpers that the kit (fig2.py) does not have.
def pbars(rows, top, label, accent, ref):
    """Phone bars with a mark: a short mark next to each bar. From brief/gen/co04.py."""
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

def lanes(rows, label, wide):
    """Two cases, one below the other: the code, what occurs, and the result. From brief/gen/co05.py.
    rows: two lists of three (text, small text, hue). One card has the hue acc."""
    if wide:
        s = Svg(700, 136, label)
        for i, row in enumerate(rows):
            y = 10 + i * 66
            for (x, w), (text, sub, hue) in zip(((10, 216), (250, 230), (504, 186)), row):
                s.card(x, y, w, 50, text, hue, sub=sub)
            s.line(226, y + 25, 244, y + 25, "ln", head=True).line(480, y + 25, 498, y + 25, "ln", head=True)
        return s.svg()
    s = Svg(340, 430, label)
    for i, row in enumerate(rows):
        for j, (text, sub, hue) in enumerate(row):
            y = 6 + i * 218 + j * 70
            s.card(10, y, 320, 48, text, hue, sub=sub)
            if j < 2:
                s.line(170, y + 48, 170, y + 64, "ln", head=True)
    return s.svg()

# ------------------------------------------------------------------ part 1
K_GRAVY = """coroutineScope {
    val gravy = async { makeGravy() }   // throws BurnedException after 100 ms
    launch { roastPotatoes() }          // needs 1 second
    delay(500)                          // the scope is cancelled here, after 100 ms
    gravy.await()                       // the code does not get to this line
}"""
J_GRAVY = """// Java equivalent: a failed future tells nothing to the other tasks
CompletableFuture<Gravy> gravy = CompletableFuture.supplyAsync(() -> makeGravy(), pool);
CompletableFuture.runAsync(() -> roastPotatoes(), pool);
Thread.sleep(500);                      // the potatoes go on
gravy.join();                           // the failure comes out only here"""

S0 = """A child that fails cancels its parent at once. This is the rule for `launch`, and it is also the rule for `async`.

A coroutine fails when it ends with an exception that is not a `CancellationException`. The parent then does three things: it cancels its other children, it waits for them, and it fails with the same exception. The lesson on structured concurrency showed this for `launch`.

An `async` returns a `Deferred`. Does a failure wait in the `Deferred` until some code calls `await`? Under `coroutineScope`, it does not:

""" + pair(K_GRAVY, J_GRAVY) + """

`AsyncFailsWithoutAwait` runs this code. The gravy is an `async` that throws `BurnedException` after 100 ms. The potatoes are a `launch` of 1 second. The block waits 500 ms before it calls `await`. One run on the test Mac (Apple M2 Max, 12 cores, JDK 25, kotlinx.coroutines 1.11.0) printed:

```text
  122 ms  potatoes: finally
  142 ms  caller caught: the gravy burned
```

The caller had the exception after 136 to 220 ms in three runs. The line that the block prints at 500 ms did not come. No code called `await`.

So a `try` around `await` does not protect a `coroutineScope`. When `await` can throw, the scope is cancelled, and the other children are stopped.

The Java twin shows a different model. A `CompletableFuture` has no parent. Nothing occurred at 100 ms. The caller got the failure at `join`, after 541 to 559 ms. The potatoes went on to their end, at 1,018 to 1,027 ms.

Where do `launch` and `async` differ? They differ only when no parent takes the failure. The next parts show the two cases: a coroutine at the top of a scope that you made, and a child of a supervisor.

Next action: do the box below, and write the lines that you expect before you run it."""

rows0 = [("coroutineScope with an async", 142, "142 ms", "sky"), ("CompletableFuture and join", 559, "559 ms", "stone")]
aria0 = ("Bars: when the caller got the failure of a task that fails after 100 milliseconds, with an await or a join after 500 milliseconds. "
         "With an async in coroutineScope: at 142 milliseconds, before the await. With a CompletableFuture in Java: at 559 milliseconds, at the join.")
FIG0 = figure("The caller of coroutineScope had the failure of the async at 142 ms, before the await at 500 ms",
              "The time when the caller caught the exception, in milliseconds. The task fails after 100 ms.",
              bars(rows0, 600, aria0, accent=0, ref=(500, "the await: 500 ms")),
              pbars(rows0, 600, aria0, 0, (500, "the await: 500 ms")),
              "One run of `AsyncFailsWithoutAwait` and of its Java twin on the test Mac. Three runs: 136 to 220 ms, and 541 to 559 ms. In the two demos, the join or the await is at 500 ms.")

# ------------------------------------------------------------------ part 2
K_HANDLER = """val handler = CoroutineExceptionHandler { context, e ->
    log.warn("${context[CoroutineName]?.name} failed", e)
}

coroutineScope {
    launch(handler) { throw BurnedException("the tray burned") }   // the handler gets nothing
}                                                                  // coroutineScope throws

val oven = CoroutineScope(SupervisorJob() + Dispatchers.Default + handler)
oven.launch { throw BurnedException("the tray burned") }            // the handler gets it"""
J_HANDLER = """// Java equivalent: the handler of a thread gets the exception of execute(), not of submit()
Thread.UncaughtExceptionHandler handler = (t, e) -> log.warn("task failed on {}", t.getName(), e);
ExecutorService oven = Executors.newFixedThreadPool(2, r -> {
    Thread t = new Thread(r, "oven");
    t.setUncaughtExceptionHandler(handler);
    return t;
});
oven.execute(() -> { throw new BurnedException("the tray burned"); });   // the handler gets it"""

S1 = """Put a `CoroutineExceptionHandler` in the context of a scope that you own. It gets a failure only when no parent and no `await` takes it.

The handler is a context element, as the dispatcher and the name are. It gets the exception of a coroutine after that coroutine ended. So it cannot repair the work. Use it to write the failure to a log, and to count it.

""" + pair(K_HANDLER, J_HANDLER) + """

`HandlerOnlyAtRoot` puts a handler in five places. The output was the same in three runs on the test Mac:

```text
1. handler on a child of coroutineScope:
  coroutineScope threw: the tray burned
2. handler in a scope with a SupervisorJob, launch:
  handler got: the tray burned (from tray-1)
  tray-2 baked: the scope is active = true
3. the same scope, async with no await:
  no line from the handler
  await threw: the tray burned
4. handler on a child of supervisorScope:
  handler got: the tray burned (from child)
  supervisorScope returned with no exception
5. a scope with a SupervisorJob and no handler:
  the uncaught exception handler of the thread got: the tray burned
```

Read the five cases:

1. A child of `coroutineScope` gives its exception to the parent. The handler on the child got nothing.
2. A `launch` in a scope with a `SupervisorJob` has no parent that takes the failure. The handler got it, and the scope stayed active.
3. An `async` keeps its exception for `await`. The handler got nothing.
4. A `launch` child of `supervisorScope` is the same as case 2.
5. With no handler in the context, the uncaught exception handler of the thread got the exception.

The Java twin has the same division. `execute` gives the exception of a task to the handler of the thread. `submit` keeps it in the `Future` until `get`.

In your code, put one handler in each scope that you own, in the line that makes the scope. Do not put a handler on a `launch` inside `coroutineScope`: that failure goes to the caller.

Next action: do the box below, and write which of the five cases print `handler got`."""

def places(wide):
    label = ("Five places of a failed coroutine, and who got the exception. 1: a launch with a handler in coroutineScope: the caller of the scope, and not the handler. "
             "2: a launch in a scope with a SupervisorJob and a handler: the handler. 3: an async in that scope: await, and not the handler. "
             "4: a launch with a handler in supervisorScope: the handler. 5: a launch in a scope with a SupervisorJob and no handler: the uncaught exception handler of the thread.")
    rows = [("launch(handler) in coroutineScope", "The caller gets it", "the handler: no line", "acc", "the caller gets it, not the handler"),
            ("launch in a SupervisorJob scope", "The handler gets it", "the scope stays active", "mint", "the handler gets it"),
            ("async in the same scope", "await gets it", "the handler: no line", "stone", "await gets it, not the handler"),
            ("launch(handler) in supervisorScope", "The handler gets it", "the scope returns", "mint", "the handler gets it"),
            ("launch in a scope with no handler", "The thread gets it", "its uncaught exception handler", "stone", "the uncaught exception handler gets it")]
    if wide:
        s = Svg(700, 10 + len(rows) * 52, label)
        for i, (place, who, sub, hue, _) in enumerate(rows):
            y = 8 + i * 52
            s.card(10, y, 330, 42, place, "sky")
            s.line(346, y + 21, 384, y + 21, "ln", head=True)
            s.card(390, y, 300, 42, who, hue, sub=sub)
        return s.svg()
    s = Svg(340, 8 + len(rows) * 58, label)
    for i, (place, who, sub, hue, short) in enumerate(rows):
        s.card(10, 6 + i * 58, 320, 48, place, hue, sub=short)
    return s.svg()

FIG1 = figure("The handler on a child of coroutineScope got nothing: the caller of the scope got the exception",
              "The five cases of `HandlerOnlyAtRoot`: the place of the coroutine that failed, and who got its exception.",
              places(True), places(False),
              "From `HandlerOnlyAtRoot` on the test Mac. The output was the same in three runs.")

# ------------------------------------------------------------------ part 3
K_SUP = """supervisorScope {
    launch { bakeCookies() }    // 300 ms
    launch { bakeScones() }     // throws BurnedException after 50 ms
    launch { bakeMuffins() }    // 100 ms
}"""
J_SUP = """// Java equivalent: the tasks of a pool do not cancel each other
try (ExecutorService oven = Executors.newVirtualThreadPerTaskExecutor()) {
    oven.execute(() -> bakeCookies());
    oven.execute(() -> bakeScones());    // its exception goes to the handler of its thread
    oven.execute(() -> bakeMuffins());
}"""

S2 = """Use a supervisor when the children do not need each other. Under a supervisor, a child that fails does not cancel its siblings, and it does not cancel the parent.

Three trays for a bake sale are in the oven: cookies, scones and muffins. If the scones burn, the other two must still come out. `SupervisorDemo` starts the three trays as `launch` children. The cookies need 300 ms, the muffins need 100 ms, and the scones throw after 50 ms. With `coroutineScope`, one run on the test Mac printed:

```text
   65 ms  cookies: finally
   80 ms  muffins: finally
   81 ms  caller caught: the scones burned
```

One tray burned, and the scope cancelled the other two. The caller had the exception after 80 to 152 ms in three runs.

With the argument `supervisor`, the demo uses `supervisorScope`:

""" + pair(K_SUP, J_SUP) + """

```text
   76 ms  handler: the scones burned
  122 ms  muffins baked
  122 ms  muffins: finally
  322 ms  cookies baked
  322 ms  cookies: finally
  322 ms  scope returned normally
```

The failure stayed with the scones. The muffins were baked after 114 to 144 ms, and the cookies after 317 to 345 ms. The scope returned with no exception.

Where did the exception go? A `launch` has no `await`, so the handler in the context got it. `supervisorScope` adds no handler. The demo puts one in the context of `runBlocking`.

A cancel still goes down. When the caller of `supervisorScope` is cancelled, each child is cancelled.

There are two forms of a supervisor:

- `supervisorScope { }` is for work that the caller waits for, in a suspend function.
- `SupervisorJob()` is for a scope that you own: `CoroutineScope(SupervisorJob() + dispatcher + handler)`. Case 2 of the handler demo used this form.

A scope decides one time, when your code makes it. Each child of a supervisor fails alone. Each child of a usual job stops its siblings. Use `coroutineScope` for a dinner course that needs each dish.

Next action: run the box below in its two modes, and write when the cookies end in each mode."""

LABEL2 = ("Two panels, each with one scope above the cookies, the scones and the muffins. With coroutineScope, the failure of the scones goes up to "
          "the scope, the scope cancels the cookies at 65 ms and the muffins at 80 ms, and the caller gets the exception at 81 ms. With "
          "supervisorScope, the scones burn and nothing goes to the siblings: the muffins are baked at 122 ms and the cookies at 322 ms, and the scope returns normally.")
def trays(supervisor):
    """One scope above its three trays. The arrows are the failure that goes up and the cancels that go down."""
    def draw(s, x, y):
        if supervisor:
            s.card(x, y, 320, 52, "supervisorScope", "acc", sub="returns normally: 322 ms")
        else:
            s.card(x, y, 320, 52, "coroutineScope", "sky", sub="throws to the caller: 81 ms")
        for i, name in enumerate(("cookies", "scones", "muffins")):
            cx = x + i * 109 + 51
            scones = i == 1
            if supervisor:
                s.line(cx, y + 58, cx, y + 94, "ln-b")
            elif scones:
                s.line(cx, y + 96, cx, y + 58, "ln", True)
            else:
                s.line(cx, y + 56, cx, y + 94, "ln", True)
            s.card(cx - 51, y + 100, 102, 52, name, "peach" if scones else "mint" if supervisor else "stone",
                   sub="burned" if scones else "baked" if supervisor else "cancelled")
            if not scones:
                s.text(cx, y + 170, {"cookies": ("65 ms", "322 ms"), "muffins": ("80 ms", "122 ms")}[name][supervisor], "cap num")
        if not supervisor:
            s.text(x + 106, y + 80, "cancel", "cap", "middle").text(x + 214, y + 80, "cancel", "cap", "middle")
    return draw
USUAL2, SUPER2 = ("With coroutineScope", trays(False)), ("With supervisorScope", trays(True))
FIG2 = figure("With coroutineScope, the burned scones stopped the other two trays, and with supervisorScope they failed alone",
              "One scope and its three `launch` children. A solid arrow is the failure that goes up or a cancel that goes down. A dotted line only says: child of.",
              compare(LABEL2, 176, USUAL2, SUPER2), compare(LABEL2, 176, USUAL2, SUPER2, wide=False),
              "One run of each mode of `SupervisorDemo` on the test Mac. With the supervisor, the handler got the exception at 76 ms. Three runs: the handler at 75 to 102 ms, the muffins at 114 to 144 ms, the cookies at 317 to 345 ms.")

# ------------------------------------------------------------------ part 4
K_AWAIT = """suspend fun bakeAll(order: String): Map<Tray, Outcome> = supervisorScope {
    val trays = bakers.mapValues { (_, baker) -> async { baker.bake(order) } }
    trays.mapValues { (_, tray) ->
        try { tray.await(); Outcome.Baked }
        catch (e: CancellationException) { throw e }               // a cancel of the caller goes on
        catch (e: Exception) { Outcome.Failed(e.message ?: e.toString()) }
    }
}"""
J_AWAIT = """// Java equivalent: each future makes a result from its own failure
Map<Tray, CompletableFuture<Outcome>> trays = new EnumMap<>(Tray.class);
bakers.forEach((tray, baker) -> trays.put(tray, CompletableFuture.runAsync(() -> baker.bake(order), pool)
    .handle((ok, e) -> e == null ? new Baked() : new Failed(e.getMessage()))));
CompletableFuture.allOf(trays.values().toArray(CompletableFuture[]::new)).join();"""

S3 = """To get one result for each task, start each task with `async` in `supervisorScope`, and put a `try` around each `await`.

Under a supervisor, a failed `async` does nothing to the scope. Its exception stays in the `Deferred`, and `await` throws it. A `try` at `await` is then at the correct place.

`AwaitEachTray` starts the three trays with `async` and has a `try` around each `await`. With `coroutineScope`, the `try` did not help. One run on the test Mac printed:

```text
   86 ms  await of the cookies threw JobCancellationException
   98 ms  the scope threw BurnedException: the scones burned
```

The scones cancelled the scope. The block was at the `await` of the cookies, and that call threw a `CancellationException`. The caller had the `BurnedException` after 95 to 99 ms in three runs.

With the argument `supervisor`:

```text
  329 ms  await of the scones threw BurnedException
  346 ms  the scope returned {cookies=baked, scones=failed: the scones burned, muffins=baked}
```

The block got a result for each tray, after 330 to 346 ms. This is the pattern:

""" + pair(K_AWAIT, J_AWAIT) + """

Keep the clause for `CancellationException` before the general clause. A cancel of the caller must not become an `Outcome`.

A supervisor protects the children from each other. It does not protect them from its own block. `AsyncFailsWithoutAwait` with the argument `supervisor` shows this:

```text
  519 ms  body: still running at 500 ms, about to await the gravy
  546 ms  potatoes: finally
  548 ms  caller caught: the gravy burned
```

Nothing occurred at 100 ms. But the block has no `try` around `await`. At 500 ms, `await` threw in the block, the scope cancelled the potatoes, and the caller had the exception after 548 to 580 ms.

The Java twin needs no supervisor. A `CompletableFuture` keeps its failure until `join`. The twin had its three results after 339 to 347 ms.

Next action: run the box below in its two modes, and write the result of the scope in each mode."""

def awaits(wide):
    label = ("Two cases of three async trays with a try around each await. In coroutineScope, the scones cancel the scope, the await of the cookies throws a "
             "CancellationException at 86 milliseconds, and the scope throws BurnedException at 98 milliseconds. In supervisorScope, the await of the scones throws "
             "BurnedException into the try at 329 milliseconds, and the scope returns three results at 346 milliseconds.")
    rows = [[("coroutineScope", "async, with a try at await", "sky"), ("The scope is cancelled", "await throws a cancel, 86 ms", "stone"),
             ("The scope throws", "BurnedException, 98 ms", "stone")],
            [("supervisorScope", "async, with a try at await", "sky"), ("The scones: await throws", "BurnedException, 329 ms", "stone"),
             ("The scope returns", "three results, 346 ms", "acc")]]
    return lanes(rows, label, wide)

FIG3 = figure("With supervisorScope, the try around await caught the burned scones, and the scope returned three results",
              "Three trays as `async` with a `try` around each `await`, in the two modes of `AwaitEachTray`. The scones throw after 50 ms.",
              awaits(True), awaits(False),
              "One run of each mode on the test Mac. Three runs: `coroutineScope` threw at 95 to 99 ms, and `supervisorScope` returned at 330 to 346 ms.")

# ------------------------------------------------------------------ part 5
K_TRAP = """coroutineScope {
    launch(SupervisorJob()) { bakeDessert() }   // wrong: the parent is the new job, not this scope
    launch { cookMainCourse() }
}"""
J_TRAP = """// Java equivalent: a task on a different executor is not a part of this dinner
try (var dinner = Executors.newVirtualThreadPerTaskExecutor()) {
    SHARED_POOL.submit(() -> bakeDessert());    // the dinner does not wait for it or stop it
    dinner.submit(() -> cookMainCourse());
}"""
K_OWNED = """// correct, for work that the caller waits for
supervisorScope {
    launch { bakeDessert() }
    launch { cookMainCourse() }
}

// correct, for work in the background: a scope that a class owns
private val scope = CoroutineScope(SupervisorJob() + dispatcher + handler)
fun bake(dessert: Dessert): Job = scope.launch { bakeDessert(dessert) }"""
J_OWNED = """// Java equivalent: the class owns its pool, and close() stops each task
private final ExecutorService pool = Executors.newFixedThreadPool(4, threadsWithHandler);
void bake(Dessert dessert) { pool.execute(() -> bakeDessert(dessert)); }
@Override public void close() { pool.shutdownNow(); }"""

S4 = """Do not give a `Job` to a builder. `launch(SupervisorJob()) { }` does not make a supervised child. It makes a coroutine with a different parent.

A dessert that burns stops the main course, so a developer writes this line:

""" + pair(K_TRAP, J_TRAP) + """

The context argument of a builder replaces the elements of the scope, and the `Job` is one of them. The parent of the new coroutine is the new `SupervisorJob`, which has no parent. So the scope does not wait for the dessert, and a cancel of the scope does not get to it.

`SupervisorTrap` starts one child in each way, and cancels the dinner after 100 ms. One run on the test Mac printed:

```text
  119 ms  normal child: finally
  132 ms  dinner cancelled and joined
  322 ms  trap child: still running, nobody cancelled me
  322 ms  trap child: finally
  538 ms  main done
```

`cancelAndJoin` returned after 126 to 132 ms in three runs. The coroutine with `SupervisorJob()` ran on, and printed its line after 317 to 322 ms. With the argument `plain`, the demo has no `SupervisorJob()`. Then the two children ended after 114 to 135 ms, before `cancelAndJoin` returned.

The compiler also tells you. With kotlinx.coroutines 1.11.0, the line gave this warning when the demo compiled:

```text
'fun CoroutineScope.launch(context: Job, ...): Job' is deprecated. Passing a Job to coroutine
builders breaks structured concurrency, leading to hard-to-diagnose errors.
```

Put the supervisor in a scope:

""" + pair(K_OWNED, J_OWNED) + """

The children then fail alone, and the scope still owns them. It waits for them, it counts them, and its cancel stops them.

In a code review, find `launch(Job())`, `launch(SupervisorJob())` and `async(SupervisorJob())`. Ask which of the two correct forms the writer wanted.

Next action: run the box below in its two modes, and compare the lines after `dinner cancelled and joined`."""

def tree(wide):
    label = ("Two trees. Left: the dinner, a launch, with a usual launch as its child. The cancel of the dinner after 100 milliseconds ended this child at 119 milliseconds. "
             "Right: a new SupervisorJob with no parent, and the coroutine of launch(SupervisorJob()) as its child. No line goes from the dinner to this job. "
             "This coroutine was not cancelled, and it ran to 322 milliseconds.")
    if wide:
        s = Svg(700, 168, label)
        s.card(40, 10, 270, 46, "The dinner: a launch", "sky", sub="cancelled after 100 ms")
        s.card(390, 10, 270, 46, "SupervisorJob()", "stone", sub="a new job with no parent")
        s.line(175, 56, 175, 100, "ln", head=True).line(525, 56, 525, 100, "ln", head=True)
        s.card(40, 106, 270, 46, "launch { }", "mint", sub="cancelled: ended at 119 ms")
        s.card(390, 106, 270, 46, "launch(SupervisorJob()) { }", "acc", sub="not cancelled: ran to 322 ms")
        s.text(350, 37, "no link", "cap sm mute")
        return s.svg()
    s = Svg(340, 306, label)
    s.card(10, 6, 320, 46, "The dinner: a launch", "sky", sub="cancelled after 100 ms")
    s.line(170, 52, 170, 70, "ln", head=True)
    s.card(10, 76, 320, 46, "launch { }", "mint", sub="cancelled: ended at 119 ms")
    s.text(170, 148, "no link from the dinner", "cap sm mute")
    s.card(10, 164, 320, 46, "SupervisorJob()", "stone", sub="a new job with no parent")
    s.line(170, 210, 170, 228, "ln", head=True)
    s.card(10, 234, 320, 46, "launch(SupervisorJob()) { }", "acc", sub="not cancelled: ran to 322 ms")
    return s.svg()

FIG4 = figure("After the cancel of the dinner at 100 ms, the coroutine with SupervisorJob() ran on to 322 ms",
              "The two children of `SupervisorTrap`, each below its parent. An arrow goes from a parent to its child.",
              tree(True), tree(False),
              "One run of `SupervisorTrap` on the test Mac. Three runs: the usual child ended at 112 to 119 ms, and the other coroutine printed at 317 to 322 ms.")

# ------------------------------------------------------------------ the record
L = {
 "id": "co-06",
 "format": 2,
 "title": "Exceptions: launch vs async, SupervisorJob, handlers",
 "minutes": 60,
 "goal": "By the end, you can tell where the exception of a coroutine goes: to the parent, to `await` or to a handler. You can let tasks fail alone with a supervisor, and put a `CoroutineExceptionHandler` and a `SupervisorJob` at the correct place.",
 "before": [
  {"id": "co-03", "idea": "A scope waits for its children, and a child that fails cancels the scope and its siblings."},
  {"id": "co-04", "idea": "The context of a coroutine holds its elements, and the argument of a builder replaces an element of the scope."},
  {"id": "co-05", "idea": "A cancel is not a failure: a `CancellationException` ends a coroutine as cancelled."}
 ],
 "warmup": {
  "q": "Inside `coroutineScope { }`, your code starts `val gravy = async { makeGravy() }`. Then it waits 500 ms, and calls `gravy.await()`. The gravy throws an exception after 100 ms. When does the caller of `coroutineScope` get the exception?",
  "options": ["After about 500 ms, at `await`: until then, the exception waits in the `Deferred`", "After about 100 ms: the scope is cancelled, and it throws", "Never: an exception of `async` with no `await` is lost", "After about 100 ms, from the uncaught exception handler of the thread"],
  "answer": 1,
  "why": "A child that fails cancels its parent at once, from `async` as from `launch`. In `AsyncFailsWithoutAwait`, the caller caught the exception after 136 to 220 ms in three runs on the test Mac. The line of the block at 500 ms did not print. The exception waits in the `Deferred` only under a supervisor, or with no parent."
 },
 "sections": [
  {"h": "A child that fails cancels its parent at once, from `launch` and from `async`", "body": S0, "figure": FIG0,
   "refs": [{"title": "Coroutine exceptions handling (Kotlin documentation)", "url": "https://kotlinlang.org/docs/exception-handling.html", "kind": "read"}],
   "try": {"title": "Burn the gravy before the await", "minutes": 3,
    "steps": ["Read `AsyncFailsWithoutAwait.kt`, and write the lines that you expect, with their times.",
              "Run the command of the box from the `labs` folder.",
              "Run the Java twin, and compare the time when the caller gets the failure."],
    "code": demo("AsyncFailsWithoutAwait"),
    "expect": "On the test Mac, the output had two lines: `potatoes: finally` after 117 to 158 ms, and `caller caught: the gravy burned` after 136 to 220 ms. The line of the block at 500 ms does not print. Your times can be different.\n\nIn the Java twin, the block prints its line after 521 to 527 ms, and the caller catches the failure after 541 to 559 ms. The potatoes print `potatoes: done` after 1,018 to 1,027 ms: a future has no parent that stops them."}},
  {"h": "A `CoroutineExceptionHandler` gets a failure only when no parent takes it", "body": S1, "figure": FIG1,
   "refs": [{"title": "CoroutineExceptionHandler (kotlinx.coroutines API)", "url": "https://kotlinlang.org/api/kotlinx.coroutines/kotlinx-coroutines-core/kotlinx.coroutines/-coroutine-exception-handler/", "kind": "docs"}],
   "try": {"title": "Put a handler in five places", "minutes": 4,
    "steps": ["Read `HandlerOnlyAtRoot.kt`, and write which of the five cases print `handler got`.",
              "Run the command of the box.",
              "Compare case 1 with case 4: the only difference is the scope function.",
              "Run the Java twin, which uses `execute` and `submit` on a pool."],
    "code": demo("HandlerOnlyAtRoot"),
    "expect": "Cases 2 and 4 print `handler got: the tray burned`. In case 1, `coroutineScope` throws, and the handler prints nothing. In case 3, the handler prints nothing, and `await` throws. In case 5, the uncaught exception handler of the thread prints the line. The output was the same in three runs on the test Mac.\n\nThe Java twin: `execute` gives the exception to the handler of the thread. `submit` keeps it until `get`. On a pool with no handler, the default handler of the JVM gets it."}},
  {"h": "A supervisor lets a child fail alone", "body": S2, "figure": FIG2,
   "refs": [{"title": "supervisorScope (kotlinx.coroutines API)", "url": "https://kotlinlang.org/api/kotlinx.coroutines/kotlinx-coroutines-core/kotlinx.coroutines/supervisor-scope.html", "kind": "docs"},
            {"title": "SupervisorJob (kotlinx.coroutines API)", "url": "https://kotlinlang.org/api/kotlinx.coroutines/kotlinx-coroutines-core/kotlinx.coroutines/-supervisor-job.html", "kind": "docs"}],
   "try": {"title": "Burn one of three trays", "minutes": 3,
    "steps": ["Read `SupervisorDemo.kt`, and write the lines that you expect with `coroutineScope`.",
              "Run the command of the box.",
              "Add `-Pargs=supervisor` to the command, and run it. This mode uses `supervisorScope`.",
              "Run the Java twin, and compare it with the two modes."],
    "code": demo("SupervisorDemo"),
    "expect": "With `coroutineScope`, the output has `cookies: finally`, `muffins: finally` and `caller caught: the scones burned`, all after 64 to 152 ms on the test Mac. No tray is baked.\n\nWith `supervisor`, the handler prints after 75 to 102 ms. The muffins are baked after 114 to 144 ms, and the cookies after 317 to 345 ms. The last line is `scope returned normally`.\n\nThe Java twin prints `handled: the scones burned`, then the muffins after 118 to 127 ms and the cookies after 320 to 325 ms. The tasks of a pool do not cancel each other."}},
  {"h": "Under a supervisor, an `async` keeps its failure for `await`", "body": S3, "figure": FIG3,
   "refs": [{"title": "Deferred.await (kotlinx.coroutines API)", "url": "https://kotlinlang.org/api/kotlinx.coroutines/kotlinx-coroutines-core/kotlinx.coroutines/-deferred/await.html", "kind": "docs"}],
   "try": {"title": "Get a result for each tray", "minutes": 4,
    "steps": ["Read `AwaitEachTray.kt`, and write the result of the scope with `coroutineScope`.",
              "Run the command of the box.",
              "Run it with `-Pargs=supervisor`, and read the map that the scope returns.",
              "Run `./gradlew :coroutines:demo -Pmain=workbench.coroutines.l06.AsyncFailsWithoutAwaitKt -Pargs=supervisor`, and find the cause of `potatoes: finally`."],
    "code": demo("AwaitEachTray"),
    "expect": "With `coroutineScope`, the `await` of the cookies throws `JobCancellationException` after 83 to 86 ms on the test Mac. The scope throws `BurnedException` after 95 to 99 ms. With `supervisor`, the `await` of the scones throws `BurnedException` after 318 to 329 ms, and the scope returns `{cookies=baked, scones=failed: the scones burned, muffins=baked}` after 330 to 346 ms.\n\nThe last command prints the line of the block after 519 to 533 ms, then `potatoes: finally` and `caller caught: the gravy burned` after 548 to 580 ms. The block of `supervisorScope` threw at `await`, so the scope cancelled the potatoes. The Java twin of `AwaitEachTray` has its three results after 339 to 347 ms."}},
  {"h": "`launch(SupervisorJob())` puts the coroutine outside the scope", "body": S4, "figure": FIG4,
   "refs": [{"title": "launch (kotlinx.coroutines API)", "url": "https://kotlinlang.org/api/kotlinx.coroutines/kotlinx-coroutines-core/kotlinx.coroutines/launch.html", "kind": "docs"}],
   "try": {"title": "Cancel the dinner, and find the coroutine that goes on", "minutes": 3,
    "steps": ["Read `SupervisorTrap.kt`, and write which of the two children prints a line after the cancel.",
              "Run the command of the box.",
              "Run it with `-Pargs=plain`. This mode has no `SupervisorJob()`.",
              "Run the Java twin in the two modes."],
    "code": demo("SupervisorTrap"),
    "expect": "With no argument, `normal child: finally` prints after 112 to 119 ms on the test Mac, and `dinner cancelled and joined` after 126 to 132 ms. Then `trap child: still running, nobody cancelled me` prints after 317 to 322 ms. With `plain`, the two children print `finally` after 114 to 135 ms, and no child prints a line after the cancel.\n\nThe Java twin: the task on the shared pool prints after 316 to 322 ms. With `plain`, the two tasks are interrupted after 118 to 127 ms. The warning of the compiler shows only when Gradle compiles the file."}}
 ],
 "analogy": "The gravy burns. All persons in the kitchen smell it at once, and no one must lift a lid. The cook stops the potatoes, because the main course needs the gravy. That is `coroutineScope`: one failure stops the full course.\n\nThree trays for a bake sale are in the oven. When the scones burn, the cook writes it in the notebook next to the oven, and the muffins and the cookies stay in. That is a supervisor with a handler. The picture breaks at the decision. A cook decides for each burned dish at that moment. A scope decides one time, when your code makes it.",
 "in_your_world": "You meet this in a service that calls three other services for one page. If the page needs each answer, `coroutineScope` is correct: one failure stops the other calls. If one part is optional, such as a list of recommendations, a failure of that part must not fail the page. Then use `supervisorScope`, with `async` and a `try` at each `await`. A class that sends events or mails in the background needs a scope with `SupervisorJob()` and a handler. With a usual `Job`, the first failure cancels the scope, and each later `launch` in it does nothing.",
 "mistake": "The usual mistake is `runCatching { deferred.await() }` inside `coroutineScope`. It is too late: in `AwaitEachTray`, the scope was cancelled before the `try` got the exception, and the caller got a `BurnedException`. Use `supervisorScope` for tasks that can fail alone. The second mistake is `launch(SupervisorJob()) { }`. In `SupervisorTrap`, that coroutine ran on after the cancel of its scope. Put the `SupervisorJob()` in the scope, not in the builder.",
 "compare": {
  "title": "A sender in the background: a pool with a handler, and a supervisor scope with a handler",
  "java": {"title": "ReminderSender.java", "src": "class ReminderSender implements AutoCloseable {\n    private final ExecutorService pool = Executors.newFixedThreadPool(4, r -> {\n        Thread t = new Thread(r, \"reminders\");\n        // 1. the last stop for the exception of a task\n        t.setUncaughtExceptionHandler((th, e) -> log.warn(\"reminder failed\", e));\n        return t;\n    });\n\n    void remind(String guest) {\n        pool.execute(() -> texts.send(guest));   // 2. execute, not submit: the handler gets a failure\n    }\n\n    @Override public void close() { pool.shutdownNow(); }\n}"},
  "kotlin": {"title": "ReminderSender.kt", "src": "class ReminderSender(dispatcher: CoroutineDispatcher = Dispatchers.IO) {\n    // 1. the last stop for the exception of a coroutine\n    private val handler = CoroutineExceptionHandler { _, e -> log.warn(\"reminder failed\", e) }\n\n    // SupervisorJob: one failed text does not cancel the others or the scope\n    private val scope = CoroutineScope(SupervisorJob() + dispatcher + handler)\n\n    fun remind(guest: String): Job =\n        scope.launch { texts.send(guest) }       // 2. launch, not async: the handler gets a failure\n\n    fun close() = scope.cancel()\n}"},
  "note": "The defaults are opposite. The tasks of a Java pool do not cancel each other: the Java twin of `SupervisorDemo` baked the muffins and the cookies with no supervisor. Your work is to make each failure visible. `execute` gives it to the handler of the thread, and `submit` keeps it in a `Future`.\n\nA coroutine scope with a usual `Job` fails as one unit. In `SupervisorDemo`, one burned tray cancelled the other two. For a sender in the background, you add `SupervisorJob()`. Then the forms agree: `launch` is as `execute`, and `async` is as `submit`. In `HandlerOnlyAtRoot`, the scope with the `SupervisorJob` stayed active after a failure, and the handler got the exception."
 },
 "worked": {
  "title": "Remove a `launch(SupervisorJob())` from a dinner",
  "steps": [
   {"say": "This function cooks a dinner, writes it in the recipe book, and posts a photo to the family chat. One day the chat failed, and that cancelled the entry in the recipe book. A developer added `SupervisorJob()`. Now photos post after a test ended. Find the cause before you read on.",
    "code": "suspend fun serveDinner(menu: Menu) = coroutineScope {\n    val dinner = kitchen.cook(menu)\n    launch { recipeBook.record(dinner) }\n    launch(SupervisorJob()) { chat.postPhoto(dinner.photo) }   // the change\n    dinner\n}", "lang": "kotlin",
    "alt_code": "// Java equivalent of the same change: the photo goes to a shared pool\nDinner serveDinner(Menu menu) throws Exception {\n    Dinner dinner = kitchen.cook(menu);\n    try (var request = Executors.newVirtualThreadPerTaskExecutor()) {\n        request.submit(() -> recipeBook.record(dinner));\n        SHARED_POOL.submit(() -> chat.postPhoto(dinner.photo()));   // the change\n    }\n    return dinner;\n}", "alt_lang": "java"},
   {"say": "The cause: the parent of the photo coroutine is the new `SupervisorJob`, so `coroutineScope` does not wait for it and does not cancel it. In `SupervisorTrap`, such a coroutine printed its line about 190 ms after the scope ended. The dinner must not wait for the chat, so give the photo an owner: a class with a supervisor scope and a handler.",
    "code": "class PhotoPoster(dispatcher: CoroutineDispatcher = Dispatchers.IO) : AutoCloseable {\n    private val handler = CoroutineExceptionHandler { ctx, e ->\n        log.warn(\"photo ${ctx[CoroutineName]?.name} not posted\", e)   // 1. the log has the name of the dinner\n    }\n    // 2. the children fail alone, and close() stops each of them\n    private val scope = CoroutineScope(SupervisorJob() + dispatcher + handler)\n\n    fun post(dinner: Dinner): Job = scope.launch(CoroutineName(dinner.name)) { chat.postPhoto(dinner.photo) }\n\n    override fun close() = scope.cancel()\n}", "lang": "kotlin",
    "alt_code": "// Java equivalent: the poster owns its pool and its handler\nclass PhotoPoster implements AutoCloseable {\n    private final ExecutorService pool = Executors.newFixedThreadPool(2, r -> {\n        Thread t = new Thread(r, \"photos\");\n        t.setUncaughtExceptionHandler((th, e) -> log.warn(\"photo not posted\", e));   // 1. the log\n        return t;\n    });\n\n    // 2. close() stops each task\n    void post(Dinner dinner) { pool.execute(() -> chat.postPhoto(dinner.photo())); }\n\n    @Override public void close() { pool.shutdownNow(); }\n}", "alt_lang": "java"},
   {"say": "The dinner is plain code again. The entry in the recipe book is a part of the dinner, so its failure fails the dinner. The photo goes to its owner, and `serveDinner` does not wait for it.",
    "code": "suspend fun serveDinner(menu: Menu): Dinner {\n    val dinner = kitchen.cook(menu)\n    recipeBook.record(dinner)          // 3. a part of the dinner\n    photoPoster.post(dinner)           //    the owner handles a failure\n    return dinner\n}", "lang": "kotlin",
    "alt_code": "Dinner serveDinner(Menu menu) {\n    Dinner dinner = kitchen.cook(menu);\n    recipeBook.record(dinner);         // 3. a part of the dinner\n    photoPoster.post(dinner);          //    the owner handles a failure\n    return dinner;\n}", "alt_lang": "java"},
   {"say": "A second version: the page must show if the photo is in the chat. Then the dinner waits for the photo, and the correct form is `supervisorScope` with `async` and a `try` at `await`. This is the pattern of `AwaitEachTray`.",
    "code": "suspend fun serveAndShare(menu: Menu): Pair<Dinner, Boolean> = supervisorScope {\n    val dinner = kitchen.cook(menu)\n    recipeBook.record(dinner)\n    val photo = async { chat.postPhoto(dinner.photo) }   // 4. it can fail alone\n    val posted = try { photo.await(); true }\n        catch (e: CancellationException) { throw e }\n        catch (e: Exception) { false }\n    dinner to posted\n}", "lang": "kotlin",
    "alt_code": "Map.Entry<Dinner, Boolean> serveAndShare(Menu menu) {\n    Dinner dinner = kitchen.cook(menu);\n    recipeBook.record(dinner);\n    boolean posted = CompletableFuture.runAsync(() -> chat.postPhoto(dinner.photo()), pool)   // 4. it can fail alone\n        .handle((ok, e) -> e == null)\n        .join();\n    return Map.entry(dinner, posted);\n}", "alt_lang": "java"},
   {"say": "Check the result: in step 4, `recipeBook.record` throws. The photo did not start. The block of `supervisorScope` threw, so the scope throws the exception to the caller. A supervisor protects the children from each other, and not from its own block.", "code": "", "lang": ""}
  ]
 },
 "lab": {
  "title": "Make an oven where one burned tray does not stop the others",
  "minutes": 15,
  "files": [f"{lab}/main/{P}/Trays.kt", f"{lab}/main/{P}/BakeAll.kt", f"{lab}/main/{P}/Oven.kt"],
  "run": "./gradlew :coroutines:test --tests 'workbench.coroutines.l06.*'",
  "steps": [
   "Read `Trays.kt`, `BakeAll.kt` and `Oven.kt`: the comment of each function names its mistake. Run the tests: on the test Mac, five of eight failed.",
   "In `BakeAll.kt`, change `coroutineScope` to `supervisorScope`. Change `runCatching` to a `try` that throws a `CancellationException` again, and makes `Outcome.Failed` from each other exception.",
   "Give each tray its own time limit: `withTimeoutOrNull(timeout)` inside the `async`. Make `Outcome.Failed(\"timed out\")` from a `null`.",
   "In `Oven.kt`, make the scope from `dispatcher + SupervisorJob() + handler`. The handler calls `reportBurned` with the name of the tray.",
   "Run the tests two times. Each run must pass all eight tests."
  ],
  "hints": [
   "`withTimeoutOrNull(timeout) { baker.bake(order) }` returns `Unit` for a baked tray, and `null` after the timeout.",
   "`CoroutineExceptionHandler { context, error -> ... }` gets the context of the coroutine that failed. `context[CoroutineName]?.name` is the name of the tray that `put` set.",
   "Do not write `launch(SupervisorJob() + ...)` in `put`: a cancel of the scope then does not get to the trays. The test of `switchOff` passes on the starting code."
  ],
  "done_when": "All eight tests in `ExceptionsTest` pass in two runs in sequence."
 },
 "drill": {
  "title": "Write a supervised sender, from memory",
  "minutes": 4,
  "prompt": "Close this page. Write `class ThankYouTexter(dispatcher: CoroutineDispatcher)` with `fun thank(guest: String): Job`. It calls the suspend function `texts.send(guest)` in the background. One failed text must not stop the others, and each failure goes to `log.warn`. `suspend fun close()` cancels the texts in progress, and waits for them. Compare your code with the answer.",
  "answer": {"lang": "kotlin", "src": "class ThankYouTexter(dispatcher: CoroutineDispatcher) {\n    private val handler = CoroutineExceptionHandler { _, e -> log.warn(\"thank-you text failed\", e) }\n    private val scope = CoroutineScope(SupervisorJob() + dispatcher + handler)\n\n    fun thank(guest: String): Job =\n        scope.launch { texts.send(guest) }\n\n    suspend fun close() {\n        scope.coroutineContext.job.cancelAndJoin()\n    }\n}",
             "alt": {"lang": "java", "title": "Java equivalent", "src": "// Java equivalent: the tasks of a pool fail alone, and the handler of the thread gets each failure\nclass ThankYouTexter implements AutoCloseable {\n    private final ExecutorService pool = Executors.newFixedThreadPool(4, r -> {\n        Thread t = new Thread(r, \"thank-you\");\n        t.setUncaughtExceptionHandler((th, e) -> log.warn(\"thank-you text failed\", e));\n        return t;\n    });\n\n    void thank(String guest) { pool.execute(() -> texts.send(guest)); }\n\n    @Override public void close() throws InterruptedException {\n        pool.shutdownNow();\n        pool.awaitTermination(30, TimeUnit.SECONDS);\n    }\n}"}}
 },
 "recap": [
  "A child that fails cancels its parent at once, from `launch` and from `async`, also when no code calls `await`.",
  "A `CoroutineExceptionHandler` gets the failure of a `launch` only when no parent takes it. That is in a scope with a `SupervisorJob`, or in `supervisorScope`.",
  "Under a supervisor, a child fails alone. A cancel still goes down to each child.",
  "Under a supervisor, an `async` keeps its failure for `await`. Put a `try` around each `await`, and throw a `CancellationException` again.",
  "`launch(SupervisorJob())` gives the coroutine a different parent. Put the `SupervisorJob()` in the scope, or use `supervisorScope`."
 ],
 "quiz": [
  {"q": "What does this code do?\n\n```kotlin\ncoroutineScope {\n    async { delay(100); throw BurnedException(\"gravy\") }\n    delay(1_000)\n    println(\"after\")\n}\n```",
   "options": ["It prints `after` after 1 second, and the exception is lost", "It prints `after`, and then `coroutineScope` throws the `BurnedException`", "It does not print `after`: after about 100 ms, `coroutineScope` throws", "The uncaught exception handler prints the error, and then `after` prints"],
   "answer": 2,
   "why": "A failed `async` child cancels its parent at once, as a `launch` does. The `delay` of the block is cancelled, and the scope throws the exception of the child. In `AsyncFailsWithoutAwait`, the line of the block did not print, and the caller caught the exception after 136 to 220 ms."},
  {"q": "What does this code do?\n\n```kotlin\nval handler = CoroutineExceptionHandler { _, e -> log.warn(\"failed\", e) }\ncoroutineScope {\n    launch(handler) { throw BurnedException(\"tray\") }\n}\n```",
   "options": ["The handler gets nothing, and `coroutineScope` throws", "The handler writes the log line, and `coroutineScope` returns", "The handler writes the log line, and then `coroutineScope` throws", "Nothing: `launch` keeps the exception"],
   "answer": 0,
   "why": "The `launch` is a child of `coroutineScope`, and a child gives its exception to its parent. This is case 1 of `HandlerOnlyAtRoot`: the output had `coroutineScope threw: the tray burned`, and no line from the handler. With `supervisorScope`, case 4, the handler got the exception."},
  {"q": "A class sends reminder texts in the background while the program runs. One failed text must not stop the others. Each failure must be in the log. A shutdown must stop the texts in progress. Which scope do you use?",
   "options": ["`GlobalScope`, with `launch(handler)` for each text", "`CoroutineScope(Job() + Dispatchers.IO)`, with `launch(SupervisorJob())` for each text", "`supervisorScope { }` around each text, in the function that asks for it", "`CoroutineScope(SupervisorJob() + Dispatchers.IO + handler)`"],
   "answer": 3,
   "why": "In a scope with a `SupervisorJob` and a handler, each text fails alone, and the handler gets the failure. A cancel of the scope stops each child. Case 2 of `HandlerOnlyAtRoot` shows the first two. With `launch(SupervisorJob())`, a cancel of the scope does not get to the texts: in `SupervisorTrap`, such a coroutine ran on. `supervisorScope` makes the caller wait."},
  {"q": "No handler is in the context. What does this code print?\n\n```kotlin\nsupervisorScope {\n    launch { throw BurnedException(\"scones\") }\n    launch { delay(100); println(\"muffins baked\") }\n}\nprintln(\"done\")\n```",
   "options": ["Nothing: `supervisorScope` throws the `BurnedException`, and the muffins are cancelled", "The uncaught exception handler gets it; then `muffins baked` and `done` print", "`muffins baked`, and then `supervisorScope` throws", "`muffins baked` and `done`, and the exception is lost"],
   "answer": 1,
   "why": "Under a supervisor, the failed child does not cancel its sibling or the scope. A `launch` has no `await`, so the exception goes to a handler. With no handler, the uncaught exception handler of the thread gets it: case 5 of `HandlerOnlyAtRoot`. In `SupervisorDemo`, the muffins were baked after the scones burned, and the scope returned."},
  {"q": "A loop sends a reminder on three channels, with `try { sender.send(guest) } catch (e: Exception) { log.warn(\"send failed\", e) }` around each call. The coroutine of the loop is cancelled while the first call waits. What occurs?",
   "options": ["The loop stops, because a `CancellationException` is not an `Exception`", "The JVM interrupts the thread, and the loop ends", "The log gets a failed call, and each later call fails at once", "The handler of the scope gets the `CancellationException`"],
   "answer": 2,
   "why": "A `CancellationException` is an `IllegalStateException`, so `catch (e: Exception)` catches it. The coroutine stays cancelled, and each later suspension point throws at once. In `SwallowedCancellation`, such a loop made 17 more calls after the cancel. Throw the `CancellationException` again, as the `try` around `await` does in this lesson.",
   "from": "co-05"}
 ],
 "flashcards": [
  {"front": "In `coroutineScope`, an `async` child fails, and no code called `await`. What occurs?", "back": "The scope is cancelled at once. It cancels its other children, and throws the exception of the child."},
  {"front": "When does a `CoroutineExceptionHandler` get the failure of a `launch`?", "back": "When no parent takes it: in a scope with a `SupervisorJob`, or as a child of `supervisorScope`."},
  {"front": "What is different in `supervisorScope`, compared with `coroutineScope`?", "back": "A child that fails does not cancel its siblings or the scope. A cancel of the scope still cancels each child."},
  {"front": "A `launch` child of `supervisorScope` fails. Where does its exception go?", "back": "To the handler in its context. With no handler, to the uncaught exception handler of the thread."},
  {"front": "An `async` child of `supervisorScope` fails. Where does its exception go?", "back": "It stays in the `Deferred`, and `await` throws it."},
  {"front": "What does `launch(SupervisorJob()) { }` do inside a scope?", "back": "The new job is the parent. The scope does not wait for the coroutine, and does not cancel it."},
  {"front": "Where do you put a `SupervisorJob()`?", "back": "`CoroutineScope(SupervisorJob() + dispatcher + handler)`, in a class that owns the scope."}
 ],
 "terms": [
  {"term": "Failure", "plain": "A coroutine fails when it ends with an exception that is not a `CancellationException`."},
  {"term": "CoroutineExceptionHandler", "plain": "A context element that gets the exception of a `launch` when no parent takes it. Use it for the log."},
  {"term": "Supervisor", "plain": "A job where each child fails alone. A cancel still goes down to each child."},
  {"term": "supervisorScope", "plain": "A scope function with a supervisor, for work that the caller waits for."},
  {"term": "SupervisorJob()", "plain": "A supervisor for a scope that a class owns. Your code cancels the scope at the end."},
  {"term": "Uncaught exception handler", "plain": "The code of a thread that gets an exception that nothing caught. It is the last stop for a failure."}
 ],
 "explain_back": {
  "prompt": "A friend has `runCatching { tray.await() }` inside `coroutineScope`, and one burned tray still fails the full bake. The friend then put a `CoroutineExceptionHandler` on the `async`, with no effect. Tell the friend the cause, and the code that you write.",
  "answer": "In `coroutineScope`, a child that fails tells its parent at once, from `async` as from `launch`. So the scope was cancelled when the tray burned, and it cancelled the other trays. The `runCatching` around `await` was too late: the scope throws the exception of the tray to its caller. The handler did nothing for two reasons. The `async` is a child, and a child gives its exception to its parent. An `async` also keeps its exception for `await`. If one burned tray must not stop the others, I use `supervisorScope`. There, a failed `async` keeps its exception in its `Deferred`. A `try` around each `await` makes a result from it, and the `try` throws a `CancellationException` again. If the bake needs each tray, I keep `coroutineScope`, and I put one `try` around the scope."
 },
 "deeper": {
  "minutes": 10,
  "body": "`SupervisorJob(parent)` can have a parent, and the link goes in one direction. The [documentation](https://kotlinlang.org/api/kotlinx.coroutines/kotlinx-coroutines-core/kotlinx.coroutines/-supervisor-job.html) says that the supervisor \"is cancelled when the parent fails or is cancelled\". The failure of a child of the supervisor does not go up. So `CoroutineScope(SupervisorJob(appJob) + dispatcher)` stops with the program, and one failed task in it does not stop the program.\n\nThe two forms of a supervisor end in different ways. The documentation of [`supervisorScope`](https://kotlinlang.org/api/kotlinx.coroutines/kotlinx-coroutines-core/kotlinx.coroutines/supervisor-scope.html) says that its job completes when the block and all the coroutines of the scope complete. A scope with `SupervisorJob()` has no block. It stays active until your code cancels it, so the `Oven` of the lab has a `switchOff()`.\n\nThe documentation of [`launch`](https://kotlinlang.org/api/kotlinx.coroutines/kotlinx-coroutines-core/kotlinx.coroutines/launch.html) has a section about a `Job` in the context argument. It says that this \"breaks structured concurrency and is not a supported pattern\". It also gives the rule for a failure of such a coroutine. The exception goes to the job in the argument, and not to the scope. For `withContext`, the documentation permits one job in the argument: `NonCancellable`, for cleanup.\n\nThe same page gives the rule for a cancel. If the block of a coroutine throws a `CancellationException`, the coroutine is cancelled, and the parent gets no failure. That is why a `withTimeout` in a `launch` does not fail its scope."
 },
 "sources": [
  {"title": "Coroutine exceptions handling (Kotlin documentation)", "url": "https://kotlinlang.org/docs/exception-handling.html"},
  {"title": "CoroutineExceptionHandler (kotlinx.coroutines API)", "url": "https://kotlinlang.org/api/kotlinx.coroutines/kotlinx-coroutines-core/kotlinx.coroutines/-coroutine-exception-handler/"},
  {"title": "supervisorScope (kotlinx.coroutines API)", "url": "https://kotlinlang.org/api/kotlinx.coroutines/kotlinx-coroutines-core/kotlinx.coroutines/supervisor-scope.html"},
  {"title": "SupervisorJob (kotlinx.coroutines API)", "url": "https://kotlinlang.org/api/kotlinx.coroutines/kotlinx-coroutines-core/kotlinx.coroutines/-supervisor-job.html"},
  {"title": "launch (kotlinx.coroutines API)", "url": "https://kotlinlang.org/api/kotlinx.coroutines/kotlinx-coroutines-core/kotlinx.coroutines/launch.html"}
 ]
}
# the stage: the lesson in five steps, at the top of the page (brief/gen/co06_stage.py)
from co06_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/co-06.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
