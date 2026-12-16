"""Lesson fp-07, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/fp-07.py

Each output and each compiler message in this lesson comes from a run or a compile of a lab demo on the test Mac
(Apple M2 Max, 12 cores, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21, Arrow 2.3.0, Gradle with --offline). The runs
are listed in brief/retrofit/fp-07.md.
"""
import json, pathlib, re, sys, textwrap
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, compare, figure

UNIT = "l07"
SRC = "labs/functional/src"
P = f"kotlin/workbench/functional/{UNIT}/demo"
J = f"java/workbench/functional/{UNIT}/demo"
read = lambda p: (ROOT / p).read_text()
run = lambda cls: f"./gradlew :functional:demo -Pmain=workbench.functional.{UNIT}.demo.{cls}"
def demo(name):
    """A Kotlin demo Foo.kt (class FooKt) and its Java twin FooJava.java, read from the lab files."""
    k = {"lang": "kotlin", "title": f"{name}.kt", "src": read(f"{SRC}/demo/{P}/{name}.kt"), "run": run(name + "Kt"), "file": f"{SRC}/demo/{P}/{name}.kt"}
    k["alt"] = {"lang": "java", "title": f"{name}Java.java", "src": read(f"{SRC}/demo/{J}/{name}Java.java"), "run": run(name + "Java"), "file": f"{SRC}/demo/{J}/{name}Java.java"}
    return k
def cut(path, first, last):
    """The lines of a demo from the line that contains `first` to the next line that contains `last`, with no indent."""
    rows = read(f"{SRC}/demo/{path}").splitlines()
    a = next(i for i, r in enumerate(rows) if first in r)
    b = next(i for i, r in enumerate(rows) if i >= a and last in r)
    return textwrap.dedent("\n".join(rows[a:b + 1]))
def kt(name, first, last): return cut(f"{P}/{name}.kt", first, last)
def jv(name, first, last): return cut(f"{J}/{name}Java.java", first, last)
def pair(kotlin, java):
    """A Kotlin fence and its Java twin, side by side, as the validator expects."""
    return f"```kotlin\n{kotlin}\n```\n\n```java\n{java}\n```"
def flow(label, steps, wide):
    """A path with steps in order. steps: (text, sub, hue), each text can be (wide, phone)."""
    n, pick = len(steps), (lambda t: t if isinstance(t, str) else t[0 if wide else 1])
    if wide:
        s, w = Svg(700, 72, label), (680 - 34 * (n - 1)) / n
        for i, (t, sub, hue) in enumerate(steps):
            x = 10 + i * (w + 34)
            s.card(x, 8, w, 56, pick(t), hue, sub=pick(sub))
            if i:
                s.line(x - 30, 36, x - 6, 36, "ln", True)
        return s.svg()
    s = Svg(340, n * 78 - 14, label)
    for i, (t, sub, hue) in enumerate(steps):
        y = 4 + i * 78
        s.card(10, y, 320, 52, pick(t), hue, sub=pick(sub))
        if i:
            s.line(170, y - 22, 170, y - 5, "ln", True)
    return s.svg()
def save(L, video_min=0.0):
    """Write the record, and print the time estimate: read time, boxes, task, questions, drill, video."""
    words = sum(len(re.sub(r"```.*?```", " ", s["body"], flags=re.S).split()) for s in L["sections"])
    m = words / 130 + sum(s["try"]["minutes"] for s in L["sections"] if "try" in s) + 3 * len(L["lab"]["steps"]) + 5 + L["drill"]["minutes"] + video_min
    out = ROOT / f"content/lessons/{L['id']}.json"
    out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
    print(out, f"{words} words, estimate {m:.0f} min, record says {L['minutes']}")

# ------------------------------------------------------------------ part 1
S0 = """Put each failure that you expect into the return type. Then the compiler can check that the caller handles it.

A function takes flour from a jar. The jar can be empty, and the bag can be too old. With exceptions, its signature is `fun takeFlour(grams: Int): Int`. Does it tell you that the jar can be empty?

No. Kotlin does not check exceptions, so the caller gets no warning. The exception goes up through the callers until some code catches it.

In Java, an exception can be checked: a method must list it with `throws`, and the caller must react. Kotlin has none of these.

First, sort the failures into two groups:

- An expected failure occurs in normal use. The caller must decide what to do. An empty jar is one.
- A bug or a broken machine is not expected. The caller cannot repair it. A broken rule in your code and a full disk are two examples.

Keep exceptions for the second group: `require`, `check` and `error()` are still correct there. For the first group, write a sealed type:

""" + pair(kt("Exhaustive", "sealed interface JarFailure", "data class NotEnough") + "\n}\n\n" + kt("Exhaustive", "sealed interface TakeResult", "data class Refused") + "\n}",
           jv("Exhaustive", "sealed interface JarFailure", "record NotEnough") + "\n\n" + jv("Exhaustive", "sealed interface TakeResult", "record Refused")) + """

`sealed` means that the compiler knows each subtype. So a `when` on it is exhaustive: it has a branch for each case, and needs no `else`:

""" + pair(kt("Exhaustive", "fun advice", "buy more flour") + "\n}", jv("Exhaustive", "static String advice", "buy more flour") + "\n    };\n}") + """

What occurs when a colleague adds a failure, `JarMissing`? Each `when` without it stops the compile. On the test Mac (Apple M2 Max, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21), the message was:

```text
'when' expression must be exhaustive. Add the 'JarMissing' branch or an 'else' branch.
```

This is the reason to use a sealed type. Do not write `else` in such a `when`. With an `else`, the new case compiles, and the cook gets the wrong advice.

Next action: run the box below, and add a failure."""
def cases(has_else):
    def draw(s, x, y):
        s.card(x, y, 130, 46, "3 failures", "peach").line(x + 136, y + 23, x + 184, y + 23, "ln", True).card(x + 190, y, 130, 46, "3 branches", "mint")
        s.card(x, y + 68, 130, 46, "JarMissing", "peach", sub="new")
        if has_else:
            s.line(x + 136, y + 91, x + 184, y + 91, "ln", True).card(x + 190, y + 68, 130, 46, "else", "acc", sub="wrong advice")
        else:
            s.line(x + 136, y + 91, x + 176, y + 91).line(x + 176, y + 77, x + 176, y + 105)
            s.rect(x + 190, y + 68, 130, 46, "ghost").text(x + 255, y + 87, "no branch", "cap").text(x + 255, y + 105, "the build stops", "cap sm mute")
    return draw
L0 = ("A when with a branch for each of three failures, after a colleague adds the failure JarMissing. With no else, JarMissing has no branch, and the build stops. "
      "With an else, JarMissing goes to the else, the code compiles, and the cook gets the wrong advice.")
V0 = [("when with no else", cases(False)), ("when with an else", cases(True))]
FIG0 = figure("With no `else`, the new failure stops the build, and an `else` hides it",
              "Each failure goes to its branch of the `when`. The failure `JarMissing` is new.",
              compare(L0, 118, *V0), compare(L0, 118, *V0, wide=False),
              "The left side is from a compile of `Exhaustive` with the new case, with Kotlin 2.4.21 on the test Mac. The right side is from a small program with an `else`: for `JarMissing`, it said \"buy more flour\".")

# ------------------------------------------------------------------ part 2
S1 = """One generic type can join all steps: `Outcome` has a value or an error. After the first error, no later step runs.

A loaf has three steps: check the batter, mix it, and bake it. With a different sealed type for each step, you need a `when` after each one. With one type, a small function does that work:

""" + pair(kt("Outcome", "sealed interface Outcome", "data class Err") + "\n}\n\n" + kt("Outcome", "inline fun <E, A, B> Outcome<E, A>.andThen", "when (this)"),
           jv("Outcome", "default <B> Outcome<E, B> andThen", "case Err<E, A> err") + "\n    };\n}") + """

`andThen` runs the next step only for `Ok`. For `Err`, it gives the error on. Its sister `map` changes the value with a function that cannot fail. So the full line is:

""" + pair(kt("Outcome", "fun makeLoaf", "fun makeLoaf"), jv("Outcome", "static Outcome<BakeErr, String> makeLoaf", "return check") + "\n}") + """

Each step prints its name. For 500 g of flour, the three names came, and `Ok(value=LOAF FROM DOUGH)`. What came for 5,000 g, which is too much for the bowl?

```text
  check
  mix
  -> Err(error=BowlTooSmall)
```

`bake` did not run. The note of the cook went past the oven, and came out at the end with no change. This style has a name, railway-oriented programming: one track for success, and one for failure. A value with an error or a result is also called an `Either`.

Look at `Err<E>`. It is an `Outcome<E, Nothing>`. `Nothing` is a type with no values, and it is a subtype of each type. With `out`, an `Outcome<E, Nothing>` is also an `Outcome<E, String>`. So Kotlin gives `this` back, with no new object.

Java has no `Nothing`, and no `out` on a type. So its branch makes a new `Err` each time. If you give `err` back, javac says `incompatible types`.

Next action: run the box below, and write the names of the steps first."""
def fig1(wide):
    label = ("A flow with two tracks. Track Ok: check, mix, bake, and Ok with the value LOAF FROM DOUGH. Track Err: with 5,000 grams, mix gives Err with BowlTooSmall. "
             "This error goes past bake to the end, with no change, and bake does not run.")
    if wide:
        s = Svg(700, 164, label)
        for x, t in ((10, "check"), (177, "mix"), (344, "bake")):
            s.card(x, 8, 116, 50, t, "sky").line(x + 123, 33, x + 160, 33, "ln", True)
        s.card(511, 8, 179, 50, "Ok", "mint", sub="LOAF FROM DOUGH")
        s.line(235, 65, 235, 99, "ln", True).text(248, 87, "5,000 g", "cap", "start")
        s.card(160, 106, 150, 50, "Err", "acc", sub="BowlTooSmall").line(317, 131, 504, 131, "ln", True)
        s.card(511, 106, 179, 50, "the same Err", "bad", sub="bake did not run")
        return s.svg()
    s = Svg(340, 294, label)
    for y, t in ((4, "check"), (84, "mix"), (164, "bake")):
        s.card(10, y, 158, 50, t, "sky").line(89, y + 56, 89, y + 73, "ln", True)
    s.card(10, 240, 158, 50, "Ok", "mint", sub="LOAF FROM DOUGH")
    s.line(173, 109, 190, 109, "ln", True).text(262, 76, "with 5,000 g", "cap sm")
    s.card(194, 84, 136, 50, "Err", "acc", sub="BowlTooSmall").line(262, 141, 262, 233, "ln", True)
    s.card(194, 240, 136, 50, "the same Err", "bad", sub="bake did not run")
    return s.svg()
FIG1 = figure("After the first error, no later step runs",
              "The steps of `makeLoaf` on two tracks: one for success, and one for failure. With 500 g, the batter stays on the first track. With 5,000 g, it changes to the second one at `mix`.",
              fig1(True), fig1(False),
              "From one run of `Outcome` on the test Mac, with 500 g and with 5,000 g. The cook is the step `mix`, the oven is `bake`, and the note is `Err`.")

# ------------------------------------------------------------------ part 3
S2 = """Use `runCatching` only around code that throws. In a coroutine, let the `CancellationException` go on.

Kotlin has a result type in its library: `Result<T>`. `runCatching { }` runs a block and makes a `Result`: a value, or the exception.

Is it a good type for the empty jar? No. The error side of `Result` is always a `Throwable`. So the signature does not say which failures you expect. The design document of `Result` says the same: it is not for the errors of your domain.

It is correct around a library that throws, when you want a value:

""" + pair("""val number = runCatching { text.toInt() }.getOrElse { 0 }""", """int number;
try { number = Integer.parseInt(text); }
catch (NumberFormatException e) { number = 0; }""") + """

It has two traps. The first one is that it catches each `Throwable`, also an `OutOfMemoryError`, and also the exception that stops a coroutine.

A coroutine is a light task that can pause. To stop it, you cancel it. Then its pause ends with a `CancellationException`. In the demo, a coroutine waits for the shop inside `runCatching`, and the cancel comes after 50 ms:

```text
  runCatching returned: isFailure=true ex=JobCancellationException
  isActive after swallow = false
  placing the order anyway (code with no suspension point keeps running)
```

The cancel became a normal value, and the next line placed the order. Nobody wanted it. So throw that exception again:

""" + pair("""val r = runCatching { delay(1_000); "basket-1" }
    .onFailure { if (it is CancellationException) throw it }""", jv("RunCatchingTrap", "} catch (InterruptedException e) {", "return; ").replace("} catch", "catch") + "\n}") + """

In Java, the stop signal of a thread is the `InterruptedException`. A `catch (Exception e)` takes it too, and the Java twin also placed the order.

The second trap is in a chain. `map` does not catch: `.map { error("boom") }` threw `IllegalStateException`. `mapCatching` gave `Failure(java.lang.IllegalStateException: boom)`. `recover` and `recoverCatching` are the same kind of pair.

Next action: run the box below, and find the line that runs after the cancel."""
L2 = ("A path in time with four steps. The cancel comes after 50 milliseconds. runCatching takes the exception and gives a Failure. "
      "The next line places the order. The next pause throws, and the coroutine ends.")
F2 = [(("A cancel", "The cancel comes"), ("after 50 ms", "after 50 ms"), "sky"), (("It is caught", "runCatching catches it"), ("a Failure", "it gives a Failure"), "stone"),
      (("The order goes", "The order goes out"), ("nobody wants it", "nobody wants it"), "acc"), (("The task ends", "The task ends"), ("at its next pause", "at its next pause"), "sky")]
FIG2 = figure("The cancel came first, and the order went out after it",
              "One coroutine, from the cancel to its end.",
              flow(L2, F2, True), flow(L2, F2, False),
              "From part 1 of `RunCatchingTrap` on the test Mac, the same in each of three runs. In part 2, with the exception thrown again, no order went out.")

# ------------------------------------------------------------------ part 4 (the video is at this index)
S3 = """Ask one question: does each check need the one before it? If yes, stop at the first error. If no, collect all errors.

Arrow is a library for functional programming in Kotlin. The lab has `arrow-core` 2.3.0. Its `Either<E, A>` is the `Outcome` of part 2, with other names: `Left(error)` and `Right(value)`. Its block `either { }` removes the chain of `andThen`.

A rule is a function that can stop the block. `ensure` stops it when the condition is false:

""" + pair(kt("EitherDemo", "fun Raise<FormError>.validAmount", "return a") + "\n}", """// Java has no block that a rule can stop. Each rule is an if with a return.
if (a <= 0) return new Invalid<>(List.of(new InvalidAmount(a)));""") + """

`Raise<FormError>` before the name says: you can call this only in a block that takes a `FormError`.

Here are the two ways to use the rules, for a line of a recipe with an amount and a unit:

""" + pair(kt("EitherDemo", "fun failFast", "Amount(validAmount") + "\n}\n" + kt("EitherDemo", "fun accumulate", "zipOrAccumulate(") + "\n}",
           jv("EitherDemo", "static Validated<Amount> accumulate", "return errors.isEmpty()") + "\n}") + """

The cook types -5 with the unit `oz`, and the app does not know `oz`. Each of the two is wrong. What does each function give?

```text
fail fast:  Either.Left(InvalidAmount(amount=-5))
accumulate: Either.Left([InvalidAmount(amount=-5), UnsupportedUnit(unit=oz)])
```

- `failFast` stopped at the amount. The unit was not tested. This is correct for steps in a line: you cannot book a basket that you did not reserve. In such a line, `.bind()` takes the value out of a `Right`, and a `Left` stops the block.
- `zipOrAccumulate` ran the two checks. Its last lambda runs only if all pass. This is correct for a form: the cook sees all the problems at one time.

The error side is a `NonEmptyList`, a list with one element or more. So a `Left` with no error is not possible.

Java has no `Either`. The twin uses the sealed type of part 2, and a list that you fill by hand.

Next action: run the box below, and correct one of the two values."""
def checks(every):
    def draw(s, x, y):
        s.card(x + 100, y, 120, 34, "-5 oz", "peach").card(x + 10, y + 72, 130, 46, "amount", "sky", sub="an error")
        s.line(x + 130, y + 40, x + 85, y + 66, "ln", True).line(x + 85, y + 124, x + 130, y + 150, "ln", True)
        if every:
            s.card(x + 180, y + 72, 130, 46, "unit", "acc", sub="an error")
            s.line(x + 190, y + 40, x + 235, y + 66, "ln", True).line(x + 235, y + 124, x + 190, y + 150, "ln", True)
        else:
            s.rect(x + 180, y + 72, 130, 46, "ghost").text(x + 245, y + 91, "unit", "cap").text(x + 245, y + 109, "not tested", "cap sm mute")
        s.card(x + 100, y + 156, 120, 34, "2 errors" if every else "1 error", "stone")
    return draw
L3 = ("One wrong line, minus 5 oz, in two functions. failFast tests the amount, finds an error and stops, so the unit is not tested: one error. "
      "accumulate tests the amount and the unit, and gives the two errors.")
V3 = [("failFast", checks(False)), ("accumulate", checks(True))]
FIG3 = figure("`failFast` stops at the amount, and `accumulate` also tests the unit",
              "The line has two errors: the amount -5 and the unit `oz`. The path is from the line to the result.",
              compare(L3, 194, *V3), compare(L3, 194, *V3, wide=False),
              "From `EitherDemo` on the test Mac with Arrow 2.3.0, the same in each of three runs.")

# ------------------------------------------------------------------ part 5
S4 = """At the edge of your program, change only the exception that you expect into a value. Let all the others go on.

The client of the shop is a Java library, so it throws. If the shop gives no answer, the cook must see "try later". That is one exception, `SocketTimeoutException`. An `IllegalStateException` is a bug, and the cook cannot repair it.

""" + pair(kt("AtTheEdge", "fun reserve", "throw it"), jv("AtTheEdge", "static Outcome<ShopClosed, String> reserve", "return new Err") + "\n    }\n}") + """

`Either.catch { }` makes a `Left` from an exception, but not from each one. The demo threw four exceptions into it. The `CancellationException` and the `OutOfMemoryError` came out again. `runCatching` took all four. So in a coroutine, `Either.catch` is safer.

`mapLeft` changes only the error side. Here it gives the timeout a name from your domain, and throws the rest again.

Now you have all the tools. Pick with this table:

| What can occur | Use |
|---|---|
| There is no value, and no reason is necessary | a nullable type |
| One function has a few failures | a sealed result |
| Many steps in a line, or errors to collect | `Either` |
| A library throws, and you want a value | `Either.catch`, or `Result` |
| A bug, or a broken machine | an exception |

Two limits stay. An error as a value helps only if the caller reads it. The call `accumulate(-5, "oz")` with no use of its result compiled with no warning.

And Kotlin has no short form for such types. The proposal KEEP-0441 describes one: `fun load(): Recipe | NotFound`. On 15 December 2026, its status was "Design review". Kotlin 2.4.21 did not compile it: `Syntax error: Expecting a top level declaration.`

Next action: run the box below, and find the two exceptions that `Either.catch` does not take."""
def edge(wide):
    label = ("Four exceptions on their way from the client to the caller of reserve. Either.catch takes SocketTimeoutException and mapLeft gives it the name ShopClosed, so the caller gets a value. "
             "Either.catch takes IllegalStateException, and mapLeft throws it again. CancellationException and OutOfMemoryError go past the two and stay exceptions.")
    rows = ["SocketTimeoutException", "IllegalStateException", "CancellationException", "OutOfMemoryError"]
    s = Svg(700, 238, label) if wide else Svg(340, 306, label)
    g1, g2, end = ((254, 120), (416, 120), (572, 118)) if wide else ((24, 92), (134, 88), (238, 98))
    cls = "lbl" if wide else "lbl sm"
    for (gx, gw), t in zip((g1, g2, end), ("Either.catch", "mapLeft", "the caller")):
        if wide and gx != end[0]:
            s.rect(gx, 28, gw, 202, "card")
        s.text(gx + gw / 2, 18, t, "lbl" if wide else "cap sm")
    for i, name in enumerate(rows):
        y = 38 + i * 48 if wide else 50 + i * 66               # the top of the lane, 34 high
        m = y + 17
        if wide:
            s.card(10, y, 208, 34, name, "peach")
        else:
            s.text(10, y - 8, name, "cap", "start")
            for gx, gw in (g1, g2):
                s.rect(gx, y, gw, 34, "card " + ("sky" if i < 2 else ""))
        x0 = 224 if wide else 8
        if i < 2:                                              # the gate takes the exception; a line over a gate goes past it
            for (gx, gw), t in ((g1, "takes it"), (g2, ("new name", "throws")[i])):
                s.line(x0, m, gx - 5, m, "ln", True)
                if wide:
                    s.card(gx + 10, y + 2, gw - 20, 30, t, "sky", "lbl sm")
                else:
                    s.text(gx + gw / 2, y + 21, t, "lbl sm")
                x0 = gx + gw + 5
        s.line(x0, m, end[0] - 5, m, "ln", True)
        s.card(end[0], y, end[1], 34, "exception" if i else "ShopClosed", "stone" if i else "acc", cls)
    return s.svg()
FIG4 = figure("`reserve` changes one exception into a value, and the others go on",
              "The path of each exception, from the client of the shop to the caller.",
              edge(True), edge(False),
              "From `AtTheEdge` on the test Mac with Arrow 2.3.0, the same in each of three runs. The `OutOfMemoryError` is an object that the demo makes and throws.")

# ------------------------------------------------------------------ the record
CK = kt("Outcome", "sealed interface Outcome", "data class Err") + "\n}\n\n" + kt("Outcome", "inline fun <E, A, B> Outcome<E, A>.map", "when (this)") + "\n\n" + kt("Outcome", "inline fun <E, A, B> Outcome<E, A>.andThen", "when (this)") + "\n\n" + kt("Outcome", "fun makeLoaf", "fun makeLoaf")
CJ = (jv("Outcome", "sealed interface Outcome", "case Err<E, A> err -> new Err<>(err.error());") + "\n        };\n    }\n\n    "
      + jv("Outcome", "default <B> Outcome<E, B> andThen", "case Err<E, A> err").replace("\n", "\n    ") + "\n        };\n    }\n}\n" + jv("Outcome", "record Ok<E, A>", "record Err<E, A>")
      + "\n\n" + jv("Outcome", "static Outcome<BakeErr, String> makeLoaf", "return check") + "\n}")
L = {
 "id": "fp-07", "format": 2,
 "title": "Errors as values: sealed results, Result and Either",
 "minutes": 65,
 "goal": "By the end, you can choose an exception, a sealed result, `Result` or `Either` for a failure. You can also write a line of steps that stops at the first error, and a check that reports all errors.",
 "before": [{"id": "fp-06", "idea": "`?:` looks at `null`, and a `null` does not say why there is no value."},
            {"id": "gen-04", "idea": "With `out`, a type with a subtype in it counts as the type with the supertype in it."}],
 "warmup": {
  "q": "`fun takeFlour(grams: Int): Int` throws `NotEnoughFlour` when the jar is empty. A new screen calls it and catches nothing. What occurs?",
  "options": ["The compile fails until the screen has a `catch`", "The call gives `null`", "It compiles, and the exception goes up until some code catches it", "Kotlin puts the exception in a `Result`"],
  "answer": 2,
  "why": "Kotlin has no checked exceptions. So the signature and the compile say nothing about the empty jar. In Java, a checked exception needs a `catch` or a `throws`."
 },
 "sections": [
  {"h": "A sealed result tells the caller what can fail", "body": S0, "figure": FIG0,
   "refs": [{"title": "Sealed classes and interfaces (Kotlin documentation)", "url": "https://kotlinlang.org/docs/sealed-classes.html", "kind": "docs"}],
   "try": {"title": "Add a failure", "minutes": 4,
    "steps": ["Run the command of the box from the `labs` folder. Compare the four lines with the branches of `advice`.",
              "In `Exhaustive.kt`, remove the slashes of `JarMissing`. Before you run, write which `when` will fail.",
              "Run, and read the line number in the message. Then add a branch, and run again.",
              "Undo the changes. Do step 2 in `ExhaustiveJava.java`."],
    "code": demo("Exhaustive"),
    "expect": "The first run prints `ok: 500 g left`, and then the advice for three failures. With `JarMissing`, the `when` in `advice` fails. The `when` in `main` compiles, because it looks only at `TakeResult`. Java says `the switch expression does not cover all possible input values`."}},
  {"h": "One type joins the steps, and an error skips the rest", "body": S1, "figure": FIG1,
   "try": {"title": "Follow three batters", "minutes": 4,
    "steps": ["Read `Outcome.kt`. For 500 g, -1 g and 5,000 g, write the steps that print a name.",
              "Run the command of the box, and compare.",
              "In `map`, change `is Outcome.Err -> this` to `is Outcome.Err -> Outcome.Err(error)`. Run, and compare the output.",
              "Undo the change. Run `OutcomeJava`, and find the line that makes a new `Err`."],
    "code": demo("Outcome"),
    "expect": "500 g prints three names and `Ok(value=LOAF FROM DOUGH)`. -1 g prints only `check`, and then `Err(error=Invalid(why=flour<=0))`. 5,000 g prints `check` and `mix`, and then `Err(error=BowlTooSmall)`. The change compiles and gives the same output, with one more object for each error."}},
  {"h": "`runCatching` also catches the cancel", "body": S2, "figure": FIG2,
   "refs": [{"title": "runCatching (Kotlin API)", "url": "https://kotlinlang.org/api/core/kotlin-stdlib/kotlin/run-catching.html", "kind": "docs"}],
   "try": {"title": "Cancel an order", "minutes": 5,
    "steps": ["Read part 1 of `RunCatchingTrap.kt`. Write what `orders` has at the end.",
              "Run the command of the box. Compare part 1 with part 2.",
              "Read part 3 of the output. Say which of the two functions throws.",
              "Run `RunCatchingTrapJava`, and find the `catch` that takes too much."],
    "code": demo("RunCatchingTrap"),
    "expect": "Part 1 ends with `orders: [placed the order]`. Part 2 ends with `cancelled=true, orders: []`. In part 3, `map` throws. In Java, `catch (Exception e)` takes the `InterruptedException`, and the thread places the order."}},
  {"h": "Stop at the first error, or collect all of them", "body": S3, "figure": FIG3,
   "refs": [{"title": "Working with typed errors (Arrow documentation)", "url": "https://arrow-kt.io/learn/typed-errors/working-with-typed-errors/", "kind": "docs"}],
   "try": {"title": "Two errors, and then one", "minutes": 5,
    "steps": ["Read `EitherDemo.kt`. Write the output of the first three lines.",
              "Run the command of the box, and compare.",
              "Change `accumulate(-5, \"oz\")` to `accumulate(250, \"oz\")`. Write the new line, and run.",
              "Undo the change. Run `EitherDemoJava`, and count the lines for one rule."],
    "code": demo("EitherDemo"),
    "expect": "The first two lines are in the text. The third is `Either.Right(Amount(amount=250, unit=g))`. With 250 and `oz`, the output is `Either.Left([UnsupportedUnit(unit=oz)])`: it is still a list, with one element. The last lines show `Either.catch` with the text `2OO`, which has two letters O."}},
  {"h": "At the edge, one exception becomes a value", "body": S4, "figure": FIG4,
   "refs": [{"title": "KEEP-0441: rich errors", "url": "https://github.com/Kotlin/KEEP/blob/main/proposals/KEEP-0441-rich-errors-motivation.md", "kind": "read"}],
   "try": {"title": "Throw four exceptions", "minutes": 4,
    "steps": ["Read the function `reserve` in `AtTheEdge.kt`. Write which of the four exceptions it keeps.",
              "Run the command of the box, and compare.",
              "Run the Java twin. Say why it needs no line that throws the others again.",
              "Find one `catch (e: Exception)` in your own code. Write which exception it expects."],
    "code": demo("AtTheEdge"),
    "expect": "`reserve` keeps only `SocketTimeoutException`, and gives `Either.Left(ShopClosed)`. The other three are thrown. With no problem, it gives `Either.Right(basket-1)`. In Java, a `catch` for one type lets the others go on."}}
 ],
 "analogy": "Picture a kitchen line for bread. A cook mixes the dough, and gives it to the oven. If there is too much flour for the bowl, the cook writes a note. The note goes past the oven, to the end of the line. There you find a loaf, or a note with the reason.\n\nThe cook and the oven are steps. The note is `Err`, or a `Left`. An exception is a different cook, who throws the bowl across the room, and you must hope that a person catches it.\n\nThe picture breaks in one place. A real cook can react to the note and bake with less flour. In the line of `andThen`, no step reads the note. If you want that, you must write it.",
 "in_your_world": "In a service, the edge is the HTTP client, the database and the queue. Change the few exceptions that you expect there into your own error type. In the middle, use that type. At the other edge, one `when` makes the HTTP status or the text. In Spring, also look for `runCatching` in suspend functions: it can hide a cancel.",
 "mistake": "The usual mistake is `fun order(item: Item): Result<Delivery>`, because `Result` is in the library. The caller sees only that it can fail. To learn how, the caller must look at classes of exceptions, and no `when` is exhaustive.\n\nUse a sealed error type: `Either<ShopError, Delivery>`, or your own sealed result. Keep `Result` near the code that throws.",
 "compare": {
  "title": "The same `Outcome` in Java and Kotlin",
  "java": {"title": "OutcomeJava.java", "src": CJ}, "kotlin": {"title": "Outcome.kt", "src": CK},
  "note": "The two versions printed the same steps, and the same results.\n\nJava has the two parameters `E` and `A` on each record, because it has no `Nothing`. Its `Err` branch makes a new object, only to change a type.\n\nIn Kotlin, `out` and `Nothing` make each `Err` fit. `inline` copies `map` and `andThen` into the caller, so the lambdas make no object."
 },
 "worked": {
  "title": "One button that collects first, and then stops",
  "steps": [
   {"say": "The cook types a line and presses \"order it\". The line has two checks. Then the shop has two steps: the basket, and the time. Before you read on, choose for each group: collect, or stop at the first error?",
    "code": "250 g   -5 oz   250 oz   5000 g   800 g", "lang": "text"},
   {"say": "The two checks do not need each other, so collect. The shop needs a correct line, and the time needs the basket, so stop. `mapLeft` puts the two kinds of error into one type for the screen, and `bind` stops the block at a `Left`.",
    "code": kt("OrderScreen", "fun orderIt", "in $minutes minutes") + "\n}", "lang": "kotlin", "alt_code": jv("OrderScreen", "static Outcome<ScreenError, String> orderIt", "in \" + minutes") + "\n        });\n    };\n}", "alt_lang": "java"},
   {"say": "Make the text in one place. The `when` has no `else`. So a new error of the shop stops the compile here, and a person must write its text.",
    "code": kt("OrderScreen", "fun message", "after your guests") + "\n    }\n}", "lang": "kotlin", "alt_code": jv("OrderScreen", "static String message", "after your guests") + "\n        };\n    };\n}", "alt_lang": "java"},
   {"say": "Run `OrderScreen`. This is the output on the test Mac, and the Java twin printed the same lines. The second line has two problems in one message. The last two lines stop at the first step that failed.",
    "code": "250 g: 250 g in 45 minutes\n-5 oz: Correct 2 thing(s) in this line\n250 oz: Correct 1 thing(s) in this line\n5000 g: The shop does not have it\n800 g: It comes in 150 minutes, after your guests", "lang": "text"}
  ]
 },
 "lab": {
  "title": "Check a line, order it, and let the cancel go on",
  "minutes": 15,
  "files": ["labs/functional/src/main/kotlin/workbench/functional/l07/Validation.kt", "labs/functional/src/main/kotlin/workbench/functional/l07/Pipeline.kt",
            "labs/functional/src/main/kotlin/workbench/functional/l07/SafeCatching.kt", "labs/functional/src/main/kotlin/workbench/functional/l07/Model.kt"],
  "run": "./gradlew :functional:test --tests 'workbench.functional.l07.*'",
  "steps": [
   "Run the tests from the `labs` folder. On the test Mac, ten of twelve failed. Nine stopped at a `TODO`, and one is the test with the cancel.",
   "In `Validation.kt`, write `checkName` and `checkNote`. The two rules above them show the form.",
   "Write `validate` with `zipOrAccumulate`. Keep the order name, amount, unit, note.",
   "In `Pipeline.kt`, write `order` as one `either` block. Use `bind` for the two calls that can fail, and `ensure` for the time.",
   "In `SafeCatching.kt`, throw the `CancellationException` again. Run the tests until all twelve pass."
  ],
  "hints": [
   "Each lambda of `zipOrAccumulate` can call a rule directly: `{ checkName(form.name) }`. The last lambda gets the four values and makes the `Ingredient`.",
   "In `order`, put the minutes into a `val`. Then write `ensure(minutes < LATEST_MINUTES) { KitchenError.TooLate(minutes) }`.",
   "Import `CancellationException` from `kotlin.coroutines.cancellation`, and `either` and `zipOrAccumulate` from `arrow.core.raise`."
  ],
  "done_when": "All twelve tests in `ErrorsAsValuesTest` pass."
 },
 "drill": {
  "title": "The line from memory",
  "minutes": 5,
  "prompt": "Close this page. Write `Outcome<E, A>` with its two cases, `map` and `andThen`. Choose the types so that an error goes on with no new object. Then chain `checkBatter`, `mix` and `bake`.",
  "answer": {"lang": "kotlin", "src": CK, "alt": {"lang": "java", "src": CJ}}
 },
 "recap": [
  "Put an expected failure into the return type. Keep exceptions for bugs and broken machines.",
  "A `when` on a sealed type with no `else` stops the compile when a person adds a case.",
  "`andThen` runs a step only after a success. An error skips the rest, with no change.",
  "`runCatching` catches each `Throwable`, also the `CancellationException`. Throw that one again.",
  "`either { }` stops at the first error. `zipOrAccumulate` runs all checks and collects the errors.",
  "`Either.catch` lets a cancel and an `OutOfMemoryError` go on."
 ],
 "quiz": [
  {"q": "Each caller of `takeFlour` must handle an empty jar, and the compiler must check it. Which return type do you use?",
   "options": ["`Int`, with a comment about the exception", "`Result<Int>`, from `runCatching`", "`Int?`", "`Either<JarFailure, Int>`, and `JarFailure` is sealed"],
   "answer": 3,
   "why": "Only the sealed error type names the failures, and a `when` on it must have each case. The error side of `Result` is a `Throwable`. `Int?` does not give the reason."},
  {"q": "In a coroutine, `val r = runCatching { shop.ask(item) }` waits, and then `orders.add(entry)` runs. The cancel comes during the wait. What occurs?",
   "options": ["The coroutine stops, and `add` does not run", "`r` is a failure, and `add` runs", "`runCatching` throws the exception again", "The cancel has no effect until `ask` gives its value"],
   "answer": 1,
   "why": "`runCatching` makes a failure from the `CancellationException`. `add` has no pause, so nothing stops it. The demo placed the order in the same way."},
  {"q": "`runCatching { parse(text) }.map { toRecipe(it) }`: `parse` is successful, and `toRecipe` throws. What does the line do?",
   "options": ["It throws the exception of `toRecipe`", "It gives a failure with that exception", "It gives the first success", "It gives a success with `null`"],
   "answer": 0,
   "why": "`map` does not catch. `mapCatching` gives the failure. In part 3 of the demo, `map` threw, and `mapCatching` did not."},
  {"q": "A form has a title and a cooking time, and the two are wrong. The user must see the two errors at one time. What do you use?",
   "options": ["`either` with two calls of `ensure`", "Two steps with `andThen`", "`zipOrAccumulate`", "`Either.catch`"],
   "answer": 2,
   "why": "The checks do not need each other, so collect. `ensure` and `andThen` stop at the first error. `Either.catch` is for code that throws."},
  {"q": "`open?.let { menu.add(it) } ?: run { menu.add(suggest()) }` ran the two blocks when `add` gave `null`. Now `add` gives an `Either`. When does `run` run?",
   "options": ["When `add` gives a `Left`", "Each time", "Only when `add` throws", "Only when `open` is `null`"],
   "answer": 3,
   "why": "`?:` looks only at `null`, and an `Either` is never `null`. So the left side is `null` only when no dish is open. The failure is now a `Left` that you can see.",
   "from": "fp-06"}
 ],
 "flashcards": [
  {"front": "The jar has no flour. Is that an exception or a value?", "back": "A value. You expect it, and the caller must decide what to do. An exception is for a bug or a broken machine."},
  {"front": "Why do you write no `else` in a `when` on a sealed type?", "back": "Then a new case stops the compile at each `when` that does not handle it."},
  {"front": "What does `runCatching` catch?", "back": "Each `Throwable`, also `OutOfMemoryError` and `CancellationException`."},
  {"front": "`Result.map` or `Result.mapCatching`: which one catches an exception of its lambda?", "back": "`mapCatching`. `map` lets the exception out."},
  {"front": "Two `ensure` calls in `either { }` are false. What comes back?", "back": "Only the first error. Use `zipOrAccumulate` to collect the two."},
  {"front": "Does `Either.catch` keep a `CancellationException`?", "back": "No. It throws it again, and an `OutOfMemoryError` too."},
  {"front": "Why can Kotlin give `this` back in the `Err` branch of `map`?", "back": "`Err<E>` is an `Outcome<E, Nothing>`. With `out`, that is an `Outcome<E, B>` for each `B`."}
 ],
 "terms": [
  {"term": "Expected failure", "plain": "A failure in normal use, such as an empty jar. The caller must decide what to do."},
  {"term": "Checked exception", "plain": "In Java, an exception that a method must list. The caller must catch it or list it too. Kotlin has none."},
  {"term": "Exhaustive when", "plain": "A `when` with a branch for each subtype of a sealed type, and no `else`."},
  {"term": "Railway-oriented programming", "plain": "Steps on two tracks: after the first failure, the value stays on the failure track, and later steps do not run."},
  {"term": "Either", "plain": "A type with two cases. In Arrow, `Left` has an error and `Right` has a value."},
  {"term": "Fail fast", "plain": "Stop at the first error, and run no later step."},
  {"term": "Error accumulation", "plain": "Run all checks that do not need each other, and give all the errors back together."}
 ],
 "explain_back": {
  "prompt": "A colleague wants `fun order(item: Item): Result<Delivery>`, \"because `Result` is the way of Kotlin to return errors\". Explain why it does not fit, and what you use.",
  "answer": "The error side of `Result` is a `Throwable`. So the signature says that the order can fail, but not how. The caller cannot see the difference between no stock, a late delivery and a closed shop, and no `when` is exhaustive. Also, a `Result` comes mostly from `runCatching`, and that catches a cancel too. I write a sealed `ShopError`, and give back `Either<ShopError, Delivery>`, or a sealed result if we do not want Arrow. A new failure then stops the compile at the correct places. A bug stays an exception."
 },
 "deeper": {
  "minutes": 4,
  "body": "The rules in this lesson have `Raise<FormError>` as a receiver. In Kotlin 2.4.21, you can also write it as a context parameter: `context(_: Raise<FormError>) fun checkedUnit(unit: String): String`. With the imports from `arrow.core.raise.context`, this compiled on the test Mac with no compiler option, and gave `Either.Left(UnsupportedUnit(unit=oz))`.\n\nFor a list, `mapOrAccumulate` checks each element. The amounts 10, -1, 20 and -2 gave `Either.Left([InvalidAmount(amount=-1), InvalidAmount(amount=-2)])`.\n\nSometimes a step must read the note. `recover` runs a block for a `Left`, and that block can fail again. Use it to try a second shop when the first one is closed. `mapLeft` only changes the error.\n\nThe issue 1814 of kotlinx.coroutines asks for a `runCatching` that throws the cancel again. It opened in February 2020, and it was open on 15 December 2026."
 },
 "sources": [
  {"title": "Exceptions (Kotlin documentation)", "url": "https://kotlinlang.org/docs/exceptions.html"},
  {"title": "KEEP-0127: the design of Result", "url": "https://github.com/Kotlin/KEEP/blob/main/proposals/stdlib/KEEP-0127-result.md"},
  {"title": "KEEP-0441: rich errors, motivation and rationale", "url": "https://github.com/Kotlin/KEEP/blob/main/proposals/KEEP-0441-rich-errors-motivation.md"},
  {"title": "Issue 1814 of kotlinx.coroutines: a runCatching for coroutines", "url": "https://github.com/Kotlin/kotlinx.coroutines/issues/1814"}
 ]
}

# the stage: the lesson in steps, at the top of the page (brief/gen/fp07_stage.py)
from fp07_stage import STAGE
L["stage"] = STAGE
save(L, 7.0)
