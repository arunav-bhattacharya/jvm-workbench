"""Lesson co-01, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/co01.py

Each number and each output in this lesson comes from a run on the test Mac (Apple M2 Max, 12 cores,
macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21, kotlinx.coroutines 1.11.0). The runs are listed in
brief/retrofit/co-01.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, figure, tw

lab = "labs/coroutines/src"
P = "kotlin/workbench/coroutines/l01"
J = "java/workbench/coroutines/l01"
read = lambda p: (ROOT / p).read_text()
run = lambda cls: f"./gradlew :coroutines:demo -Pmain=workbench.coroutines.l01.{cls}"
def demo(name):
    """A Kotlin demo Foo.kt (class FooKt) and its Java twin FooJava.java, read from the lab files."""
    return {"lang": "kotlin", "title": f"{name}.kt", "src": read(f"{lab}/demo/{P}/{name}.kt"), "run": run(name + "Kt"),
            "file": f"{lab}/demo/{P}/{name}.kt",
            "alt": {"lang": "java", "title": f"{name}Java.java", "src": read(f"{lab}/demo/{J}/{name}Java.java"),
                    "run": run(name + "Java"), "file": f"{lab}/demo/{J}/{name}Java.java"}}
def pair(kotlin, java):
    """A Kotlin fence and its Java twin, side by side, as the validator expects."""
    return f"```kotlin\n{kotlin}\n```\n\n```java\n{java}\n```"

# A helper that the kit (fig2.py) does not have: a sequence between two parties (from brief/gen/rx03.py).
def seq(wide, left, right, rows, label):
    """rows: ("call", text) goes left to right as a solid line, ("signal", text) goes right to left
    as a dashed line, ("note", text) is the one accent card."""
    W = 700 if wide else 340
    xl, xr, hw = (150, 550, 230) if wide else (66, 274, 122)
    H = 52 + sum(54 if k == "note" else 30 for k, _ in rows) + 10
    s = Svg(W, H, label)
    s.line(xl, 46, xl, H - 4, "axis").line(xr, 46, xr, H - 4, "axis")
    s.card(xl - hw / 2, 8, hw, 38, left, "sky").card(xr - hw / 2, 8, hw, 38, right, "stone")
    y = 52
    for kind, text in rows:
        if kind == "note":
            w = tw(text) + 26
            s.card(W / 2 - w / 2, y + 14, w, 30, text, "acc")
            y += 54
            continue
        y += 30
        s.text(W / 2, y - 7, text, "cap")
        if kind == "call":
            s.line(xl, y, xr - 4, y, "ln", head=True)
        else:
            s.line(xr, y, xl + 4, y, "ln-r", head=True)
    return s.svg()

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

# ------------------------------------------------------------------ part 1
K_SOUP = """suspend fun makeSoup(): Soup {
    val stock = boilStock()        // the coroutine can pause here
    return addVegetables(stock)    // and here
}"""
J_SOUP = """// Java equivalent: blocking calls on a virtual thread (JDK 21 and later); the JVM does the pause
Soup makeSoup() {
    Stock stock = boilStock();     // the virtual thread leaves its carrier while it waits
    return addVegetables(stock);   // and here
}"""

S0 = f"""Wait with `delay` in a coroutine, and the thread is free during the wait. `Thread.sleep` holds the thread for the full time.

A thread that waits for an answer in the usual way is blocked: it holds its memory, and it does no other work. A suspend function waits in a different way. It is a function with the `suspend` modifier, and it can pause in the middle and go on later. During the pause, it holds no thread.

{pair(K_SOUP, J_SOUP)}

A coroutine is one piece of such work in progress: it can pause, and it can go on later. A suspension point is a call to a suspend function, a place where the coroutine can pause. Only a coroutine or a second suspend function can call a suspend function. A builder such as `runBlocking` starts a coroutine, and the lesson on builders explains it.

`SleepVsDelay` starts five coroutines with `runBlocking`, and all five run on one thread: `main`. Each coroutine is a pot that simmers for 200 ms. On the test Mac (Apple M2 Max, 12 cores, JDK 25, kotlinx.coroutines 1.11.0), one run printed:

```text
pot 0 starts simmering on main
pot 1 starts simmering on main
pot 2 starts simmering on main
pot 3 starts simmering on main
pot 4 starts simmering on main
5 pots of 200 ms with delay took 239 ms
```

Three runs took 238 to 240 ms. The five waits ran at the same time on one thread.

With the argument `sleep`, each pot calls `Thread.sleep(200)`, and three runs took 1,054 to 1,072 ms. Each sleep held the only thread, so the five waits ran one after the other. The Kotlin compiler accepted the two calls and printed no warning.

How many pots can one thread hold? With 100,000 pots and `delay`, three runs took 356 to 419 ms.

The limit: a coroutine frees its thread only at a suspension point. A blocking call or a long calculation in a coroutine holds the thread. Your times will be different, because they change with the load of the computer.

Next action: run the box below, and write the time that you expect before each run."""

rows0 = [("5 pots, delay", 239, "239 ms", "mint"), ("5 pots, Thread.sleep", 1072, "1,072 ms", "sky"),
         ("100,000 pots, delay", 356, "356 ms", "mint")]
aria0 = ("Bars: five waits of 200 milliseconds on one thread took 239 milliseconds with delay and 1,072 milliseconds "
         "with Thread.sleep. 100,000 waits with delay took 356 milliseconds.")
FIG0 = figure("Five waits of 200 ms took 239 ms with delay, and 1,072 ms with Thread.sleep",
              "The time of one run of `SleepVsDelay`, in milliseconds. All coroutines ran on the one thread `main`. The dashed mark is one wait: 200 ms.",
              bars(rows0, 1100, aria0, accent=1, ref=(200, "one wait: 200 ms")),
              pbars(rows0, 1100, aria0, 1, (200, "one wait: 200 ms")),
              "One run of each case on the test Mac. Three runs: 238 to 240 ms, 1,054 to 1,072 ms, and 356 to 419 ms for 100,000 pots. The times change with the load of the computer.")

# ------------------------------------------------------------------ part 2
K_SCALE = """suspend fun scaleRecipe(gramsForFour: List<Int>, guests: Int): Int {
    var total = 0
    for (g in gramsForFour) total += g * guests / 4
    return total   // no suspension point
}"""
J_SCALE = """// Java equivalent: the same method with no modifier; in Kotlin, suspend changed nothing here
int scaleRecipe(List<Integer> gramsForFour, int guests) {
    int total = 0;
    for (int g : gramsForFour) total += g * guests / 4;
    return total;
}"""

S1 = f"""`suspend` does not move work to a different thread. The modifier lets a function pause, and it does nothing more.

Which thread runs the code? The dispatcher of the coroutine decides. A dispatcher is the part of the coroutine library that gives coroutines to threads, and the lesson on dispatchers explains it.

This suspend function has no suspension point:

{pair(K_SCALE, J_SCALE)}

`scaleRecipe` runs from start to end on the thread of its caller, the same as a function with no modifier. A calculation of two seconds in a suspend function keeps the thread of the caller for two seconds.

After a real pause, a different thread can run the coroutine. `Dispatchers.Default` is a thread pool of the library, and its threads have names such as `DefaultDispatcher-worker-1`. `WhichThread` starts four coroutines on this pool. Each coroutine is a dish: it records its thread and pauses for 20 ms, four times. One run on the test Mac printed:

```text
main coroutine runs on main
scaleRecipe says 2000 g, computed on main
dish 2 ran on worker-3 -> worker-1 -> worker-4 -> worker-3
dish 0 ran on worker-1 -> worker-3 -> worker-2 -> worker-4
dish 1 ran on worker-2 -> worker-1 -> worker-4 -> worker-2
dish 3 ran on worker-4 -> worker-1 -> worker-3 -> worker-2
```

`scaleRecipe` ran on `main`, the thread of its caller. In each of three runs, each dish changed its thread after one pause or more. The sequences were different in each run.

What does this change in your code? A `ThreadLocal` is a variable with one value for each thread, and it does not follow a coroutine. In a test on the test Mac, each dish wrote its name into a `ThreadLocal`, paused for 20 ms, and read the value. Dish 2 wrote `guest 2` on `worker-3`. After the pause, dish 2 ran on `worker-2` and read `guest 1`, the value of a different dish.

The local variables of a coroutine are safe. The list of threads of each dish kept all four names across three pauses.

Next action: run the box below, and write the thread that you expect for `scaleRecipe`."""

def hops(wide):
    label = ("Two rows. scaleRecipe has no pause, and it ran on the thread main from start to end. Dish 2 paused three times: "
             "it ran on worker-3, then on worker-1, then on worker-4, then on worker-3 again.")
    steps = ("worker-3", "worker-1", "worker-4", "worker-3")
    if wide:
        s = Svg(700, 148, label)
        s.text(10, 39, "scaleRecipe", "lbl", "start")
        s.text(10, 107, "dish 2", "lbl", "start")
        s.card(150, 16, 540, 38, "main, from start to end", "stone")
        s.text(420, 74, "no pause above, and a pause of 20 ms at each arrow below", "cap mute")
        for i, name in enumerate(steps):
            x = 150 + i * 144
            s.card(x, 84, 108, 38, name, "acc" if i == 1 else "sky")
            if i:
                s.line(x - 34, 103, x - 4, 103, "ln", head=True)
        s.text(420, 140, "thread of each step", "cap mute")
        return s.svg()
    s = Svg(340, 268, label)
    s.text(170, 16, "scaleRecipe: no pause", "cap mute")
    s.card(40, 24, 260, 34, "main, from start to end", "stone")
    s.text(170, 82, "dish 2: a pause at each arrow", "cap mute")
    for i, name in enumerate(steps):
        y = 90 + i * 46
        s.card(100, y, 140, 32, name, "acc" if i == 1 else "sky")
        if i:
            s.line(170, y - 13, 170, y - 3, "ln", head=True)
    return s.svg()

FIG1 = figure("With no pause, the code stays on one thread, and after a pause a different thread goes on",
              "The thread that ran each step, in one run of `WhichThread`. The accent marks the first step of dish 2 on a new thread.",
              hops(True), hops(False),
              "One run on the test Mac. In three runs, each dish changed its thread, and the sequences were different each time.")

# ------------------------------------------------------------------ part 3
K_SAUCE = """suspend fun makeSauce(onions: String): String {
    val base = fryOnions(onions)   // suspension point 1
    val sauce = simmer(base)       // suspension point 2
    return sauce
}"""
J_SAUCE = """// Java equivalent: the same steps on a virtual thread (JDK 21 and later); the JVM saves the full stack
String makeSauce(String onions) {
    String base = fryOnions(onions);   // blocks; the virtual thread leaves its carrier
    String sauce = simmer(base);       // and here
    return sauce;
}"""

S2 = f"""The Kotlin compiler turns each suspend function into a state machine: code that keeps a number for its next step. Coroutines need no special feature of the JVM.

{pair(K_SAUCE, J_SAUCE)}

The JDK tool `javap` prints the content of a compiled class. On the test Mac (Kotlin 2.4.21), it printed this line for `makeSauce`:

```text
public static final java.lang.Object makeSauce(java.lang.String, kotlin.coroutines.Continuation<? super java.lang.String>);
```

The compiler added a last parameter, a `Continuation`, and changed the return type to `Object`. A continuation is an object that can go on with a paused coroutine: some code calls its `resumeWith` method with the result. The function returns its result, or it returns the marker `COROUTINE_SUSPENDED`. The marker says: I paused, and I will call your continuation later.

The compiler also made one class for the function:

```text
final class StateMachineKt$makeSauce$1 extends kotlin.coroutines.jvm.internal.ContinuationImpl {{
  java.lang.Object L$0;
  java.lang.Object L$1;
  java.lang.Object result;
  int label;
```

`label` is the number of the next state. `L$0` and `L$1` are places for local variables during a pause. One call of `makeSauce` makes one object of this class. Follow the call:

1. State 0: set `label` to 1, and call `fryOnions`. If it returns the marker, return the marker. The thread is free.
2. Later, a timer of the library calls `resumeWith`. The object calls `makeSauce` again, and a jump on `label` goes to state 1.
3. State 1: set `label` to 2, and call `simmer`. After the next `resumeWith`, state 2 returns the sauce.

In a test on the test Mac, `makeSauce` printed its caller. Before the first pause, the caller was `main`. After the pause, the caller was `StateMachineKt$makeSauce$1.invokeSuspend`: the state object.

What does a paused coroutine cost? It costs small objects on the heap, and no thread stack. In a test, 100,000 coroutines that waited in `delay` used about 32 MB of heap.

The limit: a paused coroutine does nothing by itself. It waits until some code calls `resumeWith`.

Next action: run the box below, and find `label` in the output of `javap`."""

def machine(wide):
    label = ("Three states of makeSauce in a row. State 0 calls fryOnions, state 1 calls simmer, and state 2 returns the sauce. "
             "A resume goes from each state to the next. Below the states, one object keeps the place: "
             "the fields label, L$0, L$1 and result.")
    states = (("label 0", "call fryOnions"), ("label 1", "call simmer"), ("label 2", "return the sauce"))
    if wide:
        s = Svg(700, 176, label)
        for i, (name, sub) in enumerate(states):
            x = 20 + i * 240
            s.card(x, 24, 180, 50, name, "sky", sub=sub)
            if i:
                s.text(x - 30, 16, "resume", "cap mute")
                s.line(x - 56, 49, x - 4, 49, "ln", head=True)
            s.line(x + 90, 74, x + 90, 112, "ln-b")
        s.card(20, 112, 660, 50, "one object: StateMachineKt$makeSauce$1", "acc", sub="int label, L$0, L$1, result")
        return s.svg()
    s = Svg(340, 300, label)
    for i, (name, sub) in enumerate(states):
        y = 8 + i * 76
        s.card(60, y, 220, 46, name, "sky", sub=sub)
        if i:
            s.line(170, y - 28, 170, y - 4, "ln", head=True)
            s.text(214, y - 11, "resume", "cap sm mute")
    s.line(170, 206, 170, 238, "ln-b")
    s.card(10, 238, 320, 50, "one object: makeSauce$1", "acc", sub="int label, L$0, L$1, result")
    return s.svg()

FIG2 = figure("Two suspension points give three states, and one object keeps the place",
              "The three states of `makeSauce`. The object below them holds `label`, the number of the next state.",
              machine(True), machine(False),
              "From the output of `javap` on the test Mac: the class `StateMachineKt$makeSauce$1` and a `tableswitch` with the cases 0 to 2.")

# ------------------------------------------------------------------ part 4
K_WRAP1 = """suspend fun BakerySdk.orderAwait(bread: String): String = suspendCoroutine { cont ->
    order(bread) { ticket -> cont.resume(ticket) }   // the callback resumes the coroutine
}"""
J_WRAP1 = """// Java equivalent: complete a CompletableFuture from the callback
static CompletableFuture<String> orderAsync(BakerySdk bakery, String bread) {
    CompletableFuture<String> result = new CompletableFuture<>();
    bakery.order(bread, result::complete);           // the callback completes the future
    return result;
}"""

S3 = f"""Wrap a callback API with `suspendCoroutine`. It pauses the coroutine and gives you its continuation, and your callback calls `resume`.

A callback is a function that you give to a library, and the library calls it later with the answer. `BakerySdk` is such a library. Its `order` function returns at once. One second later, the library calls your callback with a ticket, on its own thread.

{pair(K_WRAP1, J_WRAP1)}

The caller writes `val ticket = bakery.orderAwait("sourdough")`, the same as a usual call. With a limit of 2,000 ms for the caller, `CallbackBridge` printed on the test Mac:

```text
  got ticket 17: one sourdough
withTimeout(2000) returned after 1012 ms
```

Three runs took 1,012 to 1,027 ms: the one second of the bakery.

Who calls `resumeWith`? For `delay`, a timer of the library calls it. For a callback API, your wrapper calls it. `cont.resume(value)` is a short form of `resumeWith` with a value. `cont.resumeWithException(error)` gives an error, and then the paused call throws that error in the coroutine.

A wrapper has two rules:

- Resume exactly one time. In a test on the test Mac, a second `resume` threw `IllegalStateException: Already resumed`.
- Resume on each path, also on the error path. If no code calls `resume`, the coroutine waits with no end.

A test showed the second rule. The callback printed the ticket and did not call `resume`. The program did not end, and the test stopped it after 9 seconds. The limit of 2,000 ms for the caller did not end the wait.

Why did the limit not help? A coroutine that is paused in `suspendCoroutine` cannot react to a cancel. The fix is a different function, and it comes after the box.

Next action: run the box below with a limit of 2,000 ms, and read the ticket."""

rows_w = [("call", "order(bread, callback)"), ("note", "the coroutine is paused, and it holds no thread"),
          ("signal", "callback(ticket) calls cont.resume(ticket)")]
rows_p = [("call", "order(bread, callback)"), ("note", "paused: it holds no thread"),
          ("signal", "callback: cont.resume(ticket)")]
aria3 = ("Sequence between your coroutine and the bakery library. The coroutine calls order with a callback. Then the coroutine "
         "is paused, and it holds no thread. One second later, the library calls the callback with the ticket, and the "
         "callback calls resume. The coroutine goes on.")
FIG3 = figure("The coroutine is paused until the callback of the library calls resume",
              "The calls between `orderAwait` and `BakerySdk`, from top to bottom in time. The dashed line is the answer.",
              seq(True, "orderAwait (your code)", "BakerySdk (the library)", rows_w, aria3),
              seq(False, "orderAwait", "BakerySdk", rows_p, aria3),
              "In `CallbackBridge`, the answer comes after one second, on the thread `bakery-sdk` of the library.")

# ------------------------------------------------------------------ part 5
K_WRAP2 = """suspend fun BakerySdk.orderAwait(bread: String): String =
    suspendCancellableCoroutine { cont ->
        val cancel = order(bread) { ticket -> cont.resume(ticket) }   // 1. order; resume in the callback
        cont.invokeOnCancellation { cancel() }                         // 2. after a cancel: tell the bakery
    }"""
J_WRAP2 = """// Java equivalent: when the future ends with an error (a timeout or a cancel), tell the bakery
static CompletableFuture<String> orderAsync(BakerySdk bakery, String bread) {
    CompletableFuture<String> result = new CompletableFuture<>();
    Runnable cancel = bakery.order(bread, result::complete);             // 1. order; complete in the callback
    result.whenComplete((v, e) -> { if (e != null) cancel.run(); });     // 2. after an error: tell the bakery
    return result;
}"""

S4 = f"""Use `suspendCancellableCoroutine` for each callback wrapper, and pass the cancel to the library in `invokeOnCancellation`. To cancel a coroutine is to ask it to stop.

`withTimeout(100)` cancels its block after 100 ms. With no argument, `CallbackBridge` gives the caller this limit, and the bakery needs one second. With the `suspendCoroutine` wrapper, three runs on the test Mac printed lines such as:

```text
  timed out
withTimeout(100) returned after 1016 ms
```

The limit was 100 ms, and the call returned after 1,016 to 1,019 ms. The coroutine stayed paused until the bakery called back. The bakery got no message, so it made bread that nobody wanted.

The cancellable wrapper has two changes:

{pair(K_WRAP2, J_WRAP2)}

`order` returns a function that cancels the order. The wrapper keeps that function and calls it in `invokeOnCancellation`. With this wrapper, three runs took 104 to 114 ms:

```text
  bakery: order for sourdough cancelled
  timed out
withTimeout(100) returned after 114 ms
```

What about a callback that comes after the cancel? The coroutine ignores it. In a test with no `invokeOnCancellation`, the bakery called back one second later, and the late `resume` threw no exception. The API documentation of `suspendCancellableCoroutine` names this rule the prompt cancellation guarantee: a cancelled coroutine does not go on with a value.

A late value can be a thing that you must give back, such as an open file. Then use the `resume` overload with a cleanup function. The library calls the cleanup function with the value that it did not deliver. The worked example below builds such a wrapper.

The limit: this tool is for a callback that fires one time. A `CompletableFuture` needs no wrapper of your own, because the library has `await()` for it.

Next action: do the box below, and compare the two times."""

rows4 = [("suspendCoroutine", 1016, "1,016 ms", "sky"), ("suspendCancellableCoroutine", 114, "114 ms", "mint")]
aria4 = ("Bars: with a limit of 100 milliseconds, the call returned after 1,016 milliseconds with the suspendCoroutine wrapper, "
         "and after 114 milliseconds with the suspendCancellableCoroutine wrapper.")
FIG4 = figure("With a limit of 100 ms, the plain wrapper returned after 1,016 ms",
              "The time until `withTimeout(100)` returned, for each wrapper of the bakery library. The dashed mark is the limit: 100 ms.",
              bars(rows4, 1100, aria4, accent=0, ref=(100, "the limit: 100 ms")),
              pbars(rows4, 1100, aria4, 0, (100, "the limit: 100 ms")),
              "One run of each wrapper on the test Mac. Three runs: 1,016 to 1,019 ms, and 104 to 114 ms. The bakery answers after 1,000 ms.")

# ------------------------------------------------------------------ the record
JAVAP = ("javap -p coroutines/build/classes/kotlin/demo/workbench/coroutines/l01/StateMachineKt.class\n\n"
         "javap -p 'coroutines/build/classes/kotlin/demo/workbench/coroutines/l01/StateMachineKt$makeSauce$1.class'\n\n"
         "javap -c -p coroutines/build/classes/kotlin/demo/workbench/coroutines/l01/StateMachineKt.class | grep -A4 tableswitch\n")

L = {
 "id": "co-01",
 "format": 2,
 "title": "Suspend functions from zero",
 "minutes": 65,
 "goal": "By the end, you can say what `suspend` does to a function and what it does not do. You can read the state machine of a suspend function, and wrap a callback API in a suspend function that a cancel can reach.",
 "before": [
  {"id": "conc-01", "idea": "A thread is one path of work in a program, with its own stack for its method calls."},
  {"id": "exec-06", "idea": "A `CompletableFuture` holds a result that comes later, and a callback can complete it."},
  {"id": "vt-02", "idea": "A virtual thread that blocks leaves its carrier thread, and the carrier runs other virtual threads."}
 ],
 "warmup": {
  "q": "`runBlocking` runs five coroutines on one thread. Each coroutine calls `delay(200)` one time. How long does the program wait for all five?",
  "options": ["About 1,000 ms, because one thread can do only one wait at a time",
              "About 240 ms, because the five waits overlap",
              "About 240 ms, but only because `runBlocking` starts four more threads",
              "It never ends, because the only thread waits for itself"],
  "answer": 1,
  "why": "On the test Mac, three runs of `SleepVsDelay` took 238 to 240 ms, and each coroutine printed the thread `main`. `delay` pauses the coroutine and frees the thread, so the five waits run at the same time. With `Thread.sleep(200)`, the same program took 1,054 to 1,072 ms. Your times will be different."
 },
 "sections": [
  {"h": "`delay` frees the thread, and `Thread.sleep` holds it", "body": S0, "figure": FIG0,
   "try": {"title": "Five pots on one thread", "minutes": 4,
    "steps": ["Read `SleepVsDelay.kt`, and write the time that you expect for five waits of 200 ms.",
              "Run the command of the box from the `labs` folder.",
              "Add `-Pargs=sleep` to the command, and run it again.",
              "Change `repeat(5)` to `repeat(100_000)`, and delete the `println` line in `launch`. Run the demo with no argument."],
    "code": demo("SleepVsDelay"),
    "expect": "With `delay`, the run takes a little more than 200 ms: 238 to 240 ms in three runs on the test Mac. With `sleep`, it took 1,054 to 1,072 ms. With 100,000 pots and `delay`, it took 356 to 419 ms. The last line still says `5 pots`, because that text is fixed. The Java twin uses a timer callback in the place of `delay`: 215 to 219 ms, and 1,036 to 1,044 ms with `sleep`. Your times will be different."}},
  {"h": "`suspend` chooses no thread", "body": S1, "figure": FIG1,
   "try": {"title": "See the dishes change threads", "minutes": 3,
    "steps": ["Read `WhichThread.kt`, and write the thread that you expect for `scaleRecipe`.",
              "Run the command of the box, and read the four `dish` lines.",
              "Run it two more times, and compare the sequences of threads."],
    "code": demo("WhichThread"),
    "expect": "`scaleRecipe` runs on `main`. Each dish shows a sequence such as `worker-3 -> worker-1 -> worker-4 -> worker-3`, and the sequences change between runs. The Java twin shows the same for virtual threads: after each `Thread.sleep`, a different carrier thread can go on. One line of its run on the test Mac: `dish 1 ran on worker-2 -> worker-3 -> worker-6 -> worker-4`."}},
  {"h": "The compiler makes a state machine", "body": S2, "figure": FIG2,
   "refs": [{"title": "KEEP: the design of Kotlin coroutines (continuations and state machines)", "url": "https://github.com/Kotlin/KEEP/blob/master/proposals/coroutines.md", "kind": "read"}],
   "try": {"title": "Read the state machine with javap", "minutes": 5,
    "steps": ["Run `" + run("StateMachineKt") + "` one time from the `labs` folder, so that Gradle compiles the demo.",
              "Run the first `javap` command of the box, and find the `Continuation` parameter of `makeSauce`.",
              "Run the second command, and find `label` and the two `L$` fields.",
              "Run the third command. It prints one `tableswitch` for each suspend function: write the cases of the last one."],
    "code": {"lang": "bash", "title": "javap", "src": JAVAP},
    "expect": "The demo prints `sauce from golden onions`. `makeSauce`, `fryOnions` and `simmer` each have a `Continuation` parameter and return `java.lang.Object`. The class `StateMachineKt$makeSauce$1` has the fields `L$0`, `L$1`, `result` and `int label`. The first two `tableswitch` lines say `0 to 1`: `fryOnions` and `simmer` pause one time each. The last one, of `makeSauce`, says `0 to 2`: three states for two suspension points."}},
  {"h": "A callback resumes the coroutine", "body": S3, "figure": FIG3,
   "try": {"title": "Order bread, then lose the resume", "minutes": 5,
    "steps": ["Read `CallbackBridge.kt`, and find the line that resumes the coroutine.",
              "Add `-Pargs=2000` to the command of the box, and run it. The caller now allows 2,000 ms.",
              "In `orderAwait`, replace `cont.resume(ticket)` with `println(\"  callback: $ticket\")`. Run the same command.",
              "Stop the program with Ctrl+C, and undo the change."],
    "code": demo("CallbackBridge"),
    "expect": "The first run prints `got ticket 17: one sourdough` after about one second: 1,012 to 1,027 ms in three runs on the test Mac. After the change, the program prints `callback: ticket 17: one sourdough` and then nothing more. It does not end: no code resumes the coroutine, and the limit of 2,000 ms cannot end the wait. In a test, the program still ran after 9 seconds."}},
  {"h": "A cancel must reach the wait", "body": S4, "figure": FIG4,
   "refs": [{"title": "suspendCancellableCoroutine (kotlinx.coroutines API)", "url": "https://kotlinlang.org/api/kotlinx.coroutines/kotlinx-coroutines-core/kotlinx.coroutines/suspend-cancellable-coroutine.html", "kind": "docs"}],
   "try": {"title": "Make the limit reach the bakery", "minutes": 5,
    "steps": ["Run the command of the box with no argument, and write the time. The caller allows 100 ms.",
              "In `orderAwait`, change `suspendCoroutine` to `suspendCancellableCoroutine`, and import `kotlinx.coroutines.suspendCancellableCoroutine`.",
              "Keep the function that `order` returns: `val cancel = order(bread) { ticket -> cont.resume(ticket) }`. Add `cont.invokeOnCancellation { cancel() }` after that line.",
              "Run the demo again, and compare the two times."],
    "code": demo("CallbackBridge"),
    "expect": "Before the change: `timed out`, and the call returns after about 1,000 ms (1,016 to 1,019 ms on the test Mac). After the change: `bakery: order for sourdough cancelled`, then `timed out`, and the call returns after 104 to 114 ms. The Java twin returns after 107 to 111 ms with no change, because `orTimeout` completes the future. The bakery gets the cancel only after you add `result.whenComplete((v, e) -> { if (e != null) cancel.run(); });` before `return result;`. Your times will be different."}}
 ],
 "analogy": "A cook makes a large dinner alone. She puts the soup on the stove, puts a bookmark in the recipe at that step, and sets a kitchen timer. Then she starts the salad. When the timer rings, she opens the book at the bookmark and goes on. The cook is the thread, the bookmark is the continuation, and the pot is the coroutine.\n\n`Thread.sleep` is a cook who stands at the pot for twenty minutes. The picture breaks at the timer: a real cook hears it and goes back. A paused coroutine does nothing until some code calls `resumeWith`.",
 "in_your_world": "You meet suspend functions in each Kotlin service that calls a slow system: a database, a second service, a file store. A client library with suspend functions pauses your coroutine during the wait, and a few threads can serve many requests. A library that blocks, such as a JDBC database driver, holds the thread also inside a `suspend fun`. An older Java library with callbacks needs a wrapper of your own, and that wrapper must pass the cancel to the library. Search your Kotlin code for `Thread.sleep` and for blocking calls in suspend functions.",
 "mistake": "The usual mistake is to write `suspend` in front of a function that blocks, and to think that the thread is now free. The modifier moves nothing: the function still holds the thread of its caller for the full call. The bug shows under load, when all threads of the dispatcher wait in blocking calls and new coroutines do not start. Replace `Thread.sleep` with `delay`. For a blocking library call, use a suspend API of the library. If the library has none, move the call to a thread pool for blocking work, as the lesson on dispatchers shows.",
 "compare": {
  "title": "Two waits in sequence: CompletableFuture and suspend",
  "java": {"title": "Sauce.java", "src": "CompletableFuture<String> makeSauce(String onions) {\n    return kitchen.fryOnions(onions)                  // CompletableFuture<String>\n        .thenCompose(base -> kitchen.simmer(base))    // CompletableFuture<String>\n        .orTimeout(2, TimeUnit.SECONDS);\n}"},
  "kotlin": {"title": "Sauce.kt", "src": "suspend fun makeSauce(onions: String): String = withTimeout(2.seconds) {\n    val base = kitchen.fryOnions(onions)   // suspend fun\n    kitchen.simmer(base)                   // suspend fun\n}"},
  "note": "The two versions hold no thread during the waits. The Java version says \"then\" with callbacks: `thenCompose` registers a function that runs later, and an error arrives in a `CompletionException`. The Kotlin version reads the same as blocking code, with local variables, `try` and `catch`, and loops. The compiler builds the state machine for you.\n\nThe two versions also end a wait in different ways. `orTimeout` completes the future with an error, and the code that feeds the future gets a message only through a hook such as `whenComplete`. `withTimeout` cancels the coroutine, and the cancel reaches each wait that is cancellable."
 },
 "worked": {
  "title": "Wrap a library that lends pots, and lose no pot",
  "steps": [
   {"say": "A kitchen for the neighbourhood lends large pots. The `borrow` function of its library returns a `Ticket` at once, and calls you back later with a pot or with an error. Each pot must go back to the shelf: that is the job of `close()`. The goal is `suspend fun PotLender.borrowAwait(): Pot`.",
    "code": "class Pot(val id: Int) : AutoCloseable { override fun close() { /* back to the shelf */ } }\nfun interface Ticket { fun cancel() }\ninterface PotLender {\n    fun borrow(onReady: (Pot?, Throwable?) -> Unit): Ticket\n}", "lang": "kotlin",
    "alt_code": "// Java equivalent: the same library\nfinal class Pot implements AutoCloseable {\n    @Override public void close() { /* back to the shelf */ }\n}\ninterface Ticket { void cancel(); }\ninterface PotLender {\n    Ticket borrow(BiConsumer<Pot, Throwable> onReady);\n}", "alt_lang": "java"},
   {"say": "Ask for the pot in `suspendCancellableCoroutine`, and resume exactly one time in the callback: with a value, or with an exception.",
    "code": "suspend fun PotLender.borrowAwait(): Pot = suspendCancellableCoroutine { cont ->\n    // 1. ask for a pot; the library calls back on its own thread\n    val ticket = borrow { pot, error ->\n        // 2. resume exactly one time, with a value or an error\n        if (error != null) cont.resumeWithException(error)\n        else cont.resume(pot!!)\n    }\n}", "lang": "kotlin",
    "alt_code": "// Java equivalent: complete a CompletableFuture in the callback\nstatic CompletableFuture<Pot> borrowAsync(PotLender lender) {\n    CompletableFuture<Pot> result = new CompletableFuture<>();\n    // 1. ask for a pot; the library calls back on its own thread\n    Ticket ticket = lender.borrow((pot, error) -> {\n        // 2. complete exactly one time, with a value or an error\n        if (error != null) result.completeExceptionally(error);\n        else result.complete(pot);\n    });\n    return result;\n}", "alt_lang": "java"},
   {"say": "If the caller stops, cancel the ticket. `invokeOnCancellation` runs when a cancel comes while the coroutine is paused here.",
    "code": "    // 3. the caller stopped: cancel the ticket\n    cont.invokeOnCancellation { ticket.cancel() }", "lang": "kotlin",
    "alt_code": "    // 3. the caller stopped (it cancelled the future): cancel the ticket\n    result.whenComplete((p, e) -> { if (result.isCancelled()) ticket.cancel(); });", "alt_lang": "java"},
   {"say": "One gap is left. A cancel is a request, and the library can be in the middle of its callback on a different thread. Then a pot arrives after the cancel. In a test on the test Mac with a lender that ignored the cancel, the late pot did not go back to the shelf. Use the `resume` overload with a cleanup function: the library calls it with the value that it did not deliver.",
    "code": "        else cont.resume(pot!!) { _, late, _ -> late.close() }   // 4. a late pot: give it back", "lang": "kotlin",
    "alt_code": "        // 4. a late pot: complete() returns false when the future is done, so give the pot back\n        else if (!result.complete(pot)) pot.close();", "alt_lang": "java"},
   {"say": "With the cleanup function, the same test printed that pot 7 was on the shelf again. The caller got its timeout after 100 ms in the two versions. Only the version with the cleanup function closed the late pot.", "code": "", "lang": ""}
  ]
 },
 "lab": {
  "title": "Wrap the library of the bakery, then fix a pause that blocks",
  "minutes": 15,
  "files": [f"{lab}/main/{P}/Bakery.kt", f"{lab}/main/{P}/SuspendingBakery.kt", f"{lab}/main/{P}/Backoff.kt"],
  "run": "./gradlew :coroutines:test --tests 'workbench.coroutines.l01.*'",
  "steps": [
   "Read `Bakery.kt`, the library of the bakery, and do not change it. `order` returns a `PendingOrder` at once, and later calls `onReady` or `onFailed` of your `OrderCallback`.",
   "Run the tests, and read the messages. On the test Mac, all five tests failed before the fix: four with `NotImplementedError`.",
   "Write `orderAwait` in `SuspendingBakery.kt` with `suspendCancellableCoroutine`. Resume the continuation in the two methods of an `OrderCallback` object.",
   "Add `invokeOnCancellation`, so that a cancelled caller calls `cancel()` on the `PendingOrder`. Then fix `pauseBeforeRetry` in `Backoff.kt`, so that it does not block the thread.",
   "Run the tests two times, and write the result of each run."
  ],
  "hints": [
   "`orderAwait` needs three imports: `kotlinx.coroutines.suspendCancellableCoroutine`, `kotlin.coroutines.resume` and `kotlin.coroutines.resumeWithException`.",
   "An anonymous object implements the callback: `object : OrderCallback { override fun onReady(pickup: Pickup) = cont.resume(pickup); override fun onFailed(error: Throwable) = cont.resumeWithException(error) }`.",
   "The test of `pauseBeforeRetry` runs in `runTest`, which gives `delay` a virtual clock: the clock jumps, and nothing waits. So the test expects exactly 200 on that clock."
  ],
  "done_when": "All five tests in `SuspendFunctionsTest` pass in two runs in sequence."
 },
 "drill": {
  "title": "Write a callback wrapper from memory",
  "minutes": 4,
  "prompt": "Close this page. The library of a recipe site has `fun lookup(dish: String, cb: (Recipe?, Throwable?) -> Unit): Call`, and `Call` has a `cancel()` method. Write `suspend fun RecipeSite.lookupAwait(dish: String): Recipe`. It throws each error of the library, and a cancelled caller cancels the call. Then compare your code with the answer.",
  "answer": {"lang": "kotlin", "src": "suspend fun RecipeSite.lookupAwait(dish: String): Recipe =\n    suspendCancellableCoroutine { cont ->\n        val call = lookup(dish) { recipe, error ->\n            if (error != null) cont.resumeWithException(error)\n            else cont.resume(recipe!!)\n        }\n        cont.invokeOnCancellation { call.cancel() }\n    }",
             "alt": {"lang": "java", "title": "Java equivalent", "src": "// Java equivalent: a CompletableFuture that cancels the call when the caller cancels the future\nstatic CompletableFuture<Recipe> lookupAsync(RecipeSite site, String dish) {\n    CompletableFuture<Recipe> result = new CompletableFuture<>();\n    Call call = site.lookup(dish, (recipe, error) -> {\n        if (error != null) result.completeExceptionally(error);\n        else result.complete(recipe);\n    });\n    result.whenComplete((v, e) -> { if (result.isCancelled()) call.cancel(); });\n    return result;\n}"}}
 },
 "recap": [
  "`delay` pauses the coroutine and frees the thread. `Thread.sleep` holds the thread, and each coroutine that needs that thread waits.",
  "`suspend` lets a function pause, and it chooses no thread. After a pause, a different thread can go on, so a `ThreadLocal` does not follow the coroutine.",
  "The compiler adds a `Continuation` parameter and makes a state machine: one object with a `label` for the next state.",
  "A paused coroutine waits until some code calls `resumeWith`. A callback wrapper resumes exactly one time, on each path.",
  "`suspendCancellableCoroutine` lets a cancel end the wait, and `invokeOnCancellation` passes the cancel to the library."
 ],
 "quiz": [
  {"q": "This code runs on one thread: `runBlocking { repeat(3) { launch { Thread.sleep(100) } } }`. About how long does it take?",
   "options": ["About 100 ms, because the three coroutines wait at the same time", "About 300 ms, because each sleep holds the only thread", "About 0 ms, because `launch` returns at once", "It does not compile, because a coroutine cannot call `Thread.sleep`"],
   "answer": 1,
   "why": "`Thread.sleep` blocks the thread, and `runBlocking` gives the three coroutines one thread. So the three sleeps run one after the other. On the test Mac, five sleeps of 200 ms took 1,054 to 1,072 ms, and five calls of `delay(200)` took 238 to 240 ms."},
  {"q": "`suspend fun scaleRecipe(gramsForFour: List<Int>, guests: Int): Int` is a calculation with no suspension point. A coroutine on the thread `worker-2` calls it. Which thread runs the calculation?",
   "options": ["`worker-2`, the thread of the caller", "A thread of `Dispatchers.IO`", "A new background thread for each call", "The thread `main`, where the program started"],
   "answer": 0,
   "why": "A suspend function with no suspension point is usual code on the thread of its caller. `suspend` moves no work. In `WhichThread`, the caller ran on `main`, and so `scaleRecipe` ran on `main`."},
  {"q": "How does Java code see `suspend fun stockOf(item: String): Int`?",
   "options": ["`int stockOf(String item)`", "`CompletableFuture<Integer> stockOf(String item)`", "`Object stockOf(String item, Continuation<? super Integer> c)`", "`void stockOf(String item, Consumer<Integer> callback)`"],
   "answer": 2,
   "why": "The compiler adds a `Continuation` as the last parameter and changes the return type to `Object`. The return value is the result or the marker `COROUTINE_SUSPENDED`. `javap` showed this form for `makeSauce` on the test Mac."},
  {"q": "A wrapper uses `suspendCoroutine`. The caller runs `withTimeout(200) { library.callAwait() }`, and the library answers after 3 seconds. When does `withTimeout` return?",
   "options": ["After 200 ms, and the library call is cancelled", "After 200 ms, and the library call goes on", "It never returns", "After 3 seconds, and the library gets no cancel"],
   "answer": 3,
   "why": "A coroutine that is paused in `suspendCoroutine` cannot react to a cancel, so it waits for the callback. On the test Mac, a limit of 100 ms on a bakery that answers after one second returned after 1,016 to 1,019 ms. With `suspendCancellableCoroutine`, it returned after 104 to 114 ms."},
  {"q": "A virtual thread calls `Thread.sleep(200)`. What does its carrier thread do during the 200 ms?",
   "options": ["It is blocked for the full 200 ms", "It runs other virtual threads", "It ends, and the JVM makes a new carrier", "It throws, because a virtual thread cannot sleep"],
   "answer": 1,
   "why": "A virtual thread that blocks in `sleep` leaves its carrier, and the carrier runs other virtual threads. The idea is the same as a coroutine that pauses. The JVM does it for a blocking call, and the Kotlin compiler does it for a call to a suspend function.",
   "from": "vt-02"}
 ],
 "flashcards": [
  {"front": "Does `suspend` run a function on a background thread?", "back": "No. It only lets the function pause. The dispatcher chooses the thread, and a suspend function with no suspension point runs on the thread of its caller."},
  {"front": "In a coroutine, what is the difference between `delay(200)` and `Thread.sleep(200)`?", "back": "`delay` pauses the coroutine and frees the thread. `Thread.sleep` blocks the thread, so each coroutine that needs that thread waits."},
  {"front": "What does the compiler add to the signature of a suspend function?", "back": "A `Continuation<T>` as the last parameter. The return type changes to `Any?` (`Object` in Java)."},
  {"front": "What does a compiled suspend function return when it pauses?", "back": "The marker `COROUTINE_SUSPENDED`. The result comes later, through `resumeWith` of the continuation."},
  {"front": "Which object keeps the place of a paused suspend function?", "back": "One state machine object for each call, on the heap. Its `int label` is the number of the next state, and its `L$` fields are places for local variables."},
  {"front": "Why `suspendCancellableCoroutine` and not `suspendCoroutine` for a callback wrapper?", "back": "Only the cancellable one reacts to a cancel: the wait ends at once, and `invokeOnCancellation` runs, where you cancel the library call."},
  {"front": "A callback fires after its coroutine was cancelled. What does `cont.resume(value)` do?", "back": "Nothing: the coroutine ignores the value, and no exception comes. If the value must be closed, use `cont.resume(value) { _, v, _ -> v.close() }`."}
 ],
 "terms": [
  {"term": "Coroutine", "plain": "One piece of work that can pause and go on later. During a pause, it holds no thread."},
  {"term": "Suspend function", "plain": "A function with the `suspend` modifier. It can pause at a suspension point, and only a coroutine or a suspend function can call it."},
  {"term": "Suspension point", "plain": "A call to a suspend function: a place where the caller can pause."},
  {"term": "Continuation", "plain": "The object that can go on with a paused coroutine. Some code calls its `resumeWith` method with the result."},
  {"term": "COROUTINE_SUSPENDED", "plain": "The marker that a compiled suspend function returns when it pauses."},
  {"term": "State machine", "plain": "Code that keeps a number for its next step. The compiler makes one from each suspend function."},
  {"term": "Dispatcher", "plain": "The part of the coroutine library that decides which thread runs a coroutine."},
  {"term": "Callback", "plain": "A function that you give to a library. The library calls it later with the answer."}
 ],
 "explain_back": {
  "prompt": "A friend says: \"I wrote `suspend` in front of our `loadRecipes` function, so it does not block the thread now.\" The function calls a database driver that blocks until the database answers. Explain what `suspend` changed, and what you do in its place.",
  "answer": "`suspend` only lets the function pause at a suspension point, and the compiler adds a continuation parameter for that. It moves no code to a different thread. The database call blocks and is no suspension point, so the function never pauses: it holds the thread of its caller for the full query. To free that thread, use a driver with suspend functions, or wrap a callback API of the driver with `suspendCancellableCoroutine`. A third way is to move the blocking call to a thread pool for blocking work, as the lesson on dispatchers shows."
 },
 "deeper": {
  "minutes": 10,
  "body": "Kotlin coroutines and Java virtual threads keep a paused piece of work in two different places.\n\nA Kotlin continuation is stackless. The compiler makes a state machine from each suspend function. A paused coroutine is a chain of state objects: one for each suspend function that is in progress. This is why `suspend` is a part of the type of a function. Each function between the coroutine and the wait must be compiled in this form, or its state has no place. The [design document of Kotlin coroutines](https://github.com/Kotlin/KEEP/blob/master/proposals/coroutines.md) describes the state machine in its section on implementation details.\n\nThe compiler keeps a local variable across a pause only when the code reads the variable after the pause. `makeSauce` does not read `onions` after `fryOnions`. In the bytecode of Kotlin 2.4.21 on the test Mac, the function stores the result of `SpillingKt.nullOutSpilledVariable` in `L$0`, and that method returns `null`. So the state object does not keep a value that no code needs.\n\nA virtual thread has a continuation with a stack, inside the JVM. When a virtual thread blocks, the JVM moves its stack frames to the heap, and the carrier thread is free. Each blocking call of the JDK can pause it, with no change to the code and no modifier. [JEP 444](https://openjdk.org/jeps/444) describes this design.\n\nEach design has a price. A coroutine pauses only at a call that you can see in the code, and each caller needs the `suspend` modifier. A virtual thread pauses at each blocking call of the JDK, so old code needs no change, and the code does not show the pauses."
 },
 "sources": [
  {"title": "Coroutines basics (Kotlin documentation)", "url": "https://kotlinlang.org/docs/coroutines-basics.html"},
  {"title": "KEEP: the design document of Kotlin coroutines", "url": "https://github.com/Kotlin/KEEP/blob/master/proposals/coroutines.md"},
  {"title": "suspendCancellableCoroutine (kotlinx.coroutines API)", "url": "https://kotlinlang.org/api/kotlinx.coroutines/kotlinx-coroutines-core/kotlinx.coroutines/suspend-cancellable-coroutine.html"},
  {"title": "JEP 444: Virtual Threads", "url": "https://openjdk.org/jeps/444"}
 ]
}
# the stage: the lesson in five steps, at the top of the page (brief/gen/co01_stage.py)
from co01_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/co-01.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
