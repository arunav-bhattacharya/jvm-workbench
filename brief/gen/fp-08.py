"""Lesson fp-08, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/fp-08.py

Each output and each compiler message in this lesson comes from a run or a compile of a lab demo on the test Mac
(Apple M2 Max, 12 cores, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21, kotlinx-collections-immutable 0.5.2, Gradle
with --offline). The runs are listed in brief/retrofit/fp-08.md.
"""
import json, pathlib, re, sys, textwrap
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, compare, figure

UNIT = "l08"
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
S0 = """Copy a list when it enters your object. `val` and `List` do not stop other code that holds the same list.

A screen builds the menu of the week from a list that the cook edits. The class looks safe: a data class, two `val` properties, and a `List` with no `add`. Then the screen adds a pie:

""" + pair("""val backing = mutableListOf("soup")
val menu = Menu("week-7", backing)
backing += "pie"
println(menu.dishes)""", """List<String> backing = new ArrayList<>(List.of("soup"));
Menu menu = new Menu("week-7", backing);
backing.add("pie");
System.out.println(menu.dishes());""") + """

What does the menu show? On the test Mac (Apple M2 Max, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21), it showed `[soup, pie]`.

- `val` says only that the property cannot point to a different list.
- `List` says only that you cannot change the list through this name.

So `List` is read-only, and not immutable. An immutable object cannot change, through any name. Think of a board on the kitchen wall. You can only read it, but the planner can write on it.

Is a read-only `List` at least safe from your own code? No. A cast to `MutableList` compiled, and `cake` went into the menu. On the JVM, the class of `listOf("soup", "pie")` was `java.util.Arrays$ArrayList`: there, `set` worked, and `add` threw an exception.

`copy()` has the same problem, because it is shallow. A shallow copy has new properties that point to the same objects. Two recipe cards shared one list of notes, and a note on the copy came onto the first card too.

So make a copy at the boundary, where the list enters:

""" + pair("""val menu = Menu("week-7", backing.toList())""", jv("ReadOnly", "Menu safe = new Menu", "Menu safe = new Menu")) + """

Then the menu showed `[soup]`. Use this rule for an immutable value: each property is a `val`, each type in it is immutable, and each list is a copy.

Java has one thing more: the list of `List.copyOf` throws an exception if you call `add`. `Collections.unmodifiableList` is not a copy. It is also a board.

Next action: run the box below, and write each line first."""
def menu(copied):
    """The two names and the list or the lists that they point to, after the pie came."""
    def draw(s, x, y):
        s.card(x, y, 144, 34, "backing", "sky").card(x + 176, y, 144, 34, "menu.dishes", "sky")
        if copied:
            s.line(x + 72, y + 41, x + 72, y + 83, "ln", True).line(x + 248, y + 41, x + 248, y + 83, "ln", True)
            s.card(x, y + 90, 144, 38, "[soup, pie]", "lilac").card(x + 176, y + 90, 144, 38, "[soup]", "acc")
        else:
            s.line(x + 84, y + 41, x + 124, y + 83, "ln", True).line(x + 236, y + 41, x + 196, y + 83, "ln", True)
            s.card(x + 88, y + 90, 144, 38, "[soup, pie]", "lilac")
    return draw
L0 = ("A comparison of two menus after the caller adds pie to backing. With the same list, backing and menu.dishes point to one list, soup and pie. "
      "With a copy, backing points to soup and pie, and menu.dishes points to its own list, only soup.")
V0 = [("Menu(\"week-7\", backing)", menu(False)), ("Menu(\"week-7\", backing.toList())", menu(True))]
FIG0 = figure("A menu with the same list changes, and a menu with a copy does not",
              "The two names after `backing += \"pie\"`. An arrow goes from a name to the list that it points to.",
              compare(L0, 130, *V0), compare(L0, 130, *V0, wide=False),
              "From `ReadOnly` on the test Mac. The first list is the board on the wall: the menu can only read it, but the planner can write on it.")

# ------------------------------------------------------------------ part 2
S1 = """Use a persistent list when you make many versions of a large list. Each version is immutable, and one more step costs few bytes.

Immutable values help you in three ways. Threads can share them with no lock. You can keep the old version. And a test can compare "before" and "after". But each change makes a new value. Must you copy the full list each time?

With the JDK, yes. A persistent collection does it in a better way: the new version shares most of its parts with the old one. A new edition of a book does the same when it uses the old pages again, and prints only one new page. The lab has `kotlinx-collections-immutable` 0.5.2:

""" + pair(kt("Persistent", "val v1 =", "val v3 ="), jv("Persistent", "List<String> v1 =", "List<String> v3 =") + "   // adding copies each element") + """

`v1` still has one step at the end. `OneMoreStep` measured the bytes for one more step, as a mean of 1,000 calls:

```text
     10 steps: copy      144 bytes, adding     80 bytes
  1,000 steps: copy    8,064 bytes, adding    176 bytes
100,000 steps: copy  800,064 bytes, adding    608 bytes
```

Your numbers can be a little different. The copy makes two arrays with a reference of 4 bytes for each step: `addAll` makes the first one. In `adding`, only a small part of the list is new. For ten steps, the difference is small, and a plain `List` is sufficient.

For many changes in one go, use `mutate`. It gives you a mutable builder in its block, and then a new version.

Look at the names. `add` changes a list. `adding` gives a new list back. So what does this line do?

```kotlin solo
v1.add("lost")
```

Before version 0.5.0, the method had the name `add`, and it also gave a new list. The line still compiles, with a warning: `'fun add(element: String): PersistentList<String>' is deprecated. Use adding() instead.` `v1` did not change, and the new list was lost. So always keep the result.

Not measured on the test Mac: the README of the library says that it is experimental and that its API can change. Source: its GitHub page.

Next action: run the box below, and then lose a step."""
L1 = ("Four bars on one scale: the bytes for one more step. With 1,000 steps in the list: a copy 8,064 bytes, adding 176 bytes. With 100,000 steps: a copy 800,064 bytes, adding 608 bytes.")
B1 = [("1,000 steps: copy", 8064, "8,064 bytes", "stone"), ("1,000 steps: adding", 176, "176 bytes", "mint"),
      ("100,000 steps: copy", 800064, "800,064 bytes", "stone"), ("100,000 steps: adding", 608, "608 bytes", "mint")]
FIG1 = figure("The copy grows with the list, and `adding` stays small",
              "The bytes for one new version with one more step. The number of steps is the size of the list before the new step.",
              bars(B1, 800064, L1, 2, True), bars(B1, 800064, L1, 2, False),
              "From `OneMoreStep` on the test Mac, with the default heap, the same in each of ten runs. For 10 steps, a copy takes 144 bytes and `adding` takes 80. In a small number of other runs, 80 was 81.")

# ------------------------------------------------------------------ part 3
S2 = """Use `fold` or `sumOf` first. Use `tailrec` for a problem that is recursive, and read its warnings.

With immutable data, there is no loop variable that changes. So a function can call itself with a smaller problem. This is recursion. What stops it?

The stack. Each call needs a stack frame, a small piece of memory for its variables. The frame stays until the call ends. The sum of the numbers 1 to 1,000,000 needs a million frames, and the demo ended with a `StackOverflowError`.

Kotlin can remove the frames, if the call to itself is the last thing that the function does. This is a tail call. The word `tailrec` asks for it:

""" + pair(kt("Recursion", "tailrec fun sumTo", "tailrec fun sumTo"), jv("Recursion", "static long sumLoop", "return acc") + "\n}") + """

`acc` is an accumulator: a parameter with the result up to now. So no addition waits for the call to end. The result was 500000500000. In the bytecode, `sumTo` has no call to itself. It has `goto 0`, a jump to its start. That is the Java loop.

Does the JVM do this with no help? No. `sumTail` in the Java demo has the same form, and it also ended with a `StackOverflowError`.

What occurs with `tailrec` on the wrong function? It still compiles. For `sumNaive`, there were two warnings:

```text
A function is marked as tail-recursive but no tail calls are found.
Recursive call is not a tail call.
```

The stack overflowed as before. The cause is `n + sumNaive(n - 1)`: the addition comes after the call.

Some problems have no tail call. A recipe has parts, and each part has parts. For these, the library has `DeepRecursiveFunction`. It keeps the open calls as objects on the heap. It counted a recipe with 100,001 levels. A plain function failed on the same recipe.

For a list, you need none of these. `fold` gave the same sum in one line, with no recursion.

Next action: run the box below, and write which lines fail."""
def stack(tail):
    def draw(s, x, y):
        s.rect(x + 50, y, 220, 190, "card").text(x + 160, y + 20, "the stack", "cap")
        if tail:
            s.card(x + 62, y + 148, 196, 32, "n, acc", "sky")
            s.line(x + 230, y + 142, x + 230, y + 98).line(x + 230, y + 98, x + 90, y + 98).line(x + 90, y + 98, x + 90, y + 142, "ln", True)
            s.text(x + 160, y + 126, "goto 0", "lbl")
        else:
            s.card(x + 62, y + 30, 196, 32, "StackOverflowError", "acc").text(x + 160, y + 80, "more frames", "cap")
            for i, n in enumerate(["999,998 + ...", "999,999 + ...", "1,000,000 + ..."]):
                s.card(x + 62, y + 92 + i * 32, 196, 26, n, "sky")
    return draw
L2 = ("The stack during the sum of 1 to 1,000,000. In sumNaive, the frame of 1,000,000 waits for the frame of 999,999, and so on, until the stack is full and a StackOverflowError comes. "
      "In sumTo with tailrec, one frame holds n and acc, and goto 0 jumps back to its start.")
V2 = [("sumNaive", stack(False)), ("tailrec sumTo", stack(True))]
FIG2 = figure("`sumNaive` keeps a frame for each number, and `sumTo` uses one frame again",
              "The stack while each function adds the numbers 1 to 1,000,000. A blue card is one frame.",
              compare(L2, 194, *V2), compare(L2, 194, *V2, wide=False),
              "From `Recursion` and its bytecode on the test Mac, with the default stack. With `tailrec`, `sumNaive` failed as before.")

# ------------------------------------------------------------------ part 4 (the video is at this index)
S3 = """Put each decision into a pure function that gets only values. Let a thin shell read, call it, and act.

A program must read the clock, send orders and save files. So where is the place for pure functions? In the middle. This shape has a name: functional core, imperative shell.

Here is a small one. Leftovers stay in the fridge for three days. The core decides what to throw out:

""" + pair(kt("CoreShell", "fun decideFridge", "if (age >= KEEPS_FOR)") + "\n}", jv("CoreShell", "static List<FridgeDecision> decideFridge", "}).toList();") + "\n}") + """

`now` is a parameter. The core does not read the clock, and it does not send a message. It gives a list of decisions back, as values of a sealed type.

The shell does the rest. It has no rule:

""" + pair(kt("CoreShell", "class FridgeJob", "decisions.filterIsInstance") + "\n    }\n}", jv("CoreShell", "record FridgeJob", "if (d instanceof ThrowOut t)") + "\n        }\n    }\n}") + """

The soup was four days old, and the rice 30 hours. The demo printed:

```text
  ThrowOut(id=l1)
  Keep(id=l2, goodFor=PT42H)
```

`PT42H` is 42 hours: 72 hours minus 30. What changes one day later? You can answer with no clock and no fridge, because you only change one argument. The rice then had `PT18H`.

All the parts of this track are in this shape. The core is a pure function, with `map`, `groupBy` and `sumOf`. Its data is immutable. Its expected failures are values in the result.

Two limits stay. The compiler does not check that the core is pure: Kotlin has no word for that. And a read-only list can change while the core reads it. So the shell makes a copy where the data enters.

Do not let a rule go into the shell. If you find an `if` about leftovers there, move it into the core.

Next action: run the box below, and change the day."""
L3 = ("A path with three steps. Read, in the shell: the clock and the fridge. Decide, in the core: only values go in and come out. Act, in the shell: one reminder.")
F3 = [(("Shell: read", "The shell reads"), "the clock, the fridge", "sky"), (("Core: decide", "The core decides"), "values in, values out", "acc"), (("Shell: act", "The shell acts"), "it sends one reminder", "sky")]
FIG3 = figure("The core decides in the middle, and only the shell touches the world",
              "One run of the fridge job, from the clock to the reminder.",
              flow(L3, F3, True), flow(L3, F3, False),
              "From `CoreShell`: `FridgeJob` is the shell, and `decideFridge` is the core.")

# ------------------------------------------------------------------ part 5
S4 = """Give each price the same number of digits when you read it. Then you can test the core with `==`.

A core with values gives you small tests. You build a list, call the function, and compare the result with the plan that you expect. There is no fake store, no fake phone and no clock. The shell needs only one test with fakes, and that test checks the calls.

The comparison uses `equals`. A data class compares each property with its own `equals`. For `BigDecimal`, the exact number type of Java, there is a trap:

""" + pair(kt("PriceEquals", "val lastWeek", 'println("compareTo'), jv("PriceEquals", "PriceTag lastWeek", '"compareTo')) + """

Are the two prices equal?

```text
same price?        false
compareTo:         0
in a set:          2 prices
```

`compareTo` says yes, with 0. `equals` says no, because it also compares the scale: the number of digits after the point. So one shop writes 2.50, a different shop writes 2.5, and your set has two prices for the same butter.

Repair it at the boundary, where the text comes in:

""" + pair(kt("PriceEquals", "fun readPrice", "PriceTag(item"), jv("PriceEquals", "static PriceTag readPrice", "return new PriceTag") + "\n}") + """

With `readPrice`, the two prices were equal. `UNNECESSARY` is strict. For 2.505, it threw `ArithmeticException: Rounding necessary`. So a third digit is an error that you see, and not a silent change.

A calculation also makes digits. `125.50 * 0.029` gave `3.63950`. The core must decide how to round it. With `setScale(2, RoundingMode.HALF_EVEN)`, the result was `3.64`. The lab has this rule, and its test compares with `BigDecimal("3.64")`.

An alternative is a whole number of cents in a `Long`. Then there is no scale.

Next action: run the box below, and change one price."""
def digits(read):
    """Each digit of the two prices has its own cell."""
    def draw(s, x, y):
        for i, name in enumerate(["last week", "today"]):
            yy = y + 4 + i * 50
            s.text(x, yy + 24, name, "cap", "start")
            for cx, d in ((94, "2"), (158, "5"), (204, "0")):
                if d == "0" and i and not read:
                    s.rect(x + cx, yy, 40, 38, "ghost")
                else:
                    s.card(x + cx, yy, 40, 38, d, "acc" if d == "0" and i else "lilac", "lbl num")
            s.text(x + 146, yy + 30, ".", "lbl").text(x + 320, yy + 24, "scale 2" if read or not i else "scale 1", "cap", "end")
        s.card(x + 80, y + 112, 160, 34, "equals: true" if read else "equals: false", "mint" if read else "stone")
    return draw
L4 = ("The digits of the prices 2.50 and 2.5. Read with BigDecimal, the second price has no last zero: its scale is 1 and not 2, and equals gives false. "
      "Read with readPrice, the second price gets the zero, the two have scale 2, and equals gives true.")
V4 = [("BigDecimal(text)", digits(False)), ("readPrice(item, text)", digits(True))]
FIG4 = figure("2.50 and 2.5 are equal only after `readPrice` adds the last zero",
              "The digits of the two prices of the butter. The scale is the number of digits after the point.",
              compare(L4, 150, *V4), compare(L4, 150, *V4, wide=False),
              "From `PriceEquals` on the test Mac. The Java twin printed the same lines. `compareTo` gave 0 for the prices on the left side.")

# ------------------------------------------------------------------ the record
CK = kt("Persistent", "val v1 =", "val v3 =") + "\n\n" + kt("Persistent", "val v4 =", 'steps += "bake') + "\n}"
CJ = jv("Persistent", "static List<String> adding", "return List.copyOf(copy)") + "\n}\n\n" + jv("Persistent", "List<String> v1 =", "List<String> v3 =") + "\n\n" + jv("Persistent", "List<String> builder =", "List<String> v4 =")
L = {
 "id": "fp-08", "format": 2,
 "title": "Immutable data and a functional core",
 "minutes": 65,
 "goal": "By the end, you can tell a read-only list from an immutable one, and make new versions with few bytes. You can also divide a job into a pure core that decides and a thin shell that acts.",
 "before": [{"id": "fp-01", "idea": "A pure function reads only its arguments, and changes nothing."},
            {"id": "fp-04", "idea": "`fold`, `groupBy` and `sumOf` do the work of a loop."},
            {"id": "fp-07", "idea": "An expected failure is a value in the result, and not an exception."}],
 "warmup": {
  "q": "`Menu` has `val dishes: List<String>`. You make a `Menu` from a `MutableList` with `soup`. Then the caller adds `pie` to that list. What does `menu.dishes` show?",
  "options": ["`[soup]`, because of `val`", "`[soup, pie]`", "It throws an exception", "It does not compile"],
  "answer": 1,
  "why": "The menu and the caller hold the same list. `val` fixes only the reference, and `List` only removes `add` from this name. `ReadOnly` printed `[soup, pie]`."
 },
 "sections": [
  {"h": "A read-only list can change under you", "body": S0, "figure": FIG0,
   "refs": [{"title": "Collections overview (Kotlin documentation)", "url": "https://kotlinlang.org/docs/collections-overview.html", "kind": "docs"}],
   "try": {"title": "Change a list that looks fixed", "minutes": 5,
    "steps": ["Read `ReadOnly.kt`. Write the output of lines 1, 2 and 4.",
              "Run the command of the box from the `labs` folder, and compare.",
              "Change `Menu(\"week-7\", backing)` to `Menu(\"week-7\", backing.toList())`. Write line 1, and run.",
              "Undo the change. Run the Java twin, and find the line with a copy that refuses `add`."],
    "code": demo("ReadOnly"),
    "expect": "Line 1 is `[soup, pie]`, and line 2 is `[soup, pie, cake]`. In line 4, the two cards have the same list. With `toList()`, line 1 is `[soup]`. Then the cast in line 2 throws `UnsupportedOperationException`, because `toList()` of one element gives a fixed list. With two elements, the cast worked. So do not count on it."}},
  {"h": "A persistent list makes a new version with few bytes", "body": S1, "figure": FIG1,
   "refs": [{"title": "kotlinx.collections.immutable (GitHub)", "url": "https://github.com/Kotlin/kotlinx.collections.immutable", "kind": "read"}],
   "try": {"title": "Measure, and lose a step", "minutes": 5,
    "steps": ["Run the command of the box. Compare the two columns for 100,000 steps.",
              "Run `./gradlew -q :functional:demo -Pmain=workbench.functional.l08.demo.PersistentKt --offline`. Find the version that has four steps after `mutate`.",
              "In `Persistent.kt`, remove the slashes of `v1.add(\"lost\")`. Write the last line, and run.",
              "Read the warning. Then undo the change."],
    "code": demo("OneMoreStep"),
    "expect": "The copy needs 800,064 bytes, and `adding` needs 608. In `Persistent`, `v3` still has its four steps after `v4` comes from it. With `v1.add(\"lost\")`, there is a warning, and the last line is still `v1 = [preheat the oven] at the end`."}},
  {"h": "`tailrec` is a loop, and all other recursion needs the stack", "body": S2, "figure": FIG2,
   "refs": [{"title": "Tail recursive functions (Kotlin documentation)", "url": "https://kotlinlang.org/docs/functions.html#tail-recursive-functions", "kind": "docs"}],
   "try": {"title": "Find the jump", "minutes": 5,
    "steps": ["Read `Recursion.kt`. Write which of the five lines fails. Then run the command of the box.",
              "Run `javap -c -p -cp functional/build/classes/kotlin/demo workbench.functional.l08.demo.RecursionKt`. Find `goto 0` in `sumTo`.",
              "Write `tailrec` before `fun sumNaive`, and run. Read the two warnings.",
              "Undo the change. Run the Java twin, and see what occurs to `sumTail`."],
    "code": demo("Recursion"),
    "expect": "Only `sumNaive` fails. In the bytecode, `sumNaive` has `invokestatic`, a call to itself, and `sumTo` has none. With `tailrec`, `sumNaive` gives two warnings, and it still fails. In Java, `sumTail` fails too. The loop and `LongStream` give 500000500000."}},
  {"h": "The core decides, and the shell reads and acts", "body": S3, "figure": FIG3,
   "try": {"title": "One day later", "minutes": 4,
    "steps": ["Read `CoreShell.kt`. Write the two decisions and the reminder.",
              "Run the command of the box, and compare.",
              "Change the day in `now` to `2026-03-11`. Before you run, write what is different.",
              "Undo the change. Find the line of the shell that reads the clock."],
    "code": demo("CoreShell"),
    "expect": "The core gives `ThrowOut(id=l1)` and `Keep(id=l2, goodFor=PT42H)`. The shell prints `reminder: throw out leftover l1`. One day later, only the hours are different: `PT18H`. The shell reads the clock with `clock.instant()`."}},
  {"h": "A test compares values, so the scale counts", "body": S4, "figure": FIG4,
   "refs": [{"title": "Data classes (Kotlin documentation)", "url": "https://kotlinlang.org/docs/data-classes.html", "kind": "docs"}],
   "try": {"title": "Two prices for one butter", "minutes": 4,
    "steps": ["Read `PriceEquals.kt`. Write the first four lines of its output.",
              "Run the command of the box, and compare.",
              "Change `\"2.505\"` in the `try` block to `\"2.500\"`. Say if it throws, and run.",
              "Undo the change. Find a `BigDecimal` in your own code, and say where it gets its scale."],
    "code": demo("PriceEquals"),
    "expect": "The first lines are `false`, `0`, `2 prices` and `true`. With `2.500`, no exception comes, so the line with `ArithmeticException` is not there: the third digit is zero, and no rounding is necessary."}}
 ],
 "analogy": "Picture a board on the kitchen wall with the menu of the week. You can read it, but only the planner can write on it. At noon you read \"soup\", and in the evening you read \"soup, pie\". Now picture a printed page with the same menu. It says the same thing each time.\n\nThe board is a mutable list behind a read-only `List`. The page is a copy, or an immutable list. The planner is all other code that holds the list.\n\nThe picture breaks in one place. A new page costs the same each time. A persistent list uses the old pages again, so a new version is small.",
 "in_your_world": "In a service, the shell is the controller, the repository and the message client. The core is a function with the rules: prices, limits, dates. Move one rule first. Find a function that reads `LocalDate.now()` and also decides. Give the date as a parameter, and write three tests for it. In JPA entities, lists are mutable, so copy them before they go into the core.",
 "mistake": "The usual mistake is to think that `List` in a data class makes the object immutable. Then you give it to a second thread, and the first thread clears its own list.\n\nCopy at the boundary: `Menu(id, dishes.toList())`. If the type must promise it, use `ImmutableList` for the property, and call `toImmutableList()`.",
 "compare": {
  "title": "Four versions of one recipe in Java and Kotlin",
  "java": {"title": "PersistentJava.java", "src": CJ}, "kotlin": {"title": "Persistent.kt", "src": CK},
  "note": "The two demos printed the same four lists, and `v3` did not change.\n\nThe JDK has no persistent list. `List.copyOf` gives a list that refuses changes, but `adding` copies each element before it.\n\nFor more than one change, the two languages use the same idea. They change a mutable list first. Then they give out a version that nobody can change."
 },
 "worked": {
  "title": "Take the rules out of a pantry check",
  "steps": [
   {"say": "Each night, the app checks the open jars. A jar that is too old goes out. A jar with two days or less goes on the shopping list, if it is not there. Before you read on, find the lines that read, the lines that decide and the lines that act.",
    "code": kt("PantryCheck", "fun run() {", "else if (daysLeft <= 2") + "\n    }\n}", "lang": "kotlin", "alt_code": jv("PantryCheck", "void run() {", "else if (daysLeft <= 2") + "\n    }\n}", "alt_lang": "java"},
   {"say": "Each line of the loop does more than one of the three. So name each decision as a value. Then write the core: the date is a parameter, and each rule is in one `when`.",
    "code": kt("PantryCheck", "sealed interface JarAction", "data class Wait") + "\n}\n\n" + kt("PantryCheck", "fun decideJars", "else -> JarAction.Wait") + "\n    }\n}", "lang": "kotlin",
    "alt_code": jv("PantryCheck", "sealed interface JarAction", "record Wait") + "\n\n" + jv("PantryCheck", "static List<JarAction> decideJars", "}).toList();") + "\n}", "alt_lang": "java"},
   {"say": "The shell has only the calls. Its `when` has a branch for each action, and no rule about days.",
    "code": kt("PantryCheck", "for (action in decideJars", "is JarAction.Wait -> Unit") + "\n}", "lang": "kotlin", "alt_code": jv("PantryCheck", "for (JarAction action", "case Wait w") + "\n    }\n}", "alt_lang": "java"},
   {"say": "Run `PantryCheck`. The old loop and the new shell did the same two things. But only the core can tell you about 13 March with no clock: you change one argument.",
    "code": "  10 March: [ThrowOut(name=jam), Buy(name=pesto, daysLeft=2), Wait(name=olives), Wait(name=honey)]\n  13 March: [ThrowOut(name=jam), ThrowOut(name=pesto), ThrowOut(name=olives), Wait(name=honey)]\n  old: remove jam\n  old: buy pesto\n  new: remove jam\n  new: buy pesto", "lang": "text"}
  ]
 },
 "lab": {
  "title": "Divide the shopping job into a core and a shell",
  "minutes": 15,
  "files": ["labs/functional/src/main/kotlin/workbench/functional/l08/ShoppingCore.kt", "labs/functional/src/main/kotlin/workbench/functional/l08/ShoppingJob.kt",
            "labs/functional/src/main/kotlin/workbench/functional/l08/LegacyShoppingJob.kt", "labs/functional/src/main/kotlin/workbench/functional/l08/Model.kt"],
  "run": "./gradlew :functional:test --tests 'workbench.functional.l08.*'",
  "steps": [
   "Run the tests from the `labs` folder. On the test Mac, all eight failed at a `TODO`. Seven of them need no fake.",
   "Read `LegacyShoppingJob.kt`. Write \"read\", \"decide\" or \"act\" next to each line. Do not change the file.",
   "In `ShoppingCore.kt`, write `planShopping` from the rules in its comment. The date is a parameter.",
   "Write `Budget.posting` with `copy` and `addingAll`. Then write `ShoppingJob.run`: read, call the core, send each order, save the budget one time.",
   "Run the tests until all eight pass. Then say which test fails if `planShopping` reads the clock."
  ],
  "hints": [
   "Use `partition` two times: first for the known shops, and then for the items that are due today.",
   "Use `groupBy` and `toSortedMap()` for the shops. Round the discount with `setScale(2, RoundingMode.HALF_EVEN)`.",
   "In the shell, send with `plan.orders.forEach(shopApi::send)`. The budget is `store.loadBudget().posting(plan.orders, \"shopping-$today\")`."
  ],
  "done_when": "All eight tests in `FunctionalCoreTest` pass."
 },
 "drill": {
  "title": "A `tailrec` function from memory",
  "minutes": 5,
  "prompt": "Close this page. A sourdough starter comes from a spoon of a different starter. Write `originOf(id, byId)`, which follows `parentId` to the first one, with `tailrec`. Then write the Java loop. What occurs if you add a `println` after the call to itself?",
  "answer": {"lang": "kotlin", "src": kt("Recursion", "data class Starter", "data class Starter") + "\n\n" + kt("Recursion", "tailrec fun originOf", "return originOf(parent") + "\n}\n// With a println after the call, it is not a tail call. The compiler gives the warning\n// \"Recursive call is not a tail call.\", and a long chain can overflow the stack.",
   "alt": {"lang": "java", "src": "static String originOf(String id, Map<String, Starter> byId) {\n    String current = id;\n    while (byId.get(current).parentId() != null) {\n        current = byId.get(current).parentId();\n    }\n    return current;\n}"}}
 },
 "recap": [
  "`val` fixes the reference, and `List` is only read-only. Other code can still change the list. Copy at the boundary.",
  "`copy()` is shallow: the two objects share their lists.",
  "A persistent list makes a new version with few bytes. Keep the result of `adding`.",
  "`tailrec` makes a loop only from a tail call. If not, you get a warning and a stack that can overflow.",
  "The core decides from values, and the date is one of them. The shell reads, calls the core, and acts.",
  "`BigDecimal.equals` compares the scale. Give each price one scale when you read it."
 ],
 "quiz": [
  {"q": "A screen makes `Menu(\"week-9\", editing)` from its `MutableList`, and gives the menu to a second thread that prints it. Then the screen calls `editing.clear()`. What can the second thread print?",
   "options": ["The dishes, or an empty list: it depends on the time", "Always the dishes from the start", "An error, because `List` is read-only", "Nothing, because it does not compile"],
   "answer": 0,
   "why": "The menu holds the list of the screen. So the thread reads a list that changes. `editing.toList()` gives the menu its own copy."},
  {"q": "What is the size of `setOf(Price(\"butter\", BigDecimal(\"2.5\")), Price(\"butter\", BigDecimal(\"2.50\")))`?",
   "options": ["0", "1", "It throws `ArithmeticException`", "2"],
   "answer": 3,
   "why": "The data class uses `BigDecimal.equals`, and that compares the scale too. `compareTo` says that they are equal, but a set of data classes does not use it."},
  {"q": "`val steps = persistentListOf<String>()`. Then two statements: `steps.adding(\"preheat\")` and `steps.adding(\"mix\")`. What is `steps.size`?",
   "options": ["1", "2", "0", "It does not compile"],
   "answer": 2,
   "why": "`adding` gives a new list and does not change `steps`. Nobody kept the two results. Write `val v2 = steps.adding(\"preheat\").adding(\"mix\")`."},
  {"q": "`tailrec fun depth(s: Starter?): Int = if (s == null) 0 else 1 + depth(s.parent)` gets a chain of 1,000,000. What occurs?",
   "options": ["It gives 1,000,000, because it is a loop", "It gives warnings, and then the stack overflows", "It does not compile", "It gives 0"],
   "answer": 1,
   "why": "The `1 +` comes after the call, so it is not a tail call. With an accumulator, `depth(s.parent, acc + 1)` is the last thing, and the same chain gave 1,000,000."},
  {"q": "In `planShopping`, an item has a shop that is not in the map. What does the pure core do?",
   "options": ["It throws an exception", "It prints a warning, and goes on", "It uses `!!` on the shop", "It gives the item back in a list of the plan"],
   "answer": 3,
   "why": "You expect this failure, so it is a value in the result. An exception stops the shopping for all items. A print is an action, and it is not for the core.",
   "from": "fp-07"}
 ],
 "flashcards": [
  {"front": "What is the difference between read-only and immutable?", "back": "Read-only: you cannot change it through this name. Immutable: no code can change it."},
  {"front": "`a.copy(name = \"b\")`: what occurs with a `MutableList` in `a`?", "back": "The two objects share it. `copy()` is shallow."},
  {"front": "What does `adding` do to a persistent list?", "back": "It gives a new version that shares most parts with the old one. The old one does not change."},
  {"front": "When does `tailrec` make a loop?", "back": "When the call to itself is the last thing that the function does. If not, you get only a warning."},
  {"front": "Does the JVM remove the frames of a tail call in Java?", "back": "No. `sumTail` with a million calls ended with a `StackOverflowError`. Write a loop."},
  {"front": "Which two parts does a job have, and what does each one do?", "back": "The core decides from values, and it is pure. The shell reads, calls the core, and acts."},
  {"front": "Why is `BigDecimal(\"2.50\") == BigDecimal(\"2.5\")` false?", "back": "`equals` compares the scale, the number of digits after the point. `compareTo` gives 0."}
 ],
 "terms": [
  {"term": "Read-only", "plain": "You cannot change it through this name. Other code can possibly change it."},
  {"term": "Immutable", "plain": "No code can change it after it is made."},
  {"term": "Shallow copy", "plain": "A new object with properties that point to the same objects as before."},
  {"term": "Persistent collection", "plain": "An immutable collection. A change gives a new version that shares most parts with the old one."},
  {"term": "Tail call", "plain": "A call that is the last thing that a function does."},
  {"term": "Accumulator", "plain": "A parameter with the result up to now."},
  {"term": "Functional core", "plain": "The pure part of a program: values go in, and decisions come out."},
  {"term": "Imperative shell", "plain": "The thin outer part: it reads, calls the core, and acts."}
 ],
 "explain_back": {
  "prompt": "A new colleague asks: \"The old shopping job gave the correct answers. Why did you divide it into `planShopping` and `ShoppingJob`?\" Explain what changed, and what the tests look like now.",
  "answer": "The answers are the same. In the old job, one loop read the clock, used the rules, sent orders and saved the budget. To test one discount, we needed a fake store, a fake shop and a fixed clock. Now all rules are in `planShopping`. It gets the items, the shops and the date, and gives a plan back. A test makes a few values and compares the plan. A different day is only a different argument. `ShoppingJob` reads, calls the core, sends and saves. It has no rule, so one test with fakes is sufficient."
 },
 "deeper": {
  "minutes": 4,
  "body": "A `val` is a `final` field in the bytecode. The memory model of Java has a special rule for these fields. After the constructor ends, each thread sees them with their correct values, and no lock is necessary. The rule is true only if the constructor does not give `this` to other code. The lesson on safe publication has the details. So you can give an object with immutable values to each thread.\n\nThe name `adding` follows a proposal for Kotlin, KEEP-0459. A verb such as `add` changes the object, and a form such as `adding` gives a copy. You know the pair `sort` and `sorted`. On 15 December 2026, the proposal was a draft. The changelog of the library says that 0.5.0 has the new names.\n\n`tailrec` is not permitted on an `open` function: `Tailrec is prohibited on open members.` A subclass can replace such a function, so the compiler cannot make a loop."
 },
 "sources": [
  {"title": "Collections overview (Kotlin documentation)", "url": "https://kotlinlang.org/docs/collections-overview.html"},
  {"title": "README of kotlinx.collections.immutable", "url": "https://github.com/Kotlin/kotlinx.collections.immutable"},
  {"title": "Changelog of kotlinx.collections.immutable", "url": "https://github.com/Kotlin/kotlinx.collections.immutable/blob/master/CHANGELOG.md"},
  {"title": "KEEP-0459: names for operations that return a copy", "url": "https://github.com/Kotlin/KEEP/blob/main/proposals/KEEP-0459-naming-conventions-for-copy-returning-operations.md"},
  {"title": "The Java Language Specification, 17.5: final field semantics", "url": "https://docs.oracle.com/javase/specs/jls/se25/html/jls-17.html#jls-17.5"}
 ]
}

# the stage: the lesson in steps, at the top of the page (brief/gen/fp08_stage.py)
from fp08_stage import STAGE
L["stage"] = STAGE
save(L, 7.0)
