"""Lesson dop-01, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/dop-01.py

Each output and each compiler message in this lesson comes from a run or a compile on the test Mac (Apple M2 Max,
12 cores, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21, Gradle with --offline). The runs, the sources and the choice of
each figure are in brief/retrofit/dop-01.md.
"""
import json, pathlib, re, sys, textwrap
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, compare, figure, flow, iso

UNIT = "l01"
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

def buckets(label, panels, wide):
    """Two equal panels with the 16 buckets of a HashSet. panels: (title, bucket of the crate, bucket that the set reads, words, accent)."""
    pw, cell = (330, 20) if wide else (320, 19)
    s = Svg(700, 132, label) if wide else Svg(340, 284, label)
    for p, (title, home, look, words, acc) in enumerate(panels):
        x0, y0 = (10 + p * 350, 0) if wide else (10, p * 146)
        s.text(x0 + pw / 2, y0 + 16, title, "lbl")
        left = x0 + (pw - 16 * cell) / 2
        for b in range(16):
            hue = "acc" if acc and b == look else "lilac" if b == home else "ghost"
            s.rect(left + b * cell + 1, y0 + 58, cell - 2, 26, "card " + hue, rx=3)
        s.text(left + home * cell + cell - 1, y0 + 48, "the crate", "cap sm", "end")
        for b in {home, look}:
            s.text(left + b * cell + cell / 2, y0 + 98, str(b), "cap sm")
        s.text(x0 + pw / 2, y0 + 120, words, "cap sm")
    return s.svg()
def shared(label, wide):
    """Two records, and the one list that the two records hold."""
    s = Svg(700, 190, label) if wide else Svg(340, 232, label)
    w, gap, h = (250, 180, 30) if wide else (152, 16, 30)
    for p, (name, days, hue) in enumerate((("first", "days 21", "stone"), ("renewed", "days 35", "acc"))):
        x = 10 + p * (w + gap)
        s.text(x + w / 2, 16, name, "lbl")
        for r, (t, c) in enumerate((("memberId M-1042" if wide else "M-1042", "stone"), (days, hue), ("titles", "lilac"))):
            s.card(x, 28 + r * 36, w, h, t, c)
    if wide:
        s.card(275, 148, 150, 34, "[Dune]", "lilac")
        s.line(135, 134, 135, 165, "ln"); s.line(135, 165, 267, 165, "ln", True)
        s.line(565, 134, 565, 165, "ln"); s.line(565, 165, 433, 165, "ln", True)
    else:
        s.card(95, 192, 150, 34, "[Dune]", "lilac")
        s.line(50, 134, 50, 209, "ln"); s.line(50, 209, 87, 209, "ln", True)
        s.line(290, 134, 290, 209, "ln"); s.line(290, 209, 253, 209, "ln", True)
    return s.svg()

# ------------------------------------------------------------------ part 1 (the video is at this index)
S0 = """Write the list of the data one time, in the header of a record. Java then writes the fields, the constructor, `equals`, `hashCode` and `toString`.

Why is that better than your own class? Look at a shelfmark, the label on the back of a book. `FIC 12` is a section and a shelf. This class had only the section at first. Then a person added the shelf:

""" + pair(jv("RecordAnatomy", "static final class OldShelfmark", "OldShelfmark[section=") + "\n}", kt("RecordAnatomy", "class OldShelfmark", "OldShelfmark(section=") + "\n}") + """

It compiles. But the demo compared a book on shelf 12 with a book on shelf 40:

```text
by hand:    OldShelfmark[section=FIC] equals OldShelfmark[section=FIC]: true
```

The shelf is in the fields and in the constructor. It is not in the three other places, and no compiler looks for that.

A record is a class whose header lists its components, the values that are its data:

""" + pair("record Shelfmark(String section, int shelf) {}", "data class Shelfmark(val section: String, val shelf: Int)") + """

From this line, `javac` makes a private final field and an accessor for each component. An accessor is a method with the name of the component: `section()`, with no `get`. `javac` also makes the canonical constructor, which takes all the components in order. The data class of Kotlin is the same idea.

Two limits come with it. A record has no other state: `private int cache;` in its body gave `field declaration must be static`. And a record is a usual object. The two `Shelfmark("FIC", 12)` of the demo were equal with `equals`, and `==` gave `false`.

Records came with JDK 16, and the labs compile for Java 21. This lesson gives the results of """ + MACHINE + """.

Next action: run the box below, and write the `==` line before you look."""
def places(s, x, y, full):
    """The class with its five places. Each place has a slot for the section and a slot for the shelf."""
    s.rect(x, y, 320, 190, "card stone", rx=8)
    for r, name in enumerate(("Fields", "Constructor", "equals", "hashCode", "toString")):
        yy = y + 10 + r * 35
        s.text(x + 12, yy + 19, name, "lbl", "start")
        s.card(x + 120, yy, 92, 29, "section", "lilac")
        if full or r < 2:
            s.card(x + 220, yy, 88, 29, "shelf", "sky")
        elif r == 2:
            s.card(x + 220, yy, 88, 29, "no shelf", "acc")
        else:
            s.rect(x + 220, yy, 88, 29, "card ghost")
L0 = ("The same class two times, with the five places that list its data. In the class written by hand, the fields and the constructor have the section and the shelf, but equals, hashCode and toString have only the section: three places have a hole. "
      "In the record, all five places have the section and the shelf.")
P0 = ("Written by hand", lambda s, x, y: places(s, x, y, False)), ("Record", lambda s, x, y: places(s, x, y, True))
FIG0 = figure("The old class forgets the shelf in three places, and the record in none",
              "The five places that list the data of a shelfmark. An empty slot is a place that forgot the shelf.",
              compare(L0, 190, *P0, True), compare(L0, 190, *P0, False),
              "From `RecordAnatomy`. The wrong `equals` said that shelf 12 and shelf 40 are the same place.")

# ------------------------------------------------------------------ part 2
S1 = """Put each check into the compact constructor. Each other way to make the record goes through it.

You can also put the checks into a static method, such as `Shelfmark.of(...)`. Then a caller writes `new Shelfmark("fiction!", -3)`, and goes around them. The canonical constructor has no way around it. In a record, each other constructor must call it, and each factory calls it at the end.

The compact form has no list of parameters:

""" + pair(jv("CompactConstructorDemo", "record Shelfmark(", "this(section, 1)") + "\n}", kt("CompactConstructorDemo", "data class SpineLabel", "this(section, 1)") + "\n}") + """

What do the lines do? The first two refuse a bad value. The third one changes `fic` to `FIC`. In this form, `section` is a parameter, so you can give it a new value. `javac` writes the fields after your last line:

```text
Shelfmark[section=FIC, shelf=12]
IAE: shelf must be 1 or more: 0
NPE: section
```

You cannot write the field. `this.shelf = shelf;` gave `cannot assign a value to final variable shelf`.

Kotlin is different here. The block `init` runs for each new object, and it can refuse a value. It cannot change one: `section = section.uppercase()` gave `'val' cannot be reassigned.` So a factory does that work, and `SpineLabel("fic", 12)` throws an exception.

One rule changed. With `javac` 21, `this(...)` must be the first statement of each other constructor. From JDK 25, other statements can come before it. The file `preview/FlexibleConstructor.java` uses this: it divides the text `fic 12` first, and then it calls `this(...)`.

Next action: run the box below, and then try to write a field."""
L1 = ("A path with four steps. The arguments are fic and 12. The constructor refuses a null section and a shelf below 1. It changes fic to FIC. Then javac writes the fields.")
F1 = [("Arguments", "\"fic\", 12", "peach"), ("Refuse", ("null, shelf 0", "a null section, or shelf 0"), "sky"), ("Change", "fic to FIC", "acc"), ("Store", ("javac: fields", "javac writes the fields"), "lilac")]
FIG1 = figure("The fields get their values last, so your code can still change them",
              "What occurs in `new Shelfmark(\"fic\", 12)`, from the arguments to the fields.",
              flow(L1, F1, True), flow(L1, F1, False),
              "The order in `CompactConstructorDemo`. `javac` adds the last step after your code.")

# ------------------------------------------------------------------ part 3
S2 = """Use a record for data that comes back from bytes. A record checks itself there, and an ordinary class does not.

Java can write an object to bytes and read it back. The second half is deserialization. Does it run your constructor? For an ordinary class, it does not. Java makes an empty object, and puts the values of the bytes into its fields.

The demo has a request to copy the pages 1 to 5 of a book. The class and the record have the same check:

""" + pair(jv("TamperedStream", "record PageRange(", "throw new") + "\n    }\n}", kt("TamperedStream", "data class PageRangeK", "init {") + "\n}") + """

Then the demo changed the bytes. It put the two numbers in the opposite order, so the bytes said "first 5, last 1". This was the result of the read:

```text
changed bytes gave: OldPageRange[first=5, last=1]
changed bytes rejected: first > last: 5 > 1
```

The first line is the class. It gave an object that its own constructor refuses. The second line is the record. Its canonical constructor ran, and the read ended with an `InvalidObjectException`. The documentation of `Record` promises this: deserialization calls the canonical constructor.

A plain data class is an ordinary class for the JVM. So the Kotlin demo also gave `PageRangeK(first=5, last=1)`. With `@JvmRecord`, Kotlin makes a real record, and the same bytes were rejected. Decide this when you write the class. The Kotlin documentation says that the annotation is not a binary compatible change, because the names of the accessors change.

This part is about the serialization of Java. A JSON library has its own rules: not tested here.

Next action: run the box below in the two languages."""
def read_back(s, x, y, record):
    """The bytes at the top, the constructor in the middle on the left, and the result of the read."""
    s.card(x + 10, y, 300, 36, "Bytes: first 5, last 1", "peach")
    s.card(x + 10, y + 70, 170, 48, "Constructor", "mint" if record else "stone", sub="5 > 1: exception" if record else "does not run")
    if record:
        s.line(x + 95, y + 42, x + 95, y + 64, "ln", True); s.line(x + 95, y + 124, x + 95, y + 146, "ln-r", True)
        s.card(x + 10, y + 152, 300, 36, "InvalidObjectException", "stone")
    else:
        s.line(x + 245, y + 42, x + 245, y + 146, "ln", True)
        s.card(x + 10, y + 152, 300, 36, "An object: first 5, last 1", "acc")
L2 = ("The same changed bytes say first 5 and last 1. For an ordinary class, the arrow goes past the constructor, and the read gives an object with 5 and 1. For a record, the arrow goes into the constructor, and the read gives an InvalidObjectException.")
P2 = ("Ordinary class", lambda s, x, y: read_back(s, x, y, False)), ("Record", lambda s, x, y: read_back(s, x, y, True))
FIG2 = figure("When bytes come back, a record runs its constructor, and a class does not",
              "One request for pages 1 to 5, after a change of its bytes.",
              compare(L2, 190, *P2, True), compare(L2, 190, *P2, False),
              "From `TamperedStream`. A plain Kotlin data class works as the ordinary class.")

# ------------------------------------------------------------------ part 4
S3 = """Copy each list in the compact constructor. If you do not, code outside can change your record.

The fields of a record are final, so they cannot point to a different list. But the list is an object of the caller, and the caller can change it. This is shallow immutability: the promise stops at the fields.

A library sends a crate of books to the branch NORTH. The program keeps the crates that it sent in a set:

""" + pair(jv("ShallowDemo", "record Crate(", "record Crate(") + "\n\n" + jv("ShallowDemo", "List<String> titles =", "Set<Crate> sent") + "\ntitles.add(\"Ulysses\");                  // someone uses the list again\nsent.contains(crate);",
           kt("ShallowDemo", "data class Crate(", "data class Crate(") + "\n\n" + kt("ShallowDemo", "val titles = mutableListOf", "val sent") + "\ntitles += \"Ulysses\"                      // someone uses the list again\ncrate in sent") + """

Does the set still find the crate? No. `contains` gave `false`, and the size of the set was 1. So the crate is in the set, and the set cannot find it.

Why? A `HashSet` puts each element into a bucket, and the `hashCode` gives the number of the bucket. The `hashCode` of a record uses all components, also the list. With the new title, the number changed from 15 to 5. The crate stayed in bucket 15. No exception told you.

The repair is one line:

""" + pair(jv("ShallowDemo", "record SafeCrate(", "SafeCrate {") + "\n}", kt("ShallowDemo", "data class SafeCrate(", "fun of(") + "\n    }\n}") + """

`List.copyOf` makes a copy that nobody can change. It also refuses `null` in the list.

A `List` of Kotlin does not help by itself: it is only a read-only view of the list of the caller. Also, `copy()` copies the reference and not the list. In the demo, the copy of the crate got a title that came later.

Next action: run the box below, and then repair `Crate`."""
L3 = ("Sixteen buckets of a HashSet, two times. Before titles.add, the crate is in bucket 15 and the set reads bucket 15, so it finds the crate. "
      "After titles.add, the crate is still in bucket 15 and the set reads bucket 5, so it finds nothing.")
P3 = [("Before titles.add", 15, 15, "contains reads bucket 15: true", False), ("After titles.add", 15, 5, "contains reads bucket 5: false", True)]
FIG3 = figure("The crate stays in bucket 15, and the set looks in bucket 5",
              "The 16 buckets of the set, before and after the change of the list.",
              buckets(L3, P3, True), buckets(L3, P3, False),
              "The numbers that `ShallowDemo` printed. The Kotlin twin printed the same two numbers.")

# ------------------------------------------------------------------ part 5
S4 = """To hide a value from the logs, override `toString`. Do not override the accessor, because `toString` does not call it.

A library has the phone numbers of its members, and a log must not show them. So a person puts the mask into the accessor:

""" + "```java solo\n" + jv("FieldsNotAccessors", "record MaskedAccessor(", "public String phone()") + "\n}\n```" + """

It compiles, and `phone()` gives `XXXX0123`. What does the log get? `MaskedAccessor[phone=01614960123]`: the full number.

The cause is in the class file. `equals`, `hashCode` and `toString` of a record are one `invokedynamic` instruction each. This is a call that the JVM connects when it runs the first time. `javac` gives it the names `section;shelf` and a reader for each private field. It gives no accessor.

The wrong mask breaks a second thing. The documentation of `Record` says that a copy made from the accessors must be equal to the first record. Here it was not, because the copy has the number `XXXX0123`.

Put the mask into the text:

""" + pair(jv("FieldsNotAccessors", "record MaskedText(", "return \"MaskedText") + "\n}", kt("FieldsNotAccessors", "data class MaskedText(", "override fun toString") + "\n}") + """

Then the log got `MaskedText[phone=XXXX0123]`, and the copy was equal.

`equals` also reads the fields, and it compares each type in its own way:

- Two records with `NaN` are equal, although `NaN == NaN` is false.
- Two records with `0.0` and `-0.0` are not equal, although `0.0 == -0.0` is true.
- Two records with an array of the same numbers are not equal. An array compares only its reference, so use a `List`.

The data class gave the same three results.

Next action: run the box below, and then replace the array."""
def mask(s, x, y, wrong):
    """One field, and the two methods that read it. The mask is on one of the two ways."""
    full, hidden = "01614960123", "XXXX0123"
    s.card(x, y, 320, 36, "The field: " + full, "lilac")
    for q, (name, end, masked) in enumerate((("phone()", "A caller", wrong), ("toString()", "The log", not wrong))):
        xx, c = x + q * 165, x + q * 165 + 77.5
        s.line(c, y + 42, c, y + 62, "ln", True)
        s.card(xx, y + 68, 155, 48, name, "mint" if masked else "stone", sub="with the mask" if masked else "no mask")
        s.line(c, y + 122, c, y + 142, "ln", True)
        s.card(xx, y + 148, 155, 48, end, "acc" if wrong and q else "stone", sub=hidden if masked else full)
L4 = ("One field with a phone number, and two ways out of it: phone() goes to a caller, and toString() goes to the log. With the mask in phone(), the way to the log has no mask, and the log gets the full number. "
      "With the mask in toString(), the log gets XXXX0123.")
P4 = ("Mask in phone()", lambda s, x, y: mask(s, x, y, True)), ("Mask in toString()", lambda s, x, y: mask(s, x, y, False))
FIG4 = figure("A mask in the accessor is not on the way to the log",
              "The same phone number, with the mask in two different places.",
              compare(L4, 198, *P4, True), compare(L4, 198, *P4, False),
              "From `FieldsNotAccessors`. A Kotlin data class has no syntax for the mask in the accessor.")

# ------------------------------------------------------------------ part 6
S5 = """To change a record, make a new one. Kotlin has `copy()` for this. In Java, you write a small method, and it calls the constructor.

A member renews a loan: the same member, the same books, and 35 days in place of 21. The Java method has the name `withDays`, so people call it a wither:

""" + pair(jv("WitherDemo", "record Loan(", "Loan withDays(") + "\n}", kt("WitherDemo", "data class LoanRequest(", "require(days > 0)") + "\n    }\n}\n// copy(days = 35) comes from the compiler") + """

The demo changed the days and printed the two loans:

```text
first:    Loan[memberId=M-1042, days=21, titles=[Dune]]
renewed:  Loan[memberId=M-1042, days=35, titles=[Dune]]
```

The first loan did not change. And the checks ran again: `withDays(-1)` gave `days must be positive: -1`. `copy(days = -1)` gave the same message, because `copy()` runs `init`.

The two loans hold the same list object. That is safe here, because the record made its own copy of the list.

How many withers do you need? Write one for each change that your program makes, and no more. Brian Goetz, who leads the design of the Java language, wrote that a class can have "O(2^n) withers". He does not want them to become a habit.

Does Java get a syntax for this? JEP 468 proposes `loan with { days = 35; }`. `javac` 25 gave a syntax error for it. In January 2026, Goetz wrote that this JEP is "on hold".

One more difference: a data class can have a property in its body, and Kotlin does not use it in `equals` or `copy()`. A record cannot have such a field.

Next action: run the box below, and then give `LoanRequest` a note."""
L5 = ("Two records. The first one has days 21, and the renewed one has days 35. The member is the same. The two records point to one list with Dune.")
FIG5 = figure("The renewal is a second record, and the two records share one list",
              "The loan before `withDays(35)`, and the new loan that it gave.",
              shared(L5, True), shared(L5, False),
              "From `WitherDemo`. `first.titles() == renewed.titles()` was `true`, and the Kotlin twin with `copy()` gave the same.")

# ------------------------------------------------------------------ the record
L = {
 "id": "dop-01", "format": 2,
 "title": "Records: transparent carriers for data",
 "minutes": 70,
 "goal": "By the end, you can write a record that checks and repairs its values each time that code makes one. You can also say where its equality and its immutability stop.",
 "before": [{"id": "fp-08", "idea": "A read-only list is not immutable: other code can still change it."},
            {"id": "pat-03", "idea": "A rule in the constructor of the type holds for each path that makes the object."}],
 "warmup": {
  "q": "`record Masked(String phone)` overrides its accessor, so `phone()` returns `XXXX0123` for the number 01614960123. What does `toString()` give?",
  "options": ["`Masked[phone=XXXX0123]`", "`Masked[phone=01614960123]`", "It does not compile", "An empty text: `Masked[]`"],
  "answer": 1,
  "why": "The `toString` that comes with a record reads the field, and not the accessor. So the full number goes to the log. `FieldsNotAccessors` printed it on the test Mac."
 },
 "sections": [
  {"h": "A record is its components, and javac writes the rest", "body": S0, "figure": FIG0,
   "refs": [{"title": "Record (Java SE 25 API)", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/lang/Record.html", "kind": "docs"}],
   "try": {"title": "Look inside a record", "minutes": 5,
    "steps": ["Read `RecordAnatomy.java`. Write the `equals` line and the `==` line. Then run the command of the box from the `labs` folder.",
              "Run `javap -p 'modernjava/build/classes/java/demo/workbench/modernjava/l01/demo/RecordAnatomy$Shelfmark.class'`. Count the members that you did not write.",
              "Run `javap -p modernjava/build/classes/kotlin/demo/workbench/modernjava/l01/demo/Shelfmark.class`. If the file is not there, run the Kotlin twin first.",
              "Find two methods that only the Kotlin class has."],
    "code": demo("RecordAnatomy"),
    "expect": "The demo gives `equals: true` and `==: false`. `javap` shows eight members: two fields, the constructor, `section()`, `shelf()`, `toString`, `hashCode` and `equals`. The Kotlin class has `getSection()`, and it also has `component1()` and `copy(...)`."}},
  {"h": "The compact constructor sees each new object", "body": S1, "figure": FIG1,
   "refs": [{"title": "Data classes (Kotlin documentation)", "url": "https://kotlinlang.org/docs/data-classes.html", "kind": "docs"}],
   "try": {"title": "Try to go around the check", "minutes": 5,
    "steps": ["Read `CompactConstructorDemo.java`. Write the five lines of its output, and run the command of the box.",
              "Add `this.shelf = shelf;` after the line with `toUpperCase`. Run, and read the error. Then undo the change.",
              "Run the Kotlin twin. Find the input that Java repairs and Kotlin refuses.",
              "Go to `labs/modernjava`, and run `java preview/FlexibleConstructor.java`. It needs JDK 25."],
    "code": demo("CompactConstructorDemo"),
    "expect": "Three shelfmarks, all in upper case, and then `IAE: shelf must be 1 or more: 0` and `NPE: section`. The new line gives `cannot assign a value to final variable shelf`. Kotlin ends with `section must be upper case: fic`. The last command gives `Shelfmark[section=FIC, shelf=12]` on JDK 25. With JDK 21, it gives two errors."}},
  {"h": "A record checks itself when it comes from bytes", "body": S2, "figure": FIG2,
   "refs": [{"title": "Records in Kotlin: @JvmRecord", "url": "https://kotlinlang.org/docs/jvm-records.html", "kind": "docs"}],
   "try": {"title": "Change the bytes", "minutes": 4,
    "steps": ["Read `swapLastTwoInts` in the demo. Say what the bytes mean after it.",
              "Run the command of the box, and then the Kotlin twin. Find the two wrong objects.",
              "In `TamperedStream.kt`, write `@JvmRecord` before `data class PageRangeK`. Run again, and then undo the change."],
    "code": demo("TamperedStream"),
    "expect": "Java gives `OldPageRange[first=5, last=1]`, and Kotlin gives `PageRangeK(first=5, last=1)`. These are the two wrong objects. With `@JvmRecord` on the two Kotlin classes, the two lines are `changed bytes rejected: first > last: 5 > 1`."}},
  {"h": "A list in a record can still change", "body": S3, "figure": FIG3,
   "try": {"title": "Lose a crate in a set", "minutes": 4,
    "steps": ["Read `ShallowDemo.java`. Write what `sent.contains` gives after `titles.add`.",
              "Run the command of the box, and compare the two bucket numbers.",
              "Give `Crate` the compact constructor of `SafeCrate`, with the name `Crate`. Run again, and then undo the change.",
              "Run the Kotlin twin, and read the line `copy shares list`."],
    "code": demo("ShallowDemo"),
    "expect": "The bucket goes from 15 to 5, and `contains` from `true` to `false`. After the repair, the crate keeps its two titles, and the bucket stays 15. In Kotlin, the copy has `Persuasion`, which came after the copy."}},
  {"h": "The log gets the field, and not the accessor", "body": S4, "figure": FIG4,
   "try": {"title": "Send a phone number to the log", "minutes": 4,
    "steps": ["Read `FieldsNotAccessors.java`. Write the two texts that a log gets.",
              "Run the command of the box, and compare.",
              "Replace `int[] numbers` with `java.util.List<Integer> numbers`, and `new int[] {7}` with `java.util.List.of(7)`. Run again.",
              "Undo the change. Then find one `toString` in your own code that shows private data."],
    "code": demo("FieldsNotAccessors"),
    "expect": "With the mask in `phone()`, the log gets the full number. The line with the array is `equals false`, and with the list it is `equals true`."}},
  {"h": "To change a record, make a new one", "body": S5, "figure": FIG5,
   "refs": [{"title": "Brian Goetz: Beyond Records (design note, January 2026)", "url": "https://github.com/openjdk/amber-docs/blob/master/site/design-notes/beyond-records.md", "kind": "read"}],
   "try": {"title": "Renew a loan", "minutes": 5,
    "steps": ["Read `WitherDemo.java`. Write the last two lines of its output, and run the command of the box.",
              "Run the Kotlin twin. Find the one word that is different in the last line.",
              "In `WitherDemo.kt`, write `var note = \"\"` in the body of `LoanRequest`. In `main`, set `first.note = \"by phone\"`.",
              "Print `first == first.copy()` and `first.copy().note`. Write the result first. Then undo the change."],
    "code": demo("WitherDemo"),
    "expect": "The list line is `true`, and the last line has `days must be positive: -1`. Kotlin starts it with `copy`, and Java with `wither`. The note is not in `equals` and not in the copy, so you get `true` and an empty text."}}
 ],
 "analogy": "Picture the desk of a small library. To borrow a book, you fill in a form, and it goes into a clear sleeve. Each person can read each box, and nothing is on the back. Two forms with the same words in each box are the same request. A clerk looks at each form before it goes into the sleeve.\n\nThe form is the record, and each box is a component. The clerk is the compact constructor.\n\nThe picture breaks at a list. You fasten a page with titles behind the form, and you keep a pen. On paper, the sleeve stops the pen. In Java it does not, so the clerk must make a copy of the page.",
 "in_your_world": "The JSON bodies, the messages and the settings of a service are data. Make them records, and put the checks into the compact constructor. A JPA entity is a different thing: it has an identity and it changes, so it is not a record. Look at your map keys first. A key with a list that can change is the crate of this lesson.",
 "mistake": "The usual mistake is to say \"it is a record, so it is immutable\". The program works until one caller adds to its own list. Then a set or a map cannot find the record, and no exception comes.\n\nCopy each collection in the compact constructor with `List.copyOf`, `Set.copyOf` or `Map.copyOf`. Do not use an array as a component.",
 "compare": {
  "title": "A shelfmark that checks itself, in Java and Kotlin",
  "java": {"title": "CompactConstructorDemo.java", "src": jv("CompactConstructorDemo", "record Shelfmark(", "Integer.parseInt(parts[1])") + "\n    }\n}"},
  "kotlin": {"title": "CompactConstructorDemo.kt", "src": kt("CompactConstructorDemo", "data class SpineLabel(", "return of(section, shelf.toInt())") + "\n        }\n    }\n}"},
  "note": "The two types have final fields, and `equals`, `hashCode` and `toString` from the compiler.\n\nJava can repair a value in the constructor, so `new Shelfmark(\"fic\", 12)` works. Kotlin can only refuse it, so the repair is in `of`.\n\nKotlin has `copy()` with named arguments. Java has only the withers that you write.\n\nDeserialization runs the constructor of the record. It does not run `init` of a plain data class. `@JvmRecord` closes that gap."
 },
 "worked": {
  "title": "Make a record from a form with setters",
  "steps": [
   {"say": "A new member fills in a form. The old class has a setter for each field, and it gives out its own list. Before you read on, find two ways to make a checked form wrong.",
    "code": jv("MembershipDemo", "static class OldForm", "public List<String> getBranches()") + "\n}", "lang": "java", "alt_lang": "kotlin", "alt_code": kt("MembershipDemo", "class OldForm", "val branches: MutableList") + "\n}"},
   {"say": "Write the header, and remove each setter. Each place that called a setter does not compile now. That is your list of the code that changed a form.",
    "code": "record Form(String name, Phone phone, List<String> branches) {}", "lang": "java", "alt_lang": "kotlin", "alt_code": "data class Form(val name: String, val phone: Phone, val branches: List<String>)"},
   {"say": "Add the compact constructor. Refuse first, and then copy the list. The type `Phone` is a record that checks its own digits, so the form does not do it again.",
    "code": jv("MembershipDemo", "record Form(", "no home branch") + "\n    }\n}", "lang": "java", "alt_lang": "kotlin", "alt_code": kt("MembershipDemo", "data class Form(", "// 2. copy") + "\n    }\n}"},
   {"say": "Add one wither, because members do change their phone number. Kotlin needs no code for this.",
    "code": jv("MembershipDemo", "Form withPhone(", "return new Form(") + "\n}", "lang": "java", "alt_lang": "kotlin", "alt_code": "form.copy(phone = Phone(\"01614960999\"))"},
   {"say": "Run `MembershipDemo`. The old form was correct at the check and empty later. The record refused the two changes.",
    "code": "checked: OldForm[name=Ada, branches=[NORTH]]\nlater:   OldForm[name=  , branches=[]]\nform:    Form[name=Ada, phone=Phone[digits=01614960123], branches=[NORTH]]\nchanged: Form[name=Ada, phone=Phone[digits=01614960999], branches=[NORTH]]\nIAE:     blank name\nclear(): java.lang.UnsupportedOperationException", "lang": "text"}
  ]
 },
 "lab": {
  "title": "Write the forms of the library as records",
  "minutes": 15,
  "files": ["labs/modernjava/src/main/java/workbench/modernjava/l01/Shelfmark.java", "labs/modernjava/src/main/java/workbench/modernjava/l01/LoanSlip.java", "labs/modernjava/src/main/java/workbench/modernjava/l01/PhoneNumber.java"],
  "run": "./gradlew :modernjava:test --tests 'workbench.modernjava.l01.*'",
  "steps": [
   "Run the tests from the `labs` folder. On the test Mac, all eight failed. Their names in `LibraryFormsTest` say what each record must do.",
   "In `Shelfmark.java`, write the compact constructor (TODO 1). Then write `next` (TODO 2) in one line.",
   "In `LoanSlip.java`, write the compact constructor with a copy of the titles (TODO 3). Then write `withDue` (TODO 4).",
   "In `PhoneNumber.java`, remove the spaces and check the digits (TODO 5). Then write `toString` (TODO 6) and `last4` (TODO 7).",
   "Run the tests until all eight pass. Then say which two tests fail if you put the mask into `digits()`."
  ],
  "hints": [
   "Give the parameter a new value: `section = section.trim().toUpperCase(Locale.ROOT);`. Do this before you count the letters.",
   "`next` calls the constructor with `shelf + 1`. The constructor then refuses shelf 1000 for you.",
   "`List.copyOf(titles)` throws a `NullPointerException` for a null list, so you do not need a second check."
  ],
  "done_when": "All eight tests in `LibraryFormsTest` pass."
 },
 "drill": {
  "title": "A member number from memory",
  "minutes": 5,
  "prompt": "Close this page. Write `record MemberId(String value)`. It refuses null, removes spaces at the ends, and changes the letters to upper case. Then it refuses all that is not `M-` and four to six digits. Write the Kotlin version too. Which of the two needs a factory?",
  "answer": {"lang": "java", "src": "record MemberId(String value) {\n    private static final Pattern SHAPE = Pattern.compile(\"M-[0-9]{4,6}\");\n\n    MemberId {\n        Objects.requireNonNull(value, \"value\");\n        value = value.trim().toUpperCase(Locale.ROOT);          // repair first\n        if (!SHAPE.matcher(value).matches()) {\n            throw new IllegalArgumentException(\"bad member id: \" + value);\n        }\n    }\n}",
   "alt": {"lang": "kotlin", "src": "data class MemberId(val value: String) {\n    init {\n        require(SHAPE.matches(value)) { \"bad member id: $value\" }   // can only refuse\n    }\n\n    companion object {\n        private val SHAPE = Regex(\"M-[0-9]{4,6}\")\n        fun of(raw: String) = MemberId(raw.trim().uppercase())     // so the repair is here\n    }\n}"}}
 },
 "recap": [
  "A record lists its data one time, in the header. The compiler writes the fields, the constructor, the accessors and the three methods of `Object`.",
  "The compact constructor refuses a bad value and repairs a good one. Each other way to make the record goes through it.",
  "Deserialization runs the constructor of a record. It does not run the one of an ordinary class or a plain data class.",
  "A record is only shallowly immutable. Copy each list, or a set can lose the record.",
  "`equals`, `hashCode` and `toString` read the fields. Put a mask into `toString`, and not into the accessor.",
  "A change makes a new record, with a wither in Java and with `copy()` in Kotlin."
 ],
 "quiz": [
  {"q": "`record Crate(String branch, List<String> titles)` is a key in a `HashMap` with the place of each crate. Later, the code that made the crate adds a title to its own list. What does `map.get(crate)` give?",
   "options": ["The place, because a record is immutable", "`null`", "It throws an exception", "The place, because a map compares with `==`"],
   "answer": 1,
   "why": "The `hashCode` of the record uses the list, so it is different now. The map looks in a different bucket. A copy of the list in the compact constructor prevents this."},
  {"q": "Which code makes `new Shelfmark(\"fic\", 12)` equal to `new Shelfmark(\"FIC\", 12)`?",
   "options": ["`Shelfmark { this.section = section.toUpperCase(); }`", "`public String section() { return section.toUpperCase(); }`", "`Shelfmark { section = section.toUpperCase(); }`", "`@Override public String toString() { return section.toUpperCase(); }`"],
   "answer": 2,
   "why": "In the compact form, you give the parameter a new value, and `javac` stores it. The line with `this.section` does not compile. The accessor and `toString` do not change the field, and `equals` reads the field."},
  {"q": "A Kotlin `data class PageRange(val first: Int, val last: Int) : Serializable` checks `first <= last` in `init`. A file contains bytes that say first 5 and last 1. What does the Java deserialization give?",
   "options": ["`PageRange(first=5, last=1)`", "An `InvalidObjectException`", "An `IllegalArgumentException` from `require`", "`PageRange(first=1, last=5)`"],
   "answer": 0,
   "why": "For an ordinary class, deserialization does not call the constructor, so `init` does not run. With `@JvmRecord`, the same bytes are rejected."},
  {"q": "`record OpeningHours(Map<String, String> days)` copies its map with `Map.copyOf`. One thread writes a new `OpeningHours` to a plain field, with no `volatile`. A different thread reads the new reference. What does it see?",
   "options": ["Possibly a null map", "Possibly one half of the map", "Nothing, because a record has no final fields", "The full map, because the field is final"],
   "answer": 3,
   "why": "The fields of a record are final, so the rule for final fields protects the object. It does not say when the second thread sees the new reference. For that, make the field `volatile`.",
   "from": "jmm-04"},
  {"q": "`data class Copy(val isbn: String) { var shelf = \"FIC 12\" }`. Two copies have the same ISBN, and the second one is on shelf REF 3. What is `a == b`?",
   "options": ["`false`, because the shelves are different", "`true`", "It does not compile", "It is different from run to run"],
   "answer": 1,
   "why": "Kotlin uses only the properties of the constructor in `equals`. The shelf is in the body. A record cannot have such a field, so Java does not have this trap."}
 ],
 "flashcards": [
  {"front": "What does `javac` make from `record Shelfmark(String section, int shelf)`?", "back": "Two private final fields, the accessors `section()` and `shelf()`, the canonical constructor, and `equals`, `hashCode` and `toString`."},
  {"front": "How do you repair a value in a compact constructor?", "back": "Give the parameter a new value: `section = section.trim();`. `javac` writes the fields after your code."},
  {"front": "The accessor of a record has a mask. What does `toString` show?", "back": "The full value. `toString` reads the field, so put the mask into `toString`."},
  {"front": "How do you make a record with a list safe as a map key?", "back": "Copy the list in the compact constructor: `titles = List.copyOf(titles);`."},
  {"front": "Does Java deserialization run `init` of a Kotlin data class?", "back": "No. With `@JvmRecord`, the class is a real record, and the check runs."},
  {"front": "Are two records with the same numbers in an `int[]` equal?", "back": "No. An array compares only its reference. Use a `List`."},
  {"front": "What is a wither?", "back": "A method that gives a copy of a record with one value changed, such as `withDays(35)`. You write it by hand in Java."}
 ],
 "terms": [
  {"term": "Component", "plain": "One value in the header of a record. It gets a private final field and an accessor."},
  {"term": "Accessor", "plain": "The method that gives the value of a component. It has the name of the component: `section()`."},
  {"term": "Canonical constructor", "plain": "The constructor that takes all components, in the order of the header."},
  {"term": "Compact constructor", "plain": "The canonical constructor with no list of parameters. `javac` writes the fields after its body."},
  {"term": "Deserialization", "plain": "Java makes an object from bytes, for example from a file."},
  {"term": "Shallow immutability", "plain": "The fields cannot change, but the objects that they point to can."},
  {"term": "Wither", "plain": "A method that gives a copy of a record with one value changed."}
 ],
 "explain_back": {
  "prompt": "A colleague says: \"`MemberCard(String phone, List<String> branches)` is a record. So it is safe in a `HashSet`, and I can log it.\" Explain the two things that can go wrong, and what you change.",
  "answer": "The fields of a record cannot change, but the list can. If the caller adds a branch to its own list, the `hashCode` is different, and the set does not find the card. I copy the list in the compact constructor with `List.copyOf`. The second problem is the log. The `toString` of a record shows each component, so the phone number is in the log. A mask in `phone()` does not help, because `toString` reads the field. I write my own `toString` with the last four digits."
 },
 "deeper": {
  "minutes": 5,
  "body": "Eight names are not possible for a component: `clone`, `finalize`, `getClass`, `hashCode`, `notify`, `notifyAll`, `toString` and `wait`. The accessor has the same name as a method of `Object`. For `wait`, `javac` gave `illegal record component name wait`. Kotlin makes `getWait()`, so the name is possible there.\n\nCan you hide the constructor of a record? No. In a public record, a private compact constructor gave this error:\n\n```text\ninvalid canonical constructor in record F5\n  (attempting to assign stronger access privileges; was public)\n```\n\nKotlin permits a private constructor for a data class, but `copy()` still lets a caller give a raw value. The compiler 2.4.21 warned about that. The warning says that it becomes an error in language version 2.5. The annotation `@ConsistentCopyVisibility` removes the hole.\n\nA record has no private cache and no hidden form. If your class needs one, you write all five places by hand again. A design note of Brian Goetz from January 2026 has an idea for such classes, with the name carrier classes. It names no JEP for them, so do not plan with it."
 },
 "sources": [
  {"title": "Record (Java SE 25 API)", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/lang/Record.html"},
  {"title": "Data classes (Kotlin documentation)", "url": "https://kotlinlang.org/docs/data-classes.html"},
  {"title": "Records in Kotlin: @JvmRecord", "url": "https://kotlinlang.org/docs/jvm-records.html"},
  {"title": "Brian Goetz: Beyond Records (January 2026)", "url": "https://github.com/openjdk/amber-docs/blob/master/site/design-notes/beyond-records.md"},
  {"title": "Brian Goetz: Functional Transformation of Immutable Objects (August 2020)", "url": "https://github.com/openjdk/amber-docs/blob/master/eg-drafts/reconstruction-records-and-classes.md"}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/dop01_stage.py)
from dop01_stage import STAGE
L["stage"] = STAGE
save(L, 5.6)
