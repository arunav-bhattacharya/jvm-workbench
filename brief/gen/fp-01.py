"""Lesson fp-01, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/fp-01.py

Each output and each compiler message in this lesson comes from a run or a compile of a lab demo on the test Mac
(Apple M2 Max, 12 cores, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21, Gradle with --offline). The runs are listed in
brief/retrofit/fp-01.md.
"""
import json, pathlib, re, sys, textwrap
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, compare, figure

UNIT = "l01"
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
S0 = """Run one call on two dates, and the answer changes. `flourToBuy(1500)` gave 1,000 g on 31 March and 2,000 g on 1 April, with no change of the code.

The helper is a small piece of a recipe app. Before you cook, it tells you the grams of flour to buy. A `Bag` holds three facts: the size that the shop sells, the grams that are left, and the best-before date. The shop sells only whole bags, so the helper rounds up. Then it writes a line on the shopping list.

""" + pair(kt("HiddenInputs", "fun flourToBuy(neededGrams: Int): Int {", "return toBuy") + "\n}", jv("HiddenInputs", "static int flourToBuy(int neededGrams) {", "return toBuy;") + "\n}") + """

The signature says: grams in, grams out. The body says more. It reads a global cupboard that each part of the program can change. It reads the date. It writes to a global list. A caller does not see these two inputs and this output, and a test cannot pass them in.

`HiddenInputs` sets the clock to two dates, and calls the helper with the same argument. On the test Mac (Apple M2 Max, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21), it printed:

```text
on 2026-03-31: flourToBuy(1500) = 1000
on 2026-04-01: flourToBuy(1500) = 2000
on your date, 2026-12-15: flourToBuy(1500) = 2000
lines on the shopping list: 3
```

The bag has 700 g, and it is good until 31 March. On that date 800 g are missing, so one bag is sufficient. One day later the bag counts as empty, and the helper buys two bags. A test that expects 1,000 passes in March and fails in April.

The order of the tests is the second problem. `OrderDependentTests` has a function that reads the same cupboard, and two small tests of it. The test `newBag` puts 1,700 g in the cupboard, and leaves it there. In the written order the two tests pass. In the reverse order, `halfBag` printed `FAIL (expected 800, got 0)`. The line that broke it is in the other test.

The usual fixes add work around the function: a fixed clock, a reset of the cupboard, a clean list for each test. They are necessary only because the function reaches outside its parameters.

Next action: run the box below, and find the line with the date of your computer."""
ROWS0 = [("neededGrams = 1500", "sky", "in the signature"), ("Cupboard.flour", "lilac", "hidden input"), (("LocalDate.now(Today.clock)", "LocalDate.now(clock)"), "acc", "hidden input"),
         ("ShoppingList.lines.add", "lilac", "hidden output"), ("return toBuy", "sky", "in the signature")]
def fig0(wide):
    label = ("The inputs and the outputs of flourToBuy. In the signature: the input neededGrams, 1500, and the returned value toBuy. "
             "Hidden in the body: it reads Cupboard.flour, it reads the date from the clock, and it adds a line to the shopping list.")
    s = Svg(700 if wide else 340, 236, label)
    x, w = (190, 320) if wide else (10, 320)
    s.rect(x, 8, w, 220, "card stone")
    s.text(x + w / 2, 31, "flourToBuy")
    for i, (part, hue, kind) in enumerate(ROWS0):
        y, part = 44 + i * 36, part if isinstance(part, str) else part[0 if wide else 1]
        s.card(x + (16 if wide else 8), y, w - 32 if wide else 198, 28, part, hue, "lbl" if wide else "lbl sm")
        if not wide:
            s.text(x + 214, y + 19, kind.replace("in the ", ""), "cap sm", "start")
        elif i < 3:
            s.text(140, y + 19, kind, "cap", "end").line(148, y + 14, 183, y + 14, "ln", True)
        else:
            s.line(517, y + 14, 552, y + 14, "ln", True).text(560, y + 19, kind, "cap", "start")
    return s.svg()
FIG0 = figure("`flourToBuy` has one parameter, two hidden inputs and one hidden output",
              "Each thing that goes into the function or comes out of it, in the order of the code. The first three go in, and the last two come out.",
              fig0(True), fig0(False),
              "From `HiddenInputs` on the test Mac, the same in each of three runs. The call gave 1,000 g on 31 March 2026 and 2,000 g on 1 April 2026. The code was the same.")

# ------------------------------------------------------------------ part 2 (the video is at this index)
S1 = """Give a function each input as a parameter, and make the return value its only output. Such a function is pure. It obeys two rules:

1. Its result depends only on its arguments. The same values give the same answer.
2. The call changes nothing outside the function.

Picture a recipe card for pancakes. Cook A reads only the card, so the same card gives the same pancakes. Cook B reads the same card, and then looks at the clock. It is late, so cook B makes half a batch.

The clock is a hidden input: a thing that a function reads, that can change, and that is not a parameter. The date, a random number and a mutable global are hidden inputs.

Cook B also eats a spoon of batter. That is a side effect: a thing that a call does in addition to the return of its value. A write to a file, a printed line and a change of a field are side effects.

Here is the shopping rule with each input as a parameter:

""" + pair(kt("CoreAndShell", "fun gramsToBuy(", "return bags") + "\n}", jv("CoreAndShell", "static int gramsToBuy(", "return bags") + "\n}") + """

A test now needs only plain values: `gramsToBuy(1500, bag, april1)` is 2,000 on each day of the year.

How do you find a hidden input or a side effect? Call the function two times with the same arguments, and look at the things outside it. `PureOrNot` does that with six functions:

```text
1 gramsFor(2):      240, 240
2 isFresh(bag):     true on 2026-03-31, false on 2026-04-01
3 totalGrams(list): 330, 330; the list was [sugar, flour, eggs], and is now [eggs, flour, sugar]
4 newJarLabel():    two different labels
5 shortName(name):  Sunday panca, Sunday panca
6 portion(600):     150, 150; Stats.portions went from 0 to 2
```

Only 1 and 5 are pure. Look at 3 and 6: the number is correct two times, and the function is still impure. `totalGrams` sorts the list of the caller. `portion` adds 1 to a shared counter.

Two equal answers are not a proof. The compiler gave no error for these six functions, so you must read the body.

Next action: do the box below, and write your six answers before you run it."""
def cook(pure):
    """The same function: each input is a parameter, or two inputs and one output are at the side."""
    def draw(s, x, y):
        s.card(x + 115, y, 90, 32, "1500", "peach").line(x + 160, y + 38, x + 160, y + 70, "ln", True)
        if pure:
            s.card(x, y, 90, 32, "the bag", "peach").card(x + 230, y, 90, 32, "the date", "peach")
            s.line(x + 64, y + 38, x + 120, y + 70, "ln", True).line(x + 256, y + 38, x + 200, y + 70, "ln", True)
        else:
            s.card(x, y + 80, 64, 32, "bag", "peach").card(x + 256, y + 80, 64, 32, "clock", "acc")
            s.line(x + 70, y + 96, x + 94, y + 96, "ln", True).line(x + 250, y + 96, x + 226, y + 96, "ln", True)
            s.line(x + 200, y + 122, x + 244, y + 148, "ln", True).card(x + 200, y + 154, 120, 32, "shopping list", "lilac", "lbl sm")
        s.card(x + 101, y + 76, 118, 40, "gramsToBuy" if pure else "flourToBuy", "sky")
        s.line(x + 160, y + 122, x + 160, y + 148, "ln", True).card(x + 126, y + 154, 68, 32, "grams", "mint")
    return draw
L1 = ("A comparison of two functions for the same rule. gramsToBuy: 1500, the bag and the date go in as parameters, and only the grams come out. "
      "flourToBuy: only 1500 goes in as a parameter. The bag and the clock come in from the side, and a line goes out to the shopping list next to the grams.")
V1 = [("pure: gramsToBuy", cook(True)), ("impure: flourToBuy", cook(False))]
FIG1 = figure("A pure function has its arguments and its result, and nothing else",
              "The same shopping rule in two functions. An arrow from the top is a parameter. An arrow at the side is hidden from the caller.",
              compare(L1, 188, *V1), compare(L1, 188, *V1, wide=False),
              "In the picture of the cooks, the arguments are the recipe card, and the clock is what cook B looks at. In the code, the clock is the line `LocalDate.now(Today.clock)`.")

# ------------------------------------------------------------------ part 3
S2 = """Replace a pure call with its value, and the program does the same thing. This property is referential transparency.

`batterGrams(pancakes)` is pure: it gives 55 g of batter for each pancake. `takeEgg()` is impure: it takes one egg out of a fake fridge, and returns the label of the egg. `ReplaceTheCall` has each of them in two forms. The first form keeps the value in a `val`. The second form has the call two times.

""" + pair(kt("ReplaceTheCall", "// 1. A call of a pure", 'println("listOf(takeEgg()'), jv("ReplaceTheCall", "// 1. A call of a pure", 'System.out.println("List.of(takeEgg()')) + """

On the test Mac, it printed:

```text
batterGrams(8) + batterGrams(8) = 880
val b = batterGrams(8); b + b   = 880
val e = takeEgg(); listOf(e, e)  -> [egg_1, egg_1], eggs taken: 1
listOf(takeEgg(), takeEgg())     -> [egg_1, egg_2], eggs taken: 2
```

The batter is 880 g in the two forms. The egg is different: the second form took a second egg out of the fridge. The syntax gives no warning. Only the body of `takeEgg` tells you.

You make this change often. You extract a variable, you inline a variable, or you move a call out of a loop. Each of these is safe when the call is pure.

Three more moves are safe for the same reason:

- You can keep the result and use it again, because the same arguments give the same answer.
- You can call again after a failure, because a call leaves nothing half done.
- You can call from many threads, because the calls share nothing that changes. `CoreAndShell` made 100,000 calls of `gramsToBuy` on each of 8 threads, with no lock, and got 0 wrong answers.

A printed line is a side effect too. With a `println` in `batterGrams`, the demo printed `weighing batter` three times: one time for `val b`, and two times for the sum. So the two forms are no longer the same program.

Before you inline or extract a call, read its body. If it is impure, count how many times it runs.

Next action: run the box below, and count the eggs before you read the output."""
L2 = ("A comparison of two calls in two forms. batterGrams of 8, which is pure: with a val 880 grams, with two calls 880 grams. "
      "takeEgg, which is impure: with a val 1 egg is taken, with two calls 2 eggs are taken.")
R2 = [("batterGrams(8), pure", [("880 g", "mint"), ("880 g", "mint")]), ("takeEgg(), impure", [("1 egg taken", "stone"), ("2 eggs taken", "acc")])]
FIG2 = figure("Two calls of `takeEgg()` take two eggs, and one saved value takes one egg",
              "Each call in two forms: one call with its value in a `val`, and two calls.",
              grid(L2, ["One call, saved in a val", "Two calls"], R2, True, left=200), grid(L2, [("", "One call, in a val"), "Two calls"], R2, False),
              "From `ReplaceTheCall` on the test Mac, the same in each of three runs.")

# ------------------------------------------------------------------ part 4
S3 = """Compute a `val` from an expression. Do not declare a `var` and fill it in branches. An expression is code that gives a value. In Kotlin, `if`, `when` and `try` are expressions. In Java, `if` and `try` are statements: they do something, and give no value.

A recipe book marks each recipe with one, two or three stars. Here is the statement form:

""" + pair(kt("Expressions", "fun difficultyStatement", "return level") + "\n}", jv("Expressions", "static Difficulty difficultyStatement", "return level") + "\n}") + """

And here is the expression form:

""" + pair(kt("Expressions", "fun difficultyOf", "else -> Difficulty.HARD") + "\n}", jv("Expressions", "static Difficulty difficultyOf", "};") + "\n}") + """

No later line can assign the result again, and each path has a value. Leave out the `else`, as wrong line 1 does, and the build stops:

```text
e: .../Expressions.kt:39:38 'when' expression must be exhaustive. Add an 'else' branch.
```

A `when` on an enum with each case needs no `else`. `minutesFor` in the demo is one. Wrong line 2 leaves out one case, and the message names that case:

```text
e: .../Expressions.kt:42:38 'when' expression must be exhaustive. Add the 'HARD' branch or an 'else' branch.
```

So a new case in the enum gives an error at each `when` that does not know it.

The statement form has a check too. Wrong line 3 gave `Variable 'level' must be initialized.`

`try` gives the value of its `try` block, or of the `catch` block that ran. A `finally` block runs, and does not change the value. `parseGrams("25O")`, with a letter O at the end, printed `finally ran for "25O"`, and gave -1:

""" + pair(kt("Expressions", "fun parseGrams", 'println("  finally') + "\n}", jv("Expressions", "static int parseGrams", 'System.out.println("  finally') + "\n    }\n}") + """

The Java method has a `return` in each block. Wrong lines 4 and 5 of the Java twin put `try` and `if` in the place of a value, and each one stopped with `illegal start of expression`.

The value -1 keeps this example short. The lesson on errors as values shows better ways to report a failure.

Next action: turn on wrong line 1 in the box below, and read the message."""
L3 = ("A comparison of Kotlin and Java. if: in Kotlin it gives a value, in Java it is a statement. when in Kotlin and switch in Java: each gives a value. "
      "try: in Kotlin it gives a value, in Java it is a statement.")
R3 = [("if", [("gives a value", "mint"), ("a statement", "stone")]), ("when, switch", [("gives a value", "mint"), ("gives a value", "mint")]),
      ("try", [("gives a value", "acc"), ("a statement", "stone")])]
FIG3 = figure("In Kotlin, `if`, `when` and `try` give a value. In Java, only `switch` does",
              "Three constructs of each language, in the place where the code needs a value.",
              grid(L3, ["Kotlin", "Java"], R3, True, left=160), grid(L3, ["Kotlin", "Java"], R3, False),
              "From `Expressions` and its Java twin on the test Mac. Each \"gives a value\" compiled, and each \"a statement\" gave `illegal start of expression`.")

# ------------------------------------------------------------------ part 5
S4 = """Put each decision in a pure function. Put the reads and the writes in a thin function around it. The pure part is the functional core, and the thin part is the imperative shell.

An app that is fully pure is of no use: it cannot read the calendar, and it cannot write the list. So the effects stay, at the edge. Think of the kitchen. The recipe card decides how much flour. The cook opens the cupboard, reads the date, and writes the list.

""" + pair(kt("CoreAndShell", "fun flourToBuy(", "return grams") + "\n}", jv("CoreAndShell", "static int flourToBuy(", "return grams") + "\n}") + """

The shell has three steps and no decision: read, call the core, write. Look at `shoppingLine`. The text of the line is a decision, so a pure function makes it. The `add` is an effect, so it stays in the shell.

`CoreAndShell` calls the core first, and then the shell one time. On the test Mac, it printed:

```text
gramsToBuy(1500, bag, 2026-03-31) = 1000
gramsToBuy(1500, bag, 2026-04-01) = 2000
gramsToBuy(1700, bag, 2026-03-31) = 1000
gramsToBuy(500, bag, 2026-03-31)  = 0
8 threads, 100000 calls each: 0 wrong answers
lines on the shopping list after the calls of the core: 0
flourToBuy(1500, clockOn("2026-04-01")) = 2000
shopping list: [2026-04-01: buy 2000 g flour]
```

The core made 800,004 calls and wrote 0 lines. The shell made one call and wrote one line.

Where do the tests go? Most of them go to the core, because the branches are there. The lab of this lesson has nine tests. Six test the core with plain values. Three test the shell, and those three need a fixed clock and a reset of two globals.

This design has limits. The core alone does nothing. The shell is still the part that is hard to test. No compiler message tells you that a core function started to read a clock. And a pure rule can still be a wrong rule: purity makes it easy to test, and does not make it correct.

Next action: run the box below, and find the two lines that count the shopping list."""
L4 = ("A flow with three steps. Read, in the shell: the cupboard and the clock. Then decide, in the core: gramsToBuy and shoppingLine, from plain values. "
      "Then write, in the shell: one line on the shopping list.")
F4 = [("Shell: read", ("the cupboard, the clock", "the cupboard and the clock"), "stone"), ("Core: decide", ("gramsToBuy, shoppingLine", "gramsToBuy and shoppingLine"), "acc"),
      ("Shell: write", ("one line on the list", "one line on the shopping list"), "stone")]
FIG4 = figure("The shell reads and writes, and the pure core decides in the middle",
              "One call of `flourToBuy(neededGrams, clock)`, in three steps.",
              flow(L4, F4, True), flow(L4, F4, False),
              "From `CoreAndShell`. Six of the nine lab tests call the middle step alone, with plain values.")

# ------------------------------------------------------------------ the record
CORE_K = kt("CoreAndShell", "/** The core.", "return bags") + "\n}\n\n" + kt("CoreAndShell", "/** Also the core", "fun shoppingLine") + "\n\n" + kt("CoreAndShell", "/** The shell", "return grams") + "\n}"
CORE_J = jv("CoreAndShell", "/** The core.", "return bags") + "\n}\n\n" + jv("CoreAndShell", "/** Also the core", "return today") + "\n}\n\n" + jv("CoreAndShell", "/** The shell", "return grams") + "\n}"
L = {
 "id": "fp-01", "format": 2,
 "title": "Pure functions: the idea everything else builds on",
 "minutes": 65,
 "goal": "By the end, you can find the hidden inputs and the side effects of a function. You can move its rule into a pure function, and test that rule with plain values.",
 "before": [{"id": "conc-03", "idea": "When two threads change one shared variable with no lock, updates are lost. A function that shares nothing does not have this problem."}],
 "warmup": {
  "q": "`flourToBuy(1500)` reads a global `Cupboard.flour` and the date of today. A test expects 1000, and it passes all through March. What can make it fail with no change of the code?",
  "options": ["Nothing, because the argument is the same", "Only a new JDK with a different integer division", "The date of the run, and the order of the tests", "Only a second run of the same test class"],
  "answer": 2,
  "why": "The date and the cupboard are inputs that the test does not control. On the test Mac, `HiddenInputs` gave 1000 on 31 March and 2000 on 1 April. `OrderDependentTests` in the reverse order gave `FAIL (expected 800, got 0)`."
 },
 "sections": [
  {"h": "One parameter, and three inputs", "body": S0, "figure": FIG0,
   "try": {"title": "Change the date, and then the order", "minutes": 4,
    "steps": ["Run the command of the box from the `labs` folder, and read the four lines.",
              "Run `./gradlew :functional:demo -Pmain=workbench.functional.l01.demo.OrderDependentTestsKt`.",
              "Add `-Pargs=reverse` to that command, and run it again.",
              "Open `OrderDependentTests.kt`, and find the line that makes `halfBag` fail."],
    "code": demo("HiddenInputs"),
    "expect": "The first command prints 1000 for 2026-03-31 and 2000 for 2026-04-01. The third line has your date. The four tests print `pass` in the written order. In the reverse order, three print `pass`, and the last line is `halfBag: FAIL (expected 800, got 0)`. The cause is the new bag of `newBagTest`. The two tests with plain values pass in each order."}},
  {"h": "A pure function reads only its arguments, and changes nothing", "body": S1, "figure": FIG1,
   "try": {"title": "Pure or impure?", "minutes": 4,
    "steps": ["Read the six functions of `PureOrNot.kt`. For each one, write `pure`, or the name of its hidden input or side effect.",
              "Run the command of the box, and compare the six lines with your answers.",
              "Find the two impure functions that give the same number two times."],
    "code": demo("PureOrNot"),
    "expect": "Pure: 1 `gramsFor` and 5 `shortName`. Hidden inputs: 2 reads the date, and 4 reads a random source. Side effects: 3 sorts the list of the caller, and 6 adds 1 to `Stats.portions`. Functions 3 and 6 print the same number two times: `330, 330` and `150, 150`."}},
  {"h": "A pure call and its value are the same", "body": S2, "figure": FIG2,
   "try": {"title": "One egg or two", "minutes": 4,
    "steps": ["Read `main` of `ReplaceTheCall.kt`. Write the number of eggs that each half takes.",
              "Run the command of the box, and compare.",
              "In `batterGrams`, remove the slashes of the `println`. Write how many times it will print, and run again.",
              "Put the slashes back."],
    "code": demo("ReplaceTheCall"),
    "expect": "The two batter lines print 880. The `val` form takes 1 egg and has the same label two times. The other form takes 2 eggs: `[egg_1, egg_2]`. With the `println`, `weighing batter` comes three times before the first 880."}},
  {"h": "`if`, `when` and `try` give a value in Kotlin", "body": S3, "figure": FIG3,
   "refs": [{"title": "Conditions and loops (Kotlin documentation)", "url": "https://kotlinlang.org/docs/control-flow.html", "kind": "docs"},
            {"title": "Exceptions (Kotlin documentation)", "url": "https://kotlinlang.org/docs/exceptions.html", "kind": "docs"}],
   "try": {"title": "Let the compiler find the missing branch", "minutes": 5,
    "steps": ["Run the command of the box, and make sure that the two forms agree for each number of stars.",
              "Remove the slashes of wrong line 1, and run. Then put them back.",
              "Do the same with wrong lines 2 and 3, one at a time.",
              "In the Java twin, turn on wrong line 4, and read the message."],
    "code": demo("Expressions"),
    "expect": "Kotlin: line 1 gives `'when' expression must be exhaustive. Add an 'else' branch.` Line 2 gives `Add the 'HARD' branch or an 'else' branch.` Line 3 gives `Variable 'level' must be initialized.`\n\nJava: lines 1 and 2 give `the switch expression does not cover all possible input values`, and line 3 gives `variable level might not have been initialized`. Lines 4 and 5 give `illegal start of expression`."}},
  {"h": "The core decides, and the shell reads and writes", "body": S4, "figure": FIG4,
   "refs": [{"title": "Functional Core, Imperative Shell (Destroy All Software, screencast)", "url": "https://www.destroyallsoftware.com/screencasts/catalog/functional-core-imperative-shell", "kind": "watch"}],
   "try": {"title": "Break a rule of the core, and see it in one line", "minutes": 4,
    "steps": ["Run the command of the box, and read the eight lines.",
              "In `gramsToBuy`, change `today.isAfter(bag.bestBefore)` to `!today.isBefore(bag.bestBefore)`.",
              "Write which of the first four lines will change. Run again, and compare.",
              "Undo the change."],
    "code": demo("CoreAndShell"),
    "expect": "First run: 1000, 2000, 1000 and 0, then `0 wrong answers` and 0 lines on the list. After the change, the bag does not count on its last day. The three lines for 2026-03-31 become 2000, 2000 and 1000. The line for 2026-04-01 stays 2000."}}
 ],
 "analogy": "Picture a recipe card for pancakes, and two cooks. Cook A reads only the card, and leaves the kitchen as it was. Cook B reads the same card, looks at the clock, and makes half a batch because it is late. Cook B also eats a spoon of batter.\n\nThe card has the arguments, and the pancakes are the return value. The clock is a hidden input, and the spoon of batter is a side effect. Cook A is a pure function.\n\nThe picture breaks in one place. Two batches from one card are never fully equal, because eggs and pans are different. A pure function gives the same value each time, to the last digit.",
 "in_your_world": "You meet hidden inputs in service code each day: `LocalDate.now()` in a price rule, `Random` in a retry, a static cache in a validator. The sign is a test class with a fixed clock, three fakes and a reset method, for one rule of five lines. In a review, look for `now()`, `Random` or a global inside a function that also makes a decision. Ask for that value as a parameter.",
 "mistake": "The usual mistake is to stop when the function takes a `Clock`. `flourToBuy(neededGrams, clock)` still reads the global cupboard, and still writes the list. In the lab, its three tests need a fixed clock and a reset of two globals.\n\nTake one more step. Let that function read the inputs, and give them as plain values to `gramsToBuy(neededGrams, bag, today)`. The six tests of the core need no clock and no reset.",
 "compare": {
  "title": "The same core and shell in Kotlin and Java",
  "java": {"title": "CoreAndShellJava.java", "src": CORE_J}, "kotlin": {"title": "CoreAndShell.kt", "src": CORE_K},
  "note": "The design is the same, and the two demos printed the same eight lines. In the two languages, a rule can call `LocalDate.now()` and the code still compiles.\n\nKotlin has a little less to write. `val usable = if (...) 0 else ...` is an `if`, and Java uses the `?:` operator for it. `gramsToBuy` is a function on its own in Kotlin, and a static method of a class in Java. For the data, Kotlin has a data class with `val` properties, and Java has a record."
 },
 "worked": {
  "title": "Take the decision out of a \"cook it tonight\" button",
  "steps": [
   {"say": "The button of the recipe app checks two rules, and then starts the timer and takes the ingredients. Before you read on, write each hidden input and each side effect of this function.",
    "code": kt("CookTonight", "fun cookTonightBefore", "Evening.inCupboard.removeAll") + "\n}", "lang": "kotlin", "alt_code": jv("CookTonight", "static void cookTonightBefore", "inCupboard.removeAll") + "\n}", "alt_lang": "java"},
   {"say": "The hidden inputs are the time and the content of the cupboard. The side effects are the lines in the log, the timer and the removal of the ingredients. The decision is between them. Give the decision a type, so that a function can return it.",
    "code": kt("CookTonight", "sealed interface Plan", "data class Skip") + "\n}", "lang": "kotlin", "alt_code": jv("CookTonight", "sealed interface Plan", "record Skip") + "\n}", "alt_lang": "java"},
   {"say": "Write the core. The recipe, the time and the cupboard come in as values, and a `Plan` goes out. It has three branches, so it needs three tests and no fake. On the test Mac, the demo printed `Cook(recipe=pancakes, ...)`, `Skip(recipe=stew, reason=not enough time)` and `Skip(recipe=omelette, reason=something is missing)`.",
    "code": kt("CookTonight", "fun decide(", "else -> Plan.Cook") + "\n}", "lang": "kotlin", "alt_code": jv("CookTonight", "static Plan decide(", "return new Plan.Cook") + "\n}", "alt_lang": "java"},
   {"say": "The shell reads, calls the core, and does the effect of each kind of plan. `Plan` is sealed, so the `when` has no `else`. After one omelette and one batch of pancakes, the log was `[omelette: something is missing, timer: 25 min]`, and the cupboard was empty.",
    "code": kt("CookTonight", "fun cookTonight(", "is Plan.Skip") + "\n    }\n}", "lang": "kotlin", "alt_code": jv("CookTonight", "static void cookTonight(", "case Plan.Skip") + "\n    }\n}", "alt_lang": "java"}
  ]
 },
 "lab": {
  "title": "Take the pure rule out of `flourToBuy`",
  "minutes": 15,
  "files": ["labs/functional/src/main/kotlin/workbench/functional/l01/Shopping.kt"],
  "run": "./gradlew :functional:test --tests 'workbench.functional.l01.*'",
  "steps": [
   "Run the tests from the `labs` folder. On the test Mac, six of nine failed with `NotImplementedError`. The three that pass hold the behavior of the old `flourToBuy`.",
   "In `Shopping.kt`, write `gramsToBuy` from the three rules in its comment. Use only its three arguments.",
   "Write `shoppingLine`. The format is `2026-03-02: buy 1000 g flour`.",
   "Change `flourToBuy` into a shell: read the bag and the date, call the core, add the line, return the grams.",
   "Run the tests again, until all nine pass."
  ],
  "hints": [
   "The bag still counts on its best-before date. `today.isAfter(bag.bestBefore)` is true only from the day after it.",
   "`maxOf(neededGrams - usable, 0)` stops a full cupboard from a negative result.",
   "`(missing + size - 1) / size` rounds up. `missing / size + 1` buys one bag too many when the missing grams are exactly one bag."
  ],
  "done_when": "All nine tests in `PureShoppingTest` pass, and `flourToBuy` has no arithmetic."
 },
 "drill": {
  "title": "Write a core and its shell from memory",
  "minutes": 5,
  "prompt": "Close this page. Write the pure function `gramsToBuy(neededGrams, bag, today)`: an old bag counts as empty, and the shop sells whole bags. Write `shoppingLine(ingredient, grams, today)`. Then write the shell `flourToBuy(neededGrams, clock)` with its three steps. Which of the three functions needs a fixed clock in its test?",
  "answer": {"lang": "kotlin", "src": CORE_K + "\n\n// Only flourToBuy needs a fixed clock. The two core functions take plain values.",
             "alt": {"lang": "java", "title": "CoreAndShellJava.java", "src": CORE_J + "\n\n// Only flourToBuy needs a fixed clock. The two core functions take plain values."}}
 },
 "recap": [
  "A function can have more inputs than parameters. `flourToBuy(1500)` gave 1,000 g on one date and 2,000 g on the next.",
  "A pure function reads only its arguments and changes nothing outside it. The date, a random number and a global are hidden inputs.",
  "A pure call and its value are the same, so you can extract it, inline it, save it, or call it from many threads.",
  "In Kotlin, `if`, `when` and `try` give a value, so you can compute a `val` and leave out the `var`.",
  "Put the decisions in a pure core, and the reads and the writes in a thin shell. No compiler checks this for you."
 ],
 "quiz": [
  {"q": "Which of these four functions is pure?",
   "options": ["`fun grams(cups: Int) = cups * prices.current()`, where a thread refreshes `prices`", "`fun grams(cups: Int, perCup: Int) = cups * perCup`", "`fun grams(cups: Int): Int { log.info(\"$cups\"); return cups * 120 }`", "`fun portion(g: Int) = if (LocalTime.now().hour > 17) g * 2 else g`"],
   "answer": 1,
   "why": "It reads only its two arguments, and changes nothing. The function with `prices` and the function with `LocalTime.now()` have a hidden input. The function with `log.info` writes a line at each call, and that is a side effect, also when the number is correct."},
  {"q": "The code is `val e = fridge.takeEgg(); cook(e, e)`. A person on your team changes it to `cook(fridge.takeEgg(), fridge.takeEgg())`. What is different?",
   "options": ["Nothing: a `val` and its value are the same thing", "Nothing, because each label is an immutable `String`", "It does not compile, because the call has a side effect", "The fridge now gives out two eggs"],
   "answer": 3,
   "why": "`takeEgg` is impure, so the call and its value are not the same. `ReplaceTheCall` took 1 egg with the `val`, and 2 eggs with two calls. The compiler gave no message in the two cases."},
  {"q": "What is `g` after `val g = try { \"25O\".toInt() } catch (e: NumberFormatException) { -1 } finally { println(\"done\") }`? The text ends with a letter O.",
   "options": ["`-1`, and the code prints `done`", "`Unit`, because `finally` runs last", "`25`, because `toInt` stops at the letter", "Nothing: `try` gives no value, so it does not compile"],
   "answer": 0,
   "why": "In Kotlin, `try` gives the value of the block that ran, here the `catch` block. `finally` runs, and does not change the value. `parseGrams(\"25O\")` in `Expressions` printed its `finally` line and gave -1."},
  {"q": "A meal planner has 14 rules, and it talks to a web site, a shop and a calendar. It has a functional core and an imperative shell. Where do most of its tests go?",
   "options": ["In the shell, with one fake for each of the three systems", "In the core, with plain values", "In equal parts in the core and the shell", "In end-to-end tests, because only they use the real systems"],
   "answer": 1,
   "why": "The 14 rules are in the core, so the branches are there too. A test of a rule needs only plain values. The lab has the same split: six tests of the core with plain values, and three tests of the shell with a fixed clock."},
  {"q": "Eight threads call `gramsToBuy(needed, bag, today)` at the same time. `Bag` has only `val` properties with immutable types. What is necessary to make the calls safe?",
   "options": ["A `synchronized` block around each call", "An `AtomicReference` for the result of each thread", "Nothing more", "A copy of the bag for each thread, in a `ThreadLocal`"],
   "answer": 2,
   "why": "A lost update needs a shared variable that a thread writes, such as the counter of `count++`. This function writes nothing outside itself, and the bag cannot change. `CoreAndShell` made 800,000 such calls on 8 threads with no lock, and got 0 wrong answers.",
   "from": "conc-03"}
 ],
 "flashcards": [
  {"front": "What are the two rules of a pure function?", "back": "Its result depends only on its arguments, and the call changes nothing outside it."},
  {"front": "Why is a function that calls `LocalDate.now()` impure?", "back": "The date is a hidden input. The same arguments can give a different answer on a different day."},
  {"front": "What is referential transparency?", "back": "You can replace a call with its value, and the program does the same thing. Only a pure call has this property."},
  {"front": "`val e = takeEgg(); listOf(e, e)` and `listOf(takeEgg(), takeEgg())`: how many eggs does each take?", "back": "One, and two. An inline of a variable is safe only when the call is pure."},
  {"front": "What does Kotlin say about a `when` on an `Int`, used as a value, with no `else`?", "back": "`'when' expression must be exhaustive. Add an 'else' branch.`"},
  {"front": "What is the value of a Kotlin `try` with a `catch` and a `finally`?", "back": "The value of the `try` block, or of the `catch` block that ran. `finally` runs, and does not change the value."},
  {"front": "What goes into the imperative shell?", "back": "The reads (clock, files, globals) and the writes (lists, logs, calls), with no decision."}
 ],
 "terms": [
  {"term": "Pure function", "plain": "A function whose result depends only on its arguments, and whose call changes nothing outside it."},
  {"term": "Hidden input", "plain": "A thing that a function reads, that can change, and that is not a parameter: the date, a random number, a mutable global."},
  {"term": "Side effect", "plain": "A thing that a call does in addition to the return of its value: it writes, prints, or changes a field."},
  {"term": "Referential transparency", "plain": "The property that a call and its value are the same for the program."},
  {"term": "Expression", "plain": "Code that gives a value. In Kotlin, `if`, `when` and `try` are expressions."},
  {"term": "Statement", "plain": "Code that does something and gives no value, such as `if` in Java."},
  {"term": "Functional core, imperative shell", "plain": "A design where pure functions decide, and a thin function around them reads and writes."}
 ],
 "explain_back": {
  "prompt": "A person on your team says: \"`flourToBuy` is easy to test now, because we pass in a `Clock`.\" Explain why `gramsToBuy(neededGrams, bag, today)` is still a good change.",
  "answer": "The clock controls only one of the hidden inputs. `flourToBuy` still reads the global cupboard, so each test must reset it, or the order of the tests decides the result. It also writes to the list, so a test must clean the list. With `gramsToBuy`, each input is a parameter and the grams are the only output. I can test each rule in one line of plain values, in each order, on each thread. The old function becomes a shell with three steps, and it needs only a few tests with a fixed clock."
 },
 "deeper": {
  "minutes": 5,
  "body": "Two cases are at the edge of the rules. A new object changes the heap, but no caller can see that change, so it does not count. What counts is the thing that a caller can see. A function that throws has no answer for some arguments. `\"25O\".toInt()` throws a `NumberFormatException` each time, so the same argument still gives the same result.\n\nA common error with a pure function is to call it and drop the result. The call then does nothing. Kotlin has a check for this, the unused return value checker. Not measured on the test Mac. Source: the Kotlin documentation.\n\nThe compiler option is `-Xreturn-value-checker`. In the mode `check`, it warns about functions that are marked with `@MustUseReturnValues`. In the mode `full`, it treats each function of your project as marked. `@IgnorableReturnValue` turns the warning off for one function, such as a function like `MutableList.add`."
 },
 "sources": [
  {"title": "Conditions and loops (Kotlin documentation)", "url": "https://kotlinlang.org/docs/control-flow.html"},
  {"title": "Exceptions (Kotlin documentation)", "url": "https://kotlinlang.org/docs/exceptions.html"},
  {"title": "Unused return value checker (Kotlin documentation)", "url": "https://kotlinlang.org/docs/unused-return-value-checker.html"},
  {"title": "Functional Core, Imperative Shell (Destroy All Software)", "url": "https://www.destroyallsoftware.com/screencasts/catalog/functional-core-imperative-shell"}
 ]
}
save(L, 5.6)
