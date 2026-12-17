"""Lesson pat-03, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/pat03.py

Each output and each compiler message in this lesson comes from a run or a compile of a lab demo on the test Mac
(Apple M2 Max, 12 cores, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21, Gradle with --offline). The runs are listed in
brief/retrofit/pat-03.md. The isometric scene is in brief/gen/iso/pat-03.js.
"""
import json, pathlib, re, sys, textwrap
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, compare, figure, iso

UNIT = "l03"
SRC = "labs/patterns/src"
J, K = f"{SRC}/demo/java/workbench/patterns/{UNIT}", f"{SRC}/demo/kotlin/workbench/patterns/{UNIT}"
MACHINE = "the test Mac (Apple M2 Max, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21)"
read = lambda p: (ROOT / p).read_text()
run = lambda cls: f"./gradlew :patterns:demo -Pmain=workbench.patterns.{UNIT}.{cls}"
def demo(java, kotlin, first="java"):
    """A Java demo and its Kotlin twin, read from the lab files. first: the language that the box shows first."""
    j = {"lang": "java", "title": f"{java}.java", "src": read(f"{J}/{java}.java"), "run": run(java), "file": f"{J}/{java}.java"}
    k = {"lang": "kotlin", "title": f"{kotlin}.kt", "src": read(f"{K}/{kotlin}.kt"), "run": run(kotlin + "Kt"), "file": f"{K}/{kotlin}.kt"}
    a, b = (j, k) if first == "java" else (k, j)
    a["alt"] = b
    return a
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
def grid(label, cols, rows, wide, left=190):
    """The same rows for each column. rows: (name, [(text, hue) or None, ...]). A text can be (wide, phone)."""
    n, pick = len(cols), (lambda t: t if isinstance(t, str) else t[0 if wide else 1])
    if wide:
        s, w = Svg(700, 34 + len(rows) * 42, label), (690 - left - 12 * (n - 1)) / n
        for c, name in enumerate(cols):
            s.text(left + c * (w + 12) + w / 2, 18, pick(name), "lbl")
        for r, (name, cells) in enumerate(rows):
            y = 30 + r * 42
            s.text(10, y + 21, pick(name), "lbl", "start")
            for c, cell in enumerate(cells):
                if cell:
                    s.card(left + c * (w + 12), y, w, 32, pick(cell[0]), cell[1])
        return s.svg()
    s, w = Svg(340, 26 + len(rows) * 62, label), (320 - 8 * (n - 1)) / n
    for c, name in enumerate(cols):
        s.text(10 + c * (w + 8) + w / 2, 16, pick(name), "lbl sm")
    for r, (name, cells) in enumerate(rows):
        y = 26 + r * 62
        s.text(170, y + 14, pick(name), "cap sm")
        for c, cell in enumerate(cells):
            if cell:
                s.card(10 + c * (w + 8), y + 22, w, 30, pick(cell[0]), cell[1], "lbl sm")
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
def gridfig(title, lead, label, cols, rows, caption, left=190):
    return figure(title, lead, grid(label, cols, rows, True, left), grid(label, cols, rows, False), caption)
def save(L, video_min=0.0):
    """Write the record, and print the time estimate: read time, boxes, task, questions, drill, video."""
    words = [len(re.sub(r"```.*?```", " ", s["body"], flags=re.S).split()) for s in L["sections"]]
    m = sum(words) / 130 + sum(s["try"]["minutes"] for s in L["sections"] if "try" in s) + 3 * len(L["lab"]["steps"]) + 5 + L["drill"]["minutes"] + video_min
    out = ROOT / f"content/lessons/{L['id']}.json"
    out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
    print(out, words, f"estimate {m:.0f} min, record says {L['minutes']}")

# ------------------------------------------------------------------ part 1
S0 = """Give each argument a name. Seven arguments in a row are an error that waits, because only the position says what each one means.

The shop prints a label for each parcel. The old class has seven parameters, and three of them are `boolean`. A clerk wants FRAGILE and EXPRESS, and writes this:

```java solo
new OldLabel("12 Mill Lane", "Anna", true, true, false, 2, null)
```

The second `true` is one place too early. `LabelDemo` printed the marks of that label:

```text
seven arguments:   FRAGILE THIS-WAY-UP x2
```

The compiler said nothing, because each argument has the correct type. The label is wrong, and the parcel is slow.

Kotlin has the repair in the language. Give each optional parameter a default, and name the arguments at the call:

```kotlin
""" + kt("LabelDemo", "data class Label", "fun marks") + """
}

Label("12 Mill Lane", "Anna", fragile = true, copies = 2)
```

```java
""" + jv("LabelDemo", "record NewLabel(", "String note) {") + "\n" + textwrap.indent(jv("LabelDemo", "        NewLabel {", "        }"), "    ") + """
    // and a builder, which is the subject of the part after this one
}

NewLabel.builder("12 Mill Lane", "Anna").fragile().copies(2).build();
```

Each optional argument has a name now, so it cannot go to the wrong place. The other ones keep their defaults.

The block `init` has the rules. It runs each time that an object is made, and `copy` makes an object too. So `label.copy(copies = 0)` gave `copies must be 1 or more, not 0`.

Java has no named arguments and no defaults. It sees a Kotlin class with defaults as one constructor with seven parameters. Add `@JvmOverloads`, and Java sees six constructors. On """ + MACHINE + """, they had 2 to 7 parameters. They leave out parameters only from the end, so the position problem comes back.

Next action: run the box below, and find the label that is wrong."""
def stop(s, x1, y1, x2, y2):
    """An arrow that does not arrive: a line that ends at a bar."""
    d = 9
    s.line(x1, y1, x2, y2, "ln")
    s.line(x2 - d, y2, x2 + d, y2, "ln") if x1 == x2 else s.line(x2, y2 - d, x2, y2 + d, "ln")


def slots(wide):
    label = ("The three boolean parameters of a label, and the values of one call, two times. By position: true goes to fragile, the second true goes to thisWayUp, and false goes to express. The label has FRAGILE and "
             "THIS-WAY-UP. With names: fragile = true goes to fragile, express = true goes to express, and thisWayUp stays false. The label has FRAGILE and EXPRESS.")
    def draw(named):
        def d(s, x, y):
            vals = [("true", "fragile ="), ("true", "express =")] if named else [("true", None), ("true", None), ("false", None)]
            for i, (v, name) in enumerate(vals):
                s.card(x + i * 110, y, 100, 44, v, "sky", sub=name) if not name else (s.rect(x + i * 110, y, 100, 44, "card sky"), s.text(x + i * 110 + 50, y + 18, name, "cap sm"), s.text(x + i * 110 + 50, y + 35, v, "lbl"))
            for i, (p, v) in enumerate((("fragile", "true"), ("thisWayUp", "stays false" if named else "true"), ("express", "true" if named else "false"))):
                wrong = not named and i == 1
                s.card(x + i * 110, y + 86, 100, 46, p, "acc" if wrong else "mint" if v == "true" else "ghost" if named else "stone", sub=v)
                if not named or i == 0:
                    s.line(x + i * 110 + 50, y + 47, x + i * 110 + 50, y + 81, "ln", True)
            if named:
                s.line(x + 160, y + 47, x + 258, y + 81, "ln", True)
            s.text(x + 160, y + 160, "The label: FRAGILE, " + ("EXPRESS" if named else "THIS-WAY-UP"), "lbl")
        return d
    return compare(label, 168, ("By position", draw(False)), ("With names", draw(True)), wide)

FIG0 = figure("One `true` in the wrong place prints the wrong label",
              "The clerk wants FRAGILE and EXPRESS. The upper row is the call, and the lower row is the parameters.",
              slots(True), slots(False),
              "From `LabelDemo` on the test Mac. No compiler stops the first call. The four other parameters are not in the figure.")

# ------------------------------------------------------------------ part 2
S1 = """Write a builder when Java code makes the object, or when the object grows in more than one step. A builder is a helper object. It collects the values, and its method `build()` makes the finished object.

Use a builder in these cases:

- The callers are in Java.
- A loop or an `if` adds the parts, such as one note for each wish of a customer.
- The data has a structure, such as items in an order. The part after this one is about that case.

In all other cases, a Kotlin class with defaults is sufficient.

Where do the rules go? Put them into the type, and not into the builder. The good form in Java is a record that checks, and a builder that only collects:

""" + pair(jv("RecordBuilderDemo", "record DeliveryRequest(", "retries must be") + "\n    }\n\n" + textwrap.indent(jv("RecordBuilderDemo", "DeliveryRequest withWindow", "return new DeliveryRequest"), "    ") + "\n    }\n    // the builder has the fields, the defaults and build(). It has no rules.\n}",
           kt("RecordBuilderDemo", "data class DeliveryRequest(", "require(retries") + "\n    }\n}\n// no builder: named arguments and copy(window = ...) do the two jobs") + """

A compact constructor is the constructor of a record with no list of parameters. Its body runs before Java stores the fields. So the line `notes = Map.copyOf(notes)` changes the value that the record stores.

A wither is a method such as `withWindow`. It returns a copy with one field changed. Java 25 has no syntax for this job. JEP 468 proposes one, and its status is still "Candidate".

Why do the rules go into the record? Three paths make a request: `build()`, each wither, and `new`. All three go through the compact constructor. The demo called a wither with -1, and it printed this:

```text
wither:       retries must be >= 0, was -1
```

With the rule only in `build()`, the wither and `new` go around it.

Next action: run the box below, and then give the builder a wrong number."""
L1 = ("Three paths to a DeliveryRequest: build() of the builder, a wither, and new. All three go through the compact constructor, which has the rules. Then the object exists.")
def paths(wide):
    """Three callers on the left (or at the top), the constructor with the rules in the middle, the object at the end."""
    three = [("build()", "sky"), ("withRetries(n)", "sky"), ("new", "sky")]
    if wide:
        s = Svg(700, 152, L1)
        for i, (t, hue) in enumerate(three):
            y = 8 + i * 50
            s.card(10, y, 170, 36, t, hue)
            s.line(184, y + 18, 252, 76 + (i - 1) * 12, "ln", True)
        s.card(258, 46, 206, 60, "Compact constructor", "acc", sub="checks the values")
        s.line(468, 76, 520, 76, "ln", True)
        s.card(526, 46, 164, 60, "DeliveryRequest", "mint", sub="always correct")
        return s.svg()
    s = Svg(340, 232, L1)
    for i, (t, hue) in enumerate(three):
        x = 10 + i * 109
        s.card(x, 8, 102, 34, t if i != 1 else "a wither", hue, "lbl sm")
        s.line(x + 51, 46, 170 + (i - 1) * 40, 78, "ln", True)
    s.card(40, 84, 260, 54, "Compact constructor", "acc", sub="checks the values")
    s.line(170, 142, 170, 168, "ln", True)
    s.card(40, 174, 260, 50, "DeliveryRequest", "mint", sub="always correct")
    return s.svg()
FIG1 = figure("Three paths make a request, and all three go through the same check", "The ways to get a `DeliveryRequest` in Java, and the one place that has the rules.",
              paths(True), paths(False), "The code of `RecordBuilderDemo`. With `.retries(-1)`, the first line of the stack trace is the constructor of the record.")

# ------------------------------------------------------------------ part 3
S2 = """Build data in levels with a DSL, and put a marker on each builder of it. A DSL is a small language for one job. In Kotlin, you write it with lambdas.

A delivery round has a driver and a list of stops. This is how the code looks:

""" + pair(jv("DslScopeJava", "Round r = round(", "});", 0).split("        // rb")[0] + "    });\n});",
           kt("DslScope", "val r = round {", "// driver").rsplit("\n", 1)[0] + "\n    }\n}") + """

The Kotlin form needs a lambda with receiver. Its type is `RoundBuilder.() -> Unit`. In this lambda, `this` is the builder, so you call `driver` and `stops` with no prefix:

```kotlin
""" + kt("DslScope", "fun round(block", "fun round(block") + """
```

```java
""" + jv("DslScopeJava", "static Round round(", "return b.build();") + """
}
```

Java has no such lambda. It gives the builder to the block as a parameter, and you write its name each time.

The Kotlin form has a trap. In `stops { }`, two builders are in scope: the one for the stops and the outer one for the round. So the line `driver = "oops"` in the inner block finds the outer builder. Without a marker, that line compiled, and the demo printed:

```text
Round(driver=oops, stops=[Stop(orderId=o-101, parcels=2), Stop(orderId=o-102, parcels=3)])
```

`@DslMarker` repairs this. Declare an annotation of your own with it, `@DslMarker annotation class RoundDsl`, and put `@RoundDsl` on each builder. Now only the nearest builder works with no prefix. The same line gave a compiler error. You can still reach the outer builder, but you must write it: `this@round.driver`.

Use a DSL only for data in levels. A flat label is simpler with named arguments.

Next action: do the box below, and write the wrong line."""
def scopes(wide):
    label = ("The block stops is inside the block round, and the line driver = oops is in the inner block. With the marker RoundDsl, the line cannot get out of the inner block, and the build gives an error. "
             "With no marker, the line goes out to the outer block, and the driver of the round is oops.")
    def draw(open_):
        def d(s, x, y):
            s.rect(x, y, 320, 164, "card")          # no tint: an arrow is light in the dark theme
            s.text(x + 14, y + 29, "round { }", "lbl", "start")
            s.card(x + 148, y + 8, 160, 34, 'driver = "oops"' if open_ else 'driver = "Sam"', "acc" if open_ else "stone")
            s.rect(x + 12, y + 70, 296, 82, "card ghost")
            s.text(x + 26, y + 98, "stops { }", "lbl", "start")
            s.card(x + 148, y + 110, 148, 34, 'driver = "oops"', "peach")
            if open_:
                s.line(x + 222, y + 107, x + 222, y + 47, "ln", True)
            else:
                stop(s, x + 222, y + 107, x + 222, y + 78)
                s.text(x + 238, y + 98, "an error", "cap sm", "start")
        return d
    return compare(label, 168, ("With @RoundDsl", draw(False)), ("With no marker", draw(True)), wide)

FIG2 = figure("With no marker, a line in the inner block changes the outer round",
              "The two blocks of the round, one in the other. The arrow is the line `driver = \"oops\"` of the inner block, and the builder that it finds.",
              scopes(True), scopes(False),
              "From `DslScope` on the test Mac, with the changes of the box. With the marker, the build stops, so no wrong round exists.")

# ------------------------------------------------------------------ part 4 (the video is at this index)
S3 = """Look at the type of each field before you copy an object. A copy has its own fields, but a field can point to a list that the two objects share.

The pattern Prototype makes a new object from an existing one: copy it, and change some fields. The shop does this each week. It sets up the Saturday breakfast box one time. Then each customer gets a copy with a different name. A test does the same with one sample order.

A Kotlin data class has `copy()`. A Java record has the withers that you write. `CopyTrap` makes a cart, copies it, and adds milk to the copy:

""" + pair(jv("CopyTrapJava", "Cart c1 = new Cart", "c2.items().add"), kt("CopyTrap", "val c1 = Cart", "c2.items +=")) + """

Nobody put milk into `c1`. But on the test Mac, Java and Kotlin printed the same line:

```text
c1.items after changing c2: [bread, milk]
```

Why? The field `items` has no list in it. It has a reference: the address of a list. `copy()` copies the value of each field, so it copies the address. Two carts now point to one list. This is a **shallow copy**.

Think of an order form with the line "the shopping list is on the board". A photocopy of the form has the same line. There are two forms, and one board. If you write "milk" on the board, the two forms mean the new list.

For a number or a `String`, this is not a problem, because nobody can change them. It is a problem for a field that can change: a `MutableList`, a `HashMap`, an array. And `val` does not help. It stops a new address in the field, and not a change of the list.

Next action: run the box below, and then give the copy a list of its own."""
ISO3 = iso("pat-03", "board")   # the scene is in brief/gen/iso/pat-03.js
FIG3 = figure("Two carts, and one list: the milk is in both", "`copy()` made a second form. It did not make a second board.", ISO3["svg"], ISO3["phone"],
              "The first line of `CopyTrap`: `c1.items after changing c2: [bread, milk]`. Each form points at the board, because a field has only the address of the list.", legend=ISO3["legend"])

# ------------------------------------------------------------------ part 5
S4 = """Let a template own a list that nobody can change. Then each copy can share it, and no change can leak.

Two changes make the breakfast box safe. The box takes its own unmodifiable copy of the list. And a method that "adds" a tag makes a new list:

""" + pair(jv("SafeCopyJava", "record SafeBox(", "return new SafeBox(customer, more)") + "\n    }\n}", kt("SafeCopy", "class SafeBox(", "fun withTag") + "\n}") + """

`SafeCopy` tries three boxes. On the test Mac, Java and Kotlin printed the same lines:

```text
clone():      template [weekly, no nuts], Anna [weekly, no nuts]
caller adds:  template [weekly, sneaky]
own copy:     template [weekly], Anna [weekly, no nuts]
add to it:    refused, UnsupportedOperationException
```

The first line is `clone()`, the old tool of Java. Do not use it. The interface `Cloneable` has no method `clone`, so a call through it does not compile. And `Object.clone()` is shallow, as you see in the line.

The second line is a box that stores the list of the caller. The caller keeps the list and adds to it later, so the template changes. A Kotlin `List` has this problem too. It is read-only, which means that this type has no `add`. A person with a `MutableList` can still change the list behind it.

The third box is safe. A new customer shares the list with the template, and that costs nothing. A new tag makes a new list.

Is a data class with a `List` good enough? Usually yes, if you give it a list that nobody keeps. A data class cannot change its property in `init`, so the Kotlin box with its own copy is a normal class.

A copy is as safe as the parts that it shares. So share only parts that cannot change.

Next action: run the box below, and then remove the line that copies the list."""
def tags(wide):
    """Three panels with two owners and their list or lists."""
    label = ("Three ways to make a template, with the lists behind them. clone(): the template and the box of Anna point to one list, so the template has weekly and no nuts. The list of the caller: the template and "
             "the caller point to one list, so the template has weekly and sneaky. Its own copy: the template has the list weekly, and the box of Anna has a second list with weekly and no nuts.")
    panels = [("clone()", "Anna", ["no nuts"]), ("The list of the caller", "the caller", ["sneaky"]), ("A list of its own", "Anna", None)]
    s = Svg(700, 166, label) if wide else Svg(340, 3 * 170 - 8, label)
    for k, (name, other, shared) in enumerate(panels):
        x, y = (10 + 233 * k, 0) if wide else (63, 170 * k)
        s.text(x + 107, y + 18, name, "lbl")
        s.card(x, y + 30, 102, 34, "template", "sky").card(x + 112, y + 30, 102, 34, other, "peach" if other != "Anna" else "sky")
        if shared:
            s.line(x + 51, y + 67, x + 82, y + 98, "ln", True).line(x + 163, y + 67, x + 132, y + 98, "ln", True)
            s.card(x + 47, y + 104, 120, 46, "weekly", "stone", sub=shared[0])
        else:
            s.line(x + 51, y + 67, x + 51, y + 98, "ln", True).line(x + 163, y + 67, x + 163, y + 98, "ln", True)
            s.card(x, y + 104, 102, 46, "weekly", "acc").card(x + 112, y + 104, 102, 46, "weekly", "stone", sub="no nuts")
        if k:
            s.line(x - 9, 8, x - 9, 158, "axis") if wide else s.line(10, y - 2, 330, y - 2, "axis")
    return s.svg()

FIG4 = figure("Only the box with its own list keeps its tags",
              "The template starts with the tag “weekly”, and then a person adds a tag. An arrow goes to the list that each one reads.",
              tags(True), tags(False), "From `SafeCopy` and its Java twin on the test Mac.")

# ------------------------------------------------------------------ part 6
S5 = """Put a rule into `init`, and not only into a factory. A private constructor does not stop `copy()`.

The lesson on factories gave you this shape: a private constructor, and a factory that checks. With a data class, it has a hole:

```kotlin
""" + kt("CopyTrap", "data class Email", "return Email(raw)") + """
        }
    }
}
```

```java
""" + jv("CopyTrapJava", "record Email(", "return new Email(raw)") + """
    }
}
```

The generated `copy()` is public, although the constructor is private. So this line of the demo compiled, and it made an `Email` that the factory never saw:

```text
copy() skipped the factory: Email(value=not-an-email)
```

Kotlin 2.4 gives a warning at the call. It says "This will become an error in language version 2.5."

You have two repairs:

1. Put the rule into `init`. `copy()` calls the constructor, so the rule runs. The last line of the demo shows it: `Price(5).copy(cents = -1)` gave `negative price: -1`.
2. Add `@ConsistentCopyVisibility` to the class. Then `copy()` is as private as the constructor, and the call is an error now.

Use the first one for a rule about the values. Use the second one when the factory does more than a check, such as a search for an object that exists already.

A Java record never had this hole, because its constructor cannot be more private than the record. A public record with a private compact constructor does not compile. So in Java, the rule must go into the compact constructor. The wrong form in Java is only the one above: a check in `of`, and an open `new Email(...)` beside it.

Next action: do the box below, and close the hole in two ways."""
def hole(wide):
    label = ("Two ways to make an Email from the text not-an-email, with the check at two places. The check in the factory: Email.of goes to the check, and it stops there. copy() goes past the check, and a wrong Email exists. "
             "The check in init: Email.of and copy() both go to the check, and both stop there.")
    def draw(init):
        def d(s, x, y):
            s.card(x, y, 150, 36, "Email.of", "sky").card(x + 170, y, 150, 36, "copy()", "sky")
            s.line(x + 75, y + 39, x + 75, y + 62, "ln", True)
            if init:
                s.line(x + 245, y + 39, x + 245, y + 62, "ln", True)
                s.card(x, y + 68, 320, 46, "The check in init", "mint", sub="refuses the text")
                s.card(x + 170, y + 146, 150, 36, "no Email", "ghost")
            else:
                s.card(x, y + 68, 150, 46, "The check in of", "mint", sub="refuses the text")
                s.line(x + 245, y + 39, x + 245, y + 140, "ln", True)
                s.card(x + 170, y + 146, 150, 36, "a wrong Email", "acc")
            s.card(x, y + 146, 150, 36, "no Email", "ghost")
        return d
    return compare(label, 186, ("The rule in the factory", draw(False)), ("The rule in init", draw(True)), wide)

FIG5 = figure("A check in the factory does not see `copy()`, and a check in `init` does",
              "Two ways to make an `Email` from the text `not-an-email`. An arrow stops where the rule stops the text.",
              hole(True), hole(False), "From `CopyTrap` on the test Mac. The right side is step 3 of the box.")

# ------------------------------------------------------------------ the record
DK = """data class Round(val label: String, val stops: List<Stop>)
data class Stop(val orderId: String, val parcels: Int)

@DslMarker annotation class RoundDsl

@RoundDsl
class StopsBuilder {
    private val stops = mutableListOf<Stop>()
    fun stop(orderId: String, parcels: Int) { stops += Stop(orderId, parcels) }
    fun build(): List<Stop> = stops.toList()
}

@RoundDsl
class RoundBuilder {
    var label: String? = null
    private var stops: List<Stop> = emptyList()
    fun stops(block: StopsBuilder.() -> Unit) { stops = StopsBuilder().apply(block).build() }
    fun build(): Round {
        val l = requireNotNull(label) { "label is required" }
        require(stops.isNotEmpty()) { "a round needs at least one stop" }
        return Round(l, stops)
    }
}

fun round(block: RoundBuilder.() -> Unit): Round = RoundBuilder().apply(block).build()"""
DJ = """record Stop(String orderId, int parcels) {}
record Round(String label, List<Stop> stops) {
    Round {
        Objects.requireNonNull(label, "label is required");
        if (stops.isEmpty()) throw new IllegalArgumentException("a round needs at least one stop");
        stops = List.copyOf(stops);
    }
}

static final class StopsBuilder {
    private final List<Stop> stops = new ArrayList<>();
    StopsBuilder stop(String orderId, int parcels) { stops.add(new Stop(orderId, parcels)); return this; }
    List<Stop> build() { return List.copyOf(stops); }
}

static final class RoundBuilder {
    private String label;
    private List<Stop> stops = List.of();
    RoundBuilder label(String l) { label = l; return this; }
    RoundBuilder stops(Consumer<StopsBuilder> block) {
        StopsBuilder b = new StopsBuilder();
        block.accept(b);
        stops = b.build();
        return this;
    }
    Round build() { return new Round(label, stops); }
}

static Round round(Consumer<RoundBuilder> block) {
    RoundBuilder b = new RoundBuilder();
    block.accept(b);
    return b.build();
}"""
from pat03_uml import builder as _builder, prototype as _prototype
UML1 = {"title": "The builder collects the values, and the record checks them",
        "lead": "The roles of Builder in RecordBuilderDemo, as a UML class diagram.",
        "svg": _builder(True), "phone": _builder(False),
        "caption": "An open arrow means: uses. A dashed open arrow means: makes. The checks are in the record, so each path to a request runs them."}
UML3 = {"title": "A copy gets its own fields, and the fields point to the same list",
        "lead": "The roles of Prototype in CopyTrap and SafeCopy, as a UML class diagram.",
        "svg": _prototype(True), "phone": _prototype(False),
        "caption": "A hollow diamond means: holds a reference. Each copy of a Cart holds the same MutableList. A SafeBox holds a list that nobody can change, so to share it is safe."}

L = {
 "id": "pat-03", "format": 2,
 "title": "Builder and Prototype",
 "minutes": 70,
 "goal": "By the end, you can choose between named arguments, a Java record with a builder, and a Kotlin DSL. You can also copy a template, and be sure that no copy shares a part that can change.",
 "before": [{"id": "pat-02", "idea": "A static factory is a method with a name that makes an object. It can check its input."},
            {"id": "fp-03", "idea": "A function can be an argument, and you write it as a lambda."}],
 "warmup": {
  "q": "`data class Cart(val id: String, val items: MutableList<String>)`. `c1` has bread. Then `val c2 = c1.copy(id = \"c2\")` and `c2.items += \"milk\"`. What is in `c1.items`?",
  "options": ["Only bread, because `c2` is a new object", "Bread and milk", "Nothing: `copy()` moves the list to `c2`", "The program does not compile, because `items` is a `val`"],
  "answer": 1,
  "why": "`copy()` copies the value of each field, and the value in `items` is the address of a list. So the two carts share one list. `val` stops a new address in the field, and not a change of the list. Part 4 shows it, and part 5 repairs it."
 },
 "sections": [
  {"h": "Name the arguments, and give the other ones a default", "body": S0, "figure": FIG0,
   "refs": [{"title": "Functions: default and named arguments (Kotlin documentation)", "url": "https://kotlinlang.org/docs/functions.html", "kind": "docs"}],
   "try": {"title": "The label with one `true` in the wrong place", "minutes": 4,
    "steps": ["Run the command of the box. Compare the first line with the comment above it in the file.",
              "Repair the call of `OldLabel`, so that the label has FRAGILE and EXPRESS.",
              "In the Kotlin twin, write one more label with the three arguments `note`, `name` and `address`, in this order. Give each one its name, and run."],
    "code": demo("LabelDemo", "LabelDemo", first="kotlin"),
    "expect": "The first line is `FRAGILE THIS-WAY-UP x2`, and no compiler warns you. The two wrong labels give `refused:` and the reason. Named arguments work in each order. The Java twin ends with the list `[2, 3, 4, 5, 6, 7]`: the sizes of the constructors that `@JvmOverloads` makes."}},
  {"h": "When a builder is still useful", "body": S1, "uml": UML1, "figure": FIG1,
   "refs": [{"title": "JEP 468: Derived Record Creation", "url": "https://openjdk.org/jeps/468", "kind": "docs"}],
   "try": {"title": "Find the place of the rules", "minutes": 4,
    "steps": ["Run the command of the box, and read the four lines.",
              "In the Java `main`, change `.retries(2)` to `.retries(-1)`. Write the name of the method that throws, and run.",
              "Read the first three lines of the stack trace. Then undo the change."],
    "code": demo("RecordBuilderDemo", "RecordBuilderDemo"),
    "expect": "The first run ends with `notes:        unmodifiable` and `wither:       retries must be >= 0, was -1`. With `-1` in the builder, the program stops with the same message. The first line of the trace is `RecordBuilderDemo$DeliveryRequest.<init>`, the constructor of the record. `Builder.build` is the line below it."}},
  {"h": "A builder for data in levels: the Kotlin DSL", "body": S2, "figure": FIG2,
   "refs": [{"title": "Type-safe builders (Kotlin documentation)", "url": "https://kotlinlang.org/docs/type-safe-builders.html", "kind": "docs"}],
   "try": {"title": "Change the driver from the inner block", "minutes": 5,
    "steps": ["Run the command of the box. The driver is Sam.",
              "Remove the `//` in front of `driver = \"oops\"` in the block `stops { }`. Run, and read the error.",
              "Delete the two lines `@RoundDsl` above the two builders, and keep the annotation class. Run again, and find the driver.",
              "Undo all changes. In the Java twin, remove the `//` in front of `rb.driver(\"oops\")`, and run it."],
    "code": demo("DslScopeJava", "DslScope", first="kotlin"),
    "expect": "With the marker, the build stops: `'var driver: String' cannot be called in this context with an implicit receiver.` Without it, the program prints `driver=oops`, with no warning. The Java twin prints `driver=oops` too. But there, the line itself says `rb.`, so you can see it."}},
  {"h": "A copy shares the list", "body": S3, "uml": UML3, "figure": FIG3,
   "refs": [{"title": "Data classes: copying (Kotlin documentation)", "url": "https://kotlinlang.org/docs/data-classes.html", "kind": "docs"}],
   "try": {"title": "Milk in the wrong cart", "minutes": 4,
    "steps": ["Run the command of the box, and read only the first line.",
              "Give the copy its own list. In Kotlin: `c1.copy(id = \"c2\", items = c1.items.toMutableList())`. In Java: `new Cart(\"c2\", new ArrayList<>(c1.items()))`.",
              "Write the new first line, and run. Then undo the change."],
    "code": demo("CopyTrapJava", "CopyTrap", first="kotlin"),
    "expect": "The first run prints `c1.items after changing c2: [bread, milk]`. With a list for each cart, it prints `[bread]`. The other two lines of the demo belong to part 6."}},
  {"h": "A template that is safe to copy", "body": S4, "figure": FIG4,
   "refs": [{"title": "Cloneable (Java SE 25 API)", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/lang/Cloneable.html", "kind": "docs"}],
   "try": {"title": "Remove the line that makes it safe", "minutes": 4,
    "steps": ["Run the command of the box, and compare the first three lines.",
              "In Java, delete the line `tags = List.copyOf(tags);`. In Kotlin, replace `java.util.List.copyOf(tags)` with `tags`. Write the line that changes, and run.",
              "Undo the change."],
    "code": demo("SafeCopyJava", "SafeCopy"),
    "expect": "Without the copy, the third line is `own copy:     template [weekly, sneaky], Anna [weekly, sneaky, no nuts]`. The line `add to it:` goes away, because the list now accepts the change. The last line stays `true`: two boxes share one list, and that is safe only for a list that cannot change."}},
  {"h": "copy() goes around a private constructor", "body": S5, "figure": FIG5,
   "try": {"title": "Close the hole in two ways", "minutes": 4,
    "steps": ["Run the command of the box, and read the last two lines.",
              "Add `@ConsistentCopyVisibility` on a new line above `data class Email`. Run, and read the error.",
              "Remove it. Add `init { require(\"@\" in value) { \"not an email: $value\" } }` as the first line of the class body, and run."],
    "code": demo("CopyTrapJava", "CopyTrap", first="kotlin"),
    "expect": "Step 2 stops the build: `Cannot access 'fun copy(value: String = ...): Email': it is private in 'workbench.patterns.l03.Email'.` Step 3 compiles, and the program stops at the copy with `IllegalArgumentException: not an email: not-an-email`. Undo the changes after that."}}
 ],
 "analogy": "Picture an order form in an office. It has a name, a date, and the line \"the shopping list is on the board\". You photocopy the form, and you write a new name on the copy. The two names are separate now.\n\nThen a person takes the copy, goes to the board, and writes \"milk\". The first form did not change. But it says \"the list is on the board\", and on the board is milk.\n\nThe form is the object, and the board is the list that its field points to. The repair is a printed list that nobody can write on. If you need more on it, you print a new list. The picture breaks in one place: a person sees the board and asks who wrote on it. A program gives you no such sign.",
 "in_your_world": "Search your code for a data class or a record that has a `MutableList`, a `HashMap` or an array. Then search for its `copy(` or its withers. Each one is possibly a shared list. Look at your test data too. One sample order with a mutable list makes a test that fails only when a different test runs first. In a review, read each call with two `true` in a row, and ask for names.",
 "mistake": "The usual mistake is a builder for each Kotlin class, because the old Java class had one. It is a second class with each field again, and named arguments do the same job.\n\nThe opposite mistake is worse: a builder that has the rules, beside a public constructor that has none. Half of the program then goes around the rules. Put each rule into the type.",
 "compare": {
  "title": "A template that owns its list, in Java and Kotlin",
  "java": {"title": "SafeCopyJava.java", "src": jv("SafeCopyJava", "record SafeBox(", "return new SafeBox(customer, more)") + "\n    }\n}"},
  "kotlin": {"title": "SafeCopy.kt", "src": kt("SafeCopy", "class SafeBox(", "fun withTag") + "\n}"},
  "note": "Java can keep the record, because its compact constructor can replace the list before the record stores it.\n\nA Kotlin data class cannot do that. Each parameter in its header is a property, and `init` cannot set it again. So this box is a normal class: it has no `copy()`, and no `equals` from the compiler.\n\nIn Kotlin, `tags + tag` makes the new list in one step. Java needs three lines."
 },
 "worked": {
  "title": "From seven arguments to a label that checks itself",
  "steps": [
   {"say": "This is the old class of part 1, and a call of it. Before you read on, say which rule needs two of the fields.",
    "code": "new OldLabel(\"12 Mill Lane\", \"Anna\", true, true, false, 2, null)", "lang": "java",
    "alt_code": "OldLabel(\"12 Mill Lane\", \"Anna\", true, true, false, 2, null)", "alt_lang": "kotlin"},
   {"say": "A this-way-up arrow needs a fragile label. Put this rule, and the rule for the number of copies, into the type. Each path to a label goes through this place.",
    "code": jv("LabelDemo", "record NewLabel(", "if (thisWayUp") + "\n    }\n}", "lang": "java",
    "alt_code": kt("LabelDemo", "init {", "require(!thisWayUp") + "\n}", "alt_lang": "kotlin"},
   {"say": "Where do the defaults go? In Kotlin, they go into the header. In Java, they go into the builder, as the start values of its fields. The builder has no rule.",
    "code": jv("LabelDemo", "static final class Builder {", "NewLabel build()") + "\n}", "lang": "java",
    "alt_code": kt("LabelDemo", "data class Label", "val note: String? = null"). rstrip() + "\n)", "alt_lang": "kotlin"},
   {"say": "Now the calls. The demo gave `FRAGILE x2`, and `FRAGILE EXPRESS x2` for the changed copy. With an arrow and no fragile, the two languages gave `a this-way-up arrow needs a fragile label`.",
    "code": "NewLabel label = NewLabel.builder(\"12 Mill Lane\", \"Anna\").fragile().copies(2).build();\nlabel.withExpress(true);\nNewLabel.builder(\"12 Mill Lane\", \"Anna\").thisWayUp().build();   // refused", "lang": "java",
    "alt_code": "val label = Label(\"12 Mill Lane\", \"Anna\", fragile = true, copies = 2)\nlabel.copy(express = true)\nLabel(\"12 Mill Lane\", \"Anna\", thisWayUp = true)   // refused", "alt_lang": "kotlin"}
  ]
 },
 "lab": {
  "title": "A safe order template, and a DSL for orders",
  "minutes": 15,
  "files": ["labs/patterns/src/main/java/workbench/patterns/l03/OrderTemplate.java", "labs/patterns/src/main/kotlin/workbench/patterns/l03/OrderDsl.kt"],
  "run": "./gradlew :patterns:test --tests 'workbench.patterns.l03.*'",
  "steps": [
   "Run the tests from the `labs` folder. On the test Mac, 12 of 13 failed. Then read the comments in the two files.",
   "In `OrderTemplate.java`, add a compact constructor with `List.copyOf` and `Map.copyOf`. Run again: 10 tests fail now. The two that still fail here say `UnsupportedOperationException`.",
   "Repair `withTag` and `withNote`: copy the collection, change the copy, and make a new template.",
   "In `OrderDsl.kt`, write `ItemsBuilder`, `OrderBuilder` and `order`. Do all checks in `build()`, and copy the lists there. Put `@OrderDsl` on the two builders.",
   "Run the tests again, until all 13 pass."
  ],
  "hints": [
   "`ItemsBuilder().apply(block).build()` makes a builder, runs the block on it, and gives the items.",
   "`require(!customer.isNullOrBlank()) { \"customer is required\" }` throws `IllegalArgumentException` with that message.",
   "`items.toList()` in `build()` gives the order its own list. Without it, the builder can change an order that is finished."
  ],
  "done_when": "All 13 tests in `OrderTemplateTest` and `OrderDslTest` pass."
 },
 "drill": {
  "title": "A DSL with two levels from memory",
  "minutes": 8,
  "prompt": "Close this page. In a new file, write a DSL for a delivery round: `round { label = \"north\"; stops { stop(\"o-17\", 2) } }`. A round with no label or with no stop is an error. Put a marker on the two builders. In Java, write the same thing with a `Consumer` for each block.",
  "answer": {"lang": "kotlin", "src": DK, "alt": {"lang": "java", "src": DJ}}
 },
 "recap": [
  "Named arguments and defaults replace most builders in Kotlin. Java needs a builder for the same job.",
  "The rules go into the type: the compact constructor of a record, or `init`. A builder only collects.",
  "A DSL is a builder with a lambda with receiver. Put a `@DslMarker` annotation on each builder of it.",
  "A copy is shallow. It has its own fields, and it shares each object that a field points to.",
  "A template owns an unmodifiable list, and each change makes a new list.",
  "`copy()` goes around a private constructor, and it does not go around `init`."
 ],
 "quiz": [
  {"q": "`data class Fee(val cents: Int) { init { require(cents in 0..1_000) } }`. What does `Fee(250).copy(cents = 5_000)` do?",
   "options": ["It gives `Fee(5000)`, because `copy()` does not run `init`", "It throws `IllegalArgumentException`", "It does not compile", "It gives `Fee(250)`, with no change"],
   "answer": 1,
   "why": "`copy()` calls the constructor with the new values, so `init` runs again. `Price(5).copy(cents = -1)` in the demo stopped in the same way. A check in a factory is different: `copy()` goes around it."},
  {"q": "A DSL has no `@DslMarker`. In the block `items { }`, a person writes `currency = \"USD\"`. `ItemsBuilder` has no `currency`, and the outer `OrderBuilder` has one. What occurs?",
   "options": ["The build stops, because the name is not known", "The program throws at that line", "The line makes a new local variable", "The line changes the `currency` of the outer order"],
   "answer": 3,
   "why": "The two builders are in scope in the inner block, so Kotlin finds `currency` on the outer one. In `DslScope`, the same error changed the driver to `oops`. With the marker, the line is a compiler error."},
  {"q": "`record Cart(String id, List<String> items) {}`. `c1` has `new ArrayList<>(List.of(\"bread\"))`. Then `Cart c2 = new Cart(\"c2\", c1.items());` and `c2.items().add(\"milk\");`. What occurs?",
   "options": ["`c1.items()` has milk too", "Only `c2.items()` has milk, because a record cannot change", "`add` throws `UnsupportedOperationException`", "The program does not compile"],
   "answer": 0,
   "why": "A record stops only a new value in its fields. The `ArrayList` can still change, and the two carts point to it. With `items = List.copyOf(items)` in the compact constructor, `add` throws."},
  {"q": "Java code calls your Kotlin class with five optional parameters, from many places. Each place sets one or two of them. What helps most?",
   "options": ["`@JvmStatic` on the constructor", "Nothing is necessary, because Java 21 knows the names of arguments", "A builder for the Java code", "`@JvmOverloads`, because it makes a constructor for each combination"],
   "answer": 2,
   "why": "Java has no named arguments. `@JvmOverloads` leaves out parameters only from the end. In the demo, it made six constructors for five defaults, and not one for each combination. A builder sets each field by its name."},
  {"q": "`Email` is a class with a private constructor and a factory `parse` that returns `Ok` or `Invalid`. A colleague wants an exception in place of `Invalid`. When is the sealed result better?",
   "options": ["When the text comes from a customer, and the caller must answer", "When the text is a constant in your own code", "When the program must stop at once", "Never: an exception is always shorter"],
   "answer": 0,
   "why": "A typing error of a customer is a normal answer. With a sealed result, the compiler makes the caller handle it. A wrong constant in your own code is an error in the program, so throw for that.",
   "from": "pat-02"}
 ],
 "flashcards": [
  {"front": "Does `init` run when you call `copy()` on a data class?", "back": "Yes. `copy()` calls the constructor, so each `require` in `init` runs again."},
  {"front": "What is a lambda with receiver?", "back": "A lambda with the type `Builder.() -> Unit`. In it, `this` is the builder, so you call its members with no prefix."},
  {"front": "What does `@DslMarker` stop?", "back": "A call to a member of an outer builder with no prefix, from an inner block. You must then write `this@label`."},
  {"front": "Is `copy()` deep or shallow?", "back": "Shallow. A field that points to a list gives the copy the address of the same list."},
  {"front": "Where do the rules go for a Java record with a builder?", "back": "Into the compact constructor. `build()`, each wither and `new` all go through it."},
  {"front": "Why do we not use `Cloneable`?", "back": "The interface has no method `clone`, and `Object.clone()` is shallow and protected. Use a wither or a copy constructor."},
  {"front": "`data class Email private constructor(...)`: is `copy()` private in Kotlin 2.4?", "back": "No, it is public, with a warning. `@ConsistentCopyVisibility` makes it private."}
 ],
 "terms": [
  {"term": "Builder", "plain": "A helper that collects values, and makes the finished object in `build()`."},
  {"term": "Compact constructor", "plain": "The constructor of a record with no list of parameters. Its body runs before Java stores the fields."},
  {"term": "Wither", "plain": "A method such as `withWindow(w)` that returns a copy with one field changed."},
  {"term": "Lambda with receiver", "plain": "A lambda with an object as its `this`. Its type is `T.() -> R`."},
  {"term": "DSL", "plain": "A small language for one job, written in a normal programming language."},
  {"term": "Prototype", "plain": "The pattern that makes a new object from a copy of an existing one."},
  {"term": "Shallow copy", "plain": "A copy of the fields only. It shares each object that a field points to."}
 ],
 "explain_back": {
  "prompt": "A colleague says: \"A data class cannot change, so `copy()` gives each customer a separate template.\" Explain what is wrong, and how you make the template safe in Kotlin and in Java.",
  "answer": "A data class can change as much as its properties can. `val` stops a new address in a property, and not a change of the list behind it. `copy()` copies the address, so the template and each copy share one `MutableList`. One new tag then appears in all of them. To repair it, use a list that cannot change, and make a new list for each change. In Java, I write a record with `List.copyOf` in its compact constructor. In Kotlin, I use the type `List` and `copy(tags = tags + tag)`. If a caller can keep the list, I store my own copy. The rules go into `init` or into the compact constructor, because each copy goes through it."
 },
 "deeper": {
  "minutes": 4,
  "body": "Do you need a deep copy, which copies each list and each object below it? Usually not. People write the object to bytes and read it back, or use a library with reflection. Both copy things that you did not want, such as a shared clock. If the parts cannot change, a shallow copy is sufficient, and the question goes away.\n\nKotlin has small builders with a receiver in its standard library: `buildList { }`, `buildMap { }` and `buildString { }`. Use them when a loop or an `if` adds the parts. The result is a read-only list, a read-only map or a `String`."
 },
 "sources": [
  {"title": "Data classes (Kotlin documentation)", "url": "https://kotlinlang.org/docs/data-classes.html"},
  {"title": "Type-safe builders (Kotlin documentation)", "url": "https://kotlinlang.org/docs/type-safe-builders.html"},
  {"title": "Cloneable (Java SE 25 API)", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/lang/Cloneable.html"},
  {"title": "JEP 468: Derived Record Creation (Preview)", "url": "https://openjdk.org/jeps/468"}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/pat03_stage.py)
from pat03_stage import STAGE
L["stage"] = STAGE
save(L, 5)
