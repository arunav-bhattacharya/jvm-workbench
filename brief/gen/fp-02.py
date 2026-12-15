"""Lesson fp-02, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/fp-02.py

Each output and each compiler message in this lesson comes from a run or a compile of a lab demo on the test Mac
(Apple M2 Max, 12 cores, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21, Gradle with --offline). The runs are listed in
brief/retrofit/fp-02.md.
"""
import json, pathlib, re, sys, textwrap
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, figure, sequence

UNIT = "l02"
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
def grid(label, cols, rows, wide, left=190):
    """A comparison: the same rows for each column. rows: (name, [(text, hue), ...]). A cell text can be (wide, phone)."""
    n, pick = len(cols), (lambda t: t if isinstance(t, str) else t[0 if wide else 1])
    if wide:
        s, w = Svg(700, 34 + len(rows) * 42, label), (690 - left - 12 * (n - 1)) / n
        for c, name in enumerate(cols):
            s.text(left + c * (w + 12) + w / 2, 18, pick(name), "lbl")
        for r, (name, cells) in enumerate(rows):
            y = 30 + r * 42
            s.text(10, y + 21, pick(name), "lbl", "start")
            for c, (t, hue) in enumerate(cells):
                s.card(left + c * (w + 12), y, w, 32, pick(t), hue)
        return s.svg()
    s, w = Svg(340, 26 + len(rows) * 62, label), (320 - 8 * (n - 1)) / n
    for c, name in enumerate(cols):
        s.text(10 + c * (w + 8) + w / 2, 16, pick(name), "lbl sm")
    for r, (name, cells) in enumerate(rows):
        y = 26 + r * 62
        s.text(170, y + 14, pick(name), "cap sm")
        for c, (t, hue) in enumerate(cells):
            s.card(10 + c * (w + 8), y + 22, w, 30, pick(t), hue, "lbl sm")
    return s.svg()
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
S0 = """Store a check in a `val`, put it in a list, and give each guest a different list. `ChecksAsValues` does that with three guests and four dishes.

You plan a dinner. Each dish must pass some checks: ready in an hour, with an autumn ingredient, with no meat for Sam, with no nuts for Alex. One method with an `if` for each guest gets longer with each new guest. With checks as values, a new guest is one new list.

""" + pair(kt("ChecksAsValues", "typealias Check", "typealias Check") + "\n\n" + kt("ChecksAsValues", "val readyInAnHour", "val readyInAnHour") + "\n" + kt("ChecksAsValues", "val meatFree", "val noNuts") + "\n\n" + kt("ChecksAsValues", "val everyone", "val forAlex") + "\n\n" + kt("ChecksAsValues", "fun firstProblem", "fun firstProblem"),
           jv("ChecksAsValues", "READY_IN_AN_HOUR =", "d.minutes() > 60") + "\n" + jv("ChecksAsValues", "MEAT_FREE =", "d.nuts() ?") + "\n\n" + jv("ChecksAsValues", "EVERYONE =", "List.of(NO_NUTS") + "\n\n" + jv("ChecksAsValues", "static Problem firstProblem", "if (p != null)") + "\n    }\n    return null;\n}") + """

Read the type `(Dish) -> Problem?` from left to right: a dish goes in, and a problem or `null` comes out. It is a function type, and it is a type like `Int`. `Check` is a second name for it, from `typealias`. The compiler treats the two names as the same type.

`firstProblem` receives the list, and does not know any check. On the test Mac (Apple M2 Max, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21), the demo printed:

```text
pumpkin soup: everyone=ok, Sam=ok, Alex=ok
slow roast: everyone=too-slow, Sam=too-slow, Alex=too-slow
leek and bacon tart: everyone=ok, Sam=has-meat, Alex=ok
strawberry cake: everyone=out-of-season, Sam=out-of-season, Alex=has-nuts
```

The order of the list is a rule too. The cake has two problems, and Alex gets `has-nuts` because that check is first in that list.

What is a function value on the JVM? It is an object. A Kotlin function with one parameter is an object of `kotlin.jvm.functions.Function1`, an interface with one method, `invoke`. `check(d)` is the short form of `check.invoke(d)`.

Java has no function types. It has functional interfaces: interfaces with one abstract method, such as `Function<Dish, Problem>`. You call the value with the name of that method, here `apply`.

Next action: do the box below, and give Alex the checks in a different order."""
G0 = [("everyone", ["readyInAnHour", "autumnOnly"], "ok"), ("Sam", ["readyInAnHour", "autumnOnly", "meatFree"], "has-meat"), ("Alex", ["noNuts", "readyInAnHour", "autumnOnly"], "ok")]
def fig0(wide):
    label = ("Three lists of checks for the leek and bacon tart, and one answer for each. Everyone: readyInAnHour and autumnOnly, the answer is ok. "
             "Sam: the same two and meatFree, the answer is has-meat. Alex: noNuts and the same two, the answer is ok.")
    hue = lambda t: "acc" if t == "meatFree" else "sky"
    end = lambda t: "bad" if t == "has-meat" else "mint"
    if wide:
        s, rows = Svg(700, 236, label), ["noNuts", "readyInAnHour", "autumnOnly", "meatFree"]
        for c, (guest, checks, answer) in enumerate(G0):
            x = 20 + c * 240
            s.text(x + 90, 18, guest)
            for t in checks:
                s.card(x, 30 + 36 * rows.index(t), 180, 30, t, hue(t))
            s.line(x + 90, 30 + 36 * rows.index(checks[-1]) + 36, x + 90, 190, "ln", True)
            s.card(x, 197, 180, 32, answer, end(answer))
        return s.svg()
    s, y = Svg(340, 372, label), 0
    for guest, checks, answer in G0:
        s.text(85, y + 18, guest)
        for i, t in enumerate(checks):
            s.card(10, y + 28 + 30 * i, 150, 26, t, hue(t))
        m = y + 28 + 15 * len(checks) - 2
        s.line(168, m, 218, m, "ln", True).card(226, m - 16, 104, 32, answer, end(answer))
        y += 28 + 30 * len(checks) + 14
    return s.svg()
FIG0 = figure("One function with three lists gives three guests their own answer",
              "The leek and bacon tart goes through the list of each guest, from the first check to the last. Only the list of Sam has `meatFree`.",
              fig0(True), fig0(False),
              "From `ChecksAsValues` on the test Mac, the same in each of three runs. One function, `firstProblem`, gave the three answers.")

# ------------------------------------------------------------------ part 2
S1 = """Use a lambda for a short rule, and a reference when the rule already has a name. These are two of four forms that give a function value. `FourWays` writes one check in each form: does this dish take more than 60 minutes?

""" + pair(kt("FourWays", "// 1. A lambda.", "override fun invoke") + "\n}", jv("FourWays", "// 1. A lambda.", "@Override public boolean test(Integer minutes) { return minutes > maxMinutes") + "\n}") + """

The four values have the same type, so they go into one list. The program called each of them with three times:

```text
45 -> [false, false, false, false]
90 -> [true, true, true, true]
-5 -> [false, true, false, false]
```

The second value says `true` for -5, because an anonymous function has its own `return`. A negative time is an error, and that form reports it.

A lambda gives the value of its last expression. A `return` in this lambda does not compile. Wrong line 1 of the demo gave `'return' is prohibited here.` For an early exit, put a label on the lambda, and write `return@slow true`. In Java, a `return` in a lambda leaves only the lambda.

A lambda with one parameter can leave out its name, and use `it`. A reference has more than one form:

- `::isTooSlow` is a function with a name.
- `Guest::waits` is unbound: the guest is the first argument of the call.
- `Guest(30)::waits` is bound: it holds that one guest.
- `::Guest` is the constructor.

Two more types appear in real code. `Int.() -> Boolean` has a receiver: in the lambda, `this` is the number, so you can write `45.isQuarterHour()`. Java has no such type.

`((Int) -> Unit)?` is a function that can be absent. The parentheses are necessary. Without them, the `?` belongs to the result. Call it with `onHit?.invoke(minutes)`. In the demo, `check(90, tooSlowRef)` with no callback returned `true` and printed no line.

Next action: turn on the wrong line in the box below, and read the message."""
L1 = ("A comparison of four forms of one check, with three inputs. The lambda, the reference and the object say false for 45, true for 90 and false for minus 5. "
      "The anonymous function says false for 45, true for 90 and true for minus 5.")
n1 = [("false", "stone"), ("true", "mint"), ("false", "stone")]
R1 = [("lambda", n1), ("anonymous function", [("false", "stone"), ("true", "mint"), ("true", "acc")]), ("reference", n1), ("object of a class", n1)]
FIG1 = figure("The four forms agree on 45 and 90, and the early `return` changes the answer for -5",
              "The answer of each form to \"more than 60 minutes?\", for three times in minutes.",
              grid(L1, ["45", "90", "-5"], R1, True, left=170), grid(L1, ["45", "90", "-5"], R1, False),
              "From `FourWays` on the test Mac, the same in each of three runs. The four values are in one `List`.")

# ------------------------------------------------------------------ part 3
S2 = """Look at what your lambda becomes, because it decides how many objects a loop makes. A lambda that uses nothing from outside its body gave one object for each evaluation of the same line. A lambda that captures a value gave a new object each time.

To capture is to use a variable from the code around the lambda. `LambdaShapes` has the four cases:

""" + pair(kt("LambdaShapes", "fun nonCapturing", "fun topLevelRef") + "\n" + kt("LambdaShapes", "fun boundRef", "fun boundRef"), jv("LambdaShapes", "static LongUnaryOperator nonCapturing", "static LongUnaryOperator staticRef") + "\n" + jv("LambdaShapes", "static LongUnaryOperator boundRef", "static LongUnaryOperator boundRef")) + """

It compares two results of each function with `===`, which asks if the two are one object:

```text
non-capturing lambda: same object every time?  true
capturing lambda: same object every time?      false
capturing lambdas equal with == ?              false
unbound reference ::addRest: same object?      true
bound reference oven::adjust: same object?     false
```

The reason is simple. A captured value needs a place, and that place is a field of the new object. With nothing to hold, one object is enough for all calls. This is the result of a run and not a promise, so do not compare lambdas with `===` or `==`.

Where is the class of that object? The Kotlin compiler writes the body of the lambda as a private static method, and writes an `invokedynamic` instruction at the place of the lambda. At the first run of that line, the JVM makes a hidden class. There is no file for it on the disk. The demo printed `(hidden: true)`.

A Kotlin function reference is different. The build folder has the files `LambdaShapesKt$topLevelRef$1.class` and `LambdaShapesKt$boundRef$1.class`. The class extends `FunctionReferenceImpl`. In Java, the method reference has a hidden class too.

When is this important? Not for one click on a button. A capturing lambda in a loop that runs millions of times makes millions of objects, unless the JIT compiler removes them.

Next action: read the bytecode with the command in the box below."""
L2 = ("A comparison of four function values in Kotlin. Lambda with no capture: one object, no class file. Lambda that captures: a new object each time, no class file. "
      "Reference to a function: one object, a class file. Reference bound to an object: a new object each time, a class file.")
R2 = [("lambda, no capture", [("one", "mint"), ("no", "mint")]), ("lambda, captures", [("new each time", "acc"), ("no", "mint")]),
      ("::addRest", [("one", "mint"), ("yes", "stone")]), ("oven::adjust", [("new each time", "stone"), ("yes", "stone")])]
FIG2 = figure("A function value that holds something is a new object each time",
              "Four Kotlin function values: the number of objects, and a class file in the build folder.",
              grid(L2, ["Objects", "Class file"], R2, True, left=200), grid(L2, ["Objects", "Class file"], R2, False),
              "From `LambdaShapes` and from the files of the build folder on the test Mac, with Kotlin 2.4.21. In Java, the two references have no class file.")

# ------------------------------------------------------------------ part 4 (the video is at this index)
S3 = """Find each `var` that a lambda changes, and make sure that only one thread runs that lambda. Such a `var` is not local any more.

`makeCounter` returns a lambda that uses `count`. The function is at its end, and the count goes on:

""" + pair(kt("Counters", "fun makeCounter", "return { ++count }") + "\n}", jv("Counters", "static IntSupplier makeCounter", "return () -> ++count[0]") + "\n}") + """

A closure is a function value together with the variables that it captured. Picture a recipe card with a note: "my oven is hot, take five minutes off". The note is not on the card. It is on a board on the wall, and the card says where. Give the card to a friend, and you two share one note.

`Counters` shows it. The closure `a` printed 1, 2, 3. A second name for it, `friend`, gave 4, and then `a` gave 5. The closure `b`, from a second call of `makeCounter`, gave 1.

Where is the board? The compiler moves the captured `var` into a small object on the heap, a Ref box. The demo looked at the lambda, and found one field of the type `kotlin.jvm.internal.Ref$IntRef`. Java refuses this capture: `local variables referenced from a lambda expression must be final or effectively final`. So Java programmers write the box themselves, as an array with one element.

Now four threads share one closure. In `CapturedRace`, each thread does `total += 1` 250,000 times, ten times over. Here are five of the ten lines of one run:

```text
run  1: expected 1,000,000, got   347,057 (lost 652,943)
run  2: expected 1,000,000, got   503,387 (lost 496,613)
run  3: expected 1,000,000, got   503,561 (lost 496,439)
run  4: expected 1,000,000, got   523,177 (lost 476,823)
run  5: expected 1,000,000, got 1,000,000 (lost 0)
```

`total += 1` is a read, an addition and a write. Two threads read 41, and the two write 42. The field has no lock and is not volatile. Your numbers will differ.

Two fixes gave exactly 1,000,000 in each of ten rounds:

1. Share nothing. Each task counts in its own `var` and returns it, and one thread adds the four results. Start with this one.
2. Share a safe object through a `val`, such as an `AtomicLong`.

Next action: run the race in the box below, and count the rounds that look correct."""
L3 = ("A sequence of three parties: thread A, the Ref box, and thread B. The box has 41. Thread A reads 41, and thread B reads 41. Thread A writes 42. "
      "Thread B writes 42 again, so one addition is lost.")
P3 = [("thread A", "mint"), (("the Ref box", "Ref box"), "lilac"), ("thread B", "mint")]
R3 = [("reply", 1, 0, "reads 41"), ("reply", 1, 2, "reads 41"), ("call", 0, 1, "writes 42"), ("call*", 2, 1, ("writes 42 again", "writes 42")), ("note", 1, "one addition is lost", "")]
FIG3 = figure("Two threads read 41, and the two write 42, so one addition is lost",
              "Two of the four threads and the one Ref box that they share. Read from the top to the bottom.",
              sequence(L3, P3, R3, True), sequence(L3, P3, R3, False),
              "The numbers 41 and 42 are an example of one lost update. In run 1 of `CapturedRace` on the test Mac, 652,943 of 1,000,000 additions were lost.")

# ------------------------------------------------------------------ the record
CK = kt("ChecksAsValues", "typealias Check", "typealias Check") + "\n\n" + kt("ChecksAsValues", "val meatFree", "val meatFree") + "\n\n" + kt("ChecksAsValues", "fun firstProblem", "fun firstProblem") + "\n\n" + kt("FourWays", "// A function type that can be null", "return hit") + "\n}\n\n" + kt("Counters", "/** A closure: the", "return { ++count }") + "\n}"
CJ = jv("ChecksAsValues", "MEAT_FREE =", 'd.diet().equals("meat")') + "\n\n" + jv("ChecksAsValues", "static Problem firstProblem", "if (p != null)") + "\n    }\n    return null;\n}\n\n" + jv("FourWays", "// A callback that the caller", "return hit") + "\n}\n\n" + jv("Counters", "/** A closure: the", "return () -> ++count[0]") + "\n}"
DK = kt("Counters", "/** A closure over", "fun scaleFor") + "\n\n" + kt("Counters", "/** A closure: the", "return { ++count }") + "\n}\n\n// scaleFor(6, 4)(200) is 300, and scaleFor(6, 4)(250) is 375.\n// The compiler moves `count` into a Ref$IntRef box on the heap."
DJ = jv("Counters", "/** A closure over", "return grams ->") + "\n}\n\n" + jv("Counters", "/** A closure: the", "return () -> ++count[0]") + "\n}\n\n" + jv("Counters", "// Wrong line", "// static IntSupplier wrong")
L = {
 "id": "fp-02", "format": 2,
 "title": "Function types, lambdas and closures",
 "minutes": 55,
 "goal": "By the end, you can keep functions in values and lists, and read a Kotlin function type. You can find a captured `var` that two threads share, and remove it.",
 "before": [{"id": "fp-01", "idea": "A pure function reads only its arguments, and changes nothing outside it."},
            {"id": "conc-03", "idea": "`count++` is a read, an addition and a write. Two threads that do it at the same time lose updates."}],
 "warmup": {
  "q": "`makeCounter()` has a local `var count = 0`, and returns the lambda `{ ++count }`. Four threads share that one lambda. What happens to the count?",
  "options": ["Each thread gets its own copy of `count`", "Updates can be lost, because the four threads share one variable", "It does not compile, because `count` is local", "The count is exact, because Kotlin protects a captured variable"],
  "answer": 1,
  "why": "Kotlin moves the captured `var` into one object on the heap, with no lock. In `CapturedRace`, four threads added 1,000,000 times, and one round ended at 347,057. The Java compiler refuses a captured local that changes."
 },
 "sections": [
  {"h": "A function is a value that you can put in a list", "body": S0, "figure": FIG0,
   "refs": [{"title": "Higher-order functions and lambdas (Kotlin documentation)", "url": "https://kotlinlang.org/docs/lambdas.html", "kind": "docs"}],
   "try": {"title": "Change the order of the checks", "minutes": 4,
    "steps": ["Run the command of the box from the `labs` folder, and read the line of the strawberry cake.",
              "Change `listOf(noNuts) + everyone` to `everyone + noNuts`. Write the new answer of Alex for the cake.",
              "Run again, and compare. Then undo the change.",
              "Read the last line. Find the check that prints it, and read its type."],
    "code": demo("ChecksAsValues"),
    "expect": "After the change, the cake gives `Alex=out-of-season`, because `autumnOnly` now runs before `noNuts`. The last line starts with `looked at Dish`. It comes from `logAll`, which has the type `(Any) -> Problem?`. A function that takes any object also fits in a `List<Check>`."}},
  {"h": "Four forms give a function value", "body": S1, "figure": FIG1,
   "try": {"title": "Use `return` in a lambda", "minutes": 4,
    "steps": ["Run the command of the box, and read the line for -5.",
              "Remove the slashes of the line `val wrong`, and run. Read the message.",
              "Put the slashes back. Read `tooSlowLabel`, which has the same early exit with a label.",
              "In the Java twin, find `TOO_SLOW_RETURN`, and see that its `return` needs no label."],
    "code": demo("FourWays"),
    "expect": "The first run gives `-5 -> [false, true, false, false]`, and then `with a label, -5 -> true`. The wrong line stops the build with `'return' is prohibited here.` The Java twin prints the same first four answers, with `with a return in the lambda, -5 -> true`."}},
  {"h": "A lambda becomes a method and an object", "body": S2, "figure": FIG2,
   "refs": [{"title": "What is new in Kotlin 2.0.0 (Kotlin documentation)", "url": "https://kotlinlang.org/docs/whatsnew20.html", "kind": "docs"}],
   "try": {"title": "Find the lambda in the bytecode", "minutes": 4,
    "steps": ["Run the command of the box. Write which function values are one object.",
              "Run `ls functional/build/classes/kotlin/demo/workbench/functional/l02/demo`, and look for names with `$`.",
              "Run `javap -p -c -cp functional/build/classes/kotlin/demo workbench.functional.l02.demo.LambdaShapesKt`.",
              "Find `nonCapturing`, `topLevelRef` and `nonCapturing$lambda$0` in its output."],
    "code": demo("LambdaShapes"),
    "expect": "The folder has `LambdaShapesKt$topLevelRef$1.class` and `LambdaShapesKt$boundRef$1.class`, and no file for a lambda. In the bytecode, `nonCapturing` has `invokedynamic`, and `topLevelRef` has `getstatic` for the field `INSTANCE`. The body of the lambda is `private static final long nonCapturing$lambda$0(long)`."}},
  {"h": "A captured `var` is one box that all holders share", "body": S3, "figure": FIG3,
   "try": {"title": "Lose updates, and then keep them", "minutes": 5,
    "steps": ["Run the command of the box. Count the rounds with `lost 0`.",
              "Run it again, and compare the count.",
              "Run `./gradlew :functional:demo -Pmain=workbench.functional.l02.demo.CapturedRaceFixedKt`.",
              "Read the two functions of `CapturedRaceFixed.kt`. Find the `var` that only one task uses."],
    "code": demo("CapturedRace"),
    "expect": "On the test Mac, the first 4 to 7 rounds of each run lost updates, and the rest were exact. Your count will differ. `CapturedRaceFixed` prints `[1000000]` two times: each of the ten rounds of each fix gave that number. The `var` that only one task uses is `mine`, in `ownCounts`."}}
 ],
 "analogy": "Picture a box of recipe cards. You can hold a card, put three cards in a row for dinner, or give a card to a friend. A function value is such a card.\n\nOne card has a note: \"my oven is hot, take five minutes off\". The note is on a board on the wall, and the card says where. The card with its note is a closure. The board is the box on the heap that holds the captured `var`.\n\nThe picture breaks in one place. With paper, your friend can copy the note. With a closure, there is no copy: each holder of the card reads and writes the same board.",
 "in_your_world": "Look for a `var` directly above a lambda that runs in a different place. Examples are `submit { }`, `thread { }`, and a callback of a client library. Kotlin gives no warning for it. Lists of functions are also common in service code: validators, filters of a request, rules of a price. When a class has only one method and no state, try a function type in its place.",
 "mistake": "The usual mistake is to test a shared counter a few times, see the correct number, and stop. In `CapturedRace`, rounds 8 to 10 of each run were exact, with the same wrong code.\n\nThe JIT compiler changes the loop after some rounds, and then the race is rare. With the interpreter only (`-Xint`), each of 30 rounds lost updates. So do not trust a correct number. Read the code, and find the `var` that two threads can reach.",
 "compare": {
  "title": "Checks, a callback and a counter in Kotlin and Java",
  "java": {"title": "Java twins of the demos", "src": CJ}, "kotlin": {"title": "From the Kotlin demos", "src": CK},
  "note": "Kotlin has function types, and Java has functional interfaces. So Kotlin calls each value as `check(d)`, and Java uses the method name of the interface: `apply`, `test`, `getAsInt`.\n\nA Kotlin type can say that a value is absent: `Problem?`, or `((Int) -> Unit)?` for a callback. In Java, `null` is a habit that the type does not show.\n\nKotlin lets a lambda change a captured `var`, and makes the box for you. Java refuses, and you write the box. Neither box is safe for two threads."
 },
 "worked": {
  "title": "Find the shared box in a recipe import",
  "steps": [
   {"say": "A recipe app imports a file of 1,000,000 recipes in groups of 50,000, on a pool with 4 threads. It counts the recipes that it saved. The correct count is 900,000. On the test Mac, 15 imports gave numbers between 275,141 and 368,355. Before you read on, find the variable that the threads share.",
    "code": kt("ImportRecipes", "fun importShared", "return saved") + "\n}", "lang": "kotlin", "alt_code": jv("ImportRecipes", "static int importShared", "return saved[0]") + "\n}", "alt_lang": "java"},
   {"say": "It is `saved`. The lambda of `submit` captures it, and each task runs on a pool thread. So `saved` is one Ref box, and 20 tasks add to it. The lambda of `forEach` is not the problem, because it runs inside the task. In Java, the box is the array `saved`.",
    "code": kt("CapturedRaceFixed", "var mine = 0L", "repeat(250_000)"), "lang": "kotlin", "alt_code": jv("CapturedRaceFixed", "long mine = 0", "for (int i"), "alt_lang": "java"},
   {"say": "The lines above show the safe form: a `var` that one task makes, and only that task uses. Do the same here. Each task returns its own count, and the calling thread adds the 20 numbers. On the test Mac, this gave 900000 in each of 15 imports.",
    "code": kt("ImportRecipes", "fun importAll", "return tasks.sumOf") + "\n}", "lang": "kotlin", "alt_code": jv("ImportRecipes", "static int importAll", "return total") + "\n}", "alt_lang": "java"},
   {"say": "A progress bar must read the number during the import, so here the threads must share something. Share a `LongAdder`, which is safe for many threads, and keep it in a `val`. It also gave 900000.",
    "code": kt("ImportRecipes", "fun importWithProgress", "tasks.forEach") + "\n}", "lang": "kotlin", "alt_code": jv("ImportRecipes", "static void importWithProgress", "for (Future<?> f : tasks)") + "\n}", "alt_lang": "java"}
  ]
 },
 "lab": {
  "title": "Checks as values, and a counter for eight threads",
  "minutes": 15,
  "files": ["labs/functional/src/main/kotlin/workbench/functional/l02/Checks.kt", "labs/functional/src/main/kotlin/workbench/functional/l02/Counters.kt"],
  "run": "./gradlew :functional:test --tests 'workbench.functional.l02.*'",
  "steps": [
   "Run the tests from the `labs` folder. On the test Mac, ten of ten failed: nine with `NotImplementedError`, and the test of the shared counter with a count that is too low.",
   "In `Checks.kt`, write `readyWithin`, `meatFree` and `inSeason`. Then make `seasonCheck` a reference to `inSeason`.",
   "Write `firstProblem`, `allProblems` and `suits`. `firstProblem` must stop at the first problem, because a later check can phone a guest.",
   "In `Counters.kt`, write `makeCounter`. Then repair `makeSharedCounter`, and keep its return type `() -> Long`.",
   "Run the tests until all ten pass. Then run them two more times."
  ],
  "hints": [
   "`checks.firstNotNullOfOrNull { check -> check(dish) }` stops at the first result that is not null. `mapNotNull` keeps each such result.",
   "The callback can be absent, so call it with `onProblem?.invoke(problem)`.",
   "Capture a `val` with an `AtomicLong`. Its `incrementAndGet()` is one step that no other thread can divide."
  ],
  "done_when": "All ten tests in `FunctionValuesTest` pass, three times in a row."
 },
 "drill": {
  "title": "Write two closures from memory",
  "minutes": 5,
  "prompt": "Close this page. Write `scaleFor(guests, serves)`: it returns a function from grams to `grams * guests / serves`. Then write `makeCounter()`. Add one comment: where does its `count` live after the return of the function? In Java, also write the line that the compiler refuses.",
  "answer": {"lang": "kotlin", "src": DK, "alt": {"lang": "java", "title": "CountersJava.java", "src": DJ}}
 },
 "recap": [
  "A function type such as `(Dish) -> Problem?` is a type like `Int`. Its values go into a `val`, a list or a parameter.",
  "A lambda, an anonymous function, a reference and an object of a class can all have that type.",
  "On the JVM, a function value is an object. In the demo, a value that captured something was a new object each time.",
  "A closure keeps the variables that it captured. Kotlin moves a captured `var` into one Ref box on the heap.",
  "All holders of a closure share its box, with no lock. Let each task count its own work, and add the results in one thread."
 ],
 "quiz": [
  {"q": "`fun withExtra(extra: Long): (Long) -> Long = { it + extra }`. On the test Mac, what does `withExtra(5) === withExtra(5)` give?",
   "options": ["`true`, because the two lambdas have the same code", "`false`, because each lambda holds its own `extra`", "`true`, because `5` is the same number", "Nothing: `===` does not compile for functions"],
   "answer": 1,
   "why": "The lambda captures `extra`, so each evaluation makes a new object with a field for it. `LambdaShapes` printed `false` for the same function. A lambda that captured nothing printed `true`."},
  {"q": "Which parameter is a callback that the caller can leave out?",
   "options": ["`onProblem: (Problem) -> Unit?`", "`onProblem: (Problem?) -> Unit`", "`onProblem: Problem.() -> Unit`", "`onProblem: ((Problem) -> Unit)? = null`"],
   "answer": 3,
   "why": "The parentheses make the full function type nullable. Without them, the `?` belongs to the result `Unit`. The second one takes a problem that can be null, and the third one has a receiver. You call the correct one with `onProblem?.invoke(p)`."},
  {"q": "Which line makes a file of its own in the build folder, with Kotlin 2.4.21?",
   "options": ["`val f = ::isTooSlow`", "`val f = { m: Int -> m > 60 }`", "`val f = { m: Int -> m > limit }`, which captures `limit`", "`val f = Rest { 10 }`, for a `fun interface`"],
   "answer": 0,
   "why": "The folder has `FourWaysKt$tooSlowRef$1.class` for the reference. The lambdas, with or without a capture, and the `fun interface` have a hidden class that the JVM makes at run time."},
  {"q": "Four pool threads import recipes. Each task does `saved++` on one captured `var saved = 0`. What is `saved` at the end?",
   "options": ["Exact, because Kotlin makes a captured `var` safe for threads", "The count of one thread, because each thread has a copy", "Often too low, because all threads change one box", "Nothing: the Kotlin compiler refuses the capture"],
   "answer": 2,
   "why": "The compiler moves `saved` into one Ref box. `saved++` is a read, an addition and a write, so updates are lost. `ImportRecipes` gave 368,355 in place of 900,000. Let each task return its own count."},
  {"q": "`Function1` is declared `Function1<in P1, out R>`. Can `val logAll: (Any) -> Problem?` go into a `List<Check>`, where `Check` is `(Dish) -> Problem?`?",
   "options": ["Yes: a function that takes any object also takes a dish", "No, because `Any` is not a `Dish`", "Only with an unchecked cast", "Only when `Problem` is declared with `out`"],
   "answer": 0,
   "why": "The parameter of a function is an `in` position. So `(Any) -> Problem?` is a subtype of `(Dish) -> Problem?`. `ChecksAsValues` has this line, `listOf(logAll, readyInAnHour)`, and it compiled with no cast.",
   "from": "gen-05"}
 ],
 "flashcards": [
  {"front": "What is a value of the type `(Dish) -> Problem?` on the JVM?", "back": "An object of `kotlin.jvm.functions.Function1`. `check(d)` calls its method `invoke`."},
  {"front": "How do you write a callback parameter that the caller can leave out?", "back": "`onProblem: ((Problem) -> Unit)? = null`. Call it with `onProblem?.invoke(p)`."},
  {"front": "How do you leave a lambda early in Kotlin?", "back": "With a label: `return@slow true`. A plain `return` gives `'return' is prohibited here.`"},
  {"front": "Which lambda was a new object at each evaluation?", "back": "The one that captured a value. The object needs a field for it."},
  {"front": "Where does a `var` live after a lambda captured it?", "back": "In a Ref box on the heap, such as `Ref$IntRef`. All holders of the lambda share it."},
  {"front": "What does javac say when a lambda changes a captured local?", "back": "`local variables referenced from a lambda expression must be final or effectively final`."},
  {"front": "Four threads must count together. What do you write first?", "back": "Each task counts in its own `var` and returns it. One thread adds the results."}
 ],
 "terms": [
  {"term": "Function type", "plain": "The type of a function value, such as `(Dish) -> Problem?`."},
  {"term": "Lambda", "plain": "A function with no name, written in the place where you use it: `{ d -> d.minutes > 60 }`."},
  {"term": "Function reference", "plain": "A function with a name, used as a value: `::isTooSlow` or `oven::adjust`."},
  {"term": "Functional interface", "plain": "An interface with one abstract method. Java uses it in the place of a function type."},
  {"term": "Capture", "plain": "To use, in a lambda, a variable from the code around it."},
  {"term": "Closure", "plain": "A function value together with the variables that it captured."},
  {"term": "Ref box", "plain": "The small object on the heap that holds a captured `var`, such as `Ref$IntRef`."}
 ],
 "explain_back": {
  "prompt": "Four threads call a lambda that changes a captured `var n = 0`, and counts are lost. A person on your team says: \"There is no shared field in my code.\" Explain where the shared field is, and what you change.",
  "answer": "The compiler makes it. A local variable is gone when its function returns, but the lambda lives longer. So Kotlin moves `n` into a small object on the heap, a Ref box, and the lambda holds that object. The four threads call the same lambda, so they read and write the same field. `n++` is a read, an addition and a write, and two threads can read the same old value. Java refuses to compile such a capture. I let each task count in its own `var` and return it, and then one thread adds the results. If a thread must read the count during the work, I capture a `val` with a `LongAdder`."
 },
 "deeper": {
  "minutes": 5,
  "body": "`javap -v` shows the last part of `invokedynamic`. The class file has a table with the name `BootstrapMethods`. Each entry names `LambdaMetafactory.metafactory` and a handle to the private static method with the body. For `nonCapturing`, the entry has the type `(Ljava/lang/Object;)Ljava/lang/Object;` and the type `(Ljava/lang/Long;)Ljava/lang/Long;`. So a `(Long) -> Long` works with `Long` objects, and not with the primitive `long`. `LongUnaryOperator` in the Java twin works with `long`.\n\nKotlin 2.0.0 made `invokedynamic` the default for lambdas. Such a lambda is not serializable, the `reflect()` function does not support it, and its `toString()` is less readable. The annotation `@JvmSerializableLambda` gives one lambda the old form. The compiler option `-Xlambdas=class` does it for a module. These five facts are not measured on the test Mac. Source: \"What is new in Kotlin 2.0.0\".\n\nA `fun interface` gives a function type a name of its own. `Rest { 10 }` in `LambdaShapes` makes an object of the interface `Rest` from a lambda, and it printed `(hidden: true)`. It is useful when Java code must implement the type."
 },
 "sources": [
  {"title": "Higher-order functions and lambdas (Kotlin documentation)", "url": "https://kotlinlang.org/docs/lambdas.html"},
  {"title": "What is new in Kotlin 2.0.0: lambda functions with invokedynamic (Kotlin documentation)", "url": "https://kotlinlang.org/docs/whatsnew20.html"},
  {"title": "Lambda Expressions (The Java Tutorials)", "url": "https://docs.oracle.com/javase/tutorial/java/javaOO/lambdaexpressions.html"}
 ]
}
save(L, 4.9)
