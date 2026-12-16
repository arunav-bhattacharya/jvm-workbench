"""Lesson dop-04, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/dop-04.py

Each output and each compiler message in this lesson comes from a run or a compile on the test Mac (Apple M2 Max,
12 cores, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21, Gradle with --offline). The runs, the sources and the choice of
each figure are in brief/retrofit/dop-04.md.
"""
import json, pathlib, re, sys, textwrap
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, compare, figure, flow, iso

UNIT = "l04"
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

def shapes(label, wide):
    """48 cells: one row for each status, one cell for each mix of the four optional fields. One cell in each row makes sense (mint).
    The accent is the wrong mix of the demo: a shelf and a reason, with no code (bits 1 and 2)."""
    n, cell, gap = 16, (27 if wide else 16), (5.2 if wide else 3.6)
    s = Svg(700, 172, label) if wide else Svg(340, 188, label)
    tot = n * cell + (n - 1) * gap
    x0 = 180 if wide else (340 - tot) / 2
    # bit 0 pickupCode, 1 holdShelf, 2 reasonCode, 3 waitDays
    for r, (name, good) in enumerate((("READY", 3), ("UNAVAILABLE", 4), ("WAITLISTED", 8))):
        y = (12 + r * 42) if wide else (24 + r * 52)
        if wide:
            s.text(10, y + 18, name, "lbl", "start")
        else:
            s.text(170, y - 8, name, "lbl sm")
        for i in range(n):
            s.rect(x0 + i * (cell + gap), y, cell, cell, "card acc" if r == 0 and i == 6 else "card mint" if i == good else "card stone", rx=4)
    s.text(350 if wide else 170, 158 if wide else 176, "green: the 3 correct mixes, yellow: the slip with no code" if wide else "green: correct, yellow: no code", "cap sm")
    return s.svg()
def edge(label, wide):
    """The path of a reply: the fields, parse, the constructor, and the two results."""
    s = Svg(700, 170, label) if wide else Svg(340, 320, label)
    if wide:
        s.card(10, 56, 150, 58, "The reply", "peach", sub="fields or null")
        s.card(200, 56, 140, 58, "parse", "acc", sub="status, nulls")
        s.card(380, 56, 140, 58, "Constructor", "sky", sub="the values")
        s.card(560, 8, 130, 50, "Ok", "mint", sub="to the desk"); s.card(560, 112, 130, 50, "Rejected", "stone", sub="with a reason")
        s.line(168, 85, 192, 85, "ln", True); s.line(348, 85, 372, 85, "ln", True)
        s.line(450, 48, 450, 33, "ln"); s.line(450, 33, 552, 33, "ln", True)
        s.line(450, 122, 450, 137, "ln"); s.line(270, 122, 270, 137, "ln"); s.line(270, 137, 552, 137, "ln", True)
    else:
        s.card(70, 4, 200, 50, "The reply", "peach", sub="fields or null")
        s.card(70, 84, 200, 50, "parse", "acc", sub="status, nulls")
        s.card(70, 164, 200, 50, "Constructor", "sky", sub="the values")
        s.card(10, 260, 150, 50, "Rejected", "stone", sub="with a reason"); s.card(180, 260, 150, 50, "Ok", "mint", sub="to the desk")
        s.line(170, 58, 170, 79, "ln", True); s.line(170, 138, 170, 159, "ln", True)
        s.line(62, 109, 30, 109, "ln"); s.line(30, 109, 30, 252, "ln", True)
        s.line(120, 222, 120, 252, "ln", True); s.line(220, 222, 220, 252, "ln", True)
    return s.svg()
def flat(label, wide):
    """An array with references, and the same array with the fields in its slots."""
    s = Svg(700, 196, label) if wide else Svg(340, 382, label)
    pw = 334 if wide else 320
    for p, (head, one) in enumerate((("Record today", "ref"), ("Value record, flat", "2, 14"))):
        x, y = (10 + p * 346, 0) if wide else (10, p * 190)
        s.text(x + pw / 2, y + 18, head, "lbl")
        for i in range(3):
            cx = x + 10 + i * ((pw - 20 + 10) / 3)
            w = (pw - 40) / 3
            s.card(cx, y + 34, w, 38, one, "lilac" if p else "stone", "lbl sm")
            if not p:
                s.line(cx + w / 2, y + 80, cx + w / 2, y + 112, "ln", True)
                s.card(cx, y + 118, w, 44, "object", "lilac", "lbl sm", sub="2, 14")
        if p:
            s.card(x + pw / 2 - 90, y + 118, 180, 44, "no objects", "acc")
        s.text(x + pw / 2, y + 182, "the data is in the slots" if p else "3 slots and 3 objects", "cap sm")
    return s.svg()

# ------------------------------------------------------------------ part 1 (the video is at this index)
S0 = """Give each correct mix of fields its own record. Then nobody can build a wrong mix.

A member reserves a book. The catalogue of the region answers with a status and some fields. Many programs put such an answer into one class with optional fields:

""" + pair(jv("IllegalStates", "static final class HoldReplyDto", "final Integer holdShelf") + "\n    // ...\n}", kt("IllegalStates", "data class HoldReplyDto", "val holdShelf") + "\n)") + """

How many shapes can this class have? It has three statuses. Each of the four other fields has a value or `null`. So the number is 3 × 2 × 2 × 2 × 2, which is 48. Only three of them make sense, and only the comments say which ones.

The demo gives a wrong mix to the code that prints the slips. The status is `READY`, and there is no pickup code:

```text
print slip: shelf 12, code null
```

The member stands at the desk with a slip that has no code. Now the same data in three records:

""" + pair(jv("IllegalStates", "sealed interface HoldResult", "record Waitlisted"), kt("IllegalStates", "sealed interface HoldResult", "data class Waitlisted") + "\n}") + """

A ready book with a reason is not possible now: `Ready` has no place for a reason. The constructor refuses the other mistakes, such as a missing code. In Kotlin, the type `String` refuses the `null`, so `Ready(null, 12)` did not compile.

This way to write programs has the name data-oriented programming. Brian Goetz described it in an article of 2022. One of his rules is to make illegal states unrepresentable.

The results are from """ + MACHINE + """.

Next action: run the box below, and try to build a ready book with a reason."""
L0 = ("Three rows of 16 cells, one row for each status. Each cell is one mix of the four optional fields. In each row, only one cell is a correct mix: 3 of the 48 shapes make sense. One more cell is marked: the slip of the demo, with no code.")
FIG0 = figure("The class allows 48 shapes, and 3 of them make sense",
              "One row for each status of `HoldReplyDto`. One cell is one mix of the four optional fields.",
              shapes(L0, True), shapes(L0, False),
              "Counted from the fields in `IllegalStates`. The three records have only the three green cells.")

# ------------------------------------------------------------------ part 2
S1 = """Read the data from outside in one function. It gives a value of the model, or it says why not.

The records cannot hold a wrong mix. But the answer of the catalogue is still text, and it can have each mistake. One place must change the text into records. This place is the edge of your program:

""" + pair(jv("EdgeDemo", "static Parsed parse", "a constructor refused") + "\n    }\n}", kt("EdgeDemo", "fun parseHold", "a constructor refused") + "\n}") + """

The function looks at the status, and at the fields that can be missing. It does not look at the values. The constructor of `Ready` knows that a shelf starts at 1, and `parse` does not repeat this rule. If a constructor refuses, `parse` makes a `Rejected` from the exception.

The demo has five answers. One is good, and four came back as `Rejected`:

- no pickup code
- the status `"READY "`, with a space at the end
- a wait of 0 days, which the constructor refused
- no status.

Why does `parse` not throw? A wrong answer from outside is not a bug in your program. It comes each day. With a result, the caller must decide: ask again, or tell the member to come to the desk.

After the edge, no code checks again. A method with a parameter `Ready` gets a code and a real shelf, because a different `Ready` cannot exist.

The edge has one weak point. If a colleague makes the records from the text in a second place, that place has its own rules. Keep one function.

Next action: run the box below, and then delete the check in `Waitlisted`."""
L1 = ("A reply with fields that can be null goes to parse. parse checks the status and the nulls, and then calls the constructor. The constructor checks the values. A good reply is Ok and goes to the desk. parse and the constructor can both give Rejected, with a reason.")
FIG1 = figure("A reply goes through one function, and only good ones come to the desk",
              "The path of one reply in `EdgeDemo`.",
              edge(L1, True), edge(L1, False),
              "From `EdgeDemo`. One of the five replies came to `Ok`, and the constructor refused one of the other four.")

# ------------------------------------------------------------------ part 3
S2 = """Write each rule as one function with one switch. Keep the records small, and put only their own data in them.

In a classic design, each class has the methods: for example `historyLine()` and `sendsReceipt()`. In data-oriented code, the records have only data. The rules are functions outside of them:

""" + pair(jv("ExpressionProblem", "static String historyLine", "case Renewed(") + "\n    };\n}", kt("ExpressionProblem", "fun historyLine", "is Activity.Renewed ->") + "\n}") + """

Which design is better? Look at what changes more often in your program.

**A new rule.** A third function `sendsReceipt` came into the demo, and no old line changed. With methods in the classes, a new method in the interface gave three errors: one for each record.

**A new type.** With `Lost` in the list, `javac` gave an error in each switch: two errors for two functions. With methods in the classes, you write one new class, and the old ones stay the same.

So each design makes one change cheap and the other change expensive. This is the expression problem, which you know from the pattern Visitor. With sealed types, the compiler at least finds each place.

In a library, the kinds of activity are few, and they stay the same for years. New reports and new messages come each month. There, the functions are better.

Use methods in an interface when other people add the types, such as the items of partner libraries. And a small method about the data of one record can stay in the record.

Next action: do the two changes in the box below, and count the old lines that you touch."""
def matrix(s, x, y, functions):
    """Rows are types and columns are rules. A frame is one piece of code: a class (a row) or a function (a column)."""
    X, Y, w, h = [x + 98 + i * 76 for i in range(3)], [y + 30 + i * 40 for i in range(4)], 60, 26
    for c, t in zip(X, ("rule 1", "rule 2", "new rule")):
        s.text(c + w / 2, y + 16, t, "cap sm")
    for r, t in zip(Y, ("Borrowed", "Returned", "Renewed", "new type")):
        s.text(x + 80, r + 19, t, "cap sm", "end")
    if functions:
        for i, c in enumerate(X):
            s.rect(c - 5, y + 25, 70, 158 if i < 2 else 118, "card acc" if i == 2 else "card sky", rx=8)
    else:
        for i, r in enumerate(Y):
            s.rect(X[0] - 6, r - 4, 224 if i < 3 else 148, 34, "card sky" if i < 3 else "card mint", rx=8)
    for i, r in enumerate(Y):
        for j, c in enumerate(X):
            if i < 3 or j < 2:
                s.rect(c, r, w, h, "card " + ("stone" if i < 3 and j < 2 else "peach"), rx=4)
    s.text(x + 160, y + 204, "new rule: 1 new function" if functions else "new rule: 3 old classes change", "cap sm")
L2 = ("The same table of types and rules in two designs. With methods in the records, a frame is a row, so a new rule puts a cell into three frames, and a new type is one new frame. "
      "With functions, a frame is a column, so a new rule is one new frame, and a new type puts a cell into two frames.")
P2 = ("Methods in the records", lambda s, x, y: matrix(s, x, y, False)), ("Functions with a switch", lambda s, x, y: matrix(s, x, y, True))
FIG2 = figure("With functions, a new rule is cheap, and a new type costs one edit in each function",
              "A frame is one class or one function. An orange cell is new code, and a grey cell is old code.",
              compare(L2, 208, *P2, True), compare(L2, 208, *P2, False),
              "From `ExpressionProblem`, with three records and two functions. The design with methods is from a version with an interface method.")

# ------------------------------------------------------------------ part 4
S3 = """Compare two records with `equals`, and not with `==`. Two equal records are two objects.

`equals` looks at the data. `==` asks a different question: is this the same object? Each `new` makes a new object, so the demo has two copies of one book:

""" + pair(jv("IdentityDemo", "Copy a = new Copy", '"equals: "'), kt("IdentityDemo", "val a = BookCopy", 'println("==')) + """

Java printed `equals: true, ==: false`. In Kotlin, `==` calls `equals`, and `===` asks for the same object, so the line was `==: true, ===: false`.

This property of an object has a name: identity. You can also use it in a `synchronized` block, and the demo did that with a record.

Where are the two objects? An array of records does not have the records inside. It has references, and each reference goes to an object at some other place on the heap. The array in the demo is `{ a, b, a }`:

```text
shelf[0] == shelf[2]: true, shelf[0] == shelf[1]: false
```

The slots 0 and 2 go to one object. Slot 1 goes to a second object with the same data.

Boxed numbers show how easy a mistake is. `Integer 127 == 127` was `true`, and `128 == 128` was `false`. Java keeps one object for each small number, and makes a new one for 128.

So do not build on the identity of a record: no `==`, no `synchronized`, and no map with identity keys. The next part gives a second reason for this rule.

Next action: run the box below, and say before each line if it is true or false."""
sc = iso("dop-04", "shelf")
FIG3 = figure("The array has three references, and they go to two equal records in two places",
              "The array `{ a, b, a }` of `IdentityDemo`. A board is the array, and a parcel is an object on the heap.",
              sc["svg"], sc["phone"], "From the two last answers of `IdentityDemo`.", legend=sc["legend"])

# ------------------------------------------------------------------ part 5
S4 = """Do not wait for Project Valhalla. No finished JDK has its value objects yet, and your records are ready for them.

Project Valhalla is a project of OpenJDK. Its value objects have no identity: only the values of the fields count. Then the JVM does not need one place for each object, and it can store the data in a better way. You write one word more:

""" + "```java solo\n" + "value record Spot(short floor, short row) {}     // JDK 28, with --enable-preview\n```" + """

On the test Mac, JDK 25 did not compile this line, also with the preview option. So this part has no measurement. Source: the documents of the project, and the source code of JDK 27 and JDK 28.

Which JDK has it? JDK 28, as a preview feature. A preview is off until you use the option, and it can still change. The planned date of JDK 28 is 23 March 2027. There are builds to try before that date. JDK 27 does not have the feature.

What can the JVM do with it? The documents name two things:

- Flattening: a field or an array has the data itself, and not a reference.
- Scalarization: code from the JIT compiler keeps the fields apart, and makes no object.

What is the limit? Size is one. A value with 64 bits or more of data cannot normally be flat. So a record with one `long` is too large, and two `short` fields are small enough. A variable in generic code is not flat either.

Types that refuse `null` are a separate plan, and it is still a draft.

What do you do now? Write records, and do not use their identity. Then the word `value` is a small change later.

Next action: run the box below, and read what JDK 25 says about the word `value`."""
L4 = ("Left: an array of three references to three objects, each with the data 2 and 14. Right: an array of a value record. The data 2 and 14 is in the three slots, and there are no objects.")
FIG4 = figure("A flat array has the data in its slots, and not references to objects",
              "Three places on a shelf, as records today and as value records that the JVM stores flat.",
              flat(L4, True), flat(L4, False),
              "Not measured on the test Mac. Source: the documents of Project Valhalla about flattening.")

# ------------------------------------------------------------------ part 6
S5 = """In Kotlin, put one value into a `value class`, and you get a new type with no object in most places.

""" + "```kotlin solo\n" + kt("IdentityDemo", "@JvmInline", "fun describeIsbn") + "\n```" + """

An ISBN and a phone number are both a `String`, so you can mix them up. With `Isbn`, the compiler finds the mistake. What does it cost when the program runs?

`javap` shows the methods of a class file. For `describeIsbn`, it gave this line:

```text
public static final java.lang.String describeIsbn-3aCjwxg(java.lang.String);
```

The parameter is a `String`, and not an `Isbn`. The compiler took the class away. It also put a code into the name, so that a function with a `String` parameter can have the same name.

In two other places, the object came back. With the type `Any`, and as an element of a list, the demo printed that the object is an `Isbn`. This step has the name boxing. The value gets an object around it, because the code there works for all types. The documentation also names interfaces and `Isbn?`.

Is this the same as Valhalla? No, there are two differences:

- `kotlinc` does the work, and not the JVM. So it works on each JDK today.
- This class has one property. A value record can have more.

A `data class` is not changed by any of this. It is an ordinary object with identity, the same as a record.

The lab has such a class: `PickupCode`. It has a check in its `init` block, so each code in the program is correct.

Next action: run the two commands of the box below, and find the type of the parameter."""
def isbn_at(s, x, y, boxed):
    """One value goes to a place in the program. In the list, the value is in an object of its own."""
    s.card(x + 60, y, 200, 34, "val isbn: Isbn", "sky")
    s.line(x + 160, y + 40, x + 160, y + 60, "ln", True)
    s.rect(x + 40, y + 66, 240, 68, "card stone", rx=8)
    s.text(x + 160, y + 85, "element of listOf" if boxed else "parameter of describeIsbn", "cap sm")
    if boxed:
        s.card(x + 80, y + 94, 160, 30, "a reference", "stone")
        s.line(x + 160, y + 140, x + 160, y + 160, "ln", True)
        s.rect(x + 40, y + 166, 240, 68, "card acc", rx=8)
        s.text(x + 160, y + 185, "an Isbn object", "lbl on-acc")
        s.card(x + 80, y + 194, 160, 30, "\"9780441013593\"", "lilac")
    else:
        s.card(x + 80, y + 94, 160, 30, "\"9780441013593\"", "lilac")
        s.rect(x + 40, y + 166, 240, 68, "card ghost"); s.text(x + 160, y + 204, "no Isbn object", "cap sm")
L5 = ("One Isbn goes to two places. In the parameter of describeIsbn, the String is in the place itself, and there is no Isbn object. In a list, the place has a reference, and it goes to an Isbn object with the String inside.")
P5 = ("A parameter", lambda s, x, y: isbn_at(s, x, y, False)), ("In a list", lambda s, x, y: isbn_at(s, x, y, True))
FIG5 = figure("The same `Isbn` is a `String` in a parameter and an object in a list",
              "One value class in two places.",
              compare(L5, 236, *P5, True), compare(L5, 236, *P5, False),
              "From `IdentityDemoKt` and from `javap`.")

# ------------------------------------------------------------------ the record
TERM5 = "cd modernjava\n\njava --version\njava --enable-preview --source 25 preview/ValueRecord.java"
TERM6 = (run("IdentityDemoKt") + "\n\njavap -p modernjava/build/classes/kotlin/demo/workbench/modernjava/l04/demo/IdentityDemoKt.class")
L = {
 "id": "dop-04", "format": 2,
 "title": "Data-oriented programming, and Project Valhalla",
 "minutes": 70,
 "goal": "By the end, you can model an answer from outside so that a wrong mix cannot exist, and read it in one place. You can also say what Project Valhalla has today, and what it has not.",
 "before": [{"id": "dop-01", "idea": "A record has its data in the header, and the constructor can refuse a value."},
            {"id": "dop-02", "idea": "A sealed type has a fixed list of subtypes."},
            {"id": "dop-03", "idea": "A switch over a sealed type needs a case for each subtype."}],
 "warmup": {
  "q": "A class has a status with three values, and four more fields. Each of the four has a value or `null`. How many shapes can an object of this class have?",
  "options": ["7", "12", "48", "81"],
  "answer": 2,
  "why": "3 × 2 × 2 × 2 × 2 is 48. Each new optional field doubles the number. In the first part, only three of the 48 make sense."
 },
 "sections": [
  {"h": "A wrong mix cannot exist", "body": S0, "figure": FIG0,
   "refs": [{"title": "Data Oriented Programming in Java (Brian Goetz, 2022)", "url": "https://www.infoq.com/articles/data-oriented-programming-java/", "kind": "read"}],
   "try": {"title": "Build a wrong answer", "minutes": 4,
    "steps": ["Run the command of the box from the `labs` folder. Read the slip of the member.",
              "Change `new Ready(null, 12)` to `new Ready(\"K7P2QX\", 12, \"10\")`, to give the ready book a reason. Run, and undo the change.",
              "In the Kotlin twin, change `HoldResult.Ready(\"\", 12)` to `HoldResult.Ready(null, 12)`. Say who stops you, and run."],
    "code": demo("IllegalStates"),
    "expect": "The slip has `code null`. The ready book with a reason gives `constructor Ready in record Ready cannot be applied to given types`. In Kotlin, the compiler stops you: `Null cannot be a value of a non-null type 'String'.`"}},
  {"h": "Read the outside data in one place", "body": S1, "figure": FIG1,
   "try": {"title": "Send five answers to the edge", "minutes": 5,
    "steps": ["Read the five replies in `main`. Say for each one: `Ok` or `Rejected`. Then run the command of the box.",
              "Change the shelf of the first reply from 12 to 0, and run. Find who refused it: `parse`, or a constructor.",
              "Undo it. Delete the `if` line in `Waitlisted`, and run. Find the wrong value that is in the program now.", "Undo the change."],
    "code": demo("EdgeDemo"),
    "expect": "One reply is `Ok`, and four are `Rejected`. With shelf 0, the constructor of `Ready` refuses: `hold shelves start at 1: 0`. Without the check, the fourth line is `Ok[hold=Waitlisted[days=0]]`: the edge let a wait of 0 days in."}},
  {"h": "One rule, one function", "body": S2, "figure": FIG2,
   "try": {"title": "Add a rule, and then a type", "minutes": 6,
    "steps": ["Run the command of the box. Then write `sendsReceipt` at the comment: `true` for `Borrowed` and `Renewed`, and `false` for `Returned`. Run again.",
              "Count the old lines that you changed.",
              "Add `Lost` to the `permits` list, and remove the slashes before its record. Run, and count the errors.",
              "Write the cases that are missing, and run. Then undo the changes."],
    "code": demo("ExpressionProblem"),
    "expect": "The demo prints four lines and `books out: 1`. The new function changes no old line. The new type gives three errors, one for each switch. `kotlinc` names the branch: `Add the 'is Lost' branch or an 'else' branch.`"}},
  {"h": "Two equal records are two objects", "body": S3, "figure": FIG3,
   "try": {"title": "Ask for the same object", "minutes": 4,
    "steps": ["Read `main`, and write `true` or `false` for each comparison. Then run the command of the box.",
              "Change `{ a, b, a }` to `{ a, b, b }`. Say what the last line prints now, and run.",
              "Run the Kotlin twin, and compare its first line."],
    "code": demo("IdentityDemo"),
    "expect": "The first line is `equals: true, ==: false`. `Integer 127 == 127` is `true`, and `128 == 128` is `false`. With `{ a, b, b }`, the two answers in the last line are `false`. Kotlin prints `==: true, ===: false`."}},
  {"h": "Project Valhalla is not in your JDK yet", "body": S4, "figure": FIG4,
   "refs": [{"title": "Value Objects (Project Valhalla)", "url": "https://github.com/openjdk/valhalla-docs/blob/main/site/value-objects.md", "kind": "docs"}],
   "try": {"title": "Ask your JDK for a value record", "minutes": 3,
    "steps": ["Read `preview/ValueRecord.java`. Say what your JDK does with the word `value`.",
              "Run the two commands of the box from `labs`. Find the version, and then the error.",
              "Remove the word `value` from the file, and run again. Say why the answer is `false`. Then undo the change."],
    "code": {"lang": "bash", "title": "terminal", "src": TERM5, "run": ""},
    "expect": "With JDK 25, the error is `class, interface, annotation type, enum, record, method or field expected`, and it points at `value`. Without the word, the program prints `a == b: false`: an ordinary record has an identity."}},
  {"h": "A value class of Kotlin works today", "body": S5, "figure": FIG5,
   "refs": [{"title": "Inline value classes (Kotlin documentation)", "url": "https://kotlinlang.org/docs/inline-classes.html", "kind": "docs"}],
   "try": {"title": "Look for the Isbn in the class file", "minutes": 4,
    "steps": ["Run the first command of the box from the `labs` folder. Find the two places with an `Isbn` object.",
              "Run the second command. Find `describeIsbn`, and read the type of its parameter.",
              "In `IdentityDemo.kt`, change `describeIsbn(isbn)` to `describeIsbn(\"9780441013593\")`. Run, read the error, and undo the change."],
    "code": {"lang": "bash", "title": "terminal", "src": TERM6, "run": ""},
    "expect": "The objects are `as Any` and `in a List`. `javap` shows `describeIsbn-3aCjwxg(java.lang.String)`. The change gives the error `Argument type mismatch: actual type is 'String', but 'Isbn' was expected.`"}}
 ],
 "analogy": "A library has one paper form for all answers of the catalogue. It has a box for each field, so a person can tick \"ready\" and also write \"reason: lost\". Then the library prints three small forms. The form \"ready\" has a code and a shelf, and no line for a reason.\n\nEach small form is a record, and the set of three is the sealed type. One clerk at the door copies each letter onto a form, or sends it back with a note. This clerk is the function at the edge. The rules are in one book at the desk: one page for each rule.\n\nThe picture breaks at the door. A building has one door. In a program, a colleague can write a second function that makes the records, and nobody sees it.",
 "in_your_world": "Search your code for a class with a `status` or a `type`, and fields that are `null` for some values of it. Write down the correct mixes. If the number is small, make one record for each. Keep the old class at the edge, because the JSON library needs it. Leave a table of your database as it is.",
 "mistake": "The usual mistake is to make the records, and then to put a nullable field back: `Ready(String code, int shelf, String reason)`, \"only for one special case\". The number of shapes doubles, and each reader must check again.\n\nMake a new record for the special case. The compiler then shows you each switch that must know it.",
 "compare": {
  "title": "One model and one edge in Java and Kotlin",
  "java": {"title": "EdgeDemo.java", "src": jv("EdgeDemo", "sealed interface Hold permits", "record Waitlisted") + "\n    // ...\n}\n\n" + jv("EdgeDemo", "static Parsed parse", "a constructor refused") + "\n    }\n}"},
  "kotlin": {"title": "EdgeDemo.kt", "src": kt("EdgeDemo", "sealed interface Hold {", "data class Waitlisted") + "\n        // ...\n    }\n}\n\n" + kt("EdgeDemo", "fun parseHold", "a constructor refused") + "\n}"},
  "note": "The model is the same. The checks are in the compact constructor in Java, and in the `init` block in Kotlin.\n\nKotlin shows in the type which field can be `null`. After the `if`, it knows that `raw.pickupCode` is not `null`. In Java, only your check says so.\n\nJava needs `case null, default` for a missing status. In Kotlin, `else` takes the `null` too.\n\n`require` throws an `IllegalArgumentException`, so the `catch` is the same."
 },
 "worked": {
  "title": "Read the reports of a van",
  "steps": [
   {"say": "A van carries crates between the branches, and it sends reports. The comment says which field belongs to which type. Before you read on, count the correct mixes.",
    "code": jv("VanReports", "// DELIVERED has", "record RawReport"), "lang": "java", "alt_lang": "kotlin", "alt_code": kt("VanReports", "// DELIVERED has", "data class RawReport")},
   {"say": "There are three. Write one record for each sentence of the comment. A damaged crate has one wrong book or more, so the constructor refuses 0.",
    "code": jv("VanReports", "sealed interface VanReport", "record Damaged") + "\n    Damaged {\n        if (books < 1) throw new IllegalArgumentException(\"damaged books: \" + books);\n    }\n}", "lang": "java", "alt_lang": "kotlin", "alt_code": kt("VanReports", "sealed interface VanReport", "init {") + "\n    }\n}"},
   {"say": "Write the edge. `need` refuses a missing field and gives its name. The result is `Good` with a report, or `Bad` with a reason.",
    "code": jv("VanReports", "static ReadResult read", "return new Bad(e.getMessage())") + "\n    }\n}", "lang": "java", "alt_lang": "kotlin", "alt_code": kt("VanReports", "fun read(", "ReadResult.Bad(e.message") + "\n}"},
   {"say": "Write the rule as one function. It has no check for `null`, and no `default`.",
    "code": jv("VanReports", "static String nextJob", "case Damaged(") + "\n    };\n}", "lang": "java", "alt_lang": "kotlin", "alt_code": kt("VanReports", "fun nextJob", "is VanReport.Damaged ->") + "\n}"},
   {"say": "Run `VanReports`. The fourth report has no date, and the fifth one has 0 damaged books. The edge stopped both, so `nextJob` did not see them.",
    "code": "unpack C-7, arrived 2026-09-14\ntell the branch about C-8: snow\norder 3 books for C-9\nREJECTED: missing: arrived\nREJECTED: damaged books: 0", "lang": "text"}
  ]
 },
 "lab": {
  "title": "Read the answers of the catalogue",
  "minutes": 15,
  "files": ["labs/modernjava/src/main/kotlin/workbench/modernjava/l04/HoldModel.kt", "labs/modernjava/src/main/kotlin/workbench/modernjava/l04/HoldReplies.kt"],
  "run": "./gradlew :modernjava:test --tests 'workbench.modernjava.l04.*'",
  "steps": [
   "Run the tests from the `labs` folder. On the test Mac, all ten failed. This lab is in Kotlin.",
   "In `HoldModel.kt`, write the checks of `PickupCode`, `Ready` and `Waitlisted` (TODO 1 to 3). Run the tests: three pass now.",
   "In `HoldReplies.kt`, write `parse` with one `when` over the status (TODO 4). Let the constructors check the values, and make a `Rejected` from their exception.",
   "Write `screenMessage` with one `when` and no `else` (TODO 5). Run the tests until all ten pass.",
   "Add `data class Transferring(val fromBranch: String) : HoldResult` to the model. Run `./gradlew :modernjava:compileKotlin`, and write which function has the error. Then remove the class."
  ],
  "hints": [
   "A value class can have an `init` block: `init { require(Regex(\"[A-Z0-9]{6}\").matches(value)) { \"bad pickup code: $value\" } }`.",
   "Put the full `when` into `try { ... } catch (e: IllegalArgumentException) { Rejected(e.message ?: \"invalid reply\") }`.",
   "A ready answer with a reason code contradicts itself. So test `raw.reasonCode != null` before the other fields."
  ],
  "done_when": "All ten tests in `HoldModelTest` pass."
 },
 "drill": {
  "title": "Model an answer from memory",
  "minutes": 5,
  "prompt": "Close this page. The answer to a renewal has a `type` (`\"GRANTED\"`, `\"REFUSED\"` or `\"QUEUED\"`) and a `loanId`. Only a refusal has a `refusalCode`, and it always has one. Write the sealed model, and `parse(type, loanId, refusalCode)`. For an unknown type, throw an `IllegalArgumentException`.",
  "answer": {"lang": "java", "src": "sealed interface RenewalReply permits Granted, Refused, Queued {}\nrecord Granted(String loanId) implements RenewalReply {}\nrecord Refused(String loanId, String refusalCode) implements RenewalReply {\n    Refused { Objects.requireNonNull(refusalCode, \"refusalCode\"); }   // a refusal always has a code\n}\nrecord Queued(String loanId) implements RenewalReply {}\n\nstatic RenewalReply parse(String type, String loanId, String refusalCode) {\n    return switch (type) {\n        case \"GRANTED\" -> new Granted(loanId);\n        case \"REFUSED\" -> new Refused(loanId, refusalCode);\n        case \"QUEUED\" -> new Queued(loanId);\n        case null, default -> throw new IllegalArgumentException(\"unknown renewal reply: \" + type);\n    };\n}",
   "alt": {"lang": "kotlin", "src": "sealed interface RenewalReply {\n    data class Granted(val loanId: String) : RenewalReply\n    data class Refused(val loanId: String, val refusalCode: String) : RenewalReply   // not String?\n    data class Queued(val loanId: String) : RenewalReply\n}\n\nfun parse(type: String?, loanId: String, refusalCode: String?): RenewalReply = when (type) {\n    \"GRANTED\" -> RenewalReply.Granted(loanId)\n    \"REFUSED\" -> RenewalReply.Refused(loanId, requireNotNull(refusalCode) { \"refusalCode\" })\n    \"QUEUED\" -> RenewalReply.Queued(loanId)\n    else -> throw IllegalArgumentException(\"unknown renewal reply: $type\")\n}"}}
 },
 "recap": [
  "One class with optional fields allows many wrong mixes. One record for each correct mix allows none.",
  "One function at the edge reads the outside data. It gives a value or a reason, and the constructors check the values.",
  "Write each rule as one function. A new rule is then cheap, and the compiler finds the places for a new type.",
  "Two equal records are two objects. Do not use `==` or `synchronized` on them.",
  "Value objects are a preview in JDK 28. JDK 25 and 27 do not have them.",
  "A Kotlin `value class` is its one value in a parameter, and an object in a list."
 ],
 "quiz": [
  {"q": "A class has a `status` and four nullable fields, and three mixes are correct. All readers check the fields with care. What do you gain with a sealed type and three records?",
   "options": ["The JSON library reads faster", "A wrong mix cannot exist, so no reader must check", "Nothing, if each reader checks", "The objects are smaller on the heap"],
   "answer": 1,
   "why": "With the one class, each new reader must remember the checks. With the records, the constructor checks one time, and the type has no place for a wrong field."},
  {"q": "`parse` gets a waiting-list answer with 0 days. The check for the days is in the constructor of `Waitlisted`. What does good edge code do?",
   "options": ["It checks `days < 1` a second time before the constructor", "It catches the exception of the constructor and gives `Rejected`", "It changes 0 to 1", "It lets the exception go to the member"],
   "answer": 1,
   "why": "The rule is in one place, the constructor. The edge changes the refusal into a result, and the caller decides what to do."},
  {"q": "Each month, new partner libraries join. Each one has its own module, and must answer `loanDays()` for its items. Which design is best?",
   "options": ["A sealed type with one switch in your module", "An `enum` with all partner libraries", "An interface with a method `loanDays()`", "A sealed type and a switch with `default`"],
   "answer": 2,
   "why": "Here the types change often, and the rule stays. With an interface, a partner writes one class. With a sealed type, each new partner must change your module."},
  {"q": "Which sentence about Project Valhalla is correct?",
   "options": ["JDK 25 has value classes as a preview", "Records are value objects since JDK 27", "Types that refuse `null` are final in JDK 28", "Value objects are a preview in JDK 28, and JDK 27 does not have them"],
   "answer": 3,
   "why": "A record is still an ordinary object with identity. On the test Mac, JDK 25 did not know the word `value` before `record`."},
  {"q": "You replaced a Visitor over a sealed `Expr` with functions that have a switch. Now the node type `Pow` comes. What must you do in each design?",
   "options": ["Visitor: one method in each visitor. Switches: one case in each function", "Visitor: nothing. Switches: one case in each function", "Visitor: one new class. Switches: one new function", "In both designs, only write the new record"],
   "answer": 0,
   "why": "The two designs are on the same side of the expression problem: a new type is the expensive change. With the switches, you need no visitor interface, and the compiler shows each place.",
   "from": "pat-10"}
 ],
 "flashcards": [
  {"front": "What does \"make illegal states unrepresentable\" mean in code?", "back": "One record for each correct mix of fields, below one sealed type. A wrong mix has no constructor."},
  {"front": "Three statuses and four optional fields: how many shapes?", "back": "48. Each optional field doubles the number."},
  {"front": "What does the function at the edge give back?", "back": "A value of the model, or a reason why not. The code behind it does not check again."},
  {"front": "Functions with a switch: what is cheap, and what is expensive?", "back": "A new rule is one new function. A new type is one edit in each function, and the compiler finds them."},
  {"front": "What is the identity of an object?", "back": "The property that makes it different from an equal object. `==` in Java and `===` in Kotlin ask for it."},
  {"front": "Which JDK has the value objects of Project Valhalla?", "back": "JDK 28, as a preview. The planned date is 23 March 2027."},
  {"front": "When does a Kotlin `value class` need an object?", "back": "As `Any`, as a generic type such as a list element, as an interface, and as a nullable type."}
 ],
 "terms": [
  {"term": "Data-oriented programming", "plain": "Data in small records that do not change, and the rules in functions outside of them."},
  {"term": "Illegal state", "plain": "A mix of values that has no meaning, such as ready with no pickup code."},
  {"term": "Edge", "plain": "The place where data from outside comes into your program."},
  {"term": "Expression problem", "plain": "New types and new rules cannot both be cheap in one design."},
  {"term": "Identity", "plain": "What makes one object different from an equal one."},
  {"term": "Value object", "plain": "An object of Project Valhalla with no identity. Only its fields count."},
  {"term": "Flattening", "plain": "The JVM stores the data in the field or in the array, and not a reference."},
  {"term": "Boxing", "plain": "To put a simple value into an object, because the code needs an object."}
 ],
 "explain_back": {
  "prompt": "Your team lead asks: \"Do we change our data to records and sealed types now, or do we wait for Valhalla?\" Answer in your own words. Say what the team gets today, where you do not use it, and what Valhalla adds.",
  "answer": "We do it now. With one record for each correct mix, a wrong mix cannot exist. One function at the edge checks the data from outside, and the compiler shows each switch when a new type comes. All this works on our JDK today. I do not use it where other teams add the types: there, an interface with methods is better. Valhalla is about speed and memory, and not about this design. Its value objects are a preview in JDK 28, and a value with 64 bits or more cannot normally be flat. So we write records, and we do not use `==` or `synchronized` on them. Then we can add the word `value` later."
 },
 "deeper": {
  "minutes": 5,
  "body": "The design has older names. A record is a product type: a `Ready` has a code and a shelf. A sealed type is a sum type: the result is ready, or unavailable, or waitlisted. The names tell you how to count the shapes. For a record, you multiply the shapes of the parts. For a sealed type, you add them.\n\nCount the lesson with it. The class with the optional fields gives 3 × 2 × 2 × 2 × 2, and the sealed type gives 1 + 1 + 1.\n\nThe page of Project Valhalla lists four more plans after the value objects:\n\n- types that refuse `null`\n- better arrays\n- one model for primitive types and classes\n- generic code that the JVM can fit to one type.\n\nThat page has no date for them.\n\nThe file `labs/modernjava/preview/ValueRecord.java` is ready for a build of JDK 28. It was not tested with that JDK."
 },
 "sources": [
  {"title": "Data Oriented Programming in Java (Brian Goetz, InfoQ, 2022)", "url": "https://www.infoq.com/articles/data-oriented-programming-java/"},
  {"title": "Value Objects (Project Valhalla)", "url": "https://github.com/openjdk/valhalla-docs/blob/main/site/value-objects.md"},
  {"title": "Project Valhalla: status of the JEPs", "url": "https://github.com/openjdk/valhalla-docs/blob/main/site/_index.md"},
  {"title": "PreviewFeature.java of JDK 28: the list of preview features", "url": "https://github.com/openjdk/jdk/blob/jdk28/src/java.base/share/classes/jdk/internal/javac/PreviewFeature.java"},
  {"title": "Inline value classes (Kotlin documentation)", "url": "https://kotlinlang.org/docs/inline-classes.html"}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/dop04_stage.py)
from dop04_stage import STAGE
L["stage"] = STAGE
save(L, 5.2)
