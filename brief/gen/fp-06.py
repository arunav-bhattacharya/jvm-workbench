"""Lesson fp-06, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/fp-06.py

Each output and each compiler message in this lesson comes from a run or a compile of a lab demo on the test Mac
(Apple M2 Max, 12 cores, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21, Gradle with --offline). The runs are listed in
brief/retrofit/fp-06.md.
"""
import json, pathlib, re, sys, textwrap
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, compare, figure

UNIT = "l06"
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
S0 = """A scope function runs a block with one value. The five functions `let`, `run`, `with`, `apply` and `also` look the same, but they do not give back the same thing.

The value here is a recipe for pancakes with four servings. The block is the same each time: `servings * 2`. `ScopeReturns` printed these lines on the test Mac (Apple M2 Max, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21):

```text
let   -> 8
run   -> 8
with  -> 8
also  -> Recipe(name=pancakes, servings=4, grams=200)
apply -> Recipe(name=pancakes, servings=4, grams=200)
```

`let`, `run` and `with` give back the result of the block. `also` and `apply` give back the value, and the 8 is gone. Think of two cooks with one dish. The first cook does some work, and brings you the same dish. The second cook tastes it, and brings you only an answer.

Are these five words a part of the language? No. They are small functions in the standard library. You can write two of them by hand, with one line for each:

""" + pair(kt("ScopeReturns", "fun <T, R> T.myLet", "fun <T, R> T.myLet") + "\n" + kt("ScopeReturns", "fun <T> T.myApply", "fun <T> T.myApply"),
           jv("ScopeReturns", "static <T, R> R let", "static <T, R> R let") + "\n" + jv("ScopeReturns", "static <T> T apply", "static <T> T apply")) + """

Both are extension functions: you call them on a value, as if its class had them. Look at the type of `block`.

- `(T) -> R`: the value comes as the parameter, and its name is `it`.
- `T.() -> Unit`: the value is `this` in the block. This is a lambda with a receiver. So `cookies = 12` sets a property of the value.

Java has no lambda with a receiver. The Java form must name its parameter, and write `t.cookies = 12`.

With `apply` and `also`, a setup is one expression:

""" + pair("""val program = OvenProgram().apply {
    temperatureC = 180
    minutes = 12
}.also { println("baking for ${it.minutes} minutes") }""", """OvenProgram program = new OvenProgram();
program.setTemperatureC(180);
program.setMinutes(12);
System.out.println("baking for " + program.getMinutes() + " minutes");""") + """

The Java code is also good code. The Kotlin form shows where the setup ends.

Next action: run the box below, and change one word."""
def stop(s, x1, y1, x2, y2):
    """A link that does not get through: a line with a bar at its end."""
    s.line(x1, y1, x2, y2)
    s.line(*((x2 - 9, y2, x2 + 9, y2) if x1 == x2 else (x2, y2 - 9, x2, y2 + 9)))
def gives(value):
    """The same block on the same recipe. value: the call gives back the recipe, or the result of the block."""
    def draw(s, x, y):
        s.card(x, y, 140, 48, "the recipe", "peach", sub="4 servings").card(x + 180, y, 140, 48, "servings * 2", "sky", sub="the block")
        s.line(x + 147, y + 24, x + 173, y + 24, "ln", True).line(x + 250, y + 54, x + 250, y + 72, "ln", True)
        s.card(x + 215, y + 78, 70, 32, "8", "stone")
        if value:
            s.line(x + 70, y + 54, x + 70, y + 138, "ln", True)
            s.card(x, y + 144, 140, 48, "the recipe", "peach", sub="comes back")
            stop(s, x + 250, y + 116, x + 250, y + 138)
            s.text(x + 250, y + 162, "the 8 is gone", "cap")
        else:
            s.line(x + 250, y + 116, x + 250, y + 138, "ln", True)
            s.card(x + 180, y + 144, 140, 48, "8", "acc", sub="comes back")
    return draw
L0 = ("A comparison of two groups of scope functions. In each one, the recipe with 4 servings goes into the block servings times 2, and the block makes 8. "
      "With apply and also, the recipe comes back, and the 8 is gone. With let, run and with, the 8 comes back.")
V0 = [("apply, also", gives(True)), ("let, run, with", gives(False))]
FIG0 = figure("The same block runs, and the call gives back the value or the result",
              "The recipe for pancakes goes into the same block two times. Look at the last box of each drawing: it is what the call gives back.",
              compare(L0, 194, *V0), compare(L0, 194, *V0, wide=False),
              "From the lines of `ScopeReturns` on the test Mac. The first cook of the text is `apply` or `also`, and the second cook is `let`, `run` or `with`.")

# ------------------------------------------------------------------ part 2 (the video is at this index)
S1 = """Ask two questions, and one function is left.

1. What must the call give back? If it is the same value, use `apply` or `also`. If it is a new result, use `let`, `run` or `with`.
2. How does the block use the value? If it sets or calls members of the value, use `apply`, `run` or `with`. If it gives the value to other code, use `also` or `let`.

Each place in the figure has a job that you can name:

- `apply` sets up a new object: `TraySetup().apply { paper = true; cookies = 12 }`.
- `also` does a side step, such as a log line, and the value goes on.
- `let` gives the value to other code, mostly after `?.`: `guest.favorite?.let { recipes[it] }`.
- `run` and `with` calculate a result from the members: `with(recipe) { "$name for $servings" }`.

`run` and `with` do the same job. `run` goes in a chain and after `?.`. `with` takes the value as an argument, so it cannot do that.

There is one more `run`, with no value in front of it. `run { ... }` is a block at a place where the language needs one expression, such as the right side of `?:`.

Does the compiler check that you chose correctly? It checks only the types. `soup.also { it.copy(stage = COOKING) }` compiles with no warning, and the stage is still `PLANNED`. `also` gave the first object back, and the copy was lost. The name of the function tells the reader what you want. It does not stop a block that does a different job.

So first ask a question before these two: is a scope function necessary? A plain call such as `a?.b()`, or a `val` with a good name, is frequently easier to read. Do not put one scope function in a different one. The Kotlin documentation gives the same advice, because you can confuse two `this` or two `it`.

Next action: do the box below with the figure closed."""
def two(wide):
    s = Svg(700, 190, L1) if wide else Svg(340, 186, L1)
    if wide:
        for x, t in ((285, "gives back the value"), (560, "gives back the result")):
            s.text(x, 18, t, "lbl")
        for y, name, a, b in ((32, "the value is `this`", "apply", "run, with"), (110, "the value is `it`", "also", "let")):
            s.text(10, y + 38, name.replace("`", ""), "lbl", "start")
            s.card(160, y, 250, 64, a, "mint", sub={"apply": "set up a new object", "also": "a side step: a log line"}[a])
            s.card(430, y, 260, 64, b, "acc" if b == "let" else "sky", sub={"let": "give the value to other code", "run, with": "calculate from its members"}[b])
        return s.svg()
    s.text(89, 16, "the value back", "lbl sm").text(251, 16, "the result back", "lbl sm")
    for y, name, a, b in ((26, "the value is this", "apply", "run, with"), (106, "the value is it", "also", "let")):
        s.text(170, y + 14, name, "cap sm")
        s.card(10, y + 22, 158, 50, a, "mint", sub={"apply": "set up an object", "also": "a log line"}[a])
        s.card(176, y + 22, 154, 50, b, "acc" if b == "let" else "sky", sub={"let": "use it elsewhere", "run, with": "from its members"}[b])
    return s.svg()
L1 = ("A table with two rows and two columns. The value is this: apply gives back the value, run and with give back the result of the block. "
      "The value is it: also gives back the value, let gives back the result of the block.")
FIG1 = figure("Two answers pick one place: `let` is the only function with `it` and a new result",
              "The rows show how the block names the value. The columns show what the call gives back.",
              two(True), two(False),
              "From the types of the functions in the source of Kotlin 2.4.21, and from the lines of `ScopeReturns`.")

# ------------------------------------------------------------------ part 3
S2 = """You can give a `val` its value inside the block of a scope function. The compiler permits it, because it knows that the block runs one time.

A `val` gets its value only one time. Here that occurs inside a lambda, and it compiles:

""" + pair(kt("ValInit", "val label1: String", "val jar1"), """Jar jar1 = fillJar(450);
final String label1 = jar1.label();   // a statement: a Java lambda cannot do this""") + """

Why does the compiler trust this lambda? Think of your own `also` with the same body, `plainAlso`. The compiler does not know if it calls the block one time, two times or never. `ValInit` has this case as a wrong line, and the message was:

```text
Captured values cannot be initialized because of possible reassignments.
```

The `also` of the library has two more things: the word `inline`, and a contract. A contract is a promise to the compiler:

```kotlin solo
contract { callsInPlace(block, InvocationKind.EXACTLY_ONCE) }
```

It says that the block runs here, and exactly one time. In the source of Kotlin 2.4.21, all five scope functions have this line. Is `inline` alone sufficient? No. Without the contract, `contractAlso` in the demo gave `'val' cannot be reassigned.`

The compiler does not test the promise. If you write a contract that is not true, the compiler believes it. So read contracts as a part of the library, and do not write them for daily code. The lesson on contracts and context parameters has the details.

`inline` has a second effect. A `return` in the block leaves the full function around it. `labelFor` in the demo uses that: `jar.let { if (it.grams < 50) return "no label for ${it.grams} g" }`. For a jar of 40 g, the function stopped there. In Java, a `return` in a lambda leaves only the lambda.

`inline` also means that a scope function makes no lambda object. Its cost is not the time of the computer. It is the time of the reader.

Next action: run the box below, and remove the contract."""
L2 = ("A comparison of four functions and the result of a val that gets its value in the block. also from the library: compiles. plainAlso, no inline and no contract: error. "
      "Inline with no contract: error. Inline with a contract: compiles.")
R2 = [("`also` of the library", [("yes", "stone"), ("it compiles", "mint")]), ("your own, plain", [("no", "stone"), ("an error", "stone")]),
      ("your own, `inline`", [("no", "stone"), ("an error", "acc")]), ("`inline` and a contract", [("yes", "stone"), ("it compiles", "mint")])]
R2 = [(n.replace("`", ""), c) for n, c in R2]
FIG2 = figure("The contract permits the `val`, and `inline` alone does not",
              "Four functions with the same body. Each block gives a `val` its value.",
              grid(L2, ["Has a contract?", "The val in the block"], R2, True, left=190), grid(L2, ["A contract?", "The val"], R2, False),
              "From compiles of `ValInit` on the test Mac with Kotlin 2.4.21. The function with `inline` alone is `contractAlso` without its contract line.")

# ------------------------------------------------------------------ part 4
S3 = """Before you use `?.let { } ?: run { }` as an if and an else, ask if the left block can give `null`. If it can, the two blocks run.

This code adds a dish to the menu of the week. If no dish is open, it downloads a suggestion. `add` gives the id of a slot, or `null` if the dish is on the menu before the call:

""" + pair(kt("ScopeBugs", "fun planOpen", "menu.add(suggest())") + "\n    }", jv("ScopeBugs", "static String planOpen", "return menu.add(suggest.get());") + "\n    });\n}") + """

The demo planned the same dish two times. The second call printed `no dish open, downloading a suggestion`. But a dish was open. `?:` looks only at the value on its left. That value is the result of the block, and not `open`. `Optional` in Java has the same trap.

Write an `if`. Or find the value first: `val dish = open ?: suggest()`, and then add it one time.

The other three bugs in `ScopeBugs` also compile with no warning:

- A lost result. `soup.also { it.copy(stage = COOKING) }` gives the first dish, with the stage `PLANNED`. For a new value, use `copy` alone.
- Two receivers. In `tray.apply { timer.apply { minutes = 12 } }`, `minutes` is the one of the timer. When the demo removed that property from `Timer`, the same line compiled and set the minutes of the tray.
- Two `it`. A `let` in a `let` printed `springform: 23 cm tin`. The inner `it` is the tin, so the name of the cake was hidden.

A type can catch some of these. `val total: Int = dishes.apply { sumOf { it.servings } }` does not compile: `Initializer type mismatch`. Without `: Int`, `total` is the list.

Java has the first three bugs in other forms. It cannot have the last one, because you must name each parameter, and javac refuses a name two times. So name the parameter in Kotlin too: `let { cake -> ... }`.

Next action: run the box below, and write each line before you see it."""
L3 = ("A path with four steps. A dish is open. The block calls add, and add gives null, because the dish is on the menu. The operator sees null on its left. "
      "The run block downloads a suggestion too.")
F3 = [("A dish is open", ("so let runs", "so the let block runs"), "sky"), ("add gives null", ("it is on the menu", "the dish is on the menu"), "sky"),
      ("?: sees null", ("it looks left", "it looks only at its left side"), "stone"), (("run runs too", "The run block runs too"), ("one download", "one more download"), "acc")]
FIG3 = figure("A dish is open, and the code downloads a suggestion too",
              "The second call of `planOpen`, for a dish that is on the menu.",
              flow(L3, F3, True), flow(L3, F3, False),
              "From `ScopeBugs` on the test Mac, the same in each of three runs. The Java twin with `Optional` printed the same lines.")

# ------------------------------------------------------------------ part 5
S4 = """Use a nullable type such as `String?` where Java has an `Optional`. It is not a box, and the operators do the work of the methods.

| Java `Optional` | Kotlin |
|---|---|
| `map(f)` | `x?.let(f)` or `x?.f()` |
| `orElse(d)` | `x ?: d` |
| `orElseThrow()` | `requireNotNull(x) { "..." }` |
| `filter(p)` | `x?.takeIf(p)` |

The right side of `?:` can be a `return`. So one line can leave the function early, and all lines after it have a value that is not null:

""" + pair(kt("NullTools", "fun starterFor", "return \"start with") + "\n}", jv("NullTools", "static String starterFor", "return \"start with") + "\n}") + """

`takeIf` gives the value if a test passes, and `null` if not. For 250 g, `takeIf { it > 0 }` gave 250, and `takeIf { it > 1_000 }` gave `null`. For a list, `mapNotNull` changes each element and removes each `null`.

Sometimes a `null` is an error in the program. Then stop with a message that names the thing. `NullTools` printed three forms:

```text
requireNotNull: IllegalArgumentException: shopping line flour has no amount
checkNotNull:   IllegalStateException: scale not switched on
!!:             NullPointerException: null
```

Use `requireNotNull` for a wrong argument, and `checkNotNull` for a wrong state of your object. After the line, the compiler treats the value as not null. This is a smart cast. `!!` gives no message, so you must search for the cause.

A smart cast does not work on a `var` property. Other code can change it between the test and the use. For `if (lastReading != null) show(lastReading)`, the compiler said `Smart cast to 'Int' is impossible`. Here `?.let` is the correct tool: `lastReading?.let(show)` reads the property one time.

Next action: run the box below, and compare the exceptions."""

# ------------------------------------------------------------------ the record
CK = kt("CookAgain", "fun cookAgain(id", "return Ordered") + "\n}\n\n" + kt("NullTools", "fun starterFor", "return \"start with") + "\n}"
CJ = jv("CookAgain", "static Outcome cookAgain(String", "return done") + "\n}\n\n" + jv("NullTools", "static String starterFor", "return \"start with") + "\n}"
DK = """//                 gives back the value        gives back the result of the block
// the value: this  apply (set up an object)   run, with (calculate from its members)
// the value: it    also (a side step)         let (give it to other code)

val tray = TraySetup().apply { paper = true; cookies = 12 }        // the tray
val kept = recipe.also { println("cooking ${it.name}") }           // the recipe
val double = recipe.run { servings * 2 }                           // 8
val line = with(recipe) { "$name for $servings" }                  // pancakes for 4
val length = guest.favorite?.let { it.length }                     // a number, or null"""
DJ = """// Java has no scope functions. Each line is the plain Java for it.
TraySetup tray = new TraySetup(); tray.paper = true; tray.cookies = 12;
System.out.println("cooking " + recipe.name());
int twice = recipe.servings() * 2;                                  // 8
String line = recipe.name() + " for " + recipe.servings();          // pancakes for 4
Integer length = guest.favorite() == null ? null : guest.favorite().length();"""
L = {
 "id": "fp-06", "format": 2,
 "title": "Scope functions: let, run, with, apply and also, on purpose",
 "minutes": 65,
 "goal": "By the end, you can pick a scope function with two questions, and find four bugs that compile with no warning. You can also handle `null` with `?.`, `?:`, `takeIf` and `requireNotNull` where Java has `Optional`.",
 "before": [{"id": "fp-02", "idea": "A lambda with a receiver has the type `T.() -> R`, and the value is `this` inside it."},
            {"id": "fp-03", "idea": "`inline` copies the function and its lambda into the caller, so there is no lambda object, and `return` leaves the caller."}],
 "warmup": {
  "q": "The stage of `dish` is `PLANNED`. What is `cooking.stage` after `val cooking = dish.also { it.copy(stage = COOKING) }`?",
  "options": ["`COOKING`", "`null`", "`PLANNED`", "No value: it does not compile"],
  "answer": 2,
  "why": "`also` runs the block, and then it gives back the value that you called it on. The copy is lost. `ScopeBugs` printed `PLANNED`, and Kotlin 2.4.21 gave no warning. `dish.copy(stage = COOKING)` gives the copy."
 },
 "sections": [
  {"h": "A scope function is two lines that you can write", "body": S0, "figure": FIG0,
   "try": {"title": "One block, and five functions", "minutes": 4,
    "steps": ["Open `ScopeReturns.kt`. Write the output of the first five lines of `main`.",
              "Run the command of the box from the `labs` folder, and compare.",
              "In the line with `recipe.also`, change `also` to `let`. Write the new output, and run.",
              "Undo the change. Read `ScopeReturnsJava.java`, and find the two helpers."],
    "code": demo("ScopeReturns"),
    "expect": "`let`, `run` and `with` print 8. `also` and `apply` print the recipe. `myLet` prints 8, and `myApply` prints `TraySetup(paper=true, cookies=12)`. With `let` in place of `also`, the fourth line prints 8."}},
  {"h": "Two questions pick the function", "body": S1, "figure": FIG1,
   "refs": [{"title": "Scope functions (Kotlin documentation)", "url": "https://kotlinlang.org/docs/scope-functions.html", "kind": "docs"}],
   "try": {"title": "Pick five times", "minutes": 4, "steps": [
              "Close the figure. Write the function that sets three properties of a new object.",
              "Write the function for a log line that keeps the value. Then write the one for a value that can be `null`.",
              "Write the function for two more jobs: make one text from three members, and calculate a number in a chain.",
              "Compare your answers with the result below, and then with the figure."],
    "expect": "The answers are `apply`, `also`, `?.let`, `with` and `run`. For the last two jobs, `run` and `with` give the same result. `with` is usual for a value that you have, and `run` goes in a chain."}},
  {"h": "The compiler knows that the block runs one time", "body": S2, "figure": FIG2,
   "try": {"title": "Remove the promise", "minutes": 4,
    "steps": ["Run the command of the box, and read the three lines.",
              "Remove the slashes of the two lines at the end of `main`. Run, and read the message.",
              "Undo the change. In `contractAlso`, remove the line with `contract`, and run.",
              "Undo the change. Do step 2 in `ValInitJava.java`."],
    "code": demo("ValInit"),
    "expect": "The first run prints `J-62 for 450 g`, `J-9 for 300 g`, and `J-62, no label for 40 g`. The first wrong line gives `Captured values cannot be initialized because of possible reassignments.` Without the contract, the message is `'val' cannot be reassigned.` In Java, it is `local variables referenced from a lambda expression must be final or effectively final`."}},
  {"h": "Four bugs that compile with no warning", "body": S3, "figure": FIG3,
   "refs": [{"title": "This expressions (Kotlin documentation)", "url": "https://kotlinlang.org/docs/this-expressions.html", "kind": "docs"}],
   "try": {"title": "Run the four bugs", "minutes": 5,
    "steps": ["Read `ScopeBugs.kt`. Write the output of each of its four parts.",
              "Run the command of the box, and compare.",
              "Change the class to `class Timer`, with no property. In part 3, print only `tray.minutes`. Write the number, and run.",
              "Undo the changes. Run the Java twin, and find the bug that it does not have."],
    "code": demo("ScopeBugs"),
    "expect": "The second plan prints `no dish open, downloading a suggestion`, and then `null`. The stage is `PLANNED`. The total is a list. The nested `apply` gives `tray.minutes = 0, tray.timer.minutes = 12`. Without the property in `Timer`, the same line gives `tray.minutes = 12`, with no message. Java prints the correct name, `Lemon drizzle: 23 cm tin`."}},
  {"h": "A null needs no box", "body": S4, "no_figure": "The output block in the text has each exception and its message, so a figure shows the same rows again.",
   "refs": [{"title": "Null safety (Kotlin documentation)", "url": "https://kotlinlang.org/docs/null-safety.html", "kind": "docs"}],
   "try": {"title": "Compare the null checks", "minutes": 5,
    "steps": ["Run the command of the box, and then its Java twin. Compare the exceptions.",
              "In `Scale.report`, remove the slashes of the `if` line. Run, and read the message. Then put the slashes back.",
              "In `starterFor`, change the first line to `val favorite = requireNotNull(guest?.favorite) { \"no favorite\" }`, and run.",
              "Undo the change. Say if an exception is correct for a guest with no favorite dish."],
    "code": demo("NullTools"),
    "expect": "Kotlin gives three different exceptions, and Java's `requireNonNull` gives `NullPointerException` with the message. The `if` line gives `Smart cast to 'Int' is impossible`. With `requireNotNull`, the second guest stops the program with `IllegalArgumentException: no favorite`. That is too strong: a guest with no favorite dish is a normal case."}}
 ],
 "analogy": "Picture two cooks and one dish of pancakes. You give each cook the same dish and the same job. The first cook does the job, and brings the dish back to you. The second cook does the job, and brings only an answer on a slip of paper.\n\nThe dish is the value, and the job is the block. The first cook is `apply` or `also`. The second cook is `let`, `run` or `with`.\n\nThe picture breaks in one place. You expect that the dish of the first cook did not change. Kotlin does not promise that. The block of `also` can change the object that it gets.",
 "in_your_world": "Scope functions are in almost each Kotlin code base, so you will read more of them than you write. In a review, look for three things: `?: run {` after a `let`, a `copy` inside `also`, and an `apply` inside an `apply`. For each one, ask what the call gives back. In Spring code, `apply` is frequent for an object with setters from a Java library.",
 "mistake": "The usual mistake is to read `x?.let { A } ?: run { B }` as \"if x, then A, else B\". It is correct only when A can never give `null`. `map.put` is a frequent trap: it gives the old value, and that is `null` for a new key.\n\nWrite `if (x != null) A else B` when you mean a branch. For a side step, use `also`: it gives back `x`, and `x` is not `null` there.",
 "compare": {
  "title": "One line for each null, in Kotlin and Java",
  "java": {"title": "Java twins of the demos", "src": CJ}, "kotlin": {"title": "From the Kotlin demos", "src": CK},
  "note": "The two languages have the same four steps, and the two demos printed the same outcomes.\n\nIn Kotlin, `?: return` puts the test and the exit on the line that reads the value. After it, the type is not nullable. Java needs a variable and an `if`, or an `Optional`.\n\n`also` writes the log line, and the result goes on. In Java, the same thing is a variable and two statements."
 },
 "worked": {
  "title": "Find three failures that a chain hides",
  "steps": [
   {"say": "The app has a button \"cook it again\". It finds the recipe, tests that you cooked it before, and orders the ingredients. `order` gives `null` when the shop refuses. Before you read on, count the things that can go wrong.",
    "code": kt("CookAgain", "fun cookAgainChain", "run { NotAvailable"), "lang": "kotlin", "alt_code": jv("CookAgain", "static Outcome cookAgainChain", ".orElseGet") + "\n}", "alt_lang": "java"},
   {"say": "Three things can go wrong, and each one becomes `null` in the chain. The demo used a recipe that does not exist, one that you never cooked, and one with eggs, which the shop refuses. This is the output. The user cannot see what to do.",
    "code": "stew: NotAvailable(recipeId=stew)\npie: NotAvailable(recipeId=pie)\nomelet: NotAvailable(recipeId=omelet)", "lang": "text"},
   {"say": "Write one line for each `null`, from the top to the bottom. The correct result comes last. The chain had four `it` with two meanings, and now each value has a name.",
    "code": kt("CookAgain", "fun cookAgain(id", "return Ordered") + "\n}", "lang": "kotlin", "alt_code": jv("CookAgain", "static Outcome cookAgain(String", "return done") + "\n}", "alt_lang": "java"},
   {"say": "Now each failure has its own outcome. One scope function is left: `also` writes the log line and gives the outcome back. That is the job that its name tells.",
    "code": "  log: Ordered(orderId=order-7)\nsoup: Ordered(orderId=order-7)\nstew: NotFound(recipeId=stew)\npie: NeverCooked(recipeId=pie)\nomelet: Refused(recipeId=omelet)", "lang": "text"}
  ]
 },
 "lab": {
  "title": "Repair four functions of the meal planner",
  "minutes": 15,
  "files": ["labs/functional/src/main/kotlin/workbench/functional/l06/Planner.kt", "labs/functional/src/main/kotlin/workbench/functional/l06/Model.kt"],
  "run": "./gradlew :functional:test --tests 'workbench.functional.l06.*'",
  "steps": [
   "Run the tests from the `labs` folder. On the test Mac, four of ten failed, one for each function in `Planner.kt`. Read each message before you read the code.",
   "Repair `planDish`. An open dish that is on the menu must not cause a download or a second `add`.",
   "Repair `startCooking`, so that it gives back the dish with the stage `COOKING`.",
   "Repair `ovenProgram` and `tinLabel`. The name goes on the program, and the label has the name of the cake.",
   "Run the tests again, until all ten pass. Then count the scope functions that are left in the file."
  ],
  "hints": [
   "For `planDish`, find the dish first: `open ?: suggest()`. Then call `add` one time, with `?: return` for the dish that is on the menu.",
   "`startCooking` is an `if` with two branches. In `ovenProgram`, one line can set the beep: `timer.beep = \"long\"`.",
   "In `tinLabel`, use two `val`s with names, and `?: return` on each line."
  ],
  "done_when": "All ten tests in `ScopeFunctionsTest` pass."
 },
 "drill": {
  "title": "The table from memory",
  "minutes": 5,
  "prompt": "Close this page. Draw the table with two rows (`this`, `it`) and two columns (the value back, the result back). Put the five functions in it. Then write one line of code for each function, and write what the full line gives back.",
  "answer": {"lang": "kotlin", "src": DK, "alt": {"lang": "java", "src": DJ}}
 },
 "recap": [
  "`apply` and `also` give back the value. `let`, `run` and `with` give back the result of the block.",
  "In `apply`, `run` and `with`, the value is `this`. In `let` and `also`, it is `it`.",
  "Each scope function is `inline` and has a contract: the block runs here, one time. So a `val` can get its value in it.",
  "`x?.let { A } ?: B` also runs B when A gives `null`. Use an `if` for a branch.",
  "A nullable type replaces `Optional`. Use `requireNotNull` or `checkNotNull` with a message, and not `!!`."
 ],
 "quiz": [
  {"q": "You make a new `TraySetup`, set two properties, and give the tray to the next call in the chain. Which function do you use for the setup?",
   "options": ["`let`", "`apply`", "`run`", "`with`"],
   "answer": 1,
   "why": "You want the same tray back, and the block sets its members. `apply` has the two. `let`, `run` and `with` give back the result of the block."},
  {"q": "`val size = cake?.let { tins[it.tinId]?.sizeCm } ?: 20`. The cake is there, but its tin is not in the map. What is `size`?",
   "options": ["20", "`null`", "It throws `NullPointerException`", "It does not compile"],
   "answer": 0,
   "why": "`?:` looks at the result of the `let` block, and that is `null`. So `size` is 20. Here you want this. With a `run` block on the right side, the same rule runs the two blocks."},
  {"q": "What does `val total: Int = dishes.apply { sumOf { it.servings } }` do?",
   "options": ["`total` is the sum", "`total` is 0", "It throws at run time", "It does not compile"],
   "answer": 3,
   "why": "`apply` gives back the list, so the message is `Initializer type mismatch: expected 'Int'`. Without the type `Int`, the line compiles, and `total` is the list. Use `sumOf` alone."},
  {"q": "A class has `var lastReading: Int?`, and `show` takes an `Int`. Which line compiles?",
   "options": ["`if (s.lastReading != null) show(s.lastReading)`", "`with(s.lastReading) { show(this) }`", "`s.lastReading?.let { show(it) }`", "`s.lastReading.takeIf { it != null }.let { show(it) }`"],
   "answer": 2,
   "why": "`?.let` reads the property one time, and `it` is not null in the block. A `var` property has no smart cast. In the other two lines, the block gets an `Int?`."},
  {"q": "`all` is a `sequence { }` that fetches pages. What does `all.also { println(it.count()) }.first { it.minutes < 30 }` do?",
   "options": ["It fetches only the pages that `first` needs", "It fetches all pages, and then starts again at the first page", "It fetches nothing, because `also` gives back the sequence", "It throws, because a sequence permits one read"],
   "answer": 1,
   "why": "`count()` is a terminal operation, so it reads all the pages. Then `also` gives back the same sequence, and `first` runs it again from the start. A run on the test Mac printed pages 0, 1, 2 and then page 0 again.",
   "from": "fp-05"}
 ],
 "flashcards": [
  {"front": "Which scope functions give back the value?", "back": "`apply` and `also`. The other three give back the result of the block."},
  {"front": "In which scope functions is the value `this`?", "back": "`run`, `with` and `apply`. In `let` and `also`, it is `it`."},
  {"front": "`x` is not null, but `f(x)` gives `null`. Does `g()` run in `x?.let { f(it) } ?: g()`?", "back": "Yes. `?:` looks at the result of the block, and not at `x`."},
  {"front": "Why can a `val` get its value in an `also` block?", "back": "`also` has a contract: the block runs here, exactly one time. `inline` alone is not sufficient."},
  {"front": "What does `dish.also { it.copy(stage = COOKING) }` give back?", "back": "The first dish. The copy is lost, with no warning."},
  {"front": "When do you use `requireNotNull`, and when `checkNotNull`?", "back": "`requireNotNull` for a wrong argument: `IllegalArgumentException`. `checkNotNull` for a wrong state: `IllegalStateException`. Both take a message."},
  {"front": "Why does a `var` property have no smart cast?", "back": "Other code can change it between the test and the use. Use `?.let`, or copy it into a `val`."}
 ],
 "terms": [
  {"term": "Scope function", "plain": "One of `let`, `run`, `with`, `apply` and `also`: a small function that runs a block with one value."},
  {"term": "Context object", "plain": "The value that a scope function works with. In the block, its name is `this` or `it`."},
  {"term": "Extension function", "plain": "A function that you call on a value as if it were in the class of the value."},
  {"term": "Lambda with a receiver", "plain": "A lambda in which one value is `this`, so you can use its members with no name before them."},
  {"term": "Contract", "plain": "A promise of a function to the compiler, such as \"the block runs one time\". The compiler does not test it."},
  {"term": "Smart cast", "plain": "After a test, the compiler treats a value as the tested type, for example not null."},
  {"term": "Elvis operator", "plain": "`a ?: b` gives `a` if it is not null, and `b` if it is."}
 ],
 "explain_back": {
  "prompt": "A person on your team writes `recipes[id]?.let { cache.put(id, it) } ?: run { println(\"missing $id\") }`, and says: \"It caches the recipe, or it reports a missing one.\" `cache` is a `HashMap`. Explain when it does a different thing, and write the correct code.",
  "answer": "`?:` does not look at the recipe. It looks at the result of the `let` block, and that is the result of `cache.put`. `put` gives the old value for the key, and that is `null` the first time. So for each new recipe, the block puts it into the cache, and then the `run` block reports it as missing. A branch is clearer: `val recipe = recipes[id]`, and then `if (recipe != null) cache[id] = recipe else println(...)`. Or I use `also` for the side step, because `also` gives back the recipe, and that is not null."
 },
 "deeper": {
  "minutes": 4,
  "body": "Kotlin 2.4.21 has an experimental check for a result that nobody uses. The compiler option `-Xreturn-value-checker=check` did not report the lost copy in `also` on the test Mac. With `-Xreturn-value-checker=full`, it did: `Unused return value of 'copy'. It was coerced to 'Unit' due to a functional parameter type.` The option is off by default, and it can change.\n\nIf you must use two receivers, a label names the one that you want. `tray.apply outer@{ timer.apply { this@outer.minutes = 12 } }` sets the minutes of the tray. But a label is a sign that a plain line is better: `tray.minutes = 12`.\n\n`takeUnless` is `takeIf` with the opposite test. Two negative words in one line are hard to read, so use it rarely."
 },
 "sources": [
  {"title": "Scope functions (Kotlin documentation)", "url": "https://kotlinlang.org/docs/scope-functions.html"},
  {"title": "Null safety (Kotlin documentation)", "url": "https://kotlinlang.org/docs/null-safety.html"},
  {"title": "Standard.kt in the standard library of Kotlin 2.4.21", "url": "https://github.com/JetBrains/kotlin/blob/v2.4.21/libraries/stdlib/src/kotlin/util/Standard.kt"}
 ]
}
save(L, 7.0)
