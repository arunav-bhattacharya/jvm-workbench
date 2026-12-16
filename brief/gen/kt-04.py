"""Lesson kt-04, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/kt-04.py

Each output and each compiler message in this lesson comes from a run or a compile of a lab demo on the test Mac
(Apple M2 Max, 12 cores, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21, Gradle with --offline). The runs are listed in
brief/retrofit/kt-04.md.
"""
import json, pathlib, re, sys, textwrap
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, compare, figure, flow

UNIT = "l04"
SRC = "labs/kotlin/src"
J, K = f"{SRC}/demo/java/workbench/kotlin/{UNIT}/demo", f"{SRC}/demo/kotlin/workbench/kotlin/{UNIT}/demo"
MACHINE = "the test Mac (Apple M2 Max, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21)"
read = lambda p: (ROOT / p).read_text()
run = lambda cls: f"./gradlew :kotlin:demo -Pmain=workbench.kotlin.{UNIT}.demo.{cls}"
def demo(name):
    """A Kotlin demo and its Java twin, read from the lab files."""
    return {"lang": "kotlin", "title": f"{name}.kt", "src": read(f"{K}/{name}.kt"), "run": run(name + "Kt"), "file": f"{K}/{name}.kt",
            "alt": {"lang": "java", "title": f"{name}Java.java", "src": read(f"{J}/{name}Java.java"), "run": run(name + "Java"), "file": f"{J}/{name}Java.java"}}
def cut(path, first, last, skip=0):
    """The lines of a demo from the line that contains `first` to the next line that contains `last`, with no indent."""
    rows = read(path).splitlines()
    a = [i for i, r in enumerate(rows) if first in r][skip]
    b = next(i for i, r in enumerate(rows) if i >= a and last in r)
    return textwrap.dedent("\n".join(rows[a:b + 1]))
def jv(name, first, last, skip=0): return cut(f"{J}/{name}.java", first, last, skip)
def kt(name, first, last, skip=0): return cut(f"{K}/{name}.kt", first, last, skip)
def pair(java, kotlin):
    return f"```java\n{java}\n```\n\n```kotlin\n{kotlin}\n```"
def save(L, video_min=0.0):
    """Write the record, and print the time estimate: read time, boxes, task, questions, drill, video."""
    words = [len(re.sub(r"```.*?```", " ", s["body"], flags=re.S).split()) for s in L["sections"]]
    m = sum(words) / 130 + sum(s["try"]["minutes"] for s in L["sections"] if "try" in s) + 3 * len(L["lab"]["steps"]) + 5 + L["drill"]["minutes"] + video_min
    out = ROOT / f"content/lessons/{L['id']}.json"
    out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
    print(out, words, f"estimate {m:.0f} min, record says {L['minutes']}")

# ------------------------------------------------------------------ part 1
S0 = """Write a type in front of the parentheses: `StringBuilder.() -> Unit`. A lambda of this type runs with a `StringBuilder` as its `this`. So you call `append` with no name in front of it.

A print shop makes a ticket for each job, for example `flyer.pdf x 250`. Here is a function that makes the ticket, and one call of it:

""" + pair(jv("ReceiverDemoJava", "static String ticketJava", "return sb.toString()") + "\n}\n\n" + "ticketJava(sb -> sb.append(\"menu.pdf x \").append(40));",
           kt("ReceiverDemo", "fun ticket(", "fun ticket(") + "\n\n" + "ticket { append(\"flyer.pdf x \"); append(250) }") + """

In `sb.append(x)`, the object `sb` is the receiver: the object that gets the call. In the Java lambda, you must name it. In the Kotlin lambda, it is `this`, and you can leave `this` out. A type like this is a function type with a receiver. `apply` and `with` of the standard library use it too.

What does the JVM know about a receiver? Nothing. On """ + MACHINE + """, `ReceiverDemo` printed:

```text
JVM type of withReceiver: kotlin.jvm.functions.Function1
```

`Function1` is the interface of Kotlin for a function with one parameter. The receiver is that parameter. A type with one more parameter, such as `StringBuilder.(Int) -> Unit`, is a `Function2`.

This gives you three rules:

- You can call the lambda in two ways: `sb.withReceiver()` or `withReceiver(sb)`.
- You can use a `(StringBuilder) -> Unit` where the function wants a `StringBuilder.() -> Unit`, and the other way around.
- Java sees a lambda with one parameter.

So the receiver exists only in your source code. The compiler uses it to find the names in the braces. That is enough to build a small language of your own for one job. Such a language is a DSL, a domain-specific language.

Next action: run the box below, and call one lambda in two ways."""
L0 = ("The type StringBuilder.() -> Unit in two rows. In Kotlin: StringBuilder is the receiver, which is this in the braces; the empty parentheses say that there are no more parameters; Unit is the result. On the JVM the type is Function1: StringBuilder is the first parameter, and Unit is the result. Dotted lines connect StringBuilder with the first parameter, and Unit with the result.")
def recv(wide):
    s = Svg(700 if wide else 340, 190, L0)
    cols = [(60, 200), (270, 160), (440, 200)] if wide else [(4, 128), (138, 92), (236, 100)]
    top = [("StringBuilder", "the receiver: this" if wide else "this", "acc"), ("( )", "no parameters" if wide else "none", "stone"), ("-> Unit", "the result", "sky")]
    low = [("StringBuilder", "parameter 1", "peach"), ("Function1", "the interface" if wide else "interface", "stone"), ("Unit", "the result", "sky")]
    s.text(350 if wide else 170, 18, "The type in Kotlin", "cap"), s.text(350 if wide else 170, 184, "The type on the JVM", "cap")
    for (x, w), (a, b, h), (c, d, g) in zip(cols, top, low):
        s.card(x, 28, w, 48, a, h, sub=b), s.card(x, 118, w, 48, c, g, sub=d)
        if c != "Function1":
            s.line(x + w / 2, 80, x + w / 2, 114, "ln-b")
    return s.svg()
FIG0 = figure("The receiver in Kotlin is the first parameter on the JVM", "One type, StringBuilder.() -> Unit, with its parts in two places.",
              recv(True), recv(False), "From `ReceiverDemo` and `javap` on the test Mac.")

# ------------------------------------------------------------------ part 2
S1 = """A DSL needs two things: a builder class with your words, and an entry function. The entry function makes the builder, runs your block on it, and gives the result back.

The shop sends parcels. You want to write a parcel like this, and not with a constructor and a list:

""" + pair(jv("ParcelDemoJava", "ParcelJava menus = ", "});"), kt("ParcelDemo", "val menus = ", 'item("flyers"') + "\n}") + """

The words are `note` and `item`. They are a property and a function of an ordinary class:

""" + pair(jv("ParcelDemoJava", "void item(", "items.add") + "\n}\n\n" + jv("ParcelDemoJava", "static ParcelJava parcel(", "return b.build()") + "\n}",
           kt("ParcelDemo", "fun item(", "items += ") + "\n}\n\n" + kt("ParcelDemo", "fun parcel(", "ParcelBuilder(id).apply")) + """

Kotlin calls this a type-safe builder. You need no library for it. For a section in a section, the builder itself has a function that takes a block. The order form in the next part does that.

Where do you check the input? There are two places:

- Check one value in the function that gets it. Then the error comes from the wrong line.
- Check a rule between values in `build()`. Only `build()` sees them all.

A parcel of the shop can have 2,000 grams. `ParcelDemo` makes two wrong parcels:

```text
in the block: menus has -900 g
in build():  parcel P-19 has 2300 g, and the limit is 2000 g
```

The first error stops at the line `item("menus", -900)`. In the second parcel, each weight is correct, and the sum is wrong. So it stops in `build()`, after the block.

`build()` also makes a copy of the list. Without the copy, a later call of the builder changes a parcel that is finished.

Do you need a DSL for each class? No. For an object with five flat fields, a constructor with named arguments is shorter. A DSL is good for data with parts in parts.

Next action: run the box below, and give a parcel the wrong weight."""
ST1 = [(('parcel("P-19")', 'parcel("P-19")'), "makes a builder", "sky"), (("Your block", "Your block"), "checks a weight", "peach"),
       (("build()", "build()"), "checks the total", "acc"), (("Parcel", "Parcel"), "the result", "mint")]
L1 = "A flow with four stages. The function parcel makes a builder. Your block runs, and each item checks one weight. Then build checks the total of the weights. At the end there is a Parcel."
FIG1 = figure("One weight is checked in the block, and the total only in build()", "The way of one parcel, from the call to the result.",
              flow(L1, ST1, True), flow(L1, ST1, False), "From `ParcelDemo` on the test Mac. Parcel P-19 has 900 g and 1,400 g, and it stops in `build()`.")

# ------------------------------------------------------------------ part 3 (the video belongs here: index 2)
S2 = """Put a marker annotation on each builder class of your DSL. Without it, a line in the wrong block compiles, and it changes the wrong object.

The shop has an order form with two sections: the customer, and the address for the delivery. Around them is the form itself, with the number of copies. One evening, somebody writes this:

""" + pair("f.deliverTo(p -> { p.setName(\"Back door\"); p.setPhone(\"555-0143\"); return Unit.INSTANCE; });\n" + jv("FallThroughDemoJava", "f.customer(p -> {", "does not compile") + "\n    return Unit.INSTANCE;\n});",
           kt("FallThroughDemo", 'println(openForm("ord-18")', 'deliverTo { name = "oops" }') + "\n    }\n})") + """

The section `customer` has no `copies` and no `deliverTo`. Do you expect a compiler error? `FallThroughDemo` compiles and prints:

```text
ord-18: 5 copies for Corner Bakery, deliver to oops
```

The shop prints 5 copies in place of 250, and sends them to "oops". There is no error and no warning.

Why? In the block of `customer`, two objects can be `this`: the builder of the section, and the builder of the form. A name with no object in front of it goes to the nearest one first. If that one does not have the name, Kotlin looks in the next one. The form has `copies`, so the line changes the form.

The fix is a marker. Make an annotation with `@DslMarker` on it, and put your annotation on the two builders:

""" + pair("// Java needs no marker: each lambda names its builder\nf.customer(p -> {\n    p.setName(\"Corner Bakery\");\n    f.setCopies(5);             // you see that this is the form\n    return Unit.INSTANCE;\n});",
           kt("DslMarkerDemo", "@DslMarker", "annotation class FormDsl") + "\n\n@FormDsl class ContactBuilder { /* name, phone */ }\n@FormDsl class OrderFormBuilder(private val id: String) { /* copies, customer, deliverTo */ }") + """

Now only the nearest builder is `this` in a block. The wrong line gives: `'var copies: Int' cannot be called in this context with an implicit receiver. Use an explicit receiver if necessary.`

"Implicit" means: with no object in front of it. If you want the form on purpose, name it: `this@orderForm.copies = 250`. The word after `@` is the name of the function that got the block.

Next action: run the box below, and then add the marker."""
L2 = ("The line copies = 5 in the block of customer, two times. Left, with no marker: the line goes to the builder of the section, which has no copies, and on to the builder of the form, where copies is now 5. Right, with a marker: the line goes to the builder of the section and stops there with a compiler error. No arrow goes to the builder of the form.")
def d2(s, x, y, mark):
    s.card(x + 60, y, 200, 34, "copies = 5", "peach")
    s.line(x + 160, y + 38, x + 160, y + 61, "ln", True)
    s.card(x + 60, y + 66, 200, 46, "Customer section", "sky", sub="has no copies")
    if mark:
        s.text(x + 160, y + 136, "compiler error", "lbl")
    else:
        s.line(x + 160, y + 116, x + 160, y + 149, "ln", True)
    s.card(x + 60, y + 154, 200, 46, "Order form", "stone" if mark else "acc", sub="not changed" if mark else "now has 5")
A2, B2 = ("No marker", lambda s, x, y: d2(s, x, y, False)), ("The marker on the two builders", lambda s, x, y: d2(s, x, y, True))
FIG2 = figure("With no marker, a wrong line goes on to the outer builder", "The line copies = 5 in the block of the customer.",
              compare(L2, 206, A2, B2, True), compare(L2, 206, A2, B2, False), "From `FallThroughDemo` on the test Mac, first with no marker and then with `@FormDsl` on the two builders.")

# ------------------------------------------------------------------ part 4
S3 = """Put the marker on a type, and on each builder of the DSL. One builder with no marker opens the hole again.

`DslMarkerDemo` has the order form with the marker. Take `@FormDsl` away from `ContactBuilder`, and leave it on the form. The wrong `deliverTo` compiles again. The same occurs the other way around. The rule needs two builders with the same marker: the near one hides the outer one.

In this demo, the wrong line also stops the program: `IllegalArgumentException: phone required for 'oops'`. Here you had luck. The builder checks the phone number, and `FallThroughDemo` does not.

Where else can the marker go? I compiled each case of this table with Kotlin 2.4.21:

| The marker is on | Does it stop the wrong line? |
|---|---|
| each builder class | yes |
| one superclass of all the builders | yes |
| the type of the block: `@FormDsl ContactBuilder.() -> Unit` | yes |
| a type alias of the builder | yes, with the target `TYPEALIAS` |
| a function of the builder | no |

For a DSL with twenty builders, use the superclass. For a builder from a library, use the type of the block, because you cannot change the class.

The last line is the usual error. The marker is on a function, and the code compiles. You get only a warning: `Applying DSL marker annotation 'FormDsl' to target 'member function' has no effect.` Let the compiler refuse it. `@Target` says where an annotation can go:

""" + pair("// Java has no DslMarker. @Target has the same job in Java:\n@Target(ElementType.TYPE)\n@interface FormPart {}", kt("DslMarkerDemo", "@DslMarker", "annotation class FormDsl")) + """

Now a marker on a function gives an error: `This annotation is not applicable to target 'member function'.`

Two different markers do not hide each other. In a test, a block of one DSL used a name of another DSL around it, with no error. That is correct for two languages with no relation. For one language, use one marker.

The marker checks the place of a word, and nothing more. The limit of 2,000 grams is still a check at run time.

Next action: run the box below, and take one marker away."""

# ------------------------------------------------------------------ part 5
S4 = """To build a list, a map or a text, do not write a builder. The standard library has three: `buildList`, `buildMap` and `buildString`.

""" + pair(jv("BuildersDemoJava", "List<LineJava> building", "List<LineJava> lines"), kt("BuildersDemo", "val lines = buildList {", "if (size == 2)") + "\n}") + """

In the block, `this` is a `MutableList`. So `add` works, and also `size`. The result has the type `List`.

Is the result a copy? The demo keeps the list of the block in a variable, and looks at it later:

```text
the built list is read-only: UnsupportedOperationException
the list of the block is the result: true
```

It is the same object. `buildList` fills one list. When the block ends, it closes this list. After that, `add` throws an exception, also when you cast the result to `MutableList`. So there is no second list in memory.

In Java, `List.copyOf` makes a second list. The first one stays open. The Java twin adds one more line to it, and prints `first list: 4 lines, copy: 3 lines`.

That is a good rule for your own builders too: open in the block, closed after it. `ParcelBuilder` does it with `toList()`, which is a copy.

The three functions are inline, so the block is not an object. Your own `parcel` function can also be inline. Usually it makes no difference: one parcel needs one block.

Java cannot use these three functions: `buildList` and the others are only for Kotlin code.

Next action: run the box below, and look at the class of `this`."""
L4 = ("Two panels. Left, buildList: the block and the result point to one list, which is closed after the block. Right, List.copyOf: the first variable points to a first list, which is still open, and the result points to a copy, which is closed.")
def d4(s, x, y, copy):
    s.card(x + 4, y, 150, 34, "First variable" if copy else "The block", "peach"), s.card(x + 166, y, 150, 34, "The result", "sky")
    if copy:
        s.card(x + 4, y + 76, 150, 46, "First list", "stone", sub="still open"), s.card(x + 166, y + 76, 150, 46, "Copy", "lilac", sub="closed")
    else:
        s.card(x + 4, y + 76, 312, 46, "One list", "acc", sub="closed after the block")
    s.line(x + 79, y + 38, x + 79, y + 71, "ln", True), s.line(x + 241, y + 38, x + 241, y + 71, "ln", True)
A4, B4 = ("buildList", lambda s, x, y: d4(s, x, y, False)), ("List.copyOf", lambda s, x, y: d4(s, x, y, True))
FIG4 = figure("buildList closes the list that you filled, and makes no copy", "The variables and the lists after the two programs.",
              compare(L4, 130, A4, B4, True), compare(L4, 130, A4, B4, False), "From `BuildersDemo` and its Java twin on the test Mac.")

# ------------------------------------------------------------------ part 6
S5 = """Java can call your DSL as it is. But each block must end with `return Unit.INSTANCE`. If you have many Java callers, give them a second function.

`JavaCallsDemo` prints the type that Java sees for the block of `parcel`:

```text
kotlin.jvm.functions.Function1<? super workbench.kotlin.l04.demo.ParcelBuilder, kotlin.Unit>
```

`Function1` must give an object back. A Kotlin function with no result gives `Unit`, and for Java this is an ordinary object. Without the line, `javac` says: `incompatible types: bad return type in lambda expression`, and `missing return value`.

The second function takes a `Consumer`. This interface of the JDK takes one value and gives nothing back:

""" + pair("Parcel parcel = JavaCallsDemoKt.parcelForJava(\"P-22\", b -> {\n    b.setNote(\"ring the bell\");\n    b.item(\"menus\", 900);\n});", kt("JavaCallsDemo", "fun parcelForJava", "block.accept")) + """

Give it a different name. With the name `parcel` for the two functions, a Kotlin call with `it` stopped with `Unresolved reference 'it'`: the compiler took the function with the receiver.

A Java caller gets no marker and needs none. Each lambda names its builder, so `f.setCopies(5)` shows which object changes. The price is a name on each line.

Two more things are different for Java:

- An extension function is a static method. `fragile("glass frame", 800)` is `ParcelDemoKt.fragile(b, "glass frame", 800)`.
- `var note` is `setNote` and `getNote`.

Next action: run the box below, and then do the lab. There you write an order with booklets in it."""

# ------------------------------------------------------------------ the record
L = {
 "id": "kt-04", "format": 2,
 "title": "Type-safe DSLs with lambdas with receivers",
 "minutes": 65,
 "goal": "By the end, you can write a small DSL with builder classes, and put each check in the correct place. You can also stop a line in the wrong block with `@DslMarker`, and give Java callers a function that is easy to use.",
 "before": [{"id": "fp-02", "idea": "A lambda is a function that you write in place. `(A) -> B` is a function type: it takes an `A` and gives a `B`."},
            {"id": "fp-06", "idea": "`x.apply { ... }` runs a block with `x` as `this`, and gives `x` back."},
            {"id": "pat-03", "idea": "A builder collects the parts of an object. Its `build()` checks them and makes the object."}],
 "warmup": {
  "q": "An order form has `copies = 250`. In the block of `customer { }`, somebody writes `copies = 5`. The class of this block has no `copies`, and the classes have no marker. What occurs?",
  "options": ["The compiler says that `customer` has no `copies`", "The form changes to 5 copies, with no error", "The line makes a new local variable `copies`", "The program stops with an exception at this line"],
  "answer": 1,
  "why": "`FallThroughDemo` printed `5 copies for Corner Bakery`. Kotlin looks for the name in the nearest builder, and then in the builder around it. The form has `copies`, so the line changes the form. Many people choose the compiler error. You get it only with `@DslMarker`."
 },
 "sections": [
  {"h": "A lambda that runs in an object", "body": S0, "figure": FIG0,
   "refs": [{"title": "Function literals with receiver (Kotlin documentation)", "url": "https://kotlinlang.org/docs/lambdas.html", "kind": "docs"}],
   "try": {"title": "Call one lambda in two ways", "minutes": 4,
    "steps": ["Run the command of the box. `copies: 250` is there two times on line 1. Find the two calls in `main`.",
              "In `withParameter`, change `sb -> sb.append(\"copies: \")` to `sb -> append(\"copies: \")`, and run. Then undo the change.",
              "Run the Java twin. How does Java call `withReceiver`?"],
    "code": demo("ReceiverDemo"),
    "expect": "The calls `sb.withReceiver()` and `withReceiver(sb)` do the same. In step 2, the compiler says `Unresolved reference 'append'.`: with a parameter, there is no `this`. Java calls `getWithReceiver().invoke(sb)`."}},
  {"h": "A builder class and an entry function", "body": S1, "figure": FIG1,
   "refs": [{"title": "Type-safe builders (Kotlin documentation)", "url": "https://kotlinlang.org/docs/type-safe-builders.html", "kind": "docs"}],
   "try": {"title": "Give a parcel the wrong weight", "minutes": 4,
    "steps": ["Run the command of the box, and then the Java twin.",
              "In `P-17`, change the flyers from 600 to 1200. Which check finds it? Run, and then undo the change.",
              "In `build()`, change `items.toList()` to `items`. Why is the copy still necessary? Undo the change."],
    "code": demo("ParcelDemo"),
    "expect": "In step 2, the program stops in `build()` with `parcel P-17 has 2100 g, and the limit is 2000 g`. In step 3, nothing changes, because `parcel` drops the builder. A caller that keeps a `ParcelBuilder` and calls `item` again changes the finished parcel."}},
  {"h": "A name that your block does not have", "body": S2, "figure": FIG2,
   "try": {"title": "Find the wrong line at the build", "minutes": 4,
    "steps": ["Run the command of the box. Which two lines changed the wrong object?",
              "Write `@FormDsl` before `class OpenPersonBuilder` and before `class OpenFormBuilder`. The annotation is in `DslMarkerDemo.kt`. Run again.",
              "Change the wrong `copies = 5` to `this@openForm.copies = 5`, and delete the wrong `deliverTo`. Run, and then undo all the changes."],
    "code": demo("FallThroughDemo"),
    "expect": "First `ord-18: 5 copies for Corner Bakery, deliver to oops`. With the marker, the build stops with two errors, one for each wrong line. With `this@openForm`, it compiles, and the form has 5 copies: you said it on purpose."}},
  {"h": "Where the marker works", "body": S3,
   "no_figure": "The part compares five places for one annotation, each with a yes or a no. That is a table, and the table is in the text.",
   "try": {"title": "Take one marker away", "minutes": 4,
    "steps": ["Run the command of the box. Then remove the comment marks from the last block in `main`, and run again.",
              "Delete `@FormDsl` before `class ContactBuilder` only, and run.",
              "Put it back. Write `@FormDsl` before `fun deliverTo`, and run. Then undo all the changes."],
    "code": demo("DslMarkerDemo"),
    "expect": "With two markers, the build stops at the wrong `deliverTo`. With one marker, it compiles, and the program stops with `phone required for 'oops'`. In step 3, the compiler refuses the annotation on a function: `Applicable targets: class, type usage`."}},
  {"h": "The builders of the standard library", "body": S4, "figure": FIG4,
   "try": {"title": "Look at the list in the block", "minutes": 4,
    "steps": ["Run the command of the box, and then the Java twin.",
              "Add `println(this::class.simpleName)` as the first line in `buildList`. Do you expect `ArrayList`? Run.",
              "Move the line with `if (size == 2)` to the top of the block, and run. Then undo the changes."],
    "code": demo("BuildersDemo"),
    "expect": "The class is `ListBuilder`, a list of the Kotlin library that can close itself. In step 3, `size` is 0 at the top, so there is no cover sheet. The sum is 570 in place of 571."}},
  {"h": "Java calls your DSL", "body": S5,
   "no_figure": "The part gives one interface type, one compiler message and one function that repairs it. The code shows the difference: one line more in the block.",
   "try": {"title": "Call the parcel from Java", "minutes": 3,
    "steps": ["Run the command of the box, and then the Java twin.",
              "In the Java file, delete the first `return Unit.INSTANCE;`, and run. Read the message, and undo the change.",
              "Add `return Unit.INSTANCE;` to the block of `P-22`, and run. Then undo the change."],
    "code": demo("JavaCallsDemo"),
    "expect": "The two parcels are equal in all but the number. Step 2 gives `bad return type in lambda expression`. Step 3 gives `unexpected return value`: a `Consumer` gives nothing back."}}
 ],
 "analogy": "Picture the order form of a print shop, on a clipboard. The form has a section for the customer, a section for the address, and a box for the number of copies. A clerk who holds the customer section writes \"name\", and nobody asks which form. The clipboard is the receiver.\n\nNow a new clerk comes. He holds the customer section, and wants to write \"copies\". His section has no such box. So he looks at the sheet below it, finds the box, and writes there. He is helpful, and the order is wrong. That is a DSL with no marker.\n\nThe marker is a cover on the sheet below. The clerk can still lift it, but he must say the name of the sheet first.\n\nThe picture breaks in one place. A clerk makes this error on paper, and somebody finds it after the print. The compiler finds it before the program runs.",
 "in_your_world": "You use such a DSL each day: a Gradle file with `dependencies { }` in it is a lambda with a receiver. The routes of a web framework and the HTML of a template are frequently the same.\n\nFind a DSL in your own code with a block in a block. Write one line in the wrong block on purpose. If it compiles, the builders need a marker.\n\nThen look at its `build()`. Does it check the rules between the values, or does it only copy them?",
 "mistake": "The usual mistake is a marker on only one builder. Somebody adds a new section to the DSL, with a new class, and forgets the annotation. All tests pass, because each test is correct code. A wrong line in the new section compiles.\n\nLet all the builders extend one class, and put the marker on this class. Then a new builder has the marker from the start.",
 "compare": {
  "title": "The entry function: a Consumer and a lambda with a receiver",
  "java": {"title": "ParcelDemoJava.java", "src": jv("ParcelDemoJava", "static ParcelJava parcel(", "return b.build()") + "\n}\n\n" + jv("ParcelDemoJava", "ParcelJava menus = ", "});")},
  "kotlin": {"title": "ParcelDemo.kt", "src": kt("ParcelDemo", "fun parcel(", "ParcelBuilder(id).apply") + "\n\n" + kt("ParcelDemo", "val menus = ", 'item("flyers"') + "\n}"},
  "note": "The two functions do the same three steps: make a builder, run the block, build.\n\nIn Java, the builder is a parameter, and each line starts with `b.`. That is more to read, and a line cannot go to the wrong builder by accident.\n\nIn Kotlin, the builder is `this`, so the block has only the words of the parcel. The price is the marker: without it, a block in a block can change the outer builder."
 },
 "worked": {
  "title": "Give the parcel DSL a new word",
  "steps": [
   {"say": "A glass frame needs paper around it, with 10% of its weight. Today each caller computes the weight of the paper by hand. What occurs when somebody changes 800 and forgets 80?",
    "code": "parcel(\"P-20\") {\n    item(\"glass frame\", 800)\n    item(\"paper for glass frame\", 80)      // 10%, by hand\n}", "lang": "kotlin",
    "alt_code": "parcel(\"P-20\", b -> {\n    b.item(\"glass frame\", 800);\n    b.item(\"paper for glass frame\", 80);   // 10%, by hand\n});", "alt_lang": "java"},
   {"say": "Write an extension function on the builder. It needs no change in `ParcelBuilder`, so this also works for a builder from a library.",
    "code": kt("ParcelDemo", "fun ParcelBuilder.fragile", 'item("paper for $name"') + "\n}", "lang": "kotlin",
    "alt_code": jv("ParcelDemoJava", "static void fragile", 'b.item("paper for "') + "\n}", "alt_lang": "java"},
   {"say": "Use it in the block. The receiver of the block is a `ParcelBuilder`, so the new word looks like the other words.",
    "code": 'parcel("P-20") { fragile("glass frame", 800) }', "lang": "kotlin",
    "alt_code": 'parcel("P-20", b -> fragile(b, "glass frame", 800));', "alt_lang": "java"},
   {"say": "Run `ParcelDemo`. The parcel has two items: 800 g for the frame, and 80 g for the paper. `build()` also counts the paper for the limit, because `fragile` calls `item`.",
    "code": "[Item(name=glass frame, grams=800), Item(name=paper for glass frame, grams=80)]", "lang": "text"},
   {"say": "Try the word in the wrong block, `orderForm(\"ord-1\") { fragile(\"vase\", 100) }`. The compiler says `inapplicable because of a receiver type mismatch`. There is no `ParcelBuilder` around this line.",
    "code": "", "lang": ""}
  ]
 },
 "lab": {
  "title": "An order with booklets in it",
  "minutes": 15,
  "files": ["labs/kotlin/src/main/kotlin/workbench/kotlin/l04/PrintOrder.kt"],
  "run": "./gradlew :kotlin:test --tests 'workbench.kotlin.l04.*'",
  "steps": [
   "Run the tests from the `labs` folder. All seven fail. A booklet has a cover on card and parts on plain paper, and its pages must be a multiple of 4.",
   "In `BookletBuilder`, write `cover`, `pages` and `build()` (TODO 1 and 2). Then write `printBooklet` (TODO 4), and run: five tests pass.",
   "Write `OrderBuilder` (TODO 3) and `printOrder` (TODO 4). Run: six tests pass.",
   "Before the marker, write `booklet(\"b2\") { cover(4); pages(\"a\", 4) }` in the block of another booklet. It compiles. Then put `@OrderDsl` on the two builders (TODO 5), and read the error.",
   "Delete the wrong line, and run until all seven pass."
  ],
  "hints": [
   "Write a private function `add(name, paper, pages)` with `require(pages > 0) { ... }` and `parts += Part(name, paper, pages)`. Then `cover` and `pages` are one line each.",
   "`parts.sumOf { it.pages }` gives the total. `parts.toList()` makes the copy that the fifth test looks for.",
   "In `booklet`, check the title first: `require(booklets.none { it.title == title }) { ... }`. Then build the booklet and add it."
  ],
  "done_when": "All seven tests in `OrderDslTest` and `OrderFromJavaTest` pass, and you read the compiler error of the marker."
 },
 "drill": {
  "title": "A DSL for one line of CSV, from memory",
  "minutes": 5,
  "prompt": "Close this page. Write the code for `csvLine { field(\"job_7\"); field(250); field(\"A4\") }`. The result is the text `job_7,250,A4`. You need a builder class with `field(value: Any)` and an entry function. Then write it in Java with a `Consumer`. Which part of the Kotlin code makes the builder `this`?",
  "answer": {"lang": "kotlin", "src": "class CsvLine {\n    private val fields = mutableListOf<String>()\n    fun field(value: Any) { fields += value.toString() }\n    fun build(): String = fields.joinToString(\",\")\n}\n\n// the type CsvLine.() -> Unit makes the builder `this` in the braces\nfun csvLine(block: CsvLine.() -> Unit): String = CsvLine().apply(block).build()\n\nval line = csvLine { field(\"job_7\"); field(250); field(\"A4\") }   // job_7,250,A4",
             "alt": {"lang": "java", "src": "final class CsvLine {\n    private final List<String> fields = new ArrayList<>();\n\n    void field(Object value) { fields.add(String.valueOf(value)); }\n\n    String build() { return String.join(\",\", fields); }\n\n    static String csvLine(Consumer<CsvLine> block) {\n        CsvLine b = new CsvLine();\n        block.accept(b);                       // the builder is a parameter\n        return b.build();\n    }\n}\n\nString line = CsvLine.csvLine(b -> { b.field(\"job_7\"); b.field(250); b.field(\"A4\"); });"}}
 },
 "recap": [
  "In a lambda of the type `A.() -> B`, the `A` is `this`. On the JVM it is the first parameter of a `Function1`.",
  "A DSL is a builder class and an entry function, `Builder().apply(block).build()`. Check one value in its function, and a rule between values in `build()`.",
  "A name that your block does not have goes to the builder around it. `@DslMarker` makes this a compiler error.",
  "The marker works on types, and each builder of the DSL needs it. On a function it does nothing.",
  "`buildList` closes the list that you filled. It makes no copy, and a later `add` throws an exception.",
  "Java calls the DSL with a `Function1` that returns `Unit.INSTANCE`, or with a second function that takes a `Consumer`."
 ],
 "quiz": [
  {"q": "What does Java see for the parameter `block: ParcelBuilder.() -> Unit`?",
   "options": ["`java.util.function.Consumer<ParcelBuilder>`", "`kotlin.jvm.functions.Function0<Unit>`", "`kotlin.jvm.functions.Function1<ParcelBuilder, Unit>`", "An interface that the compiler makes for this function"],
   "answer": 2,
   "why": "The receiver is the first parameter, so the type has one parameter: `Function1`. Java gives it a lambda `b -> { ...; return Unit.INSTANCE; }`. A `Consumer` has the same job in Java, but Kotlin does not use it here."},
  {"q": "`ContactBuilder` and `OrderFormBuilder` have `@FormDsl`. Which line compiles in the block of `customer { }`?",
   "options": ["`deliverTo { name = \"x\" }`", "`copies = 5`", "None of these lines", "`this@orderForm.copies = 5`"],
   "answer": 3,
   "why": "With the marker, only the nearest builder is an implicit `this`. The first two lines need the form, so they are errors. The label `this@orderForm` names the form, and that is always possible."},
  {"q": "A DSL has three builders with one marker. You add a fourth section with the class `BillingBuilder`, and forget the marker on it. What occurs with `copies = 5` in the new block?",
   "options": ["It changes the form, with no error", "It is a compiler error, because the form has the marker", "It is a warning at the build", "It throws an exception at run time"],
   "answer": 0,
   "why": "The marker hides an outer builder only when the nearest builder has the same marker. The new one has none. `DslMarkerDemo` showed this: with one marker away, the wrong line compiled again. A superclass with the marker prevents this error."},
  {"q": "What is true about the result of `buildList { add(1); if (size == 1) add(2) }`?",
   "options": ["It is `[1]`, because `size` is 0 until the block ends", "It is `[1, 2]`, and `add` after a cast throws `UnsupportedOperationException`", "It is `[1, 2]`, and after a cast to `MutableList` you can add to it", "It does not compile, because the block has no `size`"],
   "answer": 1,
   "why": "In the block, `this` is a `MutableList`, so `size` is 1 after the first `add`. When the block ends, the list closes. A cast changes only the type that the compiler sees, and the list still refuses `add`."},
  {"q": "A class `PrintRequest` has six flat fields, and four of them have a usual value. What is the best way to make one in Kotlin?",
   "options": ["A DSL with `@DslMarker`", "A Java builder with `build()`", "A constructor with named and default arguments", "`buildMap` with the names of the fields"],
   "answer": 2,
   "why": "Named and default arguments are clear for flat data, and need no more classes. A DSL is worth its classes when the data has parts in parts.",
   "from": "pat-03"}
 ],
 "flashcards": [
  {"front": "What is `this` in a lambda of the type `A.() -> Unit`?", "back": "The `A`. You can call its functions with no name in front."},
  {"front": "Can you use a `(StringBuilder) -> Unit` where a `StringBuilder.() -> Unit` is necessary?", "back": "Yes. The two are a `Function1<StringBuilder, Unit>` on the JVM."},
  {"front": "In a DSL, where do you check a rule between two values?", "back": "In `build()`. Only there do you have all the values."},
  {"front": "Your block uses a name that its builder does not have, and there is no marker. What occurs?", "back": "Kotlin looks in the builder around it, and uses the name from there."},
  {"front": "What does `@DslMarker` change in a block?", "back": "Only the nearest builder with the marker is an implicit `this`. An outer one needs `this@label`."},
  {"front": "A DSL marker on a function: what does it do?", "back": "Nothing. Put it on the builder classes, on their superclass, or on the type of the block."},
  {"front": "How does Java end a block for a Kotlin `A.() -> Unit`?", "back": "With `return Unit.INSTANCE;`, because `Function1` gives an object back."}
 ],
 "terms": [
  {"term": "Receiver", "plain": "The object that gets a call: `sb` in `sb.append(x)`, or `this` in a class."},
  {"term": "Function type with a receiver", "plain": "A type such as `A.() -> B`. In the lambda, the `A` is `this`."},
  {"term": "DSL", "plain": "A domain-specific language: a small language for one job, here made from Kotlin functions."},
  {"term": "Type-safe builder", "plain": "Builder classes and functions with blocks. You write data as code, and the compiler checks it."},
  {"term": "Implicit receiver", "plain": "An object that gets a call when you write no object in front of it."},
  {"term": "@DslMarker", "plain": "An annotation for your own annotation. Builders with the same marker hide each other in a block."},
  {"term": "Labeled this", "plain": "`this@orderForm`: the receiver of the block that the function `orderForm` got."}
 ],
 "explain_back": {
  "prompt": "A colleague wrote `copies = 5` in the block of the customer. It compiled, and the shop printed 5 copies. Say in your own words why, and what `@DslMarker` changes.",
  "answer": "In the block of the customer, two builders can be `this`: the one of the section, and the one of the form around it. The line names no object, so Kotlin looks in the nearest builder first. That one has no `copies`. Then Kotlin looks in the form, finds `copies`, and changes it. With `@DslMarker`, the two classes have the same marker. Now only the nearest one is an implicit `this`, and the line is a compiler error. To change the form on purpose, you write `this@orderForm.copies = 5`. Each builder needs the marker, or the hole is open again."
 },
 "deeper": {
  "minutes": 6,
  "body": "In old code for DSLs, you can find a context receiver. It was an experiment: a function that works only in the block of a given object. Kotlin 1.6.20 had it behind the option `-Xcontext-receivers`, and not for production code. Kotlin 2.3.20 removed it. These two facts are from the Kotlin release notes.\n\n```java\n// Java has no twin: the object is always a parameter\nstatic void hello(Log log) { log.write(\"hi\"); }\n```\n\n```kotlin\ncontext(Log) fun hello() { write(\"hi\") }    // the old form\n```\n\nKotlin 2.4.21 refuses this line: `Context parameters must be named. Use '_' to declare an anonymous context parameter.` The old option also stops the build: `Experimental context receivers are superseded by context parameters.` The lesson on contracts and context parameters has the new form.\n\nThe new form and a receiver can meet in one block:\n\n```java\n// the nearest Java: two objects of one type, and you name the one that you want\nlaser1.beep();\nlaser2.beep();\n```\n\n```kotlin\nwith(Printer(\"laser-1\")) {\n    context(Printer(\"laser-2\")) {\n        beep()       // which printer?\n    }\n}\n```\n\nOn the test Mac, this is an error, and not a warning as the page on type-safe builders says: `uses an implicit receiver shadowed by a context parameter`. Write `this.beep()` for laser-1, or `contextOf<Printer>().beep()` for laser-2."
 },
 "sources": [
  {"title": "Type-safe builders (Kotlin documentation)", "url": "https://kotlinlang.org/docs/type-safe-builders.html"},
  {"title": "Function literals with receiver (Kotlin documentation)", "url": "https://kotlinlang.org/docs/lambdas.html"},
  {"title": "What's new in Kotlin 1.6.20: the prototype of context receivers", "url": "https://kotlinlang.org/docs/whatsnew1620.html"},
  {"title": "What's new in Kotlin 2.3.20: context receivers are removed", "url": "https://kotlinlang.org/docs/whatsnew2320.html"}
 ]
}

# the stage: the lesson in steps, at the top of the page (brief/gen/kt04_stage.py)
from kt04_stage import STAGE
L["stage"] = STAGE
save(L, 5)
