"""Lesson kt-01, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/kt-01.py

Each output and each compiler message in this lesson comes from a run or a compile of a lab demo on the test Mac
(Apple M2 Max, 12 cores, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21, Gradle with --offline). The runs are listed in
brief/retrofit/kt-01.md.
"""
import json, pathlib, re, sys, textwrap
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import bars, compare, figure, flow, sequence

UNIT = "l01"
SRC = "labs/kotlin/src"
J, K = f"{SRC}/demo/java/workbench/kotlin/{UNIT}/demo", f"{SRC}/demo/kotlin/workbench/kotlin/{UNIT}/demo"
MACHINE = "the test Mac (Apple M2 Max, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21)"
read = lambda p: (ROOT / p).read_text()
run = lambda cls: f"./gradlew :kotlin:demo -Pmain=workbench.kotlin.{UNIT}.demo.{cls}"
def demo(name):
    """A Kotlin demo and its Java twin, read from the lab files."""
    return {"lang": "kotlin", "title": f"{name}.kt", "src": read(f"{K}/{name}.kt"), "run": run(name + "Kt"), "file": f"{K}/{name}.kt",
            "alt": {"lang": "java", "title": f"{name}Java.java", "src": read(f"{J}/{name}Java.java"), "run": run(name + "Java"), "file": f"{J}/{name}Java.java"}}
def cut(path, first, last, skip=0):
    """The lines of a demo from the line that contains `first` to the next line that contains `last`, with no indent."""
    rows = read(path).splitlines()
    a = [i for i, r in enumerate(rows) if first in r][skip]
    b = next(i for i, r in enumerate(rows) if i >= a and last in r)
    return textwrap.dedent("\n".join(rows[a:b + 1]))
def jv(name, first, last, skip=0): return cut(f"{J}/{name}.java", first, last, skip)
def kt(name, first, last, skip=0): return cut(f"{K}/{name}.kt", first, last, skip)
def pair(java, kotlin):
    return f"```java\n{java}\n```\n\n```kotlin\n{kotlin}\n```"
def save(L, video_min=0.0):
    """Write the record, and print the time estimate: read time, boxes, task, questions, drill, video."""
    words = [len(re.sub(r"```.*?```", " ", s["body"], flags=re.S).split()) for s in L["sections"]]
    m = sum(words) / 130 + sum(s["try"]["minutes"] for s in L["sections"] if "try" in s) + 3 * len(L["lab"]["steps"]) + 5 + L["drill"]["minutes"] + video_min
    out = ROOT / f"content/lessons/{L['id']}.json"
    out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
    print(out, words, f"estimate {m:.0f} min, record says {L['minutes']}")

# ------------------------------------------------------------------ part 1 (the video is at this index)
S0 = """Write `inline` before a small function that takes a lambda. Then the compiler makes no call. It copies the body of the function, and the body of the lambda, into each caller.

A print shop has an app. One helper in it runs a step of a job and prints the time of the step. The step here: how much ink do the pages need? The shop counts 3 ml for 100 pages.

""" + pair(jv("InlineDemoJava", "static <T> T timedJava", "/ 1_000") + "\n    }\n}", kt("InlineDemo", "fun <T> timedNotInline", "/ 1_000") + "\n    }\n}\n\n" + kt("InlineDemo", "fun inkNotInline", "fun inkNotInline")) + """

The text in braces at the end is a lambda: a small function that you write in place and pass as a value. This lambda uses `pages`, which comes from outside its braces. What does one call of the helper need?

- An object. It keeps the copy of `pages`.
- A call of `invoke` through an interface.
- An unboxing. The helper works for each type `T`, so the `long` comes back as a `Long` object.

With `inline fun`, the code is the same, and the three are gone. `javap` is a tool of the JDK. It shows the bytecode of a class file: the instructions for the JVM. On """ + MACHINE + """, it showed this for the two callers in `InlineDemo`:

```text
inkNotInline: 7 instructions          inkInline
  invokedynamic  invoke                 invokestatic  System.nanoTime
  invokestatic   timedNotInline         lmul
  checkcast      Number                 ldiv
  invokevirtual  longValue              invokestatic  System.nanoTime
```

`invokedynamic` makes the object for the lambda. In `inkInline`, the multiply (`lmul`) and the divide (`ldiv`) of the lambda are between the two calls of `nanoTime`.

You also see the price. `println` is two times in `inkInline`, because the `finally` block has one copy for the normal exit and one for an exception. Each caller has all of this code.

Many functions of the standard library are inline: `forEach`, `map`, `filter`, `let`, `apply`, `use`, `repeat` and `require`.

Java gets no copy, because `javac` cannot inline Kotlin code. For Java, `timed` is an ordinary static method that takes a `Function0`.

Next action: run the box below, and look for `invokedynamic` in the two callers."""
L0 = ("The same step with two versions of the helper. Left, without inline: the caller gives a lambda object to the helper, and the helper calls it. These are three separate boxes with arrows. Right, with inline: there is one box, the caller. The code of the helper is in it, and the code of the lambda is in the code of the helper.")
def d0a(s, x, y):
    s.card(x + 20, y, 280, 34, "The caller", "sky")
    s.line(x + 90, y + 38, x + 90, y + 64, "ln", True)
    s.text(x + 102, y + 55, "makes", "cap", "start")
    s.card(x + 20, y + 70, 140, 46, "The lambda", "peach", sub="an object")
    s.line(x + 240, y + 38, x + 240, y + 64, "ln", True)
    s.text(x + 250, y + 55, "calls", "cap", "start")
    s.card(x + 180, y + 70, 120, 46, "The helper", "mint", sub="one copy")
    s.line(x + 240, y + 120, x + 240, y + 142, "ln")
    s.line(x + 240, y + 142, x + 90, y + 142, "ln")
    s.line(x + 90, y + 142, x + 90, y + 121, "ln", True)
    s.text(x + 165, y + 160, "calls invoke", "cap")
def d0b(s, x, y):
    s.rect(x + 20, y, 280, 164, "card sky")
    s.text(x + 160, y + 22, "The caller", "lbl")
    s.rect(x + 36, y + 34, 248, 116, "card mint")
    s.text(x + 160, y + 55, "The code of the helper", "lbl")
    s.card(x + 52, y + 70, 216, 46, "The code of the lambda", "acc", sub="pages * 3 / 100")
    s.text(x + 160, y + 138, "no object, and no call", "cap")
FIG0 = figure("With inline, the lambda is code in the caller, and not an object", "One step of a job, with the helper as an ordinary function and as an inline function.",
              compare(L0, 168, ("fun", d0a), ("inline fun", d0b), True), compare(L0, 168, ("fun", d0a), ("inline fun", d0b), False),
              "From `javap` on `InlineDemo`. A second caller with `inline` gets a second copy of the helper.")

# ------------------------------------------------------------------ part 2
S1 = """Measure before you write `inline` for speed. With one lambda, the JVM can remove the same work without your help.

`LambdaCostDemo` has one small loop in two versions, `sumInline` and `sumPlain`. The lambda runs one time for each job. Java has no `inline`, so its twin compares two interfaces:

""" + pair(jv("LambdaCostDemoJava", "static long sumFunction", "return total") + "\n}", kt("LambdaCostDemo", "fun sumPlain", "return total") + "\n}") + """

The demo counts the bytes of new objects and the time for each job. Three runs on the test Mac gave these ranges:

| For each job | New objects | Time |
|---|---|---|
| not inline, first 2,000 jobs | 48 bytes | 132 to 150 ns |
| inline, one lambda | 0 bytes | 0.7 ns |
| not inline, one lambda | 0 bytes | 0.7 ns |
| inline, four lambdas | 0 bytes | 0.5 ns |
| not inline, four lambdas | 48 bytes | 4.8 to 5.3 ns |

Your times can be different. When other programs used the computer, the last line went up to 12 ns.

The 48 bytes are two `Long` objects: one for the number that goes into the lambda, and one for the result.

Why does the third line cost nothing? The JIT compiler changes busy code into machine code while the program runs. It saw only one lambda at this call, so it made a copy too, and the objects went away. With four lambdas through the same loop, the objects stayed.

So is `inline` not necessary? Use it for a helper that many callers use with many lambdas. That is the usual life of `map` or `timed`. The Kotlin documentation names the same place: a call in a loop that gets many different lambdas.

Java has a different answer: `LongUnaryOperator` takes a `long` and gives a `long`. With four lambdas, it made 0 bytes and needed about 2.5 ns.

Next action: run the box below, and compare the last line with the line before it."""
ROWS1 = [("not inline, four lambdas", 4.9, "4.9 ns", "stone"), ("not inline, one lambda", 0.7, "0.7 ns", "stone"),
         ("inline, one lambda", 0.7, "0.7 ns", "sky"), ("inline, four lambdas", 0.5, "0.5 ns", "sky")]
L1 = "Bars of the time for each job, in nanoseconds. Not inline with four lambdas: 4.9. Not inline with one lambda: 0.7. Inline with one lambda: 0.7. Inline with four lambdas: 0.5."
FIG1 = figure("With four lambdas, the loop without inline takes about ten times as long", "The time for each job in nanoseconds, after the warm-up. A short bar is fast.",
              bars(ROWS1, 4.9, L1, 0, True), bars(ROWS1, 4.9, L1, 0, False), "One run of `LambdaCostDemo` on the test Mac, with 20 million jobs for each line. The other runs gave 4.8 to 5.3 ns for the first bar.")

# ------------------------------------------------------------------ part 3
S2 = """In a lambda for an inline function, `return` leaves the function around the lambda. To leave only the lambda, write `return@forEach`.

The printers of the shop write one line for each job: `DONE job_1`, or `JAMMED job_2 in tray 2`. Two functions read this log:

""" + pair(jv("NonLocalReturnDemoJava", "static String firstJammed(", "return null") + "\n}", kt("NonLocalReturnDemo", "fun firstJammed", "return null") + "\n}\n\n" + kt("NonLocalReturnDemo", "fun countDone", "return done") + "\n}") + """

On the test Mac, `firstJammed` gave `JAMMED job_2 in tray 2`, and `countDone` gave 2.

The `return it` in `firstJammed` is a non-local return. It is possible because `forEach` is inline: the lambda is code of `firstJammed`, so `return` has its usual meaning. In an ordinary lambda, the compiler stops you: `'return' is prohibited here.`

`return@forEach` ends one call of the lambda. It is the same as `continue` in a loop.

Java has no such return. A Java lambda is a method of its own, so `return` only ends that method. `firstJammedBroken` in the Java twin shows it: it always gives `null`.

This difference makes an error for people who learned Java first:

```java
jobs.forEach(job -> {
    if (job.pages() == 0) return;      // Java: go to the next job
    printer.print(job);
});
```

```kotlin
jobs.forEach { job ->
    if (job.pages == 0) return         // Kotlin: leave the full function
    printer.print(job)
}
```

The Kotlin version compiles with no warning. After the first job with no pages, the shop prints nothing more.

`break` and `continue` also work in such a lambda, from Kotlin 2.2. In `pagesUntilEmpty`, `break` leaves the `for` loop around `forEach`.

Next action: run the box below, and then change one `return`."""
L2 = ("A log with three lines in two functions. Left, the function firstJammed: the path goes to line 1, DONE, then to line 2, JAMMED, and there it leaves the function. Line 3 is not read. Right, the function countDone: the path goes to all three lines. At line 2, JAMMED, it goes to line 3, and the function ends after line 3.")
def log(s, x, y, bare):
    s.rect(x + 50, y, 220, 164, "card")
    s.text(x + 160, y + 20, "fun firstJammed" if bare else "fun countDone", "lbl")
    for i, t in enumerate(("DONE job_1", "JAMMED job_2", "DONE job_3")):
        s.card(x + 94, y + 32 + i * 44, 150, 32, t, "peach" if i != 1 else "acc" if bare else "peach")
    c = x + 72
    s.line(c, y + 32, c, y + (92 if bare else 154), "ln", not bare)
    for i in range(1 if bare else 3):
        s.line(c, y + 48 + i * 44, x + 90, y + 48 + i * 44, "ln", True)
    if bare:
        s.line(c, y + 92, x + 90, y + 92, "ln", True)
        s.line(x + 248, y + 92, x + 304, y + 92, "ln", True)
    s.text(x + 160, y + 184, "return: out of the function" if bare else "return@forEach: to the next line", "cap")
d2a, d2b = (lambda s, x, y: log(s, x, y, True)), (lambda s, x, y: log(s, x, y, False))
FIG2 = figure("A return stops the full function at line 2, and return@forEach goes on to line 3", "The path of two functions through the same log.",
              compare(L2, 190, ("return", d2a), ("return@forEach", d2b), True), compare(L2, 190, ("return", d2a), ("return@forEach", d2b), False),
              "From `NonLocalReturnDemo` on the test Mac: `firstJammed` gave line 2, and `countDone` gave 2.")

# ------------------------------------------------------------------ part 4
S3 = """Write `noinline` before a lambda parameter that you keep or pass on. An inlined lambda is only code in the caller. There is no object to keep.

The app of the shop has listeners. Each one waits for an event, such as `job-finished`. `subscribe` takes two lambdas: it calls `log` immediately, and it puts `listener` into a list for later.

""" + pair("// no modifier in Java: each lambda is an object\nstatic void subscribe(Consumer<String> log, Consumer<String> listener) {\n    log.accept(\"subscribing listener #\" + (listeners.size() + 1));\n    listeners.add(listener);\n}", kt("ModifiersDemo", "inline fun subscribe", "listeners += listener") + "\n}") + """

Delete `noinline`, and the build stops at the line with the list:

```text
Illegal usage of inline parameter 'listener: (String) -> Unit'.
Add 'noinline' modifier to the parameter declaration.
```

With `noinline`, this one parameter is an ordinary object again. `log` is still code in the caller. So one function can have the two kinds.

When does the compiler ask for it? When you use the lambda as a value:

- You put it into a field or a collection.
- You pass it to a function that is not inline.
- You return it.

A lambda with `noinline` is an ordinary lambda for the caller too. A `return` in it does not compile.

Are all lambda parameters of your function `noinline`? Then delete `inline`. The compiler also gives a warning: the copy removes nothing.

Next action: run the box below, and delete `noinline`."""

# ------------------------------------------------------------------ part 5
S4 = """Write `crossinline` when a different object or a different thread calls the lambda. The lambda is still code and not an object, and the caller cannot write `return` in it.

The shop prints the flyers for tomorrow at night. `runInBackground` gives the task to an executor: an object that runs tasks on its own threads. The thread here has the name `night-shift`.

""" + pair("static void runInBackground(Executor executor, Runnable task) {\n    executor.execute(task);      // a return in a Java lambda only ends the lambda\n}", kt("ModifiersDemo", "inline fun runInBackground", "executor.execute") + "\n}") + """

Here the task is not called in `runInBackground`. It is called in the second lambda, the one for `execute`. Without `crossinline`, the compiler stops:

```text
Cannot inline 'task: () -> Unit' here: it might contain non-local returns.
Add 'crossinline' modifier to parameter declaration 'task: () -> Unit'.
```

Why is a `return` a problem? Look at the order in the figure. `execute` comes back immediately, and the caller goes on. When `night-shift` starts the task, the caller is possibly at its end. A `return` from the task has no function to leave.

`crossinline` is a promise of the caller: no `return` in this lambda. If you write one, you get `'return' is prohibited here.` A `return@runInBackground` is permitted, because it only ends the lambda.

Is the lambda still inlined? Yes. The compiler made a class for this one caller, `ModifiersDemoKt$main$$inlined$runInBackground$1`. In `javap`, its method `run` has the `println` of `main`, and the class has no `Function0` field.

`noinline` also compiles here. Use this rule: if you keep the lambda, write `noinline`. If a different place calls it, write `crossinline`.

You need `crossinline` for each inline helper around `execute`, `supplyAsync` or `Thread { }`.

Next action: run the box below, and read the two messages."""
ROWS4 = [("call", 0, 1, ("execute(the task)", "execute")), ("reply", 1, 0, ("comes back immediately", "comes back")),
         ("note", 0, ("goes on to the next line", "goes on"), "sky"), ("call", 1, 2, ("gives the task", "the task")),
         ("note", 2, ("runs the task", "runs it"), "mint"), ("note", 2, ("return: to where?", "return?"), "acc")]
P4 = [(("main", "main"), "sky"), (("The executor", "Executor"), "stone"), (("night-shift", "night-shift"), "mint")]
L4 = ("A sequence with three parties: main, the executor and the thread night-shift. main calls execute with the task. The executor comes back immediately, and main goes on to the next line. Later, the executor gives the task to night-shift. night-shift runs the task. A return in the task has no place to go.")
FIG4 = figure("When the task runs, main is already at a different line", "The order of one `runInBackground` call, from the top to the bottom.".replace("`", ""),
              sequence(L4, P4, ROWS4, True), sequence(L4, P4, ROWS4, False), "From `ModifiersDemo`, which printed `running on night-shift`. With `forEach`, the lambda runs in `main`, so there a `return` works.")

# ------------------------------------------------------------------ part 6
S5 = """Keep an inline function small, and build each caller again when you change it. A caller has the old copy until then.

`FrozenCopyDemo` shows it with a small library, `PrintTools.kt`. It has the same function two times:

""" + pair("// Java calls the two as static methods\nPrintToolsKt.stampInline(() -> \"flyer\");\nPrintToolsKt.stampPlain(() -> \"flyer\");", kt("PrintTools", "inline fun stampInline", "fun stampPlain")) + """

The app of the shop is compiled against version 1. Then the library gets a new jar with version 2, and nobody builds the app again. The demo plays this with a class loader: the app is the old class file, and the library has `v2`. It printed:

```text
old jar:  inline: v1 flyer   not inline: v1 flyer
new jar:  inline: v1 flyer   not inline: v2 flyer
```

The ordinary call found the new code. The inline call ran its own copy from the time of the build. So a correction in an inline function of a library does not reach an app until somebody builds that app.

The Java twin printed `v2` two times, because `javac` copied nothing.

The second price is size. Think of a body with 40 lines and 200 callers. That is 200 copies of 40 lines.

So when is `inline` wrong?

- The function has no lambda. The compiler says: `Expected performance impact from inlining is insignificant.`
- The function is long.
- The function calls itself: `Inline function ... cannot be recursive.`
- The function has a local function in it: `Local functions are not yet supported in inline functions.`

Good reasons are a small body with a lambda, a `return` that must leave the caller, and `reified`. A reified type parameter needs the copy, because only the caller knows the type.

Next action: run the box below, and then play the new build."""
ST5 = [(("Build the app", "Build the app"), ("it copies the v1 code", "it copies the v1 code"), "sky"),
       (("New library jar", "New library jar"), ("v2, and no new build", "v2, and no new build of the app"), "lilac"),
       (("Run the app", "Run the app"), ("the copy is still v1", "the copy is still v1"), "acc")]
L5 = "Three stages in order. First, the build of the app copies the v1 code of the library into it. Second, a new library jar with v2 comes, with no new build of the app. Third, the app runs, and its copy is still v1."
FIG5 = figure("The app takes its copy at the build, so the new jar does not reach it", "The life of one inline call, from the build to the run.",
              flow(L5, ST5, True), flow(L5, ST5, False), "From `FrozenCopyDemo` on the test Mac. An ordinary call has no copy, so it found `v2`.")

# ------------------------------------------------------------------ part 7
S6 = """Put the real work of an inline function into a helper with `@PublishedApi internal`. Then the copy in each caller is small, and the helper stays out of your API.

An inline body goes into callers, also into the code of other modules. A module is a part of a program that is compiled alone, such as a library. So the body can use only what these callers can use.

The shop wants an id for each step, so that two lines in the log belong together. `traced` is public and inline, and it needs `nextTraceId`:

""" + pair("// Java has no internal: a helper is public or private to its package\nstatic String nextTraceId() { return \"trace-\" + COUNTER.incrementAndGet(); }", kt("PublishedApiDemo", "inline fun <T> traced", "return result") + "\n}\n\n" + kt("PublishedApiDemo", "@PublishedApi", "private val counter")) + """

With `private fun nextTraceId`, the compiler stops in `traced`: `Public-API inline function cannot access non-public-API function.` `internal` alone gives the same error. `internal` means: visible in this module only.

`@PublishedApi internal` is the middle way. Kotlin code in a different module cannot write `nextTraceId()`. But in the bytecode, the function is public, so each copy of `traced` can call it.

Its body has no copy. So it can use the private `counter`, and you can change it, and the old callers get the change.

Two results from the demo:

- Kotlin printed `[trace-1] start weigh parcel job_7`.
- The Java twin called `nextTraceId()` itself and got `trace-2`. `javac` does not know the rule of `internal`.

A property can be inline too, if it keeps no value. `asKilos` in the demo has only a getter: `1.999 kg` for 1,999 grams. With a stored value, the compiler says `Inline property cannot have a backing field.`

Next action: run the box below, and make the helper private."""

# ------------------------------------------------------------------ the record
L = {
 "id": "kt-01", "format": 2,
 "title": "Inline functions: noinline, crossinline and non-local returns",
 "minutes": 70,
 "goal": "By the end, you can say what `inline` puts into a caller, and use a `return` that leaves the full function. You can also choose between `noinline` and `crossinline`, and say when a function must not be inline.",
 "before": [{"id": "fp-02", "idea": "A lambda is a function that you write in place. It can use variables from outside its braces."},
            {"id": "gen-08", "idea": "The JVM erases type arguments, and a `reified` type parameter needs an inline function."},
            {"id": "exec-01", "idea": "An executor takes a task and runs it on one of its own threads."}],
 "warmup": {
  "q": "A printer writes one line for each job. What does `firstJammed(listOf(\"DONE job_1\", \"JAMMED job_2\", \"DONE job_3\"))` give?\n\n```kotlin\nfun firstJammed(log: List<String>): String? {\n    log.forEach { if (it.startsWith(\"JAMMED\")) return it }\n    return null\n}\n```",
  "options": ["`null`, because `return` only ends the lambda", "`\"JAMMED job_2\"`, because `return` ends `firstJammed`", "Nothing, because `return` in a lambda does not compile", "An exception, because `forEach` cannot stop early"],
  "answer": 1,
  "why": "`forEach` is an inline function, so its lambda is code in `firstJammed`, and `return` leaves `firstJammed`. `NonLocalReturnDemo` gave the line with `JAMMED`. In Java, `return` in a `forEach` lambda only ends the lambda. With a function that is not inline, the code does not compile. Part 3 shows the three cases."
 },
 "sections": [
  {"h": "The compiler copies the function and its lambda", "body": S0, "figure": FIG0,
   "refs": [{"title": "Inline functions (Kotlin documentation)", "url": "https://kotlinlang.org/docs/inline-functions.html", "kind": "docs"}],
   "try": {"title": "Find the copy in the bytecode", "minutes": 4,
    "steps": ["Run the command of the box. Then run this command in `labs`: `javap -c -p kotlin/build/classes/kotlin/demo/workbench/kotlin/l01/demo/InlineDemoKt.class`.",
              "Find `inkNotInline` and `inkInline`. Which one has `invokedynamic ... invoke`, and which one has `lmul`?",
              "Count the `println` calls in `inkInline`."],
    "code": demo("InlineDemo"),
    "expect": "The demo prints `ink = 360 ml` two times. `inkNotInline` has `invokedynamic` for a `Function0`, and no `lmul`. `inkInline` has `lmul` and `ldiv`, and two `println` calls. Ignore the microseconds: one first call measures the start of the JVM, not `inline`."}},
  {"h": "Faster than what? Measure it", "body": S1, "figure": FIG1,
   "try": {"title": "Measure the two loops", "minutes": 4,
    "steps": ["Run the command of the box, and write down the last two lines.",
              "Write `inline` before `fun sumPlain`. Write the bytes that you expect in the last line, and run.",
              "Undo the change."],
    "code": demo("LambdaCostDemo"),
    "expect": "The first run gives 48 bytes for `not inline, four lambdas` and 0 bytes for the other three lines after the warm-up. With `inline` before `sumPlain`, each line gives 0 bytes, and the last time is the same as for `inline`. The times can be different on your computer."}},
  {"h": "A return leaves the full function", "body": S2, "figure": FIG2,
   "refs": [{"title": "What's new in Kotlin 2.2.0 (non-local break and continue)", "url": "https://kotlinlang.org/docs/whatsnew22.html", "kind": "docs"}],
   "try": {"title": "Change where the return goes", "minutes": 4,
    "steps": ["Run the command of the box. Then add the batches in `main` by hand, and compare with `pagesUntilEmpty`.",
              "In `countDone`, change `return@forEach` to `return done`. Write the number that you expect, and run.",
              "Undo the change."],
    "code": demo("NonLocalReturnDemo"),
    "expect": "The first run prints `countDone = 2` and `pagesUntilEmpty = 1650`: 1,000 + 250 + 400, and -1 stops the two loops. With `return done`, `countDone` is 1: the function ends at the line with `JAMMED`, before it sees the second `DONE`."}},
  {"h": "noinline: keep the lambda as an object", "body": S3,
   "no_figure": "The part has one rule, one line of code and one compiler message. The code block shows the place of the modifier, and there is no path or order to draw.",
   "try": {"title": "Take the object away", "minutes": 3,
    "steps": ["Run the command of the box, and read the first two lines.",
              "Delete `noinline` in `subscribe`, and run. Read the line that starts with `e:`.",
              "Undo the change."],
    "code": demo("ModifiersDemo"),
    "expect": "The first run prints `subscribing listener #1` and `listener got job-finished`. Without `noinline`, the build stops with `Illegal usage of inline parameter 'listener: (String) -> Unit'.`"}},
  {"h": "crossinline: somebody else calls the lambda", "body": S4, "figure": FIG4,
   "try": {"title": "Ask for a return that has no place to go", "minutes": 4,
    "steps": ["In `runInBackground`, delete `crossinline`, and run. Read the message, and undo the change.",
              "Remove the `//` before the last line of `main`, and run. Read the message, and undo the change.",
              "Run this command in `labs`: `javap -p -c 'kotlin/build/classes/kotlin/demo/workbench/kotlin/l01/demo/ModifiersDemoKt$main$$inlined$runInBackground$1.class'`. Find the `println`."],
    "code": demo("ModifiersDemo"),
    "expect": "First: `Cannot inline 'task: () -> Unit' here: it might contain non-local returns.` Second: `'return' is prohibited here.` `javap` needs a build with no error, so run the demo again before step 3. The method `run` has `getName` and `println`: the lambda of `main`."}},
  {"h": "A caller keeps its old copy", "body": S5, "figure": FIG5,
   "try": {"title": "A new jar, and then a new build", "minutes": 3,
    "steps": ["Run the command of the box, and find the `v1` in the second line.",
              "In `PrintTools.kt`, change the two `\"v1 \"` to `\"v2 \"`. Gradle now builds the app again. Write the two lines that you expect, and run.",
              "Undo the change. Then run the Java twin."],
    "code": demo("FrozenCopyDemo"),
    "expect": "First, only the inline call of the new jar is `v1`. After the new build, all four are `v2`. The Java twin prints `v2` two times for the new jar, because `javac` does not copy the body."}},
  {"h": "A small copy, and a door to the real work", "body": S6,
   "no_figure": "The part is about one visibility rule and its fix. The compiler message and the two lines of code show it, and no thing moves or changes its place.",
   "try": {"title": "Close the door", "minutes": 3,
    "steps": ["Run the command of the box, and then run the Java twin. Read the last line of the twin.",
              "Change `@PublishedApi internal fun nextTraceId` to `private fun nextTraceId`, and run.",
              "Undo the change."],
    "code": demo("PublishedApiDemo"),
    "expect": "Kotlin prints `[trace-1] start weigh parcel job_7`, `[trace-1] end weigh parcel job_7` and `parcel weighs 1.999 kg`. The Java twin also prints `trace-2`. With `private`, the build stops with `Public-API inline function cannot access non-public-API function.`"}}
 ],
 "analogy": "Picture a print shop with a binder of sheets. One sheet says how to time a job. A clerk has a job, and one step in it is her own.\n\nShe can give the job to a colleague who knows the sheet, with a slip for her own step. The slip is the lambda object, and the colleague comes back to her for that step. That is an ordinary function.\n\nShe can also copy the sheet into the folder of the job, and write her step in it. That is `inline`. Now \"stop here\" in her step stops the full job.\n\nA slip for the notice board must stay a slip: `noinline`. An envelope for the night shift must not say \"stop the job\", because the clerk is at home then: `crossinline`.\n\nThe picture breaks in one place. A clerk can send a correction to each folder. A program cannot: the old copy runs until somebody builds the caller again.",
 "in_your_world": "Search your Kotlin code for `return` in a `forEach {` block. Each one leaves the full function. If you wanted to go to the next item, write `return@forEach`, or use a `for` loop with `continue`.\n\nThen look at the libraries that your team publishes. A public inline function in them is part of the contract, with its body. When you correct such a body, tell the teams that use it to build again.",
 "mistake": "The usual mistake is `inline` on a long function, because \"inline is fast\". Each caller then has a copy of the full body, and a correction does not reach the callers that nobody builds.\n\nKeep the inline part to a few lines: call the lambda, and call one helper with `@PublishedApi internal`. If the function has no lambda and no `reified` type, delete `inline`. The compiler gives a warning for it.",
 "compare": {
  "title": "Time a step on a different thread",
  "java": {"title": "TimedAsyncDemoJava.java", "src": read(f"{J}/TimedAsyncDemoJava.java")},
  "kotlin": {"title": "TimedAsyncDemo.kt", "src": read(f"{K}/TimedAsyncDemo.kt")},
  "note": "The two print `printed on night-shift`. In Java, the lambda of the caller is an object, and `supplyAsync` gets a second lambda that calls it. In Kotlin, the compiler puts `timed` and the lambda of the caller into one `Supplier` class for this caller.\n\nThe rule for the caller is also different. In the Kotlin block, a `return` does not compile. In Java, a `return` only ends the lambda."
 },
 "worked": {
  "title": "An inline helper around a Java callback",
  "steps": [
   {"say": "A queue lets one job at a time use the printer. You give the work as a `Callable`, and the queue calls it. You want Kotlin callers to write `queue.printing { ... }`. Start with an ordinary function. It works, and each call makes a `Function0` and a `Callable`.",
    "code": kt("PrinterQueueDemo", "fun <T> PrinterQueue.printingPlain", "printingPlain"), "lang": "kotlin",
    "alt_code": jv("PrinterQueueDemoJava", "String done", "String done"), "alt_lang": "java"},
   {"say": "Add `inline`. Before you read on, guess the message of the compiler. It stops: `Cannot inline 'block: () -> T' here: it might contain non-local returns.` The `Callable` calls `block`, and not your function.",
    "code": "inline fun <T> PrinterQueue.printing(block: () -> T): T = withPrinter(Callable { block() })", "lang": "kotlin",
    "alt_code": "// Java has no inline, so it has no such question", "alt_lang": "java"},
   {"say": "Add `crossinline`. Now the lambda of the caller goes into the `Callable`. In exchange, `queue.printing { return }` gives `'return' is prohibited here.`",
    "code": kt("PrinterQueueDemo", "inline fun <T> PrinterQueue.printing(", "crossinline"), "lang": "kotlin",
    "alt_code": jv("PrinterQueueDemoJava", "System.out.println(PrinterQueueDemoKt", "PrinterQueueDemoKt"), "alt_lang": "java"},
   {"say": "Run `./gradlew :kotlin:demo -Pmain=workbench.kotlin.l01.demo.PrinterQueueDemoKt`. It prints `flyer.pdf printed` and `poster.pdf printed`. The function has one line and a lambda, and many callers use it. So `inline` is correct here.",
    "code": kt("PrinterQueueDemo", "println(queue.printingPlain", "println(queue.printing {"), "lang": "kotlin",
    "alt_code": jv("PrinterQueueDemoJava", "String done", "System.out.println(PrinterQueueDemoKt"), "alt_lang": "java"}
  ]
 },
 "lab": {
  "title": "An inline retry helper, with and without a second thread",
  "minutes": 15,
  "files": ["labs/kotlin/src/main/kotlin/workbench/kotlin/l01/Retry.kt", "labs/kotlin/src/main/kotlin/workbench/kotlin/l01/Callers.kt"],
  "run": "./gradlew :kotlin:test --tests 'workbench.kotlin.l01.*'",
  "steps": [
   "Run the tests from the `labs` folder. All eight fail. Then read the comment in `Callers.kt`, and do not change this file.",
   "Write `retry` (TODO 1). When you stop, throw `giveUp(attempt, e, earlier)`. Run again: the build stops.",
   "Read the message, and correct the declaration of `giveUp` (TODO 2). Run again: six tests pass.",
   "Write `retryAsync` (TODO 3) with `supplyAsync`. Add the modifier that the compiler asks for.",
   "Run the tests until all eight pass."
  ],
  "hints": [
   "Start `retry` with `require(maxAttempts >= 1) { \"maxAttempts must be at least 1\" }`. Then write a `while (true)` loop with `return block(attempt)` in a `try`.",
   "The correction in TODO 2 is two words on the declaration: `@PublishedApi internal`.",
   "`CompletableFuture.supplyAsync({ retry(maxAttempts) { block(it) } }, executor)` is the full body of `retryAsync`. It puts an exception into the future for you."
  ],
  "done_when": "All eight tests in `RetryTest` and `RetryFromJavaTest` pass, also the one where a `return` in the block leaves the caller."
 },
 "drill": {
  "title": "Two timers from memory",
  "minutes": 5,
  "prompt": "Close this page. Write an inline `timed(label, block)` that gives the result of the block. It must print the time also when the block throws. Then write `timedAsync(label, executor, block)`, which runs `timed` on an executor. Which parameter needs a modifier, and which one?",
  "answer": {"lang": "kotlin", "src": kt("InlineDemo", "inline fun <T> timed(", "/ 1_000") + "\n    }\n}\n\n" + kt("TimedAsyncDemo", "inline fun <T> timedAsync", "supplyAsync"),
             "alt": {"lang": "java", "src": jv("InlineDemoJava", "static <T> T timedJava", "/ 1_000") + "\n    }\n}\n\n" + jv("TimedAsyncDemoJava", "static <T> CompletableFuture<T> timedAsync", "supplyAsync") + "\n}"}}
 },
 "recap": [
  "`inline` copies the body of a function and its lambdas into each caller: no object, no call, no boxing.",
  "With one lambda, the JIT compiler removes the same work. With four, the loop without `inline` took about ten times as long.",
  "`return` in an inlined lambda leaves the full function, and `return@forEach` goes to the next item.",
  "Keep the lambda: `noinline`. Let a different object or thread call it: `crossinline`.",
  "A caller keeps its copy until you build it again, so keep inline functions small.",
  "A public inline function reaches a hidden helper through `@PublishedApi internal`."
 ],
 "quiz": [
  {"q": "What does the compiler say about this function?\n\n```kotlin\ninline fun onIoThread(pool: Executor, task: () -> Unit) {\n    pool.execute { task() }\n}\n```",
   "options": ["Nothing: it compiles as you see it", "`Cannot inline 'task'`, and it asks for `crossinline`", "`Illegal usage of inline parameter`, and it asks for `noinline`", "A Java method such as `execute` cannot be in an inline function"],
   "answer": 1,
   "why": "The lambda for `execute` calls `task`, and it runs later on a thread of the pool. A `return` in `task` has no function to leave then. `crossinline` forbids it. The compiler asks for `noinline` when you use the lambda itself as a value, for example in a list."},
  {"q": "What does `process(listOf(1, 0, 2))` print?\n\n```kotlin\nfun process(xs: List<Int>) {\n    xs.forEach {\n        if (it == 0) return\n        print(it)\n    }\n    print(\" done\")\n}\n```",
   "options": ["`1`", "`12 done`", "`1 done`", "`12`"],
   "answer": 0,
   "why": "`forEach` is inline, so `return` leaves `process` at the 0. The last line does not run. The result `12 done` needs `return@forEach`. That is also what the same code does in Java."},
  {"q": "The library `print-tools` corrects an error in its public `inline fun <T> withRetry(...)`. You put the new jar next to your old app, and you do not build the app again. Which code runs in the app?",
   "options": ["The new code, because the new jar is on the class path", "None: the JVM throws `NoSuchMethodError`", "The old code, because the app has a copy of it", "The old or the new code, by chance"],
   "answer": 2,
   "why": "The compiler copied the body into the app when you built the app. The app does not call `withRetry` in the jar. `FrozenCopyDemo` shows it: the inline call printed `v1`, and the ordinary call printed `v2`. Build the app again."},
  {"q": "Which of these functions gets the warning `Expected performance impact from inlining is insignificant`?",
   "options": ["`inline fun <T> timed(label: String, block: () -> T): T`", "`inline fun <reified T> Any?.isA(): Boolean = this is T`", "`inline fun <T> List<T>.sumBy(pages: (T) -> Int): Int`", "`inline fun toSheets(pages: Int): Int = (pages + 1) / 2`"],
   "answer": 3,
   "why": "`toSheets` has no lambda and no reified type, so the copy removes nothing. `isA` has no lambda too, but `reified` works only in an inline function."},
  {"q": "Why does `inline fun <reified T> Any?.isA() = this is T` need `inline`?",
   "options": ["Reflection is slow, and the copy makes it fast", "The lambda object keeps the type in a hidden field", "The JVM erases `T`, and only the caller knows the type", "It does not: an ordinary function can have `reified`"],
   "answer": 2,
   "why": "At run time, an ordinary function does not know what `T` was. The compiler copies an inline body into a caller, and there it knows the type. So it can write a check for the real class.",
   "from": "gen-08"}
 ],
 "flashcards": [
  {"front": "What does `inline` do to a function and its lambdas?", "back": "The compiler copies the two bodies into each caller. There is no lambda object and no call."},
  {"front": "In `fun f()`, what does `return` leave in `list.forEach { if (it == 0) return }`?", "back": "The full function `f`, because `forEach` is inline. `return@forEach` goes to the next item."},
  {"front": "When does the compiler ask for `noinline`?", "back": "When you use the lambda as a value: in a list, in a field, or as an argument for an ordinary function."},
  {"front": "When does the compiler ask for `crossinline`?", "back": "When a different object or lambda calls it, such as a `Runnable`. Then the caller cannot write `return` in it."},
  {"front": "You correct a public inline function in a library. When does an app get the correction?", "back": "When somebody builds the app again. Until then, it runs its old copy."},
  {"front": "A public inline function calls a private helper, and the build stops. What is the fix?", "back": "Write `@PublishedApi internal` on the helper. It is public in the bytecode only."},
  {"front": "What does Java see when it calls an inline function?", "back": "An ordinary static method that takes `Function0` or `Function1` objects. `javac` copies nothing."}
 ],
 "terms": [
  {"term": "Inline function", "plain": "A function that the compiler copies into each caller, together with the lambdas for it."},
  {"term": "Lambda", "plain": "A small function that you write in place and pass as a value."},
  {"term": "Non-local return", "plain": "A `return` in an inlined lambda. It leaves the function around the lambda."},
  {"term": "noinline", "plain": "Makes one lambda parameter of an inline function an ordinary object, so you can keep it."},
  {"term": "crossinline", "plain": "Permits a different object or thread to call the lambda, and forbids `return` in it."},
  {"term": "@PublishedApi", "plain": "Lets a public inline function use an `internal` function. That function is public in the bytecode."},
  {"term": "JIT compiler", "plain": "The part of the JVM that changes busy bytecode into machine code while the program runs."}
 ],
 "explain_back": {
  "prompt": "A colleague asks why the compiler wants `crossinline` in `inline fun <T> PrinterQueue.printing(block: () -> T) = withPrinter(Callable { block() })`. Say what can go wrong without it, and what the callers lose.",
  "answer": "The function is inline, so the lambda of the caller is code in the caller, and a `return` in it leaves the caller. But here a `Callable` calls the lambda, and a different object decides when. The caller is possibly at its end then, so the `return` has no function to leave. `crossinline` forbids that `return`, and the compiler can still put the lambda into the `Callable`. The callers lose only the plain `return`. They can still write `return@printing`."
 },
 "deeper": {
  "minutes": 5,
  "body": "Does the JIT compiler not inline everything? It inlines much, but it is a different tool.\n\n- Kotlin copies at compile time, in each caller, before the JVM sees the code. That is why it can change the meaning of `return` and make `reified` possible.\n- The JIT compiler copies at run time, and only in busy code. It cannot change what the code means.\n\nPart 2 showed the two together. With one lambda, the JIT compiler reached the same speed. With four lambdas at one call, it did not.\n\nA `crossinline` lambda leaves two classes in the build folder. `javap -p` shows them:\n\n```text\nModifiersDemoKt$runInBackground$1 implements java.lang.Runnable {\n  final kotlin.jvm.functions.Function0<kotlin.Unit> $task;\n  public final void run();\n}\nModifiersDemoKt$main$$inlined$runInBackground$1 implements java.lang.Runnable {\n  public final void run();\n}\n```\n\nThe first class is for Java callers. It keeps the `Function0` in a field. The second class is for the one Kotlin call in `main`, with the lambda in `run`. Each Kotlin call of a `crossinline` function makes one more class. That is one more reason to keep these functions few."
 },
 "sources": [
  {"title": "Inline functions (Kotlin documentation)", "url": "https://kotlinlang.org/docs/inline-functions.html"},
  {"title": "What's new in Kotlin 2.2.0 (non-local break and continue)", "url": "https://kotlinlang.org/docs/whatsnew22.html"}
 ]
}

# the stage: the lesson in steps, at the top of the page (brief/gen/kt01_stage.py)
from kt01_stage import STAGE
L["stage"] = STAGE
save(L, 8)
