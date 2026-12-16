"""Lesson dop-02, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/dop-02.py

Each output and each compiler message in this lesson comes from a run or a compile on the test Mac (Apple M2 Max,
12 cores, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21, Gradle with --offline). The runs, the sources and the choice of
each figure are in brief/retrofit/dop-02.md.
"""
import json, pathlib, re, sys, textwrap
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, compare, figure, flow, iso

UNIT = "l02"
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

def tree(label, wide):
    """The hierarchy of NonSealedDemo: three branches, and what each branch permits below it."""
    s = Svg(700, 262, label) if wide else Svg(340, 300, label)
    W, w, xs = (700, 190, (115, 350, 585)) if wide else (340, 102, (59, 170, 281))
    c = "lbl" if wide else "lbl sm"
    s.card(W / 2 - 80, 6, 160, 34, "LibraryItem", "sky")
    for x, n, m, h in zip(xs, ("Book", "Disc", "PartnerItem"), ("final", "sealed", "non-sealed"), ("stone", "stone", "acc")):
        s.card(x - w / 2, 88, w, 50, n, h, c, sub=m)
    s.line(W / 2, 80, W / 2, 48, "ln-b"); s.line(xs[0], 64, xs[2], 64, "ln-b")
    for x in (xs[0], xs[2]):
        s.line(x, 64, x, 80, "ln-b")
    if wide:
        s.text(115, 206, "nothing below", "cap sm")
        s.card(261, 186, 80, 32, "Dvd", "stone"); s.card(351, 186, 88, 32, "AudioCd", "stone")
        s.line(301, 162, 395, 162, "ln-b"); s.line(350, 162, 350, 146, "ln-b"); s.line(301, 162, 301, 178, "ln-b"); s.line(395, 162, 395, 178, "ln-b")
        s.card(525, 186, 120, 32, "ArchiveBox", "peach"); s.line(585, 178, 585, 146, "ln-b")
        s.text(350, 246, "only these two", "cap sm"); s.text(585, 246, "any class, any package", "cap sm")
    else:
        s.text(59, 180, "nothing", "cap sm")
        s.card(119, 164, 102, 28, "Dvd", "stone", "lbl sm"); s.card(119, 200, 102, 28, "AudioCd", "stone", "lbl sm"); s.line(170, 156, 170, 146, "ln-b")
        s.card(230, 164, 102, 28, "ArchiveBox", "peach", "lbl sm"); s.line(281, 156, 281, 146, "ln-b")
        s.text(170, 256, "only these", "cap sm"); s.text(281, 220, "any class", "cap sm")
        s.text(170, 286, "one case for each branch", "cap sm")
    return s.svg()
def modules(label, wide):
    """The same two packages, with no module descriptor and with one."""
    s = Svg(700, 212, label) if wide else Svg(340, 428, label)
    pw = 334 if wide else 320
    for p, (head, frame, res, hue) in enumerate((("No module-info.java", "unnamed module", "error: different package", "acc"),
                                                        ("With module-info.java", "module library", "no error", "mint"))):
        x, y = (10 + p * 346, 0) if wide else (10, p * 216)
        s.text(x + pw / 2, y + 16, head, "lbl")
        s.rect(x, y + 28, pw, 132, "card" if p else "card ghost", rx=8)
        s.text(x + pw / 2, y + 48, frame, "cap sm")
        for q, (pk, t) in enumerate((("library.api", "LibraryItem"), ("library.book", "Book"))):
            cx = x + 10 + q * (pw / 2 - 4)
            w = pw / 2 - 16
            s.rect(cx, y + 60, w, 88, "card stone", rx=6)
            s.text(cx + w / 2, y + 80, pk, "cap sm")
            s.card(cx + 14, y + 98, w - 28, 34, t, "lilac")
        s.card(x + pw / 2 - 120, y + 172, 240, 34, res, hue)
    return s.svg()

# ------------------------------------------------------------------ part 1 (the video is at this index)
S0 = """Write `sealed` and a list of names, and no other class can extend your type directly. The compiler then knows the full list.

A member of a library can ask for three things: borrow a book, renew a loan, or return it. With an ordinary interface, each class in each package can add a fourth one. It compiles. Your `if` and `else` chain does not know the new class, so the last `else` gets it.

A sealed type names its permitted subtypes:

""" + pair(jv("SealedBasics", "sealed interface Request", "record Return()"), kt("SealedBasics", "sealed interface Request", "data object Return") + "\n}") + """

What occurs with a class that is not in the list? The demo has the class `Donate` behind two slashes. Without the slashes, `javac` stopped:

```text
error: class is not allowed to extend sealed class: Request
(as it is not listed in its 'permits' clause)
```

Java has two more rules:

- If all subtypes are in the same file, you can leave `permits` out. `javac` then found `Donate` by itself.
- The list is about direct subtypes only. `Renew.class.isSealed()` gave `false`.

Kotlin has no `permits`. Its list is all direct subtypes in the same package and the same module. So `class Donate : Request` compiled there, and the list had four names. In a different package, it did not compile.

The list is also in the class file, so the JVM checks it too. The last part of this page, "Go deeper", has that experiment.

Sealed types came with JDK 17. These results are from """ + MACHINE + """.

Next action: run the box below, and try to add `Donate`."""
def gate(s, x, y, sealed):
    """Four classes that want to come below one interface."""
    s.card(x, y, 320, 48, "Request", "sky",
           sub="permits Borrow, Renew, Return" if sealed else "no list")
    for q, name in enumerate(("Borrow", "Renew", "Return", "Donate")):
        xx, out = x + q * 82, sealed and q == 3
        if out:
            s.line(xx + 37, y + 106, xx + 37, y + 78); s.line(xx + 9, y + 78, xx + 65, y + 78)
        else:
            s.line(xx + 37, y + 106, xx + 37, y + 54, "ln", True)
        s.card(xx, y + 112, 74, 34, name, "acc" if out else "peach" if q == 3 else "stone", "lbl sm")
L0 = ("Four classes, Borrow, Renew, Return and Donate, with an arrow up to one interface. With an ordinary interface, all four arrows arrive. With a sealed interface that permits three names, the arrow of Donate stops at a wall.")
P0 = ("Ordinary interface", lambda s, x, y: gate(s, x, y, False)), ("Sealed interface", lambda s, x, y: gate(s, x, y, True))
FIG0 = figure("A sealed interface refuses the class that is not in its list",
              "Four classes want to extend the same type. An arrow that arrives is a class that compiles.",
              compare(L0, 148, *P0, True), compare(L0, 148, *P0, False),
              "From `SealedBasics`, with and without the slashes before `Donate`.")

# ------------------------------------------------------------------ part 2
S1 = """Choose one of three words for each permitted subtype: `final`, `sealed` or `non-sealed`. Java does not compile without the choice.

Why must you choose? The list stops at the direct subtypes. So each subtype must say what can come below it:

- `final`: nothing. A record is final already, so it needs no word.
- `sealed`: only the types in a new list.
- `non-sealed`: each class, in each package.

A library lends books and discs. It also lends items of partner libraries, and the partners write their own classes for them:

""" + pair(jv("NonSealedDemo", "sealed interface LibraryItem", "String partnerId();") + "\n}", kt("NonSealedDemo", "sealed interface LibraryItem", "val partnerId: String") + "\n    }\n}") + """

With no word on `PartnerItem`, `javac` said `sealed or non-sealed modifiers expected`. An interface cannot be final, so the message for a class has one more word. Kotlin has no `non-sealed`. A plain interface below a sealed one does the same.

Does one open branch make the full list useless? No. Look at the switch:

""" + pair(jv("NonSealedDemo", "static String describe", "case PartnerItem p") + "\n    };\n}", kt("NonSealedDemo", "fun describe", "is LibraryItem.PartnerItem ->") + "\n}") + """

It has three cases and no `default`. `case PartnerItem p` gets each partner class, also one that comes next year. The demo gave an `ArchiveBox`, which is not in the hierarchy file of the library, and the line was `partner city-archive`. In the same way, `case Disc d` gets the DVDs and the audio CDs.

So use `non-sealed` where other people must add types, and only there.

Next action: run the box below, and remove the word `non-sealed`."""
L1 = ("A tree. LibraryItem has three branches. Book is final, with nothing below it. Disc is sealed, with only Dvd and AudioCd below it. PartnerItem is non-sealed, and any class can come below it, for example ArchiveBox.")
FIG1 = figure("Each branch says what can come below it, and only one is open",
              "The hierarchy of `NonSealedDemo`. A dotted line goes from a subtype to its parent.",
              tree(L1, True), tree(L1, False),
              "From `NonSealedDemo`. The switch has three cases, one for each branch.")

# ------------------------------------------------------------------ part 3
S2 = """Make the parent of a sealed hierarchy an interface or an abstract class. If you can make an object of the parent, its subtypes do not cover it.

The library has a rule for a renewal: how many days does it add? `FixedDays` adds a number, and `SameAgain` adds the length of the loan. The parent is a sealed class. A person forgot the word `abstract`:

""" + pair(jv("ConcreteParent", "sealed static class Extension", "static final class SameAgain"), kt("ConcreteParent", "sealed class Extension", "object SameAgain") + "\n}") + """

Are two cases sufficient? With only `FixedDays` and `SameAgain` in the switch, `javac` gave this error:

```text
error: the switch expression does not cover all possible input values
```

The message is correct. `new Extension()` is legal, and this object is not a `FixedDays` and not a `SameAgain`. The demo has a third case for it:

```text
FixedDays(7):     7 days
SameAgain():      21 days
new Extension():  no rule
```

You can repair this in two ways. With the third case, the switch compiles, and the program has a value with no meaning. With `abstract`, the third value cannot exist. Then `new Extension()` gave `Extension is abstract; cannot be instantiated`, and two cases are sufficient. Use the second way.

Kotlin does not have this problem. Its documentation says that a sealed class is always an abstract class. So `Extension()` did not compile, and the `when` needs two branches.

An interface is the safest parent, because no object can have only that type. The other parts of this lesson use interfaces.

Next action: run the box below, and then remove the third case."""
def values(s, x, y, abstract):
    """The possible values of the parent at the top, and the two cases of the switch below them."""
    s.rect(x, y, 320, 70, "card stone", rx=8)
    s.text(x + 160, y + 19, "possible values", "cap sm")
    for q, (name, case) in enumerate((("FixedDays", "a case"), ("SameAgain", "a case"), ("Extension", "no case"))):
        xx = x + 10 + q * 102
        if q == 2 and abstract:
            s.rect(xx, y + 28, 96, 32, "card ghost")
            continue
        s.card(xx, y + 28, 96, 32, name, "acc" if q == 2 else "lilac", "lbl sm")
        down(s, xx + 48, y + 76, y + 100, stop=q == 2)
        if q < 2:
            s.card(xx, y + 106, 96, 32, case, "sky", "lbl sm")
        else:
            s.text(xx + 48, y + 126, case, "cap sm")
    s.text(x + 160, y + 162, "two cases: compiles" if abstract else "two cases: an error", "lbl")
L2 = ("The possible values of the parent, and a switch with two cases. Without abstract, there are three values: FixedDays, SameAgain and Extension itself. The first two go to a case, and Extension has no case, so the switch gives an error. "
      "With abstract, the place of Extension is empty, each value has a case, and the switch compiles.")
P2 = ("sealed class", lambda s, x, y: values(s, x, y, False)), ("sealed abstract class", lambda s, x, y: values(s, x, y, True))
FIG2 = figure("Without `abstract`, the parent itself is a third value",
              "The possible values of `Extension`, and a switch with two cases.",
              compare(L2, 168, *P2, True), compare(L2, 168, *P2, False),
              "From `ConcreteParent` and the two changes of the box.")

# ------------------------------------------------------------------ part 4
S3 = """Keep a sealed type and its subtypes in one package. That works in Java and in Kotlin, with modules and without them.

The rule of Java is about modules. A module is a group of packages with a file `module-info.java` at its root. In a named module, the subtypes can be in different packages of the same module. Most programs do not have this file. Then all the code is in the unnamed module, and the rule is stricter: the same package.

The folder `javac/sealed-packages` has a small example. `LibraryItem` is in the package `library.api`, and the record `Book` is in `library.book`:

""" + "```java solo\n" + "package library.api;\n\npublic sealed interface LibraryItem permits library.book.Book {}\n```" + """

`javac` refused the two files:

```text
error: class LibraryItem in unnamed module cannot extend
a sealed class in a different package
```

The message names `LibraryItem`, but the problem is the place of `Book`. Then `javac` got one more file, `module-info.java`, which puts the two packages into the module `library`. The same two files compiled.

The rule of Kotlin is the same package and the same module, also if you use Java modules. So `class Bad : a.Status` in the package `b` gave `a class can only extend a sealed class or interface declared in the same package`.

Why is there such a rule? The word `sealed` promises a full list. The compiler can keep the promise only if it sees the full list at one time. A subtype in a different project has its own releases, so the list can be old when you read it.

In practice, the rule costs nothing. The subtypes are usually small records, and they can be inside the sealed interface itself.

Next action: run the two commands of the box below."""
L3 = ("Two panels with the same two packages, library.api with LibraryItem and library.book with Book. Without module-info.java, both are in the unnamed module, and javac gives an error: different package. "
      "With module-info.java, both are in the module library, and javac gives no error.")
FIG3 = figure("Two packages are too far apart, until one module holds them",
              "The same two files, compiled without and with `module-info.java`.",
              modules(L3, True), modules(L3, False),
              "From `javac/sealed-packages`. With the two types in one package, the first command also compiles.")

# ------------------------------------------------------------------ part 5
S4 = """Write one case for each subtype, and leave `default` out. Then a new subtype gives you a list of the code to change.

A switch is exhaustive when its cases cover each possible value. For a sealed type, the compiler can check this. The demo has three functions about one copy of a book. Here is one of them:

""" + pair(jv("StatusSwitches", "static boolean canLendToday", "case Missing missing -> false") + "\n    };\n}", kt("StatusSwitches", "fun canLendToday", "is CopyStatus.Missing -> false") + "\n}") + """

Now the library sends damaged books to repair, and you add `InRepair` to `CopyStatus`. What does the compiler say?

```text
StatusSwitches.java:21: error: the switch expression does not cover all possible input values
StatusSwitches.java:30: error: the switch expression does not cover all possible input values
```

These are two of the three functions. `kotlinc` found the same two, and it named the branch: `Add the 'is InRepair' branch or an 'else' branch.` The error of `javac` 25 has no name in it. JDK 27 adds the lines "missing patterns:" to the message. Not measured on the test Mac. Source: the message file of `javac` 27.

Where is the third function? `reminderDays` ends with `default -> 0`, so it compiled. After the repair of the other two, a copy in repair got `reminder in 0 days`. But the repair has an end date too. The `default` gave an answer, and nobody chose it.

A guide from the OpenJDK team has a section with the title "By default, avoid `default`". Use `default` only if "all other values" is one real answer. For example, a state machine refuses most events in each state.

The check is about the time of the compilation. A program that you do not compile again can meet a new subtype. The lesson on pattern matching shows what occurs then.

Next action: run the box below, and add `InRepair`."""
def build(s, x, y, silent):
    """The way of a new subtype from the build to the desk. The stop in the middle is your decision."""
    s.card(x, y, 320, 48, "Build", "stone" if silent else "mint", sub="no message" if silent else "an error at the switch")
    if silent:
        s.rect(x, y + 80, 190, 48, "card ghost"); s.text(x + 95, y + 109, "nobody asks you", "cap sm")
        s.line(x + 255, y + 54, x + 255, y + 154, "ln", True)
    else:
        s.line(x + 95, y + 54, x + 95, y + 74, "ln", True); s.card(x, y + 80, 190, 48, "You", "sky", sub="write the new case")
        s.line(x + 95, y + 134, x + 95, y + 154, "ln", True)
    s.card(x, y + 160, 320, 48, "A copy in repair", "acc" if silent else "mint", sub="reminder in 0 days" if silent else "gets your answer")
L4 = ("The way from the build to a copy in repair, two times. With no default, the build gives an error, you write the new case, and the copy gets your answer. With default, the build gives no message, the arrow goes past you, and the copy gets a reminder in 0 days.")
P4 = ("No default", lambda s, x, y: build(s, x, y, False)), ("default -> 0", lambda s, x, y: build(s, x, y, True))
FIG4 = figure("With a `default`, the new subtype goes past you to the desk",
              "What occurs after `InRepair` comes into the list.",
              compare(L4, 210, *P4, True), compare(L4, 210, *P4, False),
              "From `StatusSwitches`: `label` and `canLendToday` have no `default`, and `reminderDays` has one.")

# ------------------------------------------------------------------ the record
TERM = ("cd modernjava/javac/sealed-packages\n\n# 1. no module descriptor: two packages are not permitted\n"
        "javac -d ../../build/sealed-packages library/api/LibraryItem.java library/book/Book.java\n\n"
        "# 2. one named module: two packages are permitted\n"
        "javac -d ../../build/sealed-packages module-info.java library/api/LibraryItem.java library/book/Book.java")
L = {
 "id": "dop-02", "format": 2,
 "title": "Sealed types: hierarchies the compiler can check",
 "minutes": 65,
 "goal": "By the end, you can write a sealed hierarchy with the correct word on each branch. When you add a subtype, the compiler then shows you each switch that you must change.",
 "before": [{"id": "dop-01", "idea": "A record is a final class with its data in the header."},
            {"id": "pat-09", "idea": "A state machine can have one type for each state, and a switch over the states."}],
 "warmup": {
  "q": "`sealed class Extension permits FixedDays, SameAgain {}` is not abstract. A switch over an `Extension` has `case FixedDays f` and `case SameAgain s`, and no `default`. What does `javac` say?",
  "options": ["Nothing: the list is complete", "An error: the cases do not cover all values", "An error: only an interface can be sealed", "Nothing, and the switch fails later"],
  "answer": 1,
  "why": "`new Extension()` is a possible value too, and no case gets it. On the test Mac, `javac` gave `the switch expression does not cover all possible input values`."
 },
 "sections": [
  {"h": "A sealed type closes the list of its subtypes", "body": S0, "figure": FIG0,
   "refs": [{"title": "Sealed classes and interfaces (Kotlin documentation)", "url": "https://kotlinlang.org/docs/sealed-classes.html", "kind": "docs"}],
   "try": {"title": "Add a class that is not in the list", "minutes": 5,
    "steps": ["Run the command of the box from the `labs` folder. Find the three names in the list.",
              "Remove the slashes before `static final class Donate`. Run, and read the error.",
              "Delete `permits Borrow, Renew, Return`, and run again. Count the names. Then undo the two changes.",
              "In `SealedBasics.kt`, remove the slashes before `class Donate`. Say first if it compiles. Then run, and undo the change."],
    "code": demo("SealedBasics"),
    "expect": "The demo prints three names with `(final)`. The class that is not in the list gives `class is not allowed to extend sealed class: Request`. With no `permits`, the list has four names, and `Donate` is one of them. Kotlin compiles `Donate` with no other change."}},
  {"h": "Each branch is final, sealed or non-sealed", "body": S1, "figure": FIG1,
   "try": {"title": "Close the open branch", "minutes": 4,
    "steps": ["Read `NonSealedDemo.java`. Find the class of a partner library, and say which word permits it.",
              "Run the command of the box, and compare.",
              "Remove the word `non-sealed` from `PartnerItem`. Run, and read the error. Then undo the change.",
              "Run the Kotlin twin. Find the line that does the work of `non-sealed`."],
    "code": demo("NonSealedDemo"),
    "expect": "The class is `ArchiveBox`, and its line is `partner city-archive`. Without the word, the error is `sealed or non-sealed modifiers expected`. In Kotlin, the line is `interface PartnerItem : LibraryItem`, with no word before it."}},
  {"h": "A parent that is not abstract is a value too", "body": S2, "figure": FIG2,
   "try": {"title": "Remove the third value", "minutes": 4,
    "steps": ["Run the command of the box. Find the value with no rule.",
              "Delete the line `case Extension plain`. Run, and read the error.",
              "Write `abstract` before `static class Extension`. Run again, and read the new error.",
              "Delete the last `println` in `main`, and run. Then undo all the changes."],
    "code": demo("ConcreteParent"),
    "expect": "The value is `new Extension()`. The first error is `the switch expression does not cover all possible input values`. The second one is `Extension is abstract; cannot be instantiated`. After step 4, the program runs with two cases and two lines."}},
  {"h": "One package, or one module", "body": S3, "figure": FIG3,
   "try": {"title": "Compile two packages", "minutes": 4,
    "steps": ["Go to the folder of the box from `labs`, and run the first `javac` command. Find the line that the error points at.",
              "Run the second command. Find the file that is new in it.",
              "Read `module-info.java`. Say why the same two files compile now."],
    "code": {"lang": "bash", "title": "terminal", "src": TERM, "run": ""},
    "expect": "The first command gives `class LibraryItem in unnamed module cannot extend a sealed class in a different package`, and it points at `library.book.Book`. The second command prints nothing, so it compiled. The two packages are in the module `library` now."}},
  {"h": "A switch with no default finds the new subtype", "body": S4, "figure": FIG4,
   "refs": [{"title": "Safe Switching over Sealed APIs (OpenJDK Amber, 2026)", "url": "https://github.com/openjdk/amber-docs/blob/master/site/guides/exhaustiveness-guide.md", "kind": "read"}],
   "try": {"title": "Send a copy to repair", "minutes": 5,
    "steps": ["Run the command of the box. Find the function that has a `default`.",
              "Add `InRepair` to the `permits` list, and remove the slashes before its record. Say which functions do not compile, and run.",
              "Write the two cases that are missing. Add `new InRepair(5)` to the array in `main`, and run.",
              "Read the days of the reminder. Then undo the changes, and do step 2 in `StatusSwitches.kt`."],
    "code": demo("StatusSwitches"),
    "expect": "`reminderDays` has the `default`. `javac` gives two errors, one in `label` and one in `canLendToday`. After your two cases, the line of the new copy ends with `reminder in 0 days`. The `default` gave that 0. `kotlinc` gives the same two functions, and it names `is InRepair`."}}
 ],
 "analogy": "Picture the request form of a library. The line \"Item type\" has boxes to tick: book, disc, magazine, \"from another library\". The clerk has a sheet with one line for each box, so the sheet is complete. With an empty line in place of the boxes, a person can write \"board game\", and the sheet has no answer.\n\nThe form is the sealed type, and each box is a permitted subtype. The sheet is the switch. The box \"from another library\" has an empty line after it: that is the `non-sealed` branch.\n\nThe picture breaks when the form changes. A new box on paper does not tell the clerk anything. The compiler stops at each sheet that has no line for it.",
 "in_your_world": "Look for a set of cases that your team controls: the state of an order, the result of a payment, the kind of a message. An `enum` is good if each case has no data of its own. A sealed type is better if the cases have different data. Do not seal a type that other teams must extend, such as a plug-in.",
 "mistake": "The usual mistake is a `default` that throws an exception \"to be safe\". The build is green when a new subtype comes, and the exception comes at night from a real user.\n\nDelete the `default`, and write one case for each subtype. The compiler then finds the problem on your desk. If many subtypes need the same answer, name each one.",
 "compare": {
  "title": "One sealed hierarchy in Java and Kotlin",
  "java": {"title": "NonSealedDemo.java", "src": jv("NonSealedDemo", "sealed interface LibraryItem", "String partnerId();") + "\n}\n\n" + jv("NonSealedDemo", "static String describe", "case PartnerItem p") + "\n    };\n}"},
  "kotlin": {"title": "NonSealedDemo.kt", "src": kt("NonSealedDemo", "sealed interface LibraryItem", "val partnerId: String") + "\n    }\n}\n\n" + kt("NonSealedDemo", "fun describe", "is LibraryItem.PartnerItem ->") + "\n}"},
  "note": "Java writes the list in `permits`, or finds it in the file. The list of Kotlin is all direct subtypes in the package and the module.\n\nJava wants a word on each branch. In Kotlin, a class is final if you write nothing, and a plain interface is open.\n\nKotlin has `data object` for a case with no data. In Java, use a record with no components.\n\nThe two languages see each other. `javac` accepted a switch over a sealed interface of Kotlin with no `default`."
 },
 "worked": {
  "title": "Seal the events of a machine",
  "steps": [
   {"say": "A machine at the door lends books. It sends an event for each action, and a handler has an `instanceof` chain. Then the machine learns to renew. Before you read on, say what the handler does with the new event.",
    "code": jv("MachineEvents", "static String handleOld", "else throw new") + "\n}", "lang": "java", "alt_lang": "kotlin", "alt_code": kt("MachineEvents", "fun handleOld", "else throw")},
   {"say": "Close the list. The events are records, so they are final. Write in the comment why the type is sealed.",
    "code": jv("MachineEvents", "/**", "record Renewed(", 1), "lang": "java", "alt_lang": "kotlin", "alt_code": kt("MachineEvents", "/**", "data class Renewed(") + "\n}"},
   {"say": "Replace the chain with a switch. It has one case for each event, and no `default`. There is no \"unknown event\" now.",
    "code": jv("MachineEvents", "static String handle(", "case Renewed r") + "\n    };\n}", "lang": "java", "alt_lang": "kotlin", "alt_code": kt("MachineEvents", "fun handle(", "is MachineEvent.Renewed ->") + "\n}"},
   {"say": "Run `MachineEvents`. The open version compiled with the new event, and it failed when the event came. The sealed version cannot compile without a case for it.",
    "code": "open:   lend 0441013597 to M-1042\nopen:   take back 0441013597\nopen:   unknown event OldRenewed[memberId=M-1042, isbn=0441013597, extraDays=14]\nsealed: lend 0441013597 to M-1042\nsealed: take back 0441013597\nsealed: add 14 days for M-1042", "lang": "text"}
  ]
 },
 "lab": {
  "title": "Seal the items of the library",
  "minutes": 15,
  "files": ["labs/modernjava/src/main/java/workbench/modernjava/l02/LibraryItem.java", "labs/modernjava/src/main/java/workbench/modernjava/l02/Loans.java"],
  "run": "./gradlew :modernjava:test --tests 'workbench.modernjava.l02.*'",
  "steps": [
   "Run the tests from the `labs` folder. On the test Mac, all seven failed. Two of them call `javac` from the test, so Gradle needs a full JDK.",
   "In `LibraryItem.java`, seal `LibraryItem` and `Disc`, and give `PartnerItem` its word (TODO 1 to 3). Run the tests: four pass now.",
   "In `Loans.java`, write `loanDays` with one case for each type and no `default` (TODO 4).",
   "Write `returnBin` with one case for all discs (TODO 5). Run the tests until all seven pass.",
   "Add `record BoardGame(String title)` to the hierarchy, and run `./gradlew :modernjava:compileJava`. Write which two methods do not compile. Then remove the record."
  ],
  "hints": [
   "The subtypes are inside the interface. So write `permits LibraryItem.Book` and the other names in this form, or leave `permits` out.",
   "`sealed or non-sealed modifiers expected` tells you that one interface below `LibraryItem` has no word.",
   "If the test says \"run the tests on a JDK\", Gradle uses a Java with no compiler. Set `JAVA_HOME` to a JDK."
  ],
  "done_when": "All seven tests in `SealedHierarchyTest` pass."
 },
 "drill": {
  "title": "A sealed hierarchy from memory",
  "minutes": 5,
  "prompt": "Close this page. Write a sealed `HoldOutcome` with `Collected(String memberId)`, `Expired(int daysOnShelf)` and `Waiting`. `Waiting` is sealed too, with `InTransit()` and `OnHoldShelf(int shelf)`. Then write `label(HoldOutcome)` with three cases and no `default`.",
  "answer": {"lang": "java", "src": "sealed interface HoldOutcome permits Collected, Expired, Waiting {}\nrecord Collected(String memberId) implements HoldOutcome {}\nrecord Expired(int daysOnShelf) implements HoldOutcome {}\nsealed interface Waiting extends HoldOutcome permits InTransit, OnHoldShelf {}\nrecord InTransit() implements Waiting {}\nrecord OnHoldShelf(int shelf) implements Waiting {}\n\nstatic String label(HoldOutcome o) {\n    return switch (o) {\n        case Collected c -> \"collected by \" + c.memberId();\n        case Expired e -> \"expired after \" + e.daysOnShelf() + \" days\";\n        case Waiting w -> \"waiting\";          // one case for the sealed branch\n    };\n}",
   "alt": {"lang": "kotlin", "src": "sealed interface HoldOutcome {\n    data class Collected(val memberId: String) : HoldOutcome\n    data class Expired(val daysOnShelf: Int) : HoldOutcome\n    sealed interface Waiting : HoldOutcome\n    data object InTransit : Waiting\n    data class OnHoldShelf(val shelf: Int) : Waiting\n}\n\nfun label(o: HoldOutcome): String = when (o) {\n    is HoldOutcome.Collected -> \"collected by ${o.memberId}\"\n    is HoldOutcome.Expired -> \"expired after ${o.daysOnShelf} days\"\n    is HoldOutcome.Waiting -> \"waiting\"      // one branch for the sealed branch\n}"}}
 },
 "recap": [
  "A sealed type has a fixed list of direct subtypes, and the compiler refuses all others.",
  "Each subtype is `final`, `sealed` or `non-sealed`. A record is final already.",
  "One case covers a full branch, also the open one.",
  "A sealed class that is not abstract is a value too. Use an interface or an abstract class.",
  "Keep the hierarchy in one package.",
  "Leave `default` out. Then a new subtype gives an error at each switch that you must change."
 ],
 "quiz": [
  {"q": "`LibraryItem` is sealed. Partner libraries must write their own classes below `PartnerItem`, in their own packages. Which line is correct?",
   "options": ["`final interface PartnerItem extends LibraryItem`", "`sealed interface PartnerItem extends LibraryItem`", "`non-sealed interface PartnerItem extends LibraryItem`", "`interface PartnerItem extends LibraryItem`"],
   "answer": 2,
   "why": "`non-sealed` opens the branch again. An interface cannot be final, and `sealed` needs a list. With no word, `javac` says `sealed or non-sealed modifiers expected`."},
  {"q": "`LibraryItem` permits `Book`, `Disc`, `Magazine` and `PartnerItem`. `Disc` is sealed, with `Dvd` and `AudioCd`. `PartnerItem` is non-sealed. A switch has cases for `Book`, `Dvd`, `Magazine` and `PartnerItem`, and no `default`. What occurs?",
   "options": ["It compiles, because the list has four names", "It does not compile, because `AudioCd` has no case", "It does not compile, because an open branch needs `default`", "It compiles, and an audio CD gives an exception"],
   "answer": 1,
   "why": "`Dvd` is only one part of the branch `Disc`. Add `case AudioCd`, or use one `case Disc`. The case for `PartnerItem` covers the full open branch."},
  {"q": "Your program has no `module-info.java`. The sealed interface is in `org.town.items`, and its records are in `org.town.items.books`. What occurs?",
   "options": ["It compiles, because the first package contains the second one", "It compiles, and the JVM refuses the records", "It compiles if `permits` has the full names", "It does not compile"],
   "answer": 3,
   "why": "For Java, these are two different packages, and no package contains a different one. In the unnamed module, the subtypes must be in the package of the sealed type."},
  {"q": "In a state machine, each state has an inner switch over the event. Each inner switch ends with `default -> throw illegal(state, event)`. You add an event to the sealed type of the events. What does the compiler tell you about the inner switches?",
   "options": ["Nothing", "Each one does not compile", "Only the first one does not compile", "It gives a warning for each `default`"],
   "answer": 0,
   "why": "The `default` gets the new event in each state, so the compiler is content. Here this can be a good choice, because most events are illegal in a state. But you must look at each state by hand.",
   "from": "pat-09"},
  {"q": "A Kotlin module has `sealed interface Outcome` with three data classes, and compiles for JDK 21. Java code has a switch over an `Outcome` with three cases and no `default`. What occurs?",
   "options": ["`javac` wants a `default`", "It compiles", "It compiles only with `@JvmRecord`", "It compiles, and Java can add a fourth subtype"],
   "answer": 1,
   "why": "`kotlinc` writes the list into the class file, and `javac` reads it. So `javac` also refuses a Java class that implements `Outcome`. For a target below 17, the list is not in the class file."}
 ],
 "flashcards": [
  {"front": "Which three words can a permitted subtype have?", "back": "`final`, `sealed` or `non-sealed`. A record is final already."},
  {"front": "What does `non-sealed` do?", "back": "It opens one branch again. One case in a switch still covers the full branch."},
  {"front": "Why do `case FixedDays` and `case SameAgain` not cover a sealed class `Extension` that is not abstract?", "back": "`new Extension()` is a value too. Make the parent abstract, or use an interface."},
  {"front": "Where can the subtypes of a Java sealed type be?", "back": "In the same named module. With no `module-info.java`, in the same package."},
  {"front": "Where can the direct subtypes of a Kotlin sealed type be?", "back": "In the same package and the same module."},
  {"front": "When can you leave `permits` out?", "back": "When all subtypes are in the same file as the sealed type."},
  {"front": "Why do you leave `default` out of a switch over your own sealed type?", "back": "With `default`, the compiler says nothing when a new subtype comes."}
 ],
 "terms": [
  {"term": "Sealed type", "plain": "A class or an interface with a fixed list of direct subtypes."},
  {"term": "Permitted subtype", "plain": "A type in that list. It is final, sealed or non-sealed."},
  {"term": "`non-sealed`", "plain": "The word that opens one branch again for all classes."},
  {"term": "Exhaustive switch", "plain": "A switch with a case for each possible value, so it needs no `default`."},
  {"term": "Module", "plain": "A group of packages with a file `module-info.java`."},
  {"term": "Unnamed module", "plain": "The place of all code that has no `module-info.java`."}
 ],
 "explain_back": {
  "prompt": "A colleague wants to add `default -> throw new IllegalStateException(\"unknown item\")` to each switch over your sealed `LibraryItem`. Explain what this costs, and when a `default` is correct.",
  "answer": "The compiler knows all subtypes of a sealed type. So it stops when a switch has no case for one of them. A `default` says \"all other values come here\", and the compiler is then content with each new subtype. The new item gives an exception when a member is at the desk. Without the `default`, the build shows me each switch that I must change. A `default` is correct when all other values have one real answer, for example when a state refuses most events. For items of other teams, I use a `non-sealed` branch and one case."
 },
 "deeper": {
  "minutes": 6,
  "body": "Who checks the list? First `javac`, and then the JVM. The class file of a sealed type has a list with the name `PermittedSubclasses`.\n\nThe folder `labs/modernjava/javac/stray-subtype` shows it. First, the class `Donate` compiles against an open `Request`. Then only `Request` is compiled again, as a sealed type. The old `Donate` did not load:\n\n```text\njava.lang.IncompatibleClassChangeError: Failed listed permitted subclass check:\nclass Donate is not a permitted subclass of Request\n```\n\nThe four commands are at the top of `Donate.java`.\n\nThe list of a Kotlin type is in the class file only for a target of JDK 17 or later. For target 21, `javac` accepted a switch with no `default`, and refused a Java subtype. For target 11, it was the opposite.\n\nCan the author of a sealed type add a subtype later? Yes. The guide of the OpenJDK team wants this to be \"a permissible and compatible evolution\". It also asks authors to write down why the type is sealed. So say in the comment if new subtypes can come."
 },
 "sources": [
  {"title": "Sealed classes and interfaces (Kotlin documentation)", "url": "https://kotlinlang.org/docs/sealed-classes.html"},
  {"title": "Preparing for Change: Safe Switching over Sealed APIs (Bimpoudis, Buckley, Goetz, 2026)", "url": "https://github.com/openjdk/amber-docs/blob/master/site/guides/exhaustiveness-guide.md"},
  {"title": "The messages of javac in JDK 27 (compiler.properties)", "url": "https://github.com/openjdk/jdk/blob/jdk-27-ga/src/jdk.compiler/share/classes/com/sun/tools/javac/resources/compiler.properties"},
  {"title": "Source.java of JDK 25: which version has which feature", "url": "https://github.com/openjdk/jdk/blob/jdk-25-ga/src/jdk.compiler/share/classes/com/sun/tools/javac/code/Source.java"}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/dop02_stage.py)
from dop02_stage import STAGE
L["stage"] = STAGE
save(L, 5.3)
