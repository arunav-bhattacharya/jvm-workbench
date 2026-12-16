"""Lesson vt-05, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/vt05.py

Each number in this lesson comes from a run on the test Mac (Apple M2 Max, 12 cores, macOS 27.0.1,
OpenJDK 25.0.5, and OpenJDK 21.0.13 where the text names JDK 21). The runs are listed in
brief/retrofit/vt-05.md. The facts about JDK 26, 27 and 28 come from JEP 525, JEP 533 and JEP 543.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, sequence, figure

lab = "labs/vthreads/src"
P = "java/workbench/vthreads/l05"
K = "kotlin/workbench/vthreads/l05"
PV = "labs/vthreads/preview"
read = lambda p: (ROOT / p).read_text()
demo = lambda name: f"./gradlew :vthreads:demo -Pmain=workbench.vthreads.l05.{name}"
def kt(name):
    """The Kotlin twin of a Java demo: Foo.kt with a top-level main, class FooKt."""
    return {"lang": "kotlin", "title": f"{name}.kt", "src": read(f"{lab}/demo/{K}/{name}.kt"),
            "run": demo(f"{name}Kt"), "file": f"{lab}/demo/{K}/{name}.kt"}
def jv(name):
    return {"lang": "java", "title": f"{name}.java", "src": read(f"{lab}/demo/{P}/{name}.java"),
            "run": demo(name), "file": f"{lab}/demo/{P}/{name}.java", "alt": kt(name)}
def preview(name, java_run, jar, flags):
    """A single-file program for JDK 25 that Gradle does not compile, and its Kotlin twin."""
    return {"lang": "java", "title": f"{name}.java", "src": read(f"{PV}/{name}.java"), "run": java_run, "file": f"{PV}/{name}.java",
            "alt": {"lang": "kotlin", "title": f"{name}.kt", "src": read(f"{PV}/{name}.kt"), "file": f"{PV}/{name}.kt",
                    "run": f"kotlinc vthreads/preview/{name}.kt -include-runtime -d vthreads/build/{jar} && java {flags}-jar vthreads/build/{jar}"}}
def pair(java, kotlin):
    """A Java fence and its Kotlin twin, side by side, as the validator expects."""
    return f"```java\n{java}\n```\n\n```kotlin\n{kotlin}\n```"

RUN_SCOPE = "java --enable-preview --source 25 vthreads/preview/ScopeDemo.java"

# ------------------------------------------------------------------ part 1
FANOUT = pair("""try (ExecutorService perTask = Executors.newVirtualThreadPerTaskExecutor()) {
    Future<Approval> bank = perTask.submit(() -> theBank.approve(order));    // 2 s today
    Future<Stock> stock = perTask.submit(() -> stockService.check(order));   // fails after 100 ms
    return new Receipt(stock.get(), bank.get());
}""",
"""Executors.newVirtualThreadPerTaskExecutor().use { perTask ->
    val bank = perTask.submit(Callable { theBank.approve(order) })     // 2 s today
    val stock = perTask.submit(Callable { stockService.check(order) }) // fails after 100 ms
    Receipt(stock.get(), bank.get())
}""")

S0 = f"""An executor fan-out waits for each task, and it cancels none. So a failed checkout waits for its slowest call, or leaves that call behind.

A checkout asks two services at the same time. The stock service says if the items are in the warehouse, and the bank approves the payment. Each call is a subtask: a part of a larger job that runs on its own thread.

{FANOUT}

In `LeakDemo`, the stock service fails after 100 ms with the message "sold out", and the bank takes 2 seconds. After the stock failure, the answer of the bank has no use. Version A is the code above. Version B keeps one executor in a field, for all checkouts. On the test Mac, one run printed:

```text
A: an executor per checkout, closed by try-with-resources
  2,018 ms  bank: answered, but nobody needs the answer
  2,029 ms  checkout failed: stock service: sold out
B: one shared executor
    103 ms  checkout failed: stock service: sold out
  2,004 ms  bank: answered, but nobody needs the answer
```

In three runs, version A failed after 2,025 to 2,030 ms. Version B failed after 103 to 111 ms, and its bank call ended after 2,004 to 2,009 ms.

Why is A slow? `stock.get()` throws after 100 ms. Then the `try` block ends, and `close()` waits for the bank task. Nothing told the bank task to stop.

In B, nothing waits. The checkout fails fast, and the bank call runs for 1.9 more seconds for a checkout that is gone. During that time, the call holds a connection.

Three things are missing in the two versions:

- A failure cancels nothing. You must call `cancel(true)` on each other future, on each error path.
- The life of a subtask is not tied to the code. In B, the method returns while its thread still runs.
- The data of the order does not follow the work. In a test, a `ThreadLocal` that the checkout set was `null` in a subtask.

Next action: run the box below, and guess when each version fails."""

rows0 = [("A: the checkout fails", 2029, "2,029 ms", "sky"), ("A: the bank call ends", 2018, "2,018 ms", "sky"),
         ("B: the checkout fails", 103, "103 ms", "sky"), ("B: the bank call ends", 2004, "2,004 ms", "sky")]
aria0 = ("Bars: the stock check fails after 100 milliseconds. In version A, the bank call ends after 2,018 milliseconds and the "
         "checkout fails after 2,029. In version B, the checkout fails after 103 milliseconds and the bank call ends after 2,004.")
FIG0 = figure("The stock check failed after 100 ms, and the bank call still ran for 2 seconds in each version",
              "Time from the start of the checkout. A has one executor for each checkout, in a `try` block. B has one shared executor.",
              bars(rows0, 2029, aria0, accent=0, ref=(100, "the stock check fails: 100 ms")),
              bars(rows0, 2029, aria0, accent=0, wide=False),
              "One run of `LeakDemo` on the test Mac. In three runs, A failed after 2,025 to 2,030 ms, and B failed after 103 to 111 ms.")

# ------------------------------------------------------------------ part 2
SCOPE = pair("""try (var scope = new FailFastScope()) {
    Supplier<Approval> bank = scope.fork(() -> theBank.approve(order));
    Supplier<Stock> stock = scope.fork(() -> stockService.check(order));
    scope.join();                                    // waits, or throws the first failure
    return new Receipt(stock.get(), bank.get());
}                                                    // close(): no subtask still runs""",
"""FailFastScope().use { scope ->
    val bank = scope.fork { theBank.approve(order) }
    val stock = scope.fork { stockService.check(order) }
    scope.join()                                     // waits, or throws the first failure
    Receipt(stock.get(), bank.get())
}                                                    // close(): no subtask still runs""")

S1 = f"""Open a scope, fork the subtasks in it, and call `join()`. A scope is an object that starts subtasks and owns them. When its block ends, no subtask of the scope still runs.

{SCOPE}

A scope does four things:

- `fork` starts a subtask on a new virtual thread, and returns a handle for its result.
- `join` waits for all subtasks, or for the first failure.
- Fail fast: the first failure cancels the other subtasks, and `join` throws that failure.
- `close` waits until each thread of the scope ended.

`FailFastScope` is the class that you write in the lab. With the lab solution, the checkout of `LeakDemo` gave these lines on the test Mac:

```text
    111 ms  bank: interrupted, stopped early
    123 ms  join() threw: stock service: sold out
    123 ms  close() returned
```

Three runs ended after 123 to 127 ms. Version A of the executor code took 2,029 ms for the same failure.

What does "cancel" mean? The scope interrupts the thread of each other subtask. An interrupt wakes a thread that waits, with an `InterruptedException`. The bank subtask waited in a call, so it stopped at once.

The rule of the block has a name: structured concurrency. A subtask cannot live longer than the block of code that started it. A local variable has the same rule: it cannot live longer than its method.

The limit: an interrupt is a request. It stops a thread that waits in `sleep`, a network read, a lock or a queue. It does not stop a loop that calculates and never reads the interrupt flag. `close()` waits for that loop too.

Next action: do the box below, and write the two times before you read the result."""

LABEL1 = ("Three parties: the bank subtask, the checkout with its scope, and the stock subtask. The scope forks the bank subtask and "
          "the stock subtask. After 100 milliseconds the stock subtask fails and tells the scope. The scope interrupts the bank "
          "subtask, and the bank subtask stops at 111 milliseconds. At 123 milliseconds join throws the stock failure and close returns.")
PARTIES1 = [(("Bank subtask", "Bank call"), "mint"), (("Checkout with scope", "Scope"), "sky"), (("Stock subtask", "Stock call"), "mint")]
ROWS1 = [("call", 1, 0, "fork"), ("call", 1, 2, "fork"),
         ("reply", 2, 1, ("fails after 100 ms", "fails: 100 ms")),
         ("call*", 1, 0, "interrupt"),
         ("note", 0, "stops at 111 ms", "stone"),
         ("note", 1, ("join() throws: 123 ms", "join() throws"), "stone", ("close() returns: 123 ms", "close(): 123 ms"))]
FIG1 = figure("The stock failure makes the scope stop the bank call, and the block ends after 123 ms",
              "The messages of the checkout in a `FailFastScope`, from the top to the bottom. The scope starts the two subtasks, and it gets the failure first.",
              sequence(LABEL1, PARTIES1, ROWS1), sequence(LABEL1, PARTIES1, ROWS1, wide=False),
              "One run with the lab solution on the test Mac. Three runs ended after 123 to 127 ms. The bank call needs 2 s when nothing stops it. The distances are not drawn to scale.")

# ------------------------------------------------------------------ part 3
WRAP = pair("""future = executor.submit(() -> {
    try {
        return task.call();
    } catch (Throwable failure) {
        if (firstFailure.compareAndSet(null, failure)) executor.shutdownNow();   // only the first failure cancels
        throw failure;
    }
});""",
"""future = executor.submit(Callable {
    try {
        task.call()
    } catch (failure: Throwable) {
        if (firstFailure.compareAndSet(null, failure)) executor.shutdownNow()   // only the first failure cancels
        throw failure
    }
})""")

S2 = f"""To build a scope on an executor, keep only the first failure, and make `close()` wait for the threads.

The lab class has an executor that starts one virtual thread for each task. Each `fork` submits a wrapper around the task:

{WRAP}

`firstFailure` is an `AtomicReference<Throwable>`. The call `compareAndSet(null, failure)` stores the failure only if no failure is there. Why is that necessary? The subtasks that the scope interrupts fail too, with `InterruptedException`. They fail later, so they do not replace the first failure.

`shutdownNow()` interrupts each task of the executor that still runs. It also refuses new tasks, so a fork after the cancel never runs.

One different cancel looks correct and is wrong: `future.cancel(true)` on each other subtask. It interrupts the thread too. But it also marks the future as done at once, before the thread ends.

`CloseWaitsDemo` shows the result. One task waits, and its `finally` block needs 150 ms for cleanup. The demo cancels the task, and then calls `close()` on the executor. On the test Mac, it printed these lines with JDK 21.0.13, and then with JDK 25.0.5:

```text
JDK 21.0.13.0.3
future.cancel(true)  close() returned after   0 ms, cleanup done: false
shutdownNow()        close() returned after 160 ms, cleanup done: true

JDK 25.0.5.0.3
future.cancel(true)  close() returned after 156 ms, cleanup done: true
shutdownNow()        close() returned after 158 ms, cleanup done: true
```

Three runs with each JDK gave the same pattern. On JDK 21, `close()` returned while the cancelled thread still ran its cleanup. That subtask lived longer than its block. On JDK 25, the executor waited in the two cases.

`shutdownNow()` is correct on the two JDK versions, so the lab uses it.

Next action: run the box below, and guess the first line for your JDK."""

rows2 = [("JDK 21, future.cancel(true)", 0, "0 ms", "sky"), ("JDK 21, shutdownNow()", 160, "160 ms", "sky"),
         ("JDK 25, future.cancel(true)", 156, "156 ms", "sky"), ("JDK 25, shutdownNow()", 158, "158 ms", "sky")]
aria2 = ("Bars: the time before close returned, for a task with a cleanup of 150 milliseconds. With JDK 21, 0 milliseconds "
         "after future.cancel(true) and 160 after shutdownNow. With JDK 25, 156 milliseconds after future.cancel(true) and 158 "
         "after shutdownNow.")
FIG2 = figure("On JDK 21, close() returned after 0 ms when the code cancelled the future",
              "Time before `close()` of the executor returned. The cancelled task needs 150 ms for its cleanup.",
              bars(rows2, 160, aria2, accent=0, ref=(150, "cleanup: 150 ms")),
              bars(rows2, 160, aria2, accent=0, wide=False, ref=(150, "cleanup: 150 ms")),
              "One run of `CloseWaitsDemo` for each JDK on the test Mac. In the first row, the cleanup still ran after `close()` returned.")

# ------------------------------------------------------------------ part 4
JDKSCOPE = pair("""Receipt checkout(Order order) throws InterruptedException {
    try (var scope = StructuredTaskScope.open()) {          // fail on the first failure
        Subtask<Approval> bank = scope.fork(() -> theBank.approve(order));
        Subtask<Stock> stock = scope.fork(() -> stockService.check(order));
        scope.join();               // JDK 25: throws StructuredTaskScope.FailedException
        return new Receipt(stock.get(), bank.get());
    }                               // close(): cancels what still runs, and waits for it
}""",
"""fun checkout(order: Order): Receipt =
    StructuredTaskScope.open<Any>().use { scope ->            // fail on the first failure
        val bank = scope.fork(Callable { theBank.approve(order) })
        val stock = scope.fork(Callable { stockService.check(order) })
        scope.join()               // JDK 25: throws StructuredTaskScope.FailedException
        Receipt(stock.get(), bank.get())
    }                              // close(): cancels what still runs, and waits for it""")

S3 = f"""On JDK 25, use the scope of the JDK: `StructuredTaskScope`. It is a preview API, so the compiler and the JVM accept it only with the flag `--enable-preview`.

A preview API is complete, and it can still change in the next release. This is the checkout in the form of JDK 25:

{JDKSCOPE}

`ScopeDemo` is the checkout of `LeakDemo` in this form. It is a single-file program in `labs/vthreads/preview`, because the Gradle labs compile for JDK 21. On the test Mac, it printed:

```text
$ {RUN_SCOPE}
    112 ms  [order-42] bank: interrupted, stopped early
    119 ms  [order-42] checkout failed: stock service: sold out
    119 ms  [-] done: the binding has ended, and no subtask is still running
```

Three runs ended after 116 to 121 ms. The text `[order-42]` comes from a scoped value, the subject of the last part.

Without the flag, the compiler stopped with `error: StructuredTaskScope is a preview API and is disabled by default.`

The scope of the JDK checks more than the lab class. In a test, `get()` before `join()` threw `IllegalStateException: join not called`.

The API changes two more times before it is final:

- JDK 25 ([JEP 505](https://openjdk.org/jeps/505)): `open()` makes the scope, and `join()` throws `FailedException`.
- JDK 26 ([JEP 525](https://openjdk.org/jeps/525)): two joiners change. The next part names them.
- JDK 27 ([JEP 533](https://openjdk.org/jeps/533)): `join()` throws the checked `ExecutionException`.
- JDK 28 ([JEP 543](https://openjdk.org/jeps/543)): the API of JDK 27 is final, with no flag.

Articles about JDK 21 show `new StructuredTaskScope.ShutdownOnFailure()`. With JDK 25, that line did not compile: `cannot find symbol`.

So keep preview code small and in one place, and fix the JDK version of the build.

Next action: run the box below, and compare its three lines with the lines of `LeakDemo`."""

REL = (("JDK 25", "FailedException", "acc", "preview"), ("JDK 26", "two joiners change", "stone", "preview"),
       ("JDK 27", "ExecutionException", "stone", "preview"), ("JDK 28", "no change", "mint", "final"))
def releases(wide):
    label = ("Four releases. In JDK 25 the API is a preview, and join throws FailedException. In JDK 26 it is a preview, and two "
             "joiners change. In JDK 27 it is a preview, and join throws ExecutionException. In JDK 28 the API is final, with no "
             "more change.")
    if wide:
        s = Svg(700, 86, label)
        for i, (name, sub, hue, state) in enumerate(REL):
            x = 5 + i * 178
            s.text(x + 78, 16, state, "cap mute")
            s.card(x, 26, 156, 46, name, hue, sub=sub)
            if i < 3:
                s.line(x + 159, 49, x + 175, 49, "ln", head=True)
        return s.svg()
    s = Svg(340, 246, label)
    for i, (name, sub, hue, state) in enumerate(REL):
        y = 6 + i * 60
        s.card(90, y, 240, 46, name, hue, sub=sub)
        s.text(12, y + 27, state, "cap mute", "start")
        if i < 3:
            s.line(210, y + 47, 210, y + 58, "ln", head=True)
    return s.svg()

FIG3 = figure("The API of JDK 25 changes in JDK 26 and in JDK 27, and JDK 28 makes it final",
              "`StructuredTaskScope` in four releases. Each card gives the change of that release.",
              releases(True), releases(False),
              "From JEP 505, JEP 525, JEP 533 and JEP 543. Only JDK 25 ran on the test Mac for this lesson.")

# ------------------------------------------------------------------ part 5
FIRST = pair("""try (var scope = StructuredTaskScope.open(Joiner.<Price>anySuccessfulResultOrThrow(),
        cf -> cf.withTimeout(Duration.ofMillis(300)))) {
    scope.fork(() -> fastPost.price(parcel));
    scope.fork(() -> cheapPost.price(parcel));
    return scope.join();        // the first price; the scope cancels the other call
}""",
"""StructuredTaskScope.open(Joiner.anySuccessfulResultOrThrow<Price>()) { cf ->
    cf.withTimeout(Duration.ofMillis(300))
}.use { scope ->
    scope.fork(Callable { fastPost.price(parcel) })
    scope.fork(Callable { cheapPost.price(parcel) })
    scope.join()               // the first price; the scope cancels the other call
}""")

S4 = f"""Pass a joiner to `open` to change the policy of the scope. A joiner is an object that decides when `join()` returns, and what `join()` returns or throws.

JDK 25 has five ready joiners. Four of them are these:

- `awaitAllSuccessfulOrThrow()` is the default: fail fast, and `join()` returns `null`.
- `allSuccessfulOrThrow()`: fail fast, and `join()` returns the subtasks as a stream.
- `anySuccessfulResultOrThrow()`: the first success is the result, and the scope cancels the other subtasks.
- `awaitAll()`: wait for all subtasks and never throw. You read the `state()` of each subtask.

The fifth, `allUntil(predicate)`, cancels the scope when the predicate is true for a subtask, and `join()` returns the subtasks as a stream.

A second argument of `open` sets a timeout. Here a shop asks two delivery companies for a price. It takes the first answer, and it waits 300 ms at most:

{FIRST}

A test on the test Mac ran one workload with three policies. The workload was a subtask of 2,000 ms and a subtask of 100 ms, with no failure.

- The default joiner: `join()` returned after 2,007 to 2,012 ms.
- The default joiner with a timeout of 500 ms: `join()` threw `TimeoutException` after 502 to 507 ms.
- The first-success joiner: `join()` returned the fast result after 103 to 106 ms.

In the last two cases, the scope interrupted the slow subtask in the same millisecond. In each case, no subtask ran after the block.

The names are not final. JEP 525 says that JDK 26 gives `anySuccessfulResultOrThrow` the new name `anySuccessfulOrThrow`. Also in JDK 26, `allSuccessfulOrThrow` returns a list of results. JEP 533 says that JDK 27 removes `awaitAll()`.

Next action: do the box below, and guess the time of the checkout first."""

rows4 = [("Default: all must succeed", 2012, "2,012 ms", "sky"), ("Default, timeout of 500 ms", 507, "507 ms", "sky"),
         ("First success", 103, "103 ms", "sky")]
aria4 = ("Bars: the time before join returned or threw, for a subtask of 2,000 milliseconds and a subtask of 100 milliseconds. "
         "The default joiner: 2,012 milliseconds. The default joiner with a timeout of 500 milliseconds: 507. The first-success "
         "joiner: 103.")
FIG4 = figure("With the first-success joiner, join() returned after 103 ms and the slow subtask stopped",
              "Time before `join()` returned or threw. The scope has a subtask of 2,000 ms and a subtask of 100 ms, and no subtask fails.",
              bars(rows4, 2012, aria4, accent=2), bars(rows4, 2012, aria4, accent=2, wide=False),
              "One run of a test program on the test Mac, with JDK 25 and `--enable-preview`. Three runs gave 2,007 to 2,012 ms, 502 to 507 ms and 103 to 106 ms.")

# ------------------------------------------------------------------ part 6
SV = pair("""static final ScopedValue<String> CUSTOMER = ScopedValue.newInstance();

void handle(Order order) {
    ScopedValue.where(CUSTOMER, order.customer()).run(() -> checkout(order));   // bound only in run()
}

static String receiptLine(String item) {
    return item + " for " + CUSTOMER.get();     // NoSuchElementException if no binding is there
}""",
"""val CUSTOMER: ScopedValue<String> = ScopedValue.newInstance()

fun handle(order: Order) {
    ScopedValue.where(CUSTOMER, order.customer).run(Runnable { checkout(order) })   // bound only in run()
}

fun receiptLine(item: String): String =
    item + " for " + CUSTOMER.get()              // NoSuchElementException if no binding is there""")

S5 = f"""Bind the data of one request with a scoped value. Each method in the call can read the value, no code can change it, and the binding ends with the call.

The old tool for this job is a `ThreadLocal`. [JEP 506](https://openjdk.org/jeps/506) lists three problems of it:

- Any code can call `set()`, so a reader does not know where the value comes from.
- The value stays until some code calls `remove()`.
- A child thread that inherits the values gets a copy of each value.

`ScopedValueDemo` shows the second problem. A task on a pool of one thread sets the customer `ann`, and does not remove it. The next task on that thread never set a value. On the test Mac, it printed:

```text
1. next task, same pool thread: ThreadLocal=ann, ScopedValue=unbound
```

A scoped value has no `set()`. You bind a value for one call:

{SV}

`ScopedValue` is final in JDK 25, so it needs no flag. The other lines of the demo show the rules:

```text
2. inside run():   ThreadLocal=null, ScopedValue=ann
   after run():    ThreadLocal=null, ScopedValue=unbound
3. nested:         ThreadLocal=null, ScopedValue=ben
   outer again:    ThreadLocal=null, ScopedValue=ann
4. plain thread:   ThreadLocal=null, ScopedValue=unbound
```

A nested `where(...).run(...)` gives a new value for the nested call only. After that call, the outer value is back.

Which thread reads a binding? A test on the test Mac bound `order-42` and started work in three ways. A fork in a `StructuredTaskScope` read `order-42`. A task of an executor read no binding, and line 4 shows the same for a thread that you start.

JEP 506 gives the reason. The scope ends before the binding ends, so its forks can share the binding with no copy. A different thread can live longer than the binding, so it gets nothing. Pass the value as an argument there.

Next action: run the box below, and guess its six lines first."""

def seen(wide):
    label = ("One call binds the order id order-42. Three kinds of work start in that call. A fork in a StructuredTaskScope "
             "reads order-42. A task of an executor reads no binding. A thread that the code starts reads no binding.")
    kids = (("Fork in a scope", "reads order-42", "mint"), ("Executor task", "unbound", "acc"), ("Started thread", "unbound", "stone"))
    if wide:
        s = Svg(700, 150, label)
        s.card(180, 8, 340, 46, "where(ORDER_ID, \"order-42\").run(...)", "sky", cls="code", sub="the call that binds the value")
        for i, (name, sub, hue) in enumerate(kids):
            x = 20 + i * 230
            s.card(x, 96, 200, 46, name, hue, sub=sub)
            s.line(350 + (i - 1) * 110, 56, x + 100, 92, "ln", head=True)
        return s.svg()
    s = Svg(340, 232, label)
    s.card(10, 6, 320, 46, "where(ORDER_ID, \"order-42\")", "sky", cls="code", sub="the call that binds the value")
    s.line(170, 54, 170, 68, "ln", head=True)
    for i, (name, sub, hue) in enumerate(kids):
        s.card(40, 72 + i * 52, 260, 46, name, hue, sub=sub)
    return s.svg()

FIG5 = figure("A fork in a scope reads the binding, and an executor task does not",
              "One call binds `order-42`, and starts work in three ways. Each card says what that work read.",
              seen(True), seen(False),
              "A test program and `ScopedValueDemo` on the test Mac, with JDK 25. The fork needs `--enable-preview`, because `StructuredTaskScope` is a preview API.")

# ------------------------------------------------------------------ the record
L = {
 "id": "vt-05",
 "format": 2,
 "title": "Structured concurrency and scoped values",
 "minutes": 65,
 "goal": "By the end, you can say what structured concurrency guarantees, and build a fail-fast scope on a plain executor. You can read the `StructuredTaskScope` API of JDK 25, and you can replace a `ThreadLocal` for request data with a scoped value.",
 "before": [
  {"id": "vt-03", "idea": "A fan-out starts many calls at the same time on virtual threads, and `close()` of the executor waits for all tasks."},
  {"id": "exec-04", "idea": "To cancel a task is to interrupt its thread, and the code of the task must react to the interrupt."},
  {"id": "vt-04", "idea": "A `ThreadLocal` has one value for each thread, and a new virtual thread starts with no value."}
 ],
 "warmup": {
  "q": "A checkout submits two tasks to `newVirtualThreadPerTaskExecutor()` in a `try` block. The bank task takes 2 s. The stock task throws after 100 ms, and the checkout calls `stock.get()` first. When does the caller of the checkout get the exception?",
  "options": ["After about 100 ms, and the executor cancels the bank task",
              "After about 2 s",
              "After about 100 ms, and the bank task still runs",
              "Never: the executor keeps the exception"],
  "answer": 1,
  "why": "On the test Mac, the checkout failed after 2,025 to 2,030 ms. `stock.get()` throws after 100 ms, but the end of the `try` block calls `close()`, and `close()` waits for the bank task. Nothing cancels that task. With one shared executor, the checkout failed after 103 to 111 ms, and the bank task ran to its end."
 },
 "sections": [
  {"h": "A failed checkout waits for the bank, or leaves the call behind", "body": S0, "figure": FIG0,
   "try": {"title": "See the call that nobody needs", "minutes": 5,
    "steps": ["Read `LeakDemo`, and guess when each version fails.",
              "Run the command of the box from the `labs` folder.",
              "In version A, put the `return` line in a `try`. In a `catch (ExecutionException e)`, call `bank.cancel(true)`, and throw `e` again.",
              "Run the demo again, and read the two lines of version A."],
    "code": jv("LeakDemo"),
    "expect": "Before the change, A fails after about 2 s, and B fails after about 100 ms with a bank call that ends after 2 s. On the test Mac, the times were 2,025 to 2,030 ms for A and 103 to 111 ms for B. After the change, A printed `bank: interrupted, stopped early` and failed after 115 to 118 ms. The change repairs one fan-out. Each other fan-out needs the same code on each error path."}},
  {"h": "A scope owns its subtasks: fork, join, close", "body": S1, "figure": FIG1,
   "try": {"title": "Predict a scope with a loop", "minutes": 3,
    "steps": ["A `FailFastScope` has three subtasks. The stock check fails after 100 ms, and the bank call waits in a network read for 2 s.",
              "The third subtask calculates in a loop for 3 s, and never reads the interrupt flag.",
              "Write when `join()` throws, and when `close()` returns."],
    "expect": "`join()` throws after about 100 ms, with the stock failure. `close()` returns after about 3 s. In a test with the lab solution on the test Mac, `join()` threw after 130 ms and `close()` returned after 3,011 ms. The interrupt stopped the bank call after 118 ms. It did not stop the loop, and `close()` waited for each thread."}},
  {"h": "Build a scope: one first failure, and a close that waits for threads", "body": S2, "figure": FIG2,
   "try": {"title": "Does close() wait for the cleanup?", "minutes": 3,
    "steps": ["Read `CloseWaitsDemo`, and guess the two lines for your JDK.",
              "Run the command of the box from the `labs` folder.",
              "If your computer has JDK 21, run the class with its `java` command: `java -cp vthreads/build/classes/java/demo workbench.vthreads.l05.CloseWaitsDemo`."],
    "code": jv("CloseWaitsDemo"),
    "expect": "With JDK 25, the two lines show a wait of about 150 ms and `cleanup done: true`. On the test Mac, the times were 151 to 163 ms. With JDK 21, the first line was `close() returned after   0 ms, cleanup done: false` in three runs. The second line was 152 to 160 ms and `true`."}},
  {"h": "StructuredTaskScope: the scope of the JDK, a preview API in JDK 25", "body": S3, "figure": FIG3,
   "refs": [{"title": "JEP 505: Structured Concurrency (Fifth Preview)", "url": "https://openjdk.org/jeps/505", "kind": "read"},
            {"title": "JEP 543: Structured Concurrency", "url": "https://openjdk.org/jeps/543", "kind": "read"}],
   "try": {"title": "Run the scope of JDK 25", "minutes": 4,
    "steps": ["Run `java -version`. This program needs JDK 25, because `--enable-preview` works only with the release of your JDK.",
              "Run the command of the box from the `labs` folder.",
              "In `stock()`, replace the `throw` line with `return \"in stock\";`. Guess the time of the checkout, and run again."],
    "code": preview("ScopeDemo", RUN_SCOPE, "scope-demo.jar", "--enable-preview "),
    "expect": "The first run prints three lines, and the last one is the `done` line. On the test Mac, the checkout failed after 116 to 121 ms. With a stock check that succeeds, the default joiner waits for the two subtasks, and the checkout printed `in stock approved` after 2,017 to 2,033 ms. The Kotlin twin failed after 124 ms. On the test Mac, its jar also ran without the flag."}},
  {"h": "A joiner sets the policy: all, the first success, or a timeout", "body": S4, "figure": FIG4,
   "try": {"title": "Give the checkout a timeout", "minutes": 4,
    "steps": ["Keep the change of the box before this one: `stock()` returns `\"in stock\"`.",
              "In the Java file, open the scope with `StructuredTaskScope.open(Joiner.awaitAllSuccessfulOrThrow(), cf -> cf.withTimeout(Duration.ofMillis(500)))`.",
              "Guess what the checkout prints and when. Then run the command of the box from the `labs` folder.",
              "Undo the two changes in the file."],
    "code": {"lang": "bash", "title": "ScopeDemo with a timeout", "src": RUN_SCOPE + "\n"},
    "expect": "The bank subtask is interrupted after about 500 ms, and the checkout prints `checkout timed out`. On the test Mac, three runs printed it after 517 to 528 ms. The `done` line is last, so no subtask ran after the block. In the Kotlin file, the call is `open(Joiner.awaitAllSuccessfulOrThrow<Any>()) { cf -> cf.withTimeout(Duration.ofMillis(500)) }`."}},
  {"h": "A scoped value carries the data of one call", "body": S5, "figure": FIG5,
   "refs": [{"title": "JEP 506: Scoped Values", "url": "https://openjdk.org/jeps/506", "kind": "read"}],
   "try": {"title": "ThreadLocal and ScopedValue, line by line", "minutes": 4,
    "steps": ["Read `ScopedValueDemo`, and write the six lines that you expect. It needs JDK 25 or later, and no flag.",
              "Run the command of the box from the `labs` folder.",
              "In part 1 of the file, put `return receiptLine();` in a `try`, with `CUSTOMER_TL.remove();` in the `finally`. Run again."],
    "code": preview("ScopedValueDemo", "java vthreads/preview/ScopedValueDemo.java", "sv-demo.jar", ""),
    "expect": "Line 1 shows `ThreadLocal=ann` in a task that never set it. After your change, line 1 shows `ThreadLocal=null`. The scoped value is `ann` inside `run()` and `unbound` after it, then `ben` in the nested call and `ann` after it. The thread of line 4 prints `unbound`. The Java file and the Kotlin file printed the same six lines on the test Mac."}}
 ],
 "analogy": "A large table in a restaurant has a head waiter. He sends three helpers at the same time: one to the kitchen, one to the bar, one to the cellar. Then he stays at the table until all three are back. When the cellar has no wine and the table changes its order, he calls the other two helpers back at once. The head waiter is the scope, a helper is a subtask, and the call is the interrupt. The picture breaks at the call: a helper hears his name, but a subtask gets the interrupt only when it waits or reads the flag.",
 "in_your_world": "Search your code for a list of `Future` objects, and read what occurs with the other tasks when one `get()` throws. Search also for an executor in a field that runs the subtasks of requests: a failed request leaves its other calls there. For request data, search for `ThreadLocal` and for `MDC`, the map for request data of logging libraries. On JDK 25, a JSON thread dump (`jcmd <pid> Thread.dump_to_file -format=json threads.json`) lists each open scope. In a test, the dump showed one `StructuredTaskScopeImpl` with its owner thread and its two subtasks.",
 "mistake": "The usual mistake is to think that a `try` block around the executor is structured concurrency. The block gives one half: `close()` waits, so no task lives longer than the method. It gives no policy for a failure, so the failed checkout of `LeakDemo` took 2,029 ms where 100 ms were enough. The mistake shows as slow errors when one service is down. Use a scope that cancels the other subtasks on the first failure.",
 "compare": {
  "title": "Request data that follows the subtasks, in Java and in Kotlin coroutines",
  "java": {"title": "Java: a ScopedValue and a scope (JDK 25, the scope is a preview API)",
           "src": "static final ScopedValue<String> CUSTOMER = ScopedValue.newInstance();   // final in JDK 25\n\nReceipt checkout(Order order) throws Exception {\n    return ScopedValue.where(CUSTOMER, order.customer()).call(() -> {     // bound for this call\n        try (var scope = StructuredTaskScope.open()) {                   // preview in JDK 25\n            Subtask<Approval> bank = scope.fork(() -> theBank.approve(order));\n            Subtask<String> line = scope.fork(() -> receiptLine(order.item()));\n            scope.join();\n            return new Receipt(line.get(), bank.get());\n        }\n    });\n}\n\nstatic String receiptLine(String item) {\n    return item + \" for \" + CUSTOMER.get();   // the fork reads the binding of its parent\n}"},
  "kotlin": {"title": "Kotlin: an element of the coroutine context",
             "src": "// the coroutine carries the data, and not the thread\nclass Customer(val name: String) : AbstractCoroutineContextElement(Customer) {\n    companion object Key : CoroutineContext.Key<Customer>\n}\n\nsuspend fun checkout(order: Order): Receipt = withContext(Customer(order.customer)) {   // bound for this block\n    val bank = async { theBank.approve(order) }\n    val line = async { receiptLine(order.item) }        // a child gets the context of its parent\n    Receipt(line.await(), bank.await())\n}\n\nsuspend fun receiptLine(item: String): String =\n    item + \" for \" + (currentCoroutineContext()[Customer]?.name ?: error(\"no customer\"))"},
  "note": "The two versions give read-only data that the children get, and that ends with the block. The carrier of the data is different. A scoped value belongs to the call stack of a thread, and only the forks of a `StructuredTaskScope` get it. A context element belongs to the coroutine, and each child from `launch` or `async` gets it.\n\nA coroutine can continue on a different thread after it suspends. So in suspending code, put request data in the coroutine context, and not in a `ScopedValue` or a `ThreadLocal`. Use `ScopedValue` from Kotlin only in blocking code on threads, as `ScopedValueDemo.kt` does.\n\nA test on the test Mac compiled the Kotlin code with kotlinx.coroutines 1.11.0, and a call printed `tea for ann`."
 },
 "worked": {
  "title": "Make an order page fail fast",
  "steps": [
   {"say": "An order page needs two answers: the delivery date from a delivery company, and the points of the customer. In this example, the first call takes 300 ms and the second call takes 80 ms. The code uses a shared executor, and it keeps the order id in a `ThreadLocal` for the log. Find what goes wrong when one call fails.",
    "code": "OrderPage show(Order o) throws Exception {\n    ORDER_ID.set(o.id());                                                 // a ThreadLocal\n    Future<LocalDate> date = shared.submit(() -> delivery.estimate(o));   // 300 ms\n    Future<Integer> points = shared.submit(() -> loyalty.points(o));      // 80 ms\n    return new OrderPage(date.get(), points.get());\n}", "lang": "java",
    "alt_lang": "kotlin", "alt_code": "fun show(o: Order): OrderPage {\n    ORDER_ID.set(o.id)                                                    // a ThreadLocal\n    val date = shared.submit(Callable { delivery.estimate(o) })           // 300 ms\n    val points = shared.submit(Callable { loyalty.points(o) })            // 80 ms\n    return OrderPage(date.get(), points.get())\n}"},
   {"say": "Three things go wrong. If the points call fails, `date.get()` still waits for the delivery call first. If the delivery call fails, the points call runs after `show` threw. The two subtasks also log with no order id, because `ORDER_ID` has a value only on the thread of the handler."},
   {"say": "With JDK 21 APIs only, use a scope that owns its threads, such as `FailFastScope` of the lab. Pass the order id as an argument. Each subtask now ends before `show` returns, and the first failure cancels the other call.",
    "code": "OrderPage show(Order o) throws Exception {\n    try (var scope = new FailFastScope()) {                  // 1. open: the scope owns the subtasks\n        String id = o.id();                                  // 2. the data, as an argument\n        Supplier<LocalDate> date = scope.fork(() -> delivery.estimate(o, id));\n        Supplier<Integer> points = scope.fork(() -> loyalty.points(o, id));\n        scope.join();                                        // 3. the first failure cancels the other call\n        return new OrderPage(date.get(), points.get());\n    }                                                        // 4. close: no subtask still runs\n}", "lang": "java",
    "alt_lang": "kotlin", "alt_code": "fun show(o: Order): OrderPage =\n    FailFastScope().use { scope ->                           // 1. open: the scope owns the subtasks\n        val id = o.id                                        // 2. the data, as an argument\n        val date = scope.fork { delivery.estimate(o, id) }\n        val points = scope.fork { loyalty.points(o, id) }\n        scope.join()                                         // 3. the first failure cancels the other call\n        OrderPage(date.get(), points.get())\n    }                                                        // 4. close: no subtask still runs"},
   {"say": "On JDK 25 with `--enable-preview`, the scope of the JDK does the same work. A scoped value carries the order id into the two forks. No method gets a new parameter.",
    "code": "static final ScopedValue<String> ORDER_ID = ScopedValue.newInstance();\n\nOrderPage show(Order o) throws Exception {\n    return ScopedValue.where(ORDER_ID, o.id()).call(() -> {               // 1. bind the data\n        try (var scope = StructuredTaskScope.open()) {                   // 2. a fail-fast scope\n            Subtask<LocalDate> date = scope.fork(() -> delivery.estimate(o));   // the forks read ORDER_ID\n            Subtask<Integer> points = scope.fork(() -> loyalty.points(o));\n            scope.join();                                                // 3. FailedException on JDK 25\n            return new OrderPage(date.get(), points.get());\n        }                                                                // 4. close: no subtask still runs\n    });\n}", "lang": "java",
    "alt_lang": "kotlin", "alt_code": "val ORDER_ID: ScopedValue<String> = ScopedValue.newInstance()\n\nfun show(o: Order): OrderPage =\n    ScopedValue.where(ORDER_ID, o.id).call<OrderPage, Exception> {      // 1. bind the data\n        StructuredTaskScope.open<Any>().use { scope ->                   // 2. a fail-fast scope\n            val date = scope.fork(Callable { delivery.estimate(o) })     //    the forks read ORDER_ID\n            val points = scope.fork(Callable { loyalty.points(o) })\n            scope.join()                                                 // 3. FailedException on JDK 25\n            OrderPage(date.get(), points.get())\n        }                                                                // 4. close: no subtask still runs\n    }"},
   {"say": "For JDK 27 or JDK 28, change the error handling at the caller of `show`: catch `ExecutionException` in the place of `StructuredTaskScope.FailedException`. JEP 533 gives this change. The lines with `fork`, `join` and the `try` stay the same."}
  ]
 },
 "lab": {
  "title": "Build a fail-fast scope on an executor",
  "minutes": 15,
  "files": [f"{lab}/main/{P}/FailFastScope.java"],
  "run": "./gradlew :vthreads:test --tests 'workbench.vthreads.l05.*'",
  "steps": [
   "Run the tests, and read the comment of the class `FailFastScope`. On the test Mac, all seven tests failed with `UnsupportedOperationException`.",
   "Add four fields: the executor from `Executors.newVirtualThreadPerTaskExecutor()`, a `CopyOnWriteArrayList<Future<?>>`, an `AtomicReference<Throwable>` and a `volatile boolean joined`.",
   "Write `fork` with the wrapper of the part \"Build a scope\". Return a `Supplier` that throws `IllegalStateException` before `join()`, and that returns `future.resultNow()` after it.",
   "Write `join`: call `get()` on each future, and stop at the first recorded failure. Then write `close`: call `shutdownNow()`, and then `close()` on the executor.",
   "Run the tests three times, and write the result of each run."
  ],
  "hints": [
   "After `shutdownNow()`, `submit` throws `RejectedExecutionException`. Catch it in `fork`, and return a handle with a `get()` that always throws `IllegalStateException`.",
   "In `join`, ignore `ExecutionException` and `CancellationException` from `get()`. After the loop, set `joined`, and throw `new ExecutionException(failure)` if a failure is recorded.",
   "`catch (Throwable failure) { ...; throw failure; }` compiles in the lambda. The compiler knows that `task.call()` throws only an `Exception`."
  ],
  "done_when": "All seven tests in `FailFastScopeTest` pass in three runs in sequence."
 },
 "drill": {
  "title": "Write the scope of JDK 25 from memory",
  "minutes": 4,
  "prompt": "Close this page. Write `Receipt checkout(Order order)` with `StructuredTaskScope` of JDK 25: it asks the bank and the stock service at the same time, and it fails fast. Then write the `catch` that a caller needs on JDK 25, and the `catch` for JDK 27.",
  "answer": {"lang": "java", "src": "Receipt checkout(Order order) throws InterruptedException {\n    try (var scope = StructuredTaskScope.open()) {                  // default: fail on the first failure\n        Subtask<Approval> bank = scope.fork(() -> theBank.approve(order));\n        Subtask<Stock> stock = scope.fork(() -> stockService.check(order));\n        scope.join();                                               // throws if a subtask failed\n        return new Receipt(stock.get(), bank.get());                // get() only after join()\n    }                                                               // close() waits for each subtask\n}\n\n// a caller on JDK 25\ntry {\n    return checkout(order);\n} catch (StructuredTaskScope.FailedException e) {     // not checked; the cause is the exception of the subtask\n    throw new CheckoutFailedException(e.getCause());\n}\n// JDK 27 and later (JEP 533): join() throws the checked ExecutionException\n// } catch (ExecutionException e) { throw new CheckoutFailedException(e.getCause()); }",
             "alt": {"lang": "kotlin", "src": "fun checkout(order: Order): Receipt =\n    StructuredTaskScope.open<Any>().use { scope ->                 // default: fail on the first failure\n        val bank = scope.fork(Callable { theBank.approve(order) })\n        val stock = scope.fork(Callable { stockService.check(order) })\n        scope.join()                                               // throws if a subtask failed\n        Receipt(stock.get(), bank.get())                           // get() only after join()\n    }                                                              // close() waits for each subtask\n\n// a caller on JDK 25\ntry {\n    return checkout(order)\n} catch (e: StructuredTaskScope.FailedException) {    // the cause is the exception of the subtask\n    throw CheckoutFailedException(e.cause)\n}\n// JDK 27 and later (JEP 533): catch ExecutionException\n// } catch (e: ExecutionException) { throw CheckoutFailedException(e.cause) }"}}
 },
 "recap": [
  "An executor fan-out cancels nothing when one task fails. The checkout waits for the slowest call, or leaves it behind.",
  "A scope owns its subtasks: `fork`, `join`, fail fast, and a `close` that waits. No subtask lives longer than the block.",
  "To build a scope, keep the first failure with `compareAndSet`, and cancel with `shutdownNow()`, so that `close()` waits for the threads.",
  "`StructuredTaskScope` is a preview API in JDK 25, 26 and 27, with a change in each release. JDK 28 makes it final.",
  "A joiner sets the policy: all must succeed, the first success, or wait for all. A timeout is a second argument of `open`.",
  "A scoped value is bound for one call, has no `set()`, and only the forks of a `StructuredTaskScope` share it."
 ],
 "quiz": [
  {"q": "You compile with JDK 25 and `--enable-preview`. Which fan-out compiles, and fails fast?",
   "options": ["`new StructuredTaskScope.ShutdownOnFailure()`, then `scope.join().throwIfFailed()`",
               "`StructuredTaskScope.open()`, then `scope.join()`, and the caller catches `FailedException`",
               "`StructuredTaskScope.open()`, then `scope.join()` in a `try` with `catch (ExecutionException e)`",
               "`Executors.newStructuredTaskScope()`, then `scope.join()`"],
   "answer": 1,
   "why": "JDK 25 has the static method `open()`, and `join()` throws `FailedException`, which is not checked. In tests on the test Mac, the `ShutdownOnFailure` line failed with `cannot find symbol`. The `catch (ExecutionException e)` failed with `exception ExecutionException is never thrown`: that is the form of JDK 27."},
  {"q": "What does this code print on JDK 25?\n\n```java solo\nstatic final ScopedValue<String> ID = ScopedValue.newInstance();\n\nScopedValue.where(ID, \"a\").run(() -> {\n    ScopedValue.where(ID, \"b\").run(() -> System.out.print(ID.get()));\n    System.out.print(ID.get());\n});\nSystem.out.print(ID.orElse(\"-\"));\n```",
   "options": ["`bb-`", "`ab-`", "`ba-`", "`bab`"],
   "answer": 2,
   "why": "The inner `where` binds `b` for the nested call only. After that call, the outer binding `a` is back. After the outer `run()`, no binding is there, so `orElse` gives `-`. `ScopedValueDemo` showed the same rule with `ben` and `ann`."},
  {"q": "Inside `ScopedValue.where(CUSTOMER, \"ann\").run(...)`, a handler submits a task to `Executors.newVirtualThreadPerTaskExecutor()`. What does `CUSTOMER.isBound()` return in that task?",
   "options": ["`false`: only a fork in a `StructuredTaskScope` gets the binding",
               "`true`: each virtual thread gets the scoped values of the thread that made it",
               "`true`, but only if the task starts before `run()` returns",
               "It throws `IllegalStateException` on a virtual thread"],
   "answer": 0,
   "why": "A binding goes only to the forks of a `StructuredTaskScope`, because the scope ends before the binding ends. In a test on the test Mac, the fork read `order-42`, and the executor task read no binding. Pass the value as an argument to an executor task."},
  {"q": "A shop asks two delivery companies for a price. It wants the first answer, and the slower call must stop. Which tool fits on JDK 25?",
   "options": ["`CompletableFuture.anyOf(fast, cheap)`",
               "`StructuredTaskScope.open()` with the default joiner",
               "`StructuredTaskScope.open(Joiner.allSuccessfulOrThrow())`",
               "`StructuredTaskScope.open(Joiner.anySuccessfulResultOrThrow())`"],
   "answer": 3,
   "why": "This joiner returns the first result that succeeds, and the scope cancels the other subtasks. In a test on the test Mac, `join()` returned after 103 to 106 ms, and the subtask of 2,000 ms was interrupted. `anyOf` cancels nothing. The other two joiners wait for all subtasks."},
  {"q": "A fail-fast scope cancels a subtask that runs `while (true) { total = total.add(nextChunk(buffer)); }`. The loop never waits and never reads the interrupt flag. What occurs with that subtask?",
   "options": ["It stops at once, because the scope stops its thread",
               "It runs on: a cancel is only an interrupt",
               "It stops at the next pass of the loop",
               "The JVM throws `InterruptedException` in `add`"],
   "answer": 1,
   "why": "A cancel sets the interrupt flag of the thread. A call that waits reacts with `InterruptedException`, and a loop must read the flag itself. In a test on the test Mac, a loop of 3 s ran to its end, and `close()` of the scope returned after 3,011 ms.",
   "from": "exec-04"}
 ],
 "flashcards": [
  {"front": "What does structured concurrency guarantee at the end of the block of a scope?", "back": "Each subtask of the scope ended. This is true if the block returned, and also if it threw."},
  {"front": "In a fail-fast scope, what occurs with the other subtasks when one fails?", "back": "The scope interrupts them, and `join()` throws the first failure."},
  {"front": "What does `join()` throw on JDK 25 when a subtask fails in `StructuredTaskScope.open()`?", "back": "`StructuredTaskScope.FailedException`, with the exception of the subtask as its cause. JEP 533 changes this to `ExecutionException` in JDK 27."},
  {"front": "Is `StructuredTaskScope` final in JDK 25?", "back": "No. It is a preview API in JDK 25, 26 and 27, and it needs `--enable-preview`. JEP 543 makes it final in JDK 28."},
  {"front": "Is `ScopedValue` final in JDK 25?", "back": "Yes (JEP 506). It needs no flag."},
  {"front": "Which code can read the binding of a scoped value?", "back": "The code inside `where(...).run(...)` or `call(...)`, and the forks of a `StructuredTaskScope` that this code opens."},
  {"front": "Why does a scope on an executor cancel with `shutdownNow()` and not with `future.cancel(true)`?", "back": "A cancelled future is done at once. On JDK 21, `close()` of the executor then returned while the thread still ran its `finally` block."}
 ],
 "terms": [
  {"term": "Structured concurrency", "plain": "A rule: a subtask cannot live longer than the block of code that started it."},
  {"term": "Subtask", "plain": "A part of a larger job that runs on its own thread."},
  {"term": "Scope", "plain": "An object that forks subtasks, waits for them, and ends only after each subtask ended."},
  {"term": "Fail fast", "plain": "The first failure cancels the other subtasks, and the caller gets that failure at once."},
  {"term": "Joiner", "plain": "The policy of a `StructuredTaskScope`: when `join()` returns, and what it returns or throws."},
  {"term": "Preview API", "plain": "A complete API of the JDK that is not final. It needs `--enable-preview`, and it can change in the next release."},
  {"term": "Scoped value", "plain": "A value that is bound for one call. Each method in that call can read it, and no code can change it."}
 ],
 "explain_back": {
  "prompt": "A person in your team says: \"A `try` block around `newVirtualThreadPerTaskExecutor()` is structured concurrency.\" Explain what the block gives, what is missing, and what `StructuredTaskScope` and scoped values add.",
  "answer": "The block gives one half: `close()` waits for each task, so no task lives longer than the method. It has no policy for a failure. When one task fails, nothing cancels the others, so the failed checkout of `LeakDemo` took 2,029 ms. A `StructuredTaskScope` adds the policy: the first failure interrupts the other subtasks, and `join()` throws it. On the test Mac, the same checkout failed after 119 ms. A scoped value adds request data that the forks of the scope can read, that no code can change, and that ends with the call."
 },
 "deeper": {
  "minutes": 10,
  "body": "You can write a joiner. [JEP 505](https://openjdk.org/jeps/505) describes the interface: `onFork` and `onComplete` return `true` to cancel the scope, and `result` gives the value that `join()` returns. That is sufficient for a policy such as \"stop when three of five price services agree\". The interface changes in JDK 26 and JDK 27, so read the API documentation of your JDK.\n\n`CompletableFuture` does not give this guarantee. The [API documentation](https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/concurrent/CompletableFuture.html) says that the argument of `cancel(mayInterruptIfRunning)` has no effect, because interrupts are not used to control processing. So a cancel of a `CompletableFuture` does not stop the thread that does the work.\n\nKotlin coroutines give structured concurrency with no preview flag: [`coroutineScope`](https://kotlinlang.org/api/kotlinx.coroutines/kotlinx-coroutines-core/kotlinx.coroutines/coroutine-scope.html) waits for its children, and a failure of one child cancels the others. `StructuredTaskScope` is for Java code, and for Kotlin code that blocks on threads.\n\nThis lesson did not test JDK 26, JDK 27 or JDK 28. The changes of these releases come from JEP 525, JEP 533 and JEP 543."
 },
 "sources": [
  {"title": "JEP 505: Structured Concurrency (Fifth Preview)", "url": "https://openjdk.org/jeps/505"},
  {"title": "JEP 533: Structured Concurrency (Seventh Preview)", "url": "https://openjdk.org/jeps/533"},
  {"title": "JEP 543: Structured Concurrency", "url": "https://openjdk.org/jeps/543"},
  {"title": "JEP 506: Scoped Values", "url": "https://openjdk.org/jeps/506"},
  {"title": "StructuredTaskScope (Java SE 25 API)", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/concurrent/StructuredTaskScope.html"}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/vt05_stage.py)
from vt05_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/vt-05.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
