"""Lesson dop-03, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/dop-03.py

Each output and each compiler message in this lesson comes from a run or a compile on the test Mac (Apple M2 Max,
12 cores, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21, Gradle with --offline). The runs, the sources and the choice of
each figure are in brief/retrofit/dop-03.md.
"""
import json, pathlib, re, sys, textwrap
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, compare, figure, flow, iso

UNIT = "l03"
SRC = "labs/modernjava/src"
J, K = f"{SRC}/demo/java/workbench/modernjava/{UNIT}/demo", f"{SRC}/demo/kotlin/workbench/modernjava/{UNIT}/demo"
MACHINE = "the test Mac (Apple M2 Max, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21)"
read = lambda p: (ROOT / p).read_text()
run = lambda cls: f"./gradlew -q :modernjava:demo -Pmain=workbench.modernjava.{UNIT}.demo.{cls} --offline"
def demo(name):
    """A Java demo Foo.java and its Kotlin twin Foo.kt (class FooKt), read from the lab files."""
    j = {"lang": "java", "title": f"{name}.java", "src": read(f"{J}/{name}.java"), "run": run(name), "file": f"{J}/{name}.java"}
    j["alt"] = {"lang": "kotlin", "title": f"{name}.kt", "src": read(f"{K}/{name}.kt"), "run": run(name + "Kt"), "file": f"{K}/{name}.kt"}
    return j
def cut(path, first, last, skip=0):
    """The lines of a demo from the line that contains `first` to the next line that contains `last`, with no indent."""
    rows = read(path).splitlines()
    a = [i for i, r in enumerate(rows) if first in r][skip]
    b = next(i for i, r in enumerate(rows) if i >= a and last in r)
    return textwrap.dedent("\n".join(rows[a:b + 1]))
def jv(name, first, last, skip=0): return cut(f"{J}/{name}.java", first, last, skip)
def kt(name, first, last, skip=0): return cut(f"{K}/{name}.kt", first, last, skip)
def pair(java, kotlin):
    """A Java fence and its Kotlin twin, side by side, as the validator expects."""
    return f"```java\n{java}\n```\n\n```kotlin\n{kotlin}\n```"
def down(s, x, y1, y2, stop=False):
    """An arrow down from y1 to y2. With stop, the line ends at a wall, and does not arrive."""
    if stop:
        s.line(x, y1, x, y2 - 6); s.line(x - 24, y2 - 6, x + 24, y2 - 6)
    else:
        s.line(x, y1, x, y2, "ln", True)
def save(L, video_min=0.0):
    """Write the record, and print the time estimate: read time, boxes, task, questions, drill, video."""
    words = sum(len(re.sub(r"```.*?```", " ", s["body"], flags=re.S).split()) for s in L["sections"])
    m = words / 130 + sum(s["try"]["minutes"] for s in L["sections"] if "try" in s) + 3 * len(L["lab"]["steps"]) + 5 + L["drill"]["minutes"] + video_min
    out = ROOT / f"content/lessons/{L['id']}.json"
    out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
    print(out, f"{words} words, estimate {m:.0f} min, record says {L['minutes']}")

def anatomy(label, wide):
    """One record pattern, and the value of each name in it."""
    s = Svg(700, 246, label) if wide else Svg(340, 300, label)
    x0, W, pw = (10, 680, 322) if wide else (10, 320, 142)
    s.rect(x0, 4, W, 150 if wide else 196, "card sky", rx=8)
    s.text(x0 + W / 2, 26, "Line(from, to)", "lbl")
    for q, (part, names) in enumerate((("from is a Point", (("var x1", "1"), ("var y1", "0"))), ("to is a Point", (("int x2", "1"), ("int y2", "5"))))):
        px = x0 + 12 + q * (W - 24 - pw)
        s.rect(px, 42, pw, 98 if wide else 144, "card stone", rx=6)
        s.text(px + pw / 2, 62, part, "cap sm")
        for r, (n, v) in enumerate(names):
            if wide:
                s.card(px + 14 + r * 152, 76, 142, 50, n, "lilac", sub=v)
            else:
                s.card(px + 14, 74 + r * 54, pw - 28, 46, n, "lilac", "lbl sm", sub=v)
    y = 166 if wide else 212
    s.line(x0 + W / 2, y - 8, x0 + W / 2, y + 12, "ln", True)
    s.card(x0 + W / 2 - 130, y + 16, 260, 50, "when x1 == x2", "acc", sub="1 == 1, so this case wins")
    return s.svg()
def remainder(label, wide):
    """The list of version 2 next to the cases of a switch that was compiled with version 1."""
    s = Svg(700, 196, label) if wide else Svg(340, 198, label)
    w, gap = (300, 80) if wide else (136, 48)
    x2 = 10 + w + gap
    c = "lbl" if wide else "lbl sm"
    s.text(10 + w / 2, 18, "Status, version 2", c); s.text(x2 + w / 2, 18, "The old switch", c)
    for r, (a, b, h) in enumerate((("Active", "case Active a", "sky"), ("Closed", "case Closed c", "sky"), ("Frozen", "hidden case", "acc"))):
        y = 32 + r * 54
        s.card(10, y, w, 44, a, "peach" if r == 2 else "stone", c)
        s.line(10 + w + 8, y + 22, x2 - 8, y + 22, "ln", True)
        if r == 2:
            s.card(x2, y, w, 44, b, h, c, sub="throws MatchException" if wide else "MatchException")
        else:
            s.card(x2, y, w, 44, b, h, c)
    return s.svg()

# ------------------------------------------------------------------ part 1 (the video is at this index)
S0 = """Use a switch over the sealed type, and not a chain of `instanceof`. The compiler checks the switch, and it does not check the chain.

A pattern is a test with a name. `Book b` asks: is this value a `Book`? If it is, the variable `b` is that book, and you need no cast.

You can use a pattern in an `if`, or in a switch. Both versions here describe an item at the desk:

""" + pair(jv("PatternBasics", "static String viaChain", "case Magazine m ->") + "\n    };\n}", kt("PatternBasics", "fun viaChain", "is Item.Magazine ->") + "\n}") + """

They printed the same three lines. Then one mistake went into each version: the line for `Magazine` was deleted.

- The chain compiled. The program ran until the magazine, and stopped with `IllegalStateException: unreachable?`.
- The switch did not compile: `the switch expression does not cover all possible input values`.

`kotlinc` did the same for the `when`, and it named the branch: `Add the 'is Magazine' branch or an 'else' branch.`

The reason is the sealed type. Its list is complete, so the compiler can compare the cases with the list. An `if` has no such check. The compiler sees only one test after the other.

A pattern in an `if` is still useful for one question. After `if (!(o instanceof Book b)) return "not a book";`, the name `b` is good for all the lines below. In Kotlin, `o` itself is a `Book` after that test.

The results are from """ + MACHINE + """.

Next action: run the box below, and delete the line for the magazine in each version."""
def where(s, x, y, chain):
    """Three stations from the build to the desk. The path stops at the station with the error."""
    cells = ((("Build", "no message", "mint"), ("Start", "the program runs", "mint"), ("A magazine at the desk", "IllegalStateException", "acc")) if chain
             else (("Build", "error: a value has no case", "sky"), ("Start", None, None), ("A magazine at the desk", None, None)))
    for r, (name, what, hue) in enumerate(cells):
        yy = y + r * 76
        if hue:
            s.card(x + 30, yy, 260, 48, name, hue, sub=what)
        else:
            s.rect(x + 30, yy, 260, 48, "card ghost"); s.text(x + 160, yy + 28, name, "cap")
        if r:
            if chain:
                s.line(x + 160, yy - 22, x + 160, yy - 6, "ln", True)
            elif r == 1:
                s.line(x + 160, yy - 22, x + 160, yy - 11); s.line(x + 136, yy - 11, x + 184, yy - 11)
L0 = ("The path from the build to the desk, two times, with the line for Magazine deleted. The chain goes through the build and the start, and a magazine at the desk gives an IllegalStateException. "
      "The switch stops at the build with an error, so the start and the desk are empty.")
P0 = ("instanceof chain", lambda s, x, y: where(s, x, y, True)), ("switch", lambda s, x, y: where(s, x, y, False))
FIG0 = figure("Without the magazine line, the chain fails at the desk and the switch at the build",
              "The same mistake in the two versions, and the place where you see it.",
              compare(L0, 202, *P0, True), compare(L0, 202, *P0, False),
              "From `PatternBasics`, after the two changes of the box.")

# ------------------------------------------------------------------ part 2
S1 = """Write the parts of a record in the case, and you get the parts with names. You do not call an accessor.

A record pattern is the name of a record with a pattern for each component. A component can be a record too, so you can put one pattern in a different one. This switch describes a line between two points:

""" + "```java solo\n" + jv("RecordPatterns", "static String describe", 'case Line(Point from, Point to)') + "\n    };\n}\n```" + """

Read the first case from the outside to the inside. The value must be a `Line`. Its first component must be a `Point`, and its two numbers get the names `x1` and `y1`. The second component works in the same way. The word `when` adds a condition: the two x values must be equal.

With `var`, the compiler takes the type from the record. You can also write the type, as in `int x2`. A wrong type does not compile. With `String x2`, `javac` said `incompatible types: int cannot be converted to String`.

The order of the names is the order of the header, and the names are free. So with `var` you can mix up two components that have the same type. Look at the header of the record when you write the pattern.

Kotlin has no record patterns. It has two other tools:

- A smart cast: after `is`, you read the properties, also the nested ones.
- Destructuring: `val (from, to) = line` takes the components in their order.

Destructuring has a trap. The demo has `val (pages, title) = Book("Dune", 412)`, and the header has the title first. It compiled with no warning, and the line was `swapped names: pages=Dune title=412`. With the option `-Xname-based-destructuring=name-mismatch`, `kotlinc` 2.4.21 gave a warning for each name. This option is experimental.

Next action: say what the third line of the demo is, and then run the box below."""
L1 = ("One record pattern in three levels. The outer box is Line with two parts. Each part is a Point with two names: x1 is 1 and y1 is 0, x2 is 1 and y2 is 5. Below, the condition when x1 == x2 is true, so this case wins.")
FIG1 = figure("One case opens the line and its two points, and gives four names",
              "The first case of `describe`, for a line from (1, 0) to (1, 5).",
              anatomy(L1, True), anatomy(L1, False),
              "From `RecordPatterns`. The result is `vertical at x=1 len 5`.")

# ------------------------------------------------------------------ part 3
S2 = """Put the most important rule at the top. Java and Kotlin try the cases from the top, and the first one that fits wins.

The condition after `when` is a guard. In Kotlin, the word is `if`. These are the loan rules for a book:

""" + pair(jv("GuardsDemo", "static int loanDays", "// 3") + "\n        // ...", kt("GuardsDemo", "fun loanDays", "// 3") + "\n    // ...") + """

A new book in large print fits the first case, and it fits the second one too. The demo gave it 42 days, because the case for large print is at the top.

Then the cases 1 and 2 changed places. The same book got 7 days. The other four items got the same number as before.

`javac` accepted both orders, with no warning. Why? A guard can be any condition, and the compiler does not compare two guards. It cannot know which rule of the library is more important.

So write a test for a value that fits two cases. In the lab, this is the test "rule order matters". With the two cases in the wrong order, seven tests passed and that one failed.

Guards are good for rules about the data in one type. Do not put the type test in a guard, as in `case Item i when i instanceof Book`. The compiler then sees only a condition, and it cannot count this case for `Book`.

Next action: change the places of lines 1 and 2 in the box below. Say first which number changes."""
def first_fit(s, x, y, swapped):
    """One book comes to the top of the list, and leaves it at the first case that fits."""
    s.card(x, y, 200, 34, "New, in large print", "peach")
    s.line(x + 100, y + 40, x + 100, y + 58, "ln", True)
    large, new = ("large print", "mint", "42 days"), ("new release", "lilac", "7 days")
    for r, (name, hue, days) in enumerate((new, large) if swapped else (large, new)):
        yy = y + 64 + r * 48
        s.card(x, yy, 200, 34, name, hue)
        if r == 0:
            s.line(x + 206, yy + 17, x + 226, yy + 17, "ln", True)
            s.card(x + 232, yy, 88, 34, days, "acc" if swapped else hue)
    s.card(x, y + 160, 200, 34, "any book", "stone")
L2 = ("The same book and the same three cases, in two orders. The book comes to the top of the list, and leaves at the first case. With large print at the top, it leaves with 42 days. With new release at the top, it leaves with 7 days.")
P2 = ("Large print first", lambda s, x, y: first_fit(s, x, y, False)), ("New release first", lambda s, x, y: first_fit(s, x, y, True))
FIG2 = figure("The same book gets 42 days or 7 days, and only the order is different",
              "A book that fits the first two cases. It leaves the list at the case on the top.",
              compare(L2, 196, *P2, True), compare(L2, 196, *P2, False),
              "From `GuardsDemo`, before and after the change of the box. The Kotlin twin gave the same numbers.")

# ------------------------------------------------------------------ part 4
S3 = """End each group of cases with one case that has no guard. Put it last in its group, and not first.

Why must it be there? The compiler does not count a case with a guard. It cannot know if your conditions cover each book. Without line 3, `javac` said that the switch does not cover all values, and `kotlinc` asked for `the 'is Book' branch`.

Why must it be last? A case with no guard takes each book. Then the lines below it can never run. `javac` calls such a case "dominated", and it refused lines 1 and 2:

```text
error: this case label is dominated by a preceding case label
```

Two more pairs gave the same error: `case String s` after `case CharSequence cs`, and `case 1` after `case Integer i`.

`kotlinc` does not have this check. With `is LoanItem.Book` in the first place, the Kotlin twin compiled with no warning. Each book got 21 days, also the large print. So in Kotlin, the test of the last part is more important.

| The case with no guard | `javac` | `kotlinc` |
|---|---|---|
| Last | compiles | compiles |
| First | an error | compiles |
| Not there | an error | an error |

Can you say before the compiler what is missing? Write the list of the permitted subtypes. Remove each one that has a case with no guard. The rest is the error.

With nested patterns, think in pairs. Take a record `Pair(Light a, Light b)`, where a `Light` is `Red` or `Green`. The cases `Pair(Red a, Red b)` and `Pair(Green a, Light b)` did not compile. One pair has no case: red first, and green second.

Next action: run the box below two times, with line 3 at the top and with no line 3."""


# ------------------------------------------------------------------ part 5
S4 = """Refuse `null` before the switch, or write `case null`. A `default` does not take a `null` in Java.

The demo asks for the section of a book, and the scanner gives `null`:

""" + pair(jv("NullDemo", "static String withNull", 'default -> "other"') + "\n    };\n}", kt("NullDemo", "fun withNullWhen", 'else -> "other"') + "\n}") + """

With `case null`, the answer was `missing`. Without this case, the Java switch threw a `NullPointerException`, although it had a `default`. The Kotlin `when` without the branch `null` gave `other`. In Kotlin, `else` takes the `null` too, and the type `String?` tells you that it can come.

Which way is better in Java? The guide of the OpenJDK team prefers `Objects.requireNonNull` before the switch. Then the error is at the place where the wrong value comes in.

Inside a record pattern, the rule is different. Here are the two cases for a line:

""" + "```java solo\n" + jv("NullDemo", "case Line(Point(var x1", "case Line(Point from") + "\n```" + """

One line has no start: its first component is `null`. A nested record pattern must open the point, so it does not take a `null`. The type pattern `Point from` only gives a name, so it takes the `null`. The answer was `other line null -> Point[x=1, y=1]`.

Then the second case became `Line(Point(var a, var b), Point to)`. It compiled. The same line fits no case now, and the program stopped with a `MatchException`.

Next action: run the box below, and change the second case in that way."""
def meets(s, x, y, nested):
    """A line with no start comes to the second case. Each part of the line goes to its part of the pattern."""
    s.card(x, y, 155, 36, "from: null", "peach"); s.card(x + 165, y, 155, 36, "to: a Point", "stone")
    down(s, x + 77.5, y + 42, y + 66, stop=nested); down(s, x + 242.5, y + 42, y + 66)
    if nested:
        s.rect(x, y + 72, 155, 70, "card acc", rx=8)
        s.text(x + 77.5, y + 91, "Point( , )", "lbl on-acc")
        s.card(x + 10, y + 101, 63, 30, "var a", "stone", "lbl sm"); s.card(x + 82, y + 101, 63, 30, "var b", "stone", "lbl sm")
    else:
        s.card(x, y + 72, 155, 70, "Point from", "sky")
    s.card(x + 165, y + 72, 155, 70, "Point to", "sky")
    s.line(x + 160, y + 150, x + 160, y + 170, "ln-r" if nested else "ln", True)
    s.card(x + 40, y + 176, 240, 36, "MatchException" if nested else "other line null", "stone" if nested else "mint")
L4 = ("A line with no start comes to the last case, in two forms. Its first part is null, and its second part is a Point. With Point from, the null goes in, and the answer is other line null. "
      "With Point(var a, var b), the pattern must open the point, so the null stops at a wall, and the result is a MatchException.")
P4 = ("Point from", lambda s, x, y: meets(s, x, y, False)), ("Point(var a, var b)", lambda s, x, y: meets(s, x, y, True))
FIG4 = figure("`Point from` takes a `null`, and `Point(var a, var b)` does not",
              "A line with no start, at the last case of the switch, in two forms.",
              compare(L4, 214, *P4, True), compare(L4, 214, *P4, False),
              "From `NullDemo`, before and after the change of the box.")

# ------------------------------------------------------------------ part 6
S5 = """Compile your program again when the list of a sealed type changes. The compiler checked the old list, and not the new one.

A library gives you the sealed type `Status` with `Active` and `Closed`. Your class `Client` has a switch with two cases and no `default`. Then the library gets a third status, `Frozen`. You take the new jar file, and you do not compile `Client` again.

The folder `javac/remainder` does this with four commands. The old `Client` met `Frozen`, and printed:

```text
active, priority 1
sealed switch: java.lang.MatchException
enum switch:   java.lang.MatchException
```

Where does the exception come from? You did not write it. `javac` adds a hidden case at the end of the switch, for values that it did not know. The class file of `PatternBasics` has it too: `javap` shows `new java/lang/MatchException`.

The second switch is over an `enum`, and it had the same problem with a new constant.

An old Kotlin `when` did the same. Its exception was `kotlin.NoWhenBranchMatchedException`.

Is a `default` better here? No. A `default` gives an answer that nobody chose, and you do not see the problem. The exception says where it is.

The fifth command compiles `Client` again. Now `javac` gives two errors, one for each switch, and you write the cases.

So the word "exhaustive" has a limit. The cases cover each value that the compiler saw. In one project, Gradle compiles all the code that needs it. With a jar file from a different team, build and test again after each update.

Next action: go to the folder of the box below, and run the five commands in order."""
L5 = ("The list of version 2 has Active, Closed and Frozen. The old switch has a case for Active and a case for Closed. Frozen goes to the hidden case, which throws a MatchException.")
FIG5 = figure("The new status has no case, so it goes to the hidden one",
              "The list of version 2, and a switch that was compiled with version 1.",
              remainder(L5, True), remainder(L5, False),
              "From `javac/remainder`, after command 4.")

# ------------------------------------------------------------------ the record
TERM = ("cd modernjava/javac/remainder\n\n# 1. compile the client with version 1, and run it\n"
        "javac -d ../../build/remainder v1/*.java Client.java\njava -cp ../../build/remainder Client\n\n"
        "# 2. compile only the hierarchy, version 2, and run the old client\n"
        "javac -d ../../build/remainder v2/*.java\njava -cp ../../build/remainder Client\n\n"
        "# 3. compile the client again\n"
        "javac -cp ../../build/remainder -d ../../build/remainder Client.java")
RULES = cut("labs/modernjava/src/solution/java/workbench/modernjava/l03/LoanRules.java", "public static int loanDays", "Magazine mag, var b) -> 7")
L = {
 "id": "dop-03", "format": 2,
 "title": "Pattern matching with switch and record patterns",
 "minutes": 70,
 "goal": "By the end, you can write a switch with record patterns and guards in the correct order. You can say what it does with a `null` and with a new subtype, before you run it.",
 "before": [{"id": "dop-02", "idea": "A sealed type has a fixed list of subtypes, so a switch needs no `default`."},
            {"id": "dop-01", "idea": "A record has its components in the header, with one accessor for each."}],
 "warmup": {
  "q": "A switch has these cases, in this order: `case Book b when b.newRelease() -> 7;`, `case Book b when b.format() == LARGE_PRINT -> 42;`, `case Book b -> 21;`. How many days does a new book in large print get?",
  "options": ["42, because the rule is more special", "7", "It does not compile: two cases fit the same book", "21, because two guards cancel each other"],
  "answer": 1,
  "why": "The first case that fits wins, and the book is new. The compiler does not compare the guards, so it gives no warning. On the test Mac, the demo gave 7 in this order and 42 in the other one."
 },
 "sections": [
  {"h": "A switch is checked, and a chain is not", "body": S0, "figure": FIG0,
   "refs": [{"title": "Pattern matching with switch (Java SE 25 language guide)", "url": "https://docs.oracle.com/en/java/javase/25/language/pattern-matching-switch.html", "kind": "docs"}],
   "try": {"title": "Forget the magazine", "minutes": 5,
    "steps": ["Run the command of the box from the `labs` folder. Compare the two halves of each line.",
              "In `viaChain`, delete the line for `Magazine`, and run. Read where the program stops. Then undo the change.",
              "In `viaSwitch`, delete the case for `Magazine`, and run. Read what is different now, and undo the change.",
              "Do step 3 in `viaWhen` of the Kotlin twin."],
    "code": demo("PatternBasics"),
    "expect": "The two halves are the same. The chain compiles, and stops at the magazine with `IllegalStateException: unreachable?`. The switch does not compile: `the switch expression does not cover all possible input values`. `kotlinc` says `Add the 'is Magazine' branch or an 'else' branch.`"}},
  {"h": "A record pattern opens the record", "body": S1, "figure": FIG1,
   "refs": [{"title": "Destructuring declarations (Kotlin documentation)", "url": "https://kotlinlang.org/docs/destructuring-declarations.html", "kind": "docs"}],
   "try": {"title": "Open a line and its points", "minutes": 4,
    "steps": ["Read the third `println` in `main`. Say which case gets this line, and then run the command of the box.",
              "In `describe`, change `Point(int x2, int y2)` to `Point(String x2, int y2)`. Run, read the first error, and undo the change.",
              "Run the Kotlin twin. Read its last line, and find the two names in the wrong order."],
    "code": demo("RecordPatterns"),
    "expect": "The third line is `diagonal Point[x=0, y=0]->Point[x=2, y=2]`, from the last case. The wrong type gives `incompatible types: int cannot be converted to String`. The Kotlin twin ends with `swapped names: pages=Dune title=412`."}},
  {"h": "The first case that fits wins", "body": S2, "figure": FIG2,
   "refs": [{"title": "Guard conditions in when expressions (Kotlin documentation)", "url": "https://kotlinlang.org/docs/control-flow.html#guard-conditions-in-when-expressions", "kind": "docs"}],
   "try": {"title": "Change the order of two rules", "minutes": 4,
    "steps": ["Run the command of the box. Write down the days of the new book in large print.",
              "Change the places of the lines `// 1` and `// 2`. Say which of the five numbers changes, and run.",
              "Undo the change, and do it in the Kotlin twin."],
    "code": demo("GuardsDemo"),
    "expect": "The book gets 42 days. After the change, it gets 7, and the other four numbers are the same. Kotlin gives the same numbers. The two compilers give no message."}},
  {"h": "The general case comes last", "body": S3,
   "no_figure": "Three places with the same two answers are a table, and the table is in the text.",
   "try": {"title": "Move the general case", "minutes": 5,
    "steps": ["Move line `// 3` above line `// 1`. Say what `javac` does, and run the command of the box.",
              "Undo it. Delete line `// 3`, run, and read the different error.",
              "Undo it. Do the two changes in the Kotlin twin, and read the days of the books after the first one.",
              "Undo all the changes."],
    "code": demo("GuardsDemo"),
    "expect": "With line 3 at the top, `javac` gives the error `dominated by a preceding case label` two times. Without line 3, the switch does not cover all values. Kotlin compiles the first change, and each book gets 21 days. The second change gives `Add the 'is Book' branch`."}},
  {"h": "A null needs its own case", "body": S4, "figure": FIG4,
   "try": {"title": "Give a null to four switches", "minutes": 5,
    "steps": ["Run the command of the box, and then the Kotlin twin. Compare the first lines.",
              "In the Java `describe`, change `Point from` to `Point(var a, var b)` in the last case, and `from` to `a` in the text. Say if it compiles.",
              "Run. Read what occurs to the line with no start, and undo the change."],
    "code": demo("NullDemo"),
    "expect": "Java says `NullPointerException`, and Kotlin says `other`. The changed switch compiles. The first three lines are the same, and then the program stops with `java.lang.MatchException`."}},
  {"h": "An old program can meet a new subtype", "body": S5, "figure": FIG5,
   "refs": [{"title": "MatchException (Java SE 25 API)", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/lang/MatchException.html", "kind": "docs"}],
   "try": {"title": "Change the list, and not the client", "minutes": 5,
    "steps": ["Go to the folder of the box from `labs`, and do block 1. Read the three lines.",
              "Read `v2/Status.java`, and find what is new. Say what the old client does with it.",
              "Do block 2. Compare the last two lines with the lines of step 1.",
              "Do block 3, and count the errors."],
    "code": {"lang": "bash", "title": "terminal", "src": TERM, "run": ""},
    "expect": "First, the lines are `active, priority 1`, `sealed switch: closed` and `enum switch:   priority 2`. After block 2, the last two lines have `java.lang.MatchException`. Block 3 gives two errors: `the switch expression does not cover all possible input values`."}}
 ],
 "analogy": "A clerk at the desk has a printed sheet with rules. The clerk takes an item, reads its labels, and goes down the sheet. The first line that fits gives the number of days.\n\nThe sheet is the switch, and each line is a case. To read the labels is the record pattern. A condition on a line, such as \"if it is new\", is the guard. The compiler is the person who prints the sheet: no sheet goes out with a kind of item missing.\n\nThe picture breaks with a new kind of item. A clerk asks a colleague. The switch asks nobody, and throws a `MatchException`.",
 "in_your_world": "Search your code for `instanceof` with a cast or an accessor in the next line. Two or more in one method are a switch that nobody checks. If the type is yours, seal it, and write the switch. If the type is from a library and not sealed, keep one `default`, and write down what it means.",
 "mistake": "The usual mistake is to add a special rule at the bottom of a switch. A case below the general one does not compile in Java. But a case below a different guard compiles, and for some values it never runs.\n\nAdd the rule, and then write a test for one value that fits two cases.",
 "compare": {
  "title": "The loan rules in Java and Kotlin",
  "java": {"title": "LoanRules.java", "src": re.sub(r" {4,}//.*", "", re.sub(r"(?m)^ *//.*\n", "", RULES), flags=re.M) + "\n    };\n}"},
  "kotlin": {"title": "LoanRules.kt", "src": "fun loanDays(loan: Loan): Int {\n    val age = loan.member.age\n    return when (val item = loan.item) {\n        is Book if item.format == Format.LARGE_PRINT -> 42\n        is Book if item.newRelease -> 7\n        is Book if loan.branch == Branch.BUS -> 28\n        is Book -> 21\n        is Disc if item.boxSet -> 14\n        is Disc -> 7\n        is Magazine if age < 12 -> 14\n        is Magazine -> 7\n    }\n}"},
  "note": "This is the answer of the lab, so do the lab first. The rules, their order and the check for missing cases are the same.\n\nJava opens the loan in the case, and each part gets a name. Kotlin takes the item out first, and then it tests the type of the item.\n\n`javac` finds a case that can never run. `kotlinc` does not.\n\nJava needs a rule for `null`. In Kotlin, the type says if a `null` can come."
 },
 "worked": {
  "title": "Find the forgotten rule",
  "steps": [
   {"say": "When an item comes back, this code says where it goes. It compiles. One kind of item has no rule. Find it before you read on.",
    "code": jv("ShelvingRules", "static String oldShelveTo", 'return "nowhere";') + "\n}", "lang": "java", "alt_lang": "kotlin", "alt_code": kt("ShelvingRules", "fun oldShelveTo", 'return "nowhere"') + "\n}"},
   {"say": "Write the same rules as a switch. The events are sealed, and the items too. The special case is at the top.",
    "code": jv("ShelvingRules", "static String shelveTo", "case Returned(Disc d") + "\n        case Borrowed b -> \"nowhere\";\n    };\n}", "lang": "java", "alt_lang": "kotlin", "alt_code": kt("ShelvingRules", "fun shelveTo", "is DeskItem.Disc ->") + "\n    }\n    is DeskEvent.Borrowed -> \"nowhere\"\n}"},
   {"say": "This does not compile, in the two languages. `javac` says that the switch does not cover all values, and `kotlinc` asks for `is Magazine`. Add the rule.",
    "code": jv("ShelvingRules", "case Returned(Magazine", "case Returned(Magazine"), "lang": "java", "alt_lang": "kotlin", "alt_code": kt("ShelvingRules", "is DeskItem.Magazine ->", "is DeskItem.Magazine ->")},
   {"say": "Run `ShelvingRules`. The old answers are on the left. The fourth line is the magazine: the chain sent it `nowhere`, and no error told you.",
    "code": "reservations desk  reservations desk\nbook trolley       book trolley\ndisc shelf         disc shelf\nnowhere            reading room\nnowhere            nowhere", "lang": "text"}
  ]
 },
 "lab": {
  "title": "Loan rules with one switch",
  "minutes": 15,
  "files": ["labs/modernjava/src/main/java/workbench/modernjava/l03/LoanRules.java"],
  "run": "./gradlew :modernjava:test --tests 'workbench.modernjava.l03.*'",
  "steps": [
   "Run the tests from the `labs` folder. On the test Mac, all eight failed. Read the list of rules above `loanDays`: it is the order of your cases.",
   "Write `loanDays` as one switch over the `Loan`, with no `default` (TODO 1). Start with the case for large print.",
   "Write `label` with a `case null` (TODO 2). Think about a magazine whose title is `null`. Run the tests until all eight pass.",
   "Change the places of the cases for large print and for new releases. Run the tests, find the one that fails, and undo the change.",
   "Delete the book case that has no guard. Run `./gradlew :modernjava:compileJava`, read the error, and undo the change."
  ],
  "hints": [
   "The first case can be `case Loan(var m, Book(var format, var isNew), var b) when format == Format.LARGE_PRINT -> 42;`.",
   "For the children, open the member too: `case Loan(Member(var id, int age), Magazine mag, var b) when age < 12 -> 14;`.",
   "`Magazine(String t)` also fits a magazine with no title, and `t` is `null`. So put `case Magazine(String t) when t == null` before it."
  ],
  "done_when": "All eight tests in `LoanRulesTest` pass."
 },
 "drill": {
  "title": "A switch with guards from memory",
  "minutes": 5,
  "prompt": "Close this page. `Check` is sealed, with `record Returned(int daysLate)` and `record Damaged(String part, boolean repairable)`. Write `nextStep(Check)`: 30 or more days late gives `\"send a letter\"`, and other returns give `\"reshelve\"`. Damage gives `\"repair\"` or `\"replace\"`. Write no `default`.",
  "answer": {"lang": "java", "src": "static String nextStep(Check c) {\n    return switch (c) {\n        case Returned(int late) when late >= 30 -> \"send a letter\";\n        case Returned r -> \"reshelve\";                       // no guard: the end of the group\n        case Damaged(var part, var repairable) when repairable -> \"repair\";\n        case Damaged d -> \"replace\";                         // no guard: the end of the group\n    };\n}",
   "alt": {"lang": "kotlin", "src": "fun nextStep(c: Check): String = when (c) {\n    is Check.Returned if c.daysLate >= 30 -> \"send a letter\"\n    is Check.Returned -> \"reshelve\"                      // no guard: the end of the group\n    is Check.Damaged if c.repairable -> \"repair\"\n    is Check.Damaged -> \"replace\"                        // no guard: the end of the group\n}"}}
 },
 "recap": [
  "The compiler checks a switch over a sealed type. It does not check a chain of `instanceof`.",
  "A record pattern opens a record in the case. Kotlin has smart casts and destructuring for this.",
  "The first case that fits wins, and no compiler compares two guards. A test must do it.",
  "End each group with a case with no guard. `javac` refuses it at the top, and `kotlinc` does not.",
  "In Java, `default` does not take a `null`. A nested record pattern does not take one either.",
  "An old switch that meets a new subtype throws a `MatchException`. Compile it again."
 ],
 "quiz": [
  {"q": "A switch has `case Line(Point(var x1, var y1), Point(var x2, var y2)) when x1 == x2 -> \"vertical\"` and then `case Line(Point from, Point to) -> \"other\"`. What does it give for `new Line(null, new Point(1, 1))`?",
   "options": ["A `NullPointerException`", "`\"other\"`", "A `MatchException`", "`\"vertical\"`"],
   "answer": 1,
   "why": "`Point(var x1, var y1)` must open the point, so it does not take a `null`. `Point from` only gives it a name."},
  {"q": "Which two cases, in this order, does `javac` refuse?",
   "options": ["`case Integer i when i > 0`, then `case Integer i`", "`case Integer i`, then `case Integer i when i > 0`", "`case Integer i when i > 0`, then `case 1`", "`case Book b when b.newRelease()`, then `case Book b when b.format() == LARGE_PRINT`"],
   "answer": 1,
   "why": "The first case takes each number, so the second one can never run. A case with a guard does not hide the cases below it, so the other three pairs compile."},
  {"q": "The Kotlin twin of the loan rules has `is LoanItem.Book -> 21` above the two cases with guards. What occurs?",
   "options": ["`kotlinc` gives an error for the two cases below", "`kotlinc` gives a warning, and the rules still work", "The case with the most conditions wins", "It compiles with no message, and each book gets 21 days"],
   "answer": 3,
   "why": "`kotlinc` does not look for cases that can never run. Only a test with a large-print book finds the mistake."},
  {"q": "The record `Masked(String phone)` has its own accessor: `phone()` gives `XXXX` and the last four digits. What does `switch (m) { case Masked(var p) -> p; }` give for 01614960123?",
   "options": ["`01614960123`", "`XXXX0123`", "It does not compile", "`null`"],
   "answer": 1,
   "why": "A record pattern calls the accessor. The `toString` of the record reads the field, so a log still gets the full number.",
   "from": "dop-01"},
  {"q": "A library jar adds the subtype `Frozen` to its sealed `Status`. You take the new jar, and you do not compile your program again. Your switch has no `default`. What occurs with a `Frozen`?",
   "options": ["The last case of the switch gets it", "The program does not start", "The switch gives `null`", "The switch throws a `MatchException`"],
   "answer": 3,
   "why": "`javac` added a hidden case for values that it did not know. Compile again, and the problem is a compile error at the switch."}
 ],
 "flashcards": [
  {"front": "Why is a switch over a sealed type better than a chain of `instanceof`?", "back": "The compiler finds a missing case in the switch. It does not check the chain."},
  {"front": "Two cases with guards fit the same value. Which one wins?", "back": "The first one from the top. The compiler gives no warning."},
  {"front": "What does \"this case label is dominated\" mean?", "back": "A case above it takes all its values, so it can never run. `kotlinc` does not have this check."},
  {"front": "Does a case with a guard count for the check of missing cases?", "back": "No. End each group with a case that has no guard."},
  {"front": "What does a Java switch do with a `null` if it has only a `default`?", "back": "It throws a `NullPointerException`. Write `case null`, or refuse the `null` before."},
  {"front": "Which nested pattern takes a `null`: `Point p` or `Point(var x, var y)`?", "back": "`Point p`. The other one must open the point."},
  {"front": "When does a switch with all cases throw a `MatchException`?", "back": "When it meets a subtype that came after its compilation, or a nested `null` with no case."}
 ],
 "terms": [
  {"term": "Pattern", "plain": "A test that also gives a name to the value, such as `Book b`."},
  {"term": "Record pattern", "plain": "A pattern that opens a record and gives a name to each part."},
  {"term": "Guard", "plain": "A condition after the pattern: `when` in Java, `if` in Kotlin."},
  {"term": "Dominated case", "plain": "A case that can never run, because a case above it takes all its values."},
  {"term": "`MatchException`", "plain": "The exception of a switch that meets a value with no case."},
  {"term": "Destructuring", "plain": "The Kotlin way to take the components of an object into variables, in their order."}
 ],
 "explain_back": {
  "prompt": "A colleague says: \"Our switch over `CopyStatus` compiles with no `default`, so it can never fail.\" Explain two ways in which it can fail, and what you do about each one.",
  "answer": "The compiler checks the switch one time, with the list of that day. First, a `null` is not in the list. The switch throws a `NullPointerException`, or a `MatchException` if the `null` is inside a record pattern. I refuse the `null` with `Objects.requireNonNull` where it comes in. Second, the list can change. If a library adds `InRepair` and I do not compile my program again, the old switch throws a `MatchException`. I compile and test again after each update of the library. Then the compiler shows me the switch. I do not add a `default`, because it hides the new status."
 },
 "deeper": {
  "minutes": 6,
  "body": "How does the JVM find the case? `javap` shows one call for the full switch of `PatternBasics`: `invokedynamic`, with the name `typeSwitch`. It gives the number of the first case that fits. The Kotlin `when` has the same call, if the target is JDK 21.\n\nJDK 22 added a pattern with no name. `_` takes a component that you do not need, as in `case Borrow(var member, _)`. Two types can then share one case: `case Return _, Renew _ ->`. Run `java preview/UnnamedPatterns.java` from `labs/modernjava` to see it. With JDK 21, the same file gives an error. There, `case Return r, Renew n ->` gives `illegal fall-through from a pattern`.\n\nPatterns for numbers, such as `case int p when p < 100`, are a preview in JDK 25. So they are off, and they can still change. Run `java --enable-preview --source 25 preview/PrimitivePatterns.java` in the same folder. Without the option, `javac` says `primitive patterns are a preview feature and are disabled by default`."
 },
 "sources": [
  {"title": "Pattern matching with switch (Java SE 25 language guide)", "url": "https://docs.oracle.com/en/java/javase/25/language/pattern-matching-switch.html"},
  {"title": "MatchException (Java SE 25 API)", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/lang/MatchException.html"},
  {"title": "Destructuring declarations (Kotlin documentation)", "url": "https://kotlinlang.org/docs/destructuring-declarations.html"},
  {"title": "Conditions and loops: guard conditions (Kotlin documentation)", "url": "https://kotlinlang.org/docs/control-flow.html"},
  {"title": "Preparing for Change: Safe Switching over Sealed APIs (Bimpoudis, Buckley, Goetz, 2026)", "url": "https://github.com/openjdk/amber-docs/blob/master/site/guides/exhaustiveness-guide.md"}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/dop03_stage.py)
from dop03_stage import STAGE
L["stage"] = STAGE
save(L, 4.8)
