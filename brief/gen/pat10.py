"""Lesson pat-10, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/pat10.py

Each output and each compiler message in this lesson comes from a run or a compile of a lab demo on the test Mac
(Apple M2 Max, 12 cores, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21, Gradle with --offline). The runs are listed in
brief/retrofit/pat-10.md. The isometric scene is in brief/gen/iso/pat-10.js.
"""
import json, pathlib, re, sys, textwrap
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, sequence, flow, compare, figure, iso

UNIT = "l10"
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
def both(kind, label, *args):
    """The wide and the phone drawing of one figure of the kit."""
    return kind(label, *args, wide=True), kind(label, *args, wide=False)
def save(L, video_min=0.0):
    """Write the record, and print the time estimate: read time, boxes, task, questions, drill, video."""
    words = [len(re.sub(r"```.*?```", " ", s["body"], flags=re.S).split()) for s in L["sections"]]
    m = sum(words) / 130 + sum(s["try"]["minutes"] for s in L["sections"] if "try" in s) + 3 * len(L["lab"]["steps"]) + 5 + L["drill"]["minutes"] + video_min
    out = ROOT / f"content/lessons/{L['id']}.json"
    out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
    print(out, words, f"estimate {m:.0f} min, record says {L['minutes']}")

# ------------------------------------------------------------------ part 1 (the video is at this index)
S0 = """Give each job its own class, with one method for each kind of goods. Each kind of goods has one small method, `accept`, that calls the correct method of the job. This plan is Visitor.

An inspector comes to the shop. She has one checklist. At the milk she reads the date, and at the jam she reads the price label. She opens each box and starts again. The goods do not know what is on her list.

The breakfast box has three kinds: an `Item`, `Fresh` food with its days left, and a `Box`. The job is the price, and fresh food on its last day costs half:

""" + pair(jv("VisitorVsSwitch", "interface GoodsVisitor", "interface GoodsVisitor") + "\n\n" + jv("VisitorVsSwitch", "record Fresh(", "    }") + "\n\n" + jv("VisitorVsSwitch", "static final class Price", "        }") + "\n}",
              kt("VisitorVsSwitch", "interface GoodsVisitor", "}") + "\n\n" + kt("VisitorVsSwitch", "data class Fresh(", "}") + "\n\n" + kt("VisitorVsSwitch", "object Price", "visitBox") + "\n}") + """

Follow one call, `breakfast.accept(new Price())`. It chooses the code in two steps:

1. `accept` runs on the box. The box knows its own kind, so it calls `visitBox`.
2. `visitBox` runs on the price. It asks each thing in the box to accept the same visitor.

`accept` picks the kind, and the visitor is the job. So two types choose the code, the goods and the job. The name for that is double dispatch. A normal call looks at one type only, the object before the dot.

On """ + MACHINE + """, `VisitorVsSwitch` printed:

```text
breakfast box: 1060 cents (visitor) = 1060 cents (switch)
inspector found: [milk: last day]
```

The milk costs 120, and it has no day left, so it counts as 60. The second price in the line comes from a `switch`. Part 3 shows it.

Is a plain method `price()` in each class not simpler? Yes, for one job. But each month, the shop wants a new one: labels, weights, the check of the inspector. Part 2 compares the two plans.

Next action: run the box below, and then add a job."""
L0 = ("A sequence with three parties. The box accepts the price visitor, and it calls visitBox. The visitor asks the milk to accept it. The milk calls visitFresh. The visitor answers 60 for the milk, and 1060 for the box.")
PARTIES0 = [("The box", "stone"), (("Visitor: the price", "The price"), "sky"), ("The milk", "peach")]
ROWS0 = [("call", 0, 1, ("visitBox(this)", "visitBox")), ("call", 1, 2, ("accept(the price)", "accept")), ("call*", 2, 1, ("visitFresh(this)", "visitFresh")),
         ("reply", 1, 2, "60"), ("reply", 2, 1, "60"), ("reply", 1, 0, "1060")]
FIG0 = figure("The milk picks the method, and the visitor has the code", "One part of the call `breakfast.accept(new Price())`, from the top to the bottom.".replace("`", ""), *both(sequence, L0, PARTIES0, ROWS0),
              "From `VisitorVsSwitch` and its Kotlin twin on the test Mac. The box asks the bread, the jam and the tea in the same way.")

# ------------------------------------------------------------------ part 2
S1 = """Ask one question before you choose a plan: what will grow, the kinds of goods or the jobs?

Draw a table on paper. Each kind of goods is a row, and each job is a column. Each cell is a small piece of code: the price of fresh food, the label of a box. All the cells must be somewhere. The plans only cut the table in a different way.

- With a method in each class, a class has one row. A new kind is one new class. A new job opens each class.
- With a visitor, a class has one column. A new job is one new class. A new kind opens each visitor.

No plan of these two makes the two changes cheap. This is the expression problem.

How much does a new kind cost with a visitor? The shop starts to sell frozen peas. In `VisitorVsSwitch`, the new kind `Frozen` needs three changes: `accept` in `Frozen`, `visitFrozen` in the interface, and a method in the visitor `Price`. With four visitors, it is six changes. `javac` on the test Mac told it in steps. First:

```text
error: cannot find symbol
  symbol:   method visitFrozen(Frozen)
```

After that change:

```text
error: Price is not abstract and does not override abstract method visitFrozen(Frozen) in GoodsVisitor
```

The JDK has the same problem. An annotation processor gets an `ElementVisitor`, and the language of Java gets new kinds of elements. The documentation has a method for that case, `visitUnknown`. An old visitor that meets a new kind throws an `UnknownElementException` by default. Not measured on the test Mac. Source: the Java SE 25 API.

So which side does the shop expect to grow? The three kinds are old, and a new job comes each month. The jobs grow, so a plan that cuts by job is correct. Part 3 has a lighter one.

Next action: do the box below, and count your changes."""
L1 = ("Two tables with the same cells. The rows are the kinds of goods: item, fresh and box. The columns are the jobs: price, check, label, and a new job, weight. Left, with methods in the goods, each class is a row, so the new job changes three classes. Right, with visitors, each class is a column, so the new job is one new class.")
def table(by_job):
    JOBS, KINDS, x0, cw, rh = ("price", "check", "label", "weight"), ("Item", "Fresh", "Box"), 56, 66, 38
    def draw(s, x, y):
        for c, n in enumerate(JOBS):
            s.text(x + x0 + c * cw + cw / 2, y + 14, n, "cap")
        for r, n in enumerate(KINDS):
            s.text(x, y + 24 + r * rh + 23, n, "lbl", "start")
        if by_job:
            for c in range(4):
                s.rect(x + x0 + c * cw + 3, y + 24, cw - 6, 3 * rh - 4, "card " + ("acc" if c == 3 else "sky"))
            for r in range(3):
                s.text(x + x0 + 3.5 * cw, y + 24 + r * rh + 22, "new", "cap on-acc")
        else:
            for r in range(3):
                s.rect(x + x0 + 3, y + 24 + r * rh, 4 * cw - 6, rh - 6, "card peach")
                s.text(x + x0 + 3.5 * cw, y + 24 + r * rh + 21, "new", "cap")
        s.text(x + 160, y + 162, ("The new job changes 3 classes", "The new job is 1 new class")[by_job], "lbl")
    return draw
FIG1 = figure("A visitor cuts the table by job, so a new job is one new class", "Each card is one class. The rows are the kinds of goods, and the columns are the jobs.", *both(compare, L1, 168, ("A method in each class", table(False)), ("A visitor for each job", table(True))),
              "A new kind of goods is a new row. Then the left plan has 1 new class, and the right plan changes each visitor.")

# ------------------------------------------------------------------ part 3
S2 = """If the kinds are yours and the list is closed, write each job as one function with a `switch`. You need no visitor and no `accept`.

The goods are a sealed type, so the compiler knows each kind. The job of the price is now:

""" + pair(jv("VisitorVsSwitch", "static long price(", "};") + "\n}", kt("VisitorVsSwitch", "private fun price(", "is Box ->") + "\n}") + """

The check of the inspector is one more function, `inspect`, in the same form. No class of the goods changes for it. This is the good side of a visitor, with less code.

What happens with the frozen peas now? The two functions have no `default`, so the build gives one error for each:

```text
javac:   the switch expression does not cover all possible input values
kotlinc: 'when' expression must be exhaustive. Add the 'is Frozen' branch or an 'else' branch.
```

A new kind still costs one change for each job. But now the list comes from the compiler, and the interface and `accept` are gone.

The authors of pattern matching in Java wrote about this in their design notes. With strong pattern matching, "the Visitor pattern is almost completely unnecessary".

The word "almost" is important. Use a visitor in two cases:

- A library gives you one, such as `ElementVisitor` in the JDK.
- The list of kinds is open: other teams add kinds in code that you do not compile.

A pattern in Java can also look into a pattern. `case Gift(Fresh f, var paper)` is a gift with fresh food in it. Kotlin says the same with a guard: `is Gift if g.inside is FreshFood`.

Here is one trap. Put the narrow case first. In Java, the other order does not compile: `this case label is dominated by a preceding case label`. Kotlin 2.4.21 compiled it with no message, and the milk cost 270 and not 120.

Next action: run the box below, and then exchange the two cases."""

# ------------------------------------------------------------------ part 4
S3 = """Give the reader of a list one item at a time, and get the next page only when the reader needs it. This plan is Iterator.

The program of the warehouse sends its stock in pages. Each page has some items and a cursor: the number of the next page, or `null` on the last one. With all pages in one list, the first item waits for the last page. An iterator hides the pages, and the reader sees only items.

In Java, you write the memory of the iterator by hand. In Kotlin, you write a loop in `sequence`, and the compiler makes the memory:

""" + pair(jv("PagingDemoJava", "@Override public boolean hasNext", "return current.hasNext();") + "\n}", kt("PagingDemo", "fun stock(", "    }") + "\n}") + """

`yieldAll` gives the items to the reader and then pauses. The loop continues when the reader asks for one more item.

The warehouse has three pages: two items, an empty page, and the tea. On the test Mac, `PagingDemo` printed this for the first two items:

```text
  warehouse: sending page 0
first two: [rye bread, jam]
```

For two items, the warehouse sent one page. For the full list, it sent three.

Look at the `while` in `hasNext`. Is an `if` not sufficient? With an `if`, the demo in Java printed `all: [rye bread, jam]`. The tea was gone, and there was no error. The iterator got the empty page, found nothing, and said "no more items". With a `while`, it asks for pages until it finds an item or the cursor is `null`.

In Kotlin, you cannot make this error. An empty page gives nothing to `yieldAll`, and the loop goes on.

Do you want a `for` loop over your own type? Then make it an `Iterable` with a method that gives a new iterator. Part 5 shows why it must be a new one.

Next action: run the box below, and ask for a third item."""
L3 = ("A sequence with three parties. Your loop asks the iterator for a third item. The iterator gets page 1 from the warehouse, and it is empty. So the iterator gets page 2, and it has the tea. The iterator gives the tea to the loop.")
PARTIES3 = [(("Your loop", "Loop"), "sky"), ("Iterator", "butter"), ("Warehouse", "lilac")]
ROWS3 = [("call", 0, 1, ("a third item?", "item 3?")), ("call", 1, 2, "page 1"), ("reply", 2, 1, "empty"), ("call*", 1, 2, "page 2"), ("reply", 2, 1, "tea"), ("reply", 1, 0, "tea")]
FIG3 = figure("The iterator sees an empty page and asks for one more", "The loop has the bread and the jam of page 0. Now it wants a third item.", *both(sequence, L3, PARTIES3, ROWS3),
              "From `PagingDemo` with `take(3)`, and from its Java twin, on the test Mac. With an `if` in `hasNext`, the walk ends after the empty page.")

# ------------------------------------------------------------------ part 5
S4 = """Expect each walk to do all the work again. And do not put the close of a connection in a walk, because a walk can stop early.

How many pages does the warehouse send, if you count the items two times? `StoppedWalkDemo` walks two times over one sequence. On the test Mac, the demo had these two lines in it:

```text
count: 3, pages sent: 3
a second walk, pages sent: 6
```

The sequence keeps no item. Each walk starts at page 0, so it is cold. If you need the items two times, keep them with `toList()`.

Now think of a connection to the warehouse. The sequence opens it, and a `finally` closes it:

""" + pair(jv("StoppedWalkDemo", "if (open && !current", "if (open && !current"), kt("StoppedWalkDemo", "private val shelf = sequence", "connection: closed") + "\n    }\n}") + """

Java has no `sequence`, so there the iterator closes the connection when no item is left. After a full walk, the two languages print `connection: closed`. Then the demo reads only the first item:

```text
  connection: open
first: rye bread
```

There is no third line. The connection stays open. The reader took one item and left, so the code after that item did not run, and the `finally` did not run. The documentation of Kotlin says it too: "`finally` blocks may be left unexecuted".

So give the connection to somebody who always gets to the end of a block: the caller. The caller opens it with `use` in Kotlin, or with `try (...)` in Java. Then it is closed for one item and for all:

""" + pair(jv("StoppedWalkDemo", "try (Connection", "take(") + "\n}", kt("StoppedWalkDemo", "Connection().use", "println(") + "\n}") + """

Next action: run the box below, and find the walk with no `closed` line."""
L4 = ("The stages of one walk. First, open the connection. Second, get page 0. Third, the reader takes one item and leaves. Last, close the connection: the walk never gets there.")
STEPS4 = [("Open", "the connection", "sky"), ("Get page 0", "rye bread, jam", "lilac"), ("Give one item", "then it stops", "peach"), (("Close", "Close the connection"), "never runs", "acc")]
def stopped(label, steps, wide=True):
    """A flow, but the walk does not get to the last stage: a stop bar takes the place of the last arrow."""
    n = len(steps)
    s, w = (Svg(700, 72, label), (680 - 34 * (n - 1)) / n) if wide else (Svg(340, n * 78 - 14, label), 320)
    for i, (t, sub, hue) in enumerate(steps):
        t = t if isinstance(t, str) else t[0 if wide else 1]
        x, y = (10 + i * (w + 34), 8) if wide else (10, 4 + i * 78)
        s.card(x, y, w, 56 if wide else 52, t, hue, sub=sub)
        if i == n - 1:
            s.line(*((x - 17, 20, x - 17, 52) if wide else (154, y - 13, 186, y - 13)))
        elif i:
            s.line(*((x - 30, 36, x - 6, 36) if wide else (170, y - 22, 170, y - 5)), "ln", True)
    return s.svg()
FIG4 = figure("The reader leaves after one item, so the walk never closes the connection", "One walk that stops early.", *both(stopped, L4, STEPS4),
              "From `StoppedWalkDemo` and its Kotlin twin on the test Mac. The bar shows where the walk stops. A full walk gets to the last stage.")

# ------------------------------------------------------------------ part 6
S5 = """Take a copy of the state before a change, and you can put the old state back. The copy is a memento.

The owner wants a new front shelf for the autumn sale. First, she takes a photo. If the new shelf is ugly, she makes it like the photo again.

The lesson on Observer and Command has a different undo: each command knows its opposite. But what is the opposite of "arrange the full shelf again"? Nobody can write that. A photo works for each change.

The shelf makes the photo and reads it. The caller only keeps it:

""" + pair(jv("MementoDemo", "Memento save()", "}") + "\n" + jv("MementoDemo", "void restore(", "        }"), kt("MementoDemo", "fun save()", "fun save()") + "\n" + kt("MementoDemo", "fun restore(", "    }")) + """

The type `Memento` is empty for the caller. The record `Photo` behind it is private, so no other code can read the photo or change it. `MementoDemo` printed:

```text
changed:  [rye bread, jam] sign=Autumn sale
restored: [rye bread] sign=
```

What happens if `save` keeps the list of the shelf, and not a copy? On the test Mac, the last line was then:

```text
restored: [] sign=
```

The shelf is empty. That is worse than no undo. The photo and the shelf had one list. `restore` clears the shelf first, and that also clears the photo. Then it copies nothing from it.

So copy two times: on `save`, and on `restore`. With the second copy, you can use the same photo again.

Two more points:

- Keep a limit. Each photo uses memory, so the history in the lab keeps only the newest ones.
- If the state is an immutable record, you need no copy. The old record is the photo, and a list of old records is the history.

Next action: run the box below, and then take the copy away."""
L5 = ("The shelf and its photo after the jam came. Left, save made a copy: the list of the shelf has bread and jam, and the list of the photo has only bread. Restore gives bread. Right, the shelf and the photo have one list. Restore clears it, so the result is an empty shelf.")
def photo(shared):
    def draw(s, x, y):
        for c, (n, hue) in enumerate((("Shelf", "sky"), ("Photo", "butter"))):
            s.card(x + c * 170, y, 150, 34, n, hue)
            if not shared:
                s.line(x + 75 + c * 170, y + 40, x + 75 + c * 170, y + 64, "ln", True)
                s.card(x + c * 170, y + 72, 150, 34, ("bread, jam", "bread")[c], "lilac")
            else:
                s.line(x + 75 + c * 170, y + 40, x + 75 + c * 170, y + 64, "ln", True)
        if shared:
            s.card(x, y + 72, 320, 34, "one list: bread, jam", "lilac")
        s.line(x + 160, y + 112, x + 160, y + 136, "ln", True)
        s.text(x + 170, y + 129, "restore", "cap", "start")
        s.card(x + 60, y + 144, 200, 34, ("The shelf has bread", "The shelf is empty")[shared], ("mint", "acc")[shared])
    return draw
FIG5 = figure("If the photo shares the list, restore gives an empty shelf", "The lists after somebody put jam on the shelf, and the shelf after `restore`.".replace("`", ""), *both(compare, L5, 182, ("The photo has a copy", photo(False)), ("The photo has the same list", photo(True))),
              "From `MementoDemo` and its Kotlin twin on the test Mac, with the copy in `save` and without it.")

# ------------------------------------------------------------------ part 7
S6 = """Put one object between the parts that react to each other, and let it have the rules: who must hear what. This plan is Mediator.

A bike rider, a van, the counter and the stock room bring an order to the customer. When a parcel is too heavy, the bike calls the van. When a parcel is ready, the stock room calls the bike and the counter. If each part calls each other part, four parts have six lines between them, and a fifth part adds four more.

The shop has a dispatcher with a telephone. Each part knows only her. She knows the rules:

""" + pair(jv("DispatcherDemo", "dispatcher.on(\"packed\", new Bike", "dispatcher.on(\"too heavy\""), kt("DispatcherDemo", "dispatcher.on(\"packed\", Bike", "dispatcher.on(\"too heavy\"")) + """

The bike has a parcel of 30 kg. It sends the message "too heavy", and it names no van. On the test Mac, `DispatcherDemo` printed:

```text
stock room says: packed
bike says: too heavy
  van: comes for the parcel
  counter: sends a text to the customer
```

A new rule is one new line at the dispatcher. The customer must also hear it when the van comes? Add `on("too heavy", counter)`. The bike and the van stay the same.

Is this not Observer? The code is almost the same: a map from a message to the listeners. The difference is the purpose. In Observer, one subject tells its own news, and it does not care who listens. A mediator is between many parts, and the rules between them are its work.

A mediator has one danger. It is so easy to add "only one small calculation" to it. Then it knows the prices, the routes and the addresses, and each change of the shop is a change there. So let the mediator send messages. The work stays in the part that knows it: the bike knows its limit of 10 kg.

Next action: run the box below, and then make the parcel lighter."""
ISO6 = iso("pat-10", "dispatcher")   # the scene is in brief/gen/iso/pat-10.js
FIG6 = figure("The dispatcher is between the parts, so the bike does not know the van", "A parcel of 30 kg. A dotted line means: this part knows only the dispatcher.", ISO6["svg"], ISO6["phone"],
              "From `DispatcherDemo` and its Kotlin twin on the test Mac. The stock room and the counter also have a line to the dispatcher only.", legend=ISO6["legend"])

# ------------------------------------------------------------------ the record
DJ = """static Iterator<String> stock(Function<Integer, StockPage> fetch) {
    return new Iterator<>() {
        private Iterator<String> current = Collections.emptyIterator();
        private Integer cursor = 0;                              // null = no more pages

        @Override public boolean hasNext() {
            while (!current.hasNext() && cursor != null) {       // while, not if: skip empty pages
                StockPage page = fetch.apply(cursor);
                current = page.items().iterator();
                cursor = page.next();
            }
            return current.hasNext();
        }

        @Override public String next() {
            if (!hasNext()) throw new NoSuchElementException();
            return current.next();
        }
    };
}"""
DK = """fun stock(fetch: (Int) -> StockPage): Sequence<String> = sequence {
    var cursor: Int? = 0                                         // the only memory that you write
    while (cursor != null) {
        val page = fetch(cursor)
        yieldAll(page.items)                                     // an empty page gives nothing
        cursor = page.next
    }
}"""
from pat10_uml import visitor as _visitor, iterator as _iterator, memento as _memento, mediator as _mediator
UML0 = {"title": "The goods pick the method, and each job implements the visitor",
        "lead": "The roles of Visitor in VisitorVsSwitch, as a UML class diagram.",
        "svg": _visitor(True), "phone": _visitor(False),
        "caption": "A dashed line with a hollow triangle means: implements. A dashed open arrow means: depends. GoodsVisitor has one method for each kind of goods, so a new kind changes each visitor."}

UML3 = {"title": "The reader knows the interface, and the iterator knows the pages",
        "lead": "The roles of Iterator in PagingDemoJava, as a UML class diagram.",
        "svg": _iterator(True), "phone": _iterator(False),
        "caption": "A dashed line with a hollow triangle means: implements. An open arrow means: uses. The reader calls only hasNext and next, and it never sees a StockPage."}

UML5 = {"title": "Only the shelf can read the photo",
        "lead": "The roles of Memento in MementoDemo, as a UML class diagram.",
        "svg": _memento(True), "phone": _memento(False),
        "caption": "A hollow diamond means: keeps a reference. A dashed line with a hollow triangle means: implements. The caller holds an empty Memento, and the private Photo has the copy."}

UML6 = {"title": "Each part knows only the dispatcher",
        "lead": "The roles of Mediator in DispatcherDemo, as a UML class diagram.",
        "svg": _mediator(True), "phone": _mediator(False),
        "caption": "An open arrow means: uses. A hollow diamond means: keeps a reference. The routes are in the Dispatcher, so a new rule changes no part."}

L = {
 "id": "pat-10", "format": 2,
 "title": "Visitor, Iterator, Mediator and Memento",
 "minutes": 75,
 "goal": "By the end, you can choose between a visitor and a sealed `switch`, and write an iterator over pages. You can also put an old state back from a copy, and let parts of a program talk through one mediator.",
 "before": [{"id": "pat-06", "idea": "In a composite, a box has the same type as one item, and it asks its contents."},
            {"id": "pat-09", "idea": "With no `default`, a `switch` over a sealed type stops the build for each new subtype."},
            {"id": "pat-08", "idea": "A subject tells its listeners about an event, and a command can know its opposite."}],
 "warmup": {
  "q": "A shelf has rye bread. `save()` puts the list of the shelf into a photo, with no copy. Then somebody adds jam, and `restore()` clears the shelf and copies the list of the photo back. What is on the shelf?",
  "options": ["Rye bread", "Rye bread and jam", "Nothing", "The program stops with an exception"],
  "answer": 2,
  "why": "`MementoDemo` printed `restored: [] sign=` after we took the copy away. The photo and the shelf have one list. `restore` clears the shelf, and that clears the photo too, so it copies an empty list. Part 6 shows the picture."
 },
 "sections": [
  {"h": "The goods pick the method, and the visitor has the code", "body": S0, "uml": UML0, "figure": FIG0,
   "try": {"title": "Write a second visitor", "minutes": 5,
    "steps": ["Write the price of the box: bread 250, jam 300, tea 450, and milk 120 on its last day. Then run the command.",
              "Add a visitor that counts the things: copy `Price`, name it `Count`, and let `visitItem` and `visitFresh` give 1. In Java, write `1L`. In Kotlin, write `1L` too.",
              "In `main`, print `breakfast.accept(new Count())`, or `breakfast.accept(Count)` in Kotlin. Run, and then undo the change."],
    "code": demo("VisitorVsSwitch", "VisitorVsSwitch"),
    "expect": "The first run prints 1060 cents two times, and `inspector found: [milk: last day]`. The new visitor prints 4. You changed no class of the goods."}},
  {"h": "A new job is cheap, or a new kind is cheap", "body": S1, "figure": FIG1,
   "refs": [{"title": "ElementVisitor (Java SE 25 API)", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.compiler/javax/lang/model/element/ElementVisitor.html", "kind": "docs"}],
   "try": {"title": "Sell frozen peas", "minutes": 6,
    "steps": ["Copy the record `Item`, and name the copy `Frozen`. Let its `accept` call `v.visitFrozen(this)`. In Java, add `Frozen` after `permits`.",
              "Run the command of the box, and change only what the first error asks for. Run again until no error is left.",
              "Count the places that you changed for the visitor, and the places for the two functions. Then undo the change."],
    "code": demo("VisitorVsSwitch", "VisitorVsSwitch"),
    "expect": "The visitor costs three places: `accept`, the interface, and `Price`. The functions cost two: one case in `price` and one in `inspect`. `javac` shows the errors in three rounds. Kotlin shows the missing method and the two functions in one list."}},
  {"h": "A sealed switch does the job with no visitor", "body": S2,
   "no_figure": "The part compares two pieces of code for the same job, and the code block shows the new one. The table of part 2 already shows the cost of a new job and of a new kind.",
   "refs": [{"title": "Pattern matching for Java (design notes)", "url": "https://raw.githubusercontent.com/openjdk/amber-docs/master/site/design-notes/patterns/pattern-matching-for-java.md", "kind": "read"}],
   "try": {"title": "Exchange two cases", "minutes": 4,
    "steps": ["Run the command of the box. Find the line of the milk, and say why its paper is free.",
              "In `price`, put the case of each `Gift` before the case of a gift with fresh food. Run again.",
              "Undo the change."],
    "code": demo("GoodsJobsDemo", "GoodsJobsDemo"),
    "expect": "First, `milk (2 days left) in blue paper: 120 cents, things: 1`. After the change, Java does not compile: `this case label is dominated by a preceding case label`. Kotlin compiles, and the milk costs 270 cents."}},
  {"h": "An iterator gets a page only when you need it", "body": S3, "uml": UML3, "figure": FIG3,
   "refs": [{"title": "Sequences (Kotlin documentation)", "url": "https://kotlinlang.org/docs/sequences.html", "kind": "docs"}],
   "try": {"title": "Count the pages", "minutes": 4,
    "steps": ["Write how many lines with `warehouse:` you expect for the first two items. Then run the command of the box.",
              "Ask for three items: change `take(2)` to `take(3)`. In Java, change the 2 in `take(stock(fetchPage), 2)` to 3. Run again.",
              "In Java, change the `while` in `hasNext` to `if`, and run. Then undo the changes."],
    "code": demo("PagingDemoJava", "PagingDemo", "kotlin"),
    "expect": "One page for two items, and three pages for three items, because the tea is behind the empty page. The line still says `first two:`. With the `if`, Java prints `all: [rye bread, jam]`, and the tea is gone."}},
  {"h": "Each walk starts again, and a walk can stop early", "body": S4, "figure": FIG4,
   "refs": [{"title": "iterator (Kotlin API)", "url": "https://kotlinlang.org/api/core/kotlin-stdlib/kotlin.sequences/iterator.html", "kind": "docs"}],
   "try": {"title": "Find the open connection", "minutes": 4,
    "steps": ["Run the command of the box. Count the lines with `open` and the lines with `closed`.",
              "In Kotlin, change `shelf.first()` to `shelf.take(3).toList()`. In Java, delete the `break`.",
              "Write the number of `closed` lines that you expect, and run. Then undo the change."],
    "code": demo("StoppedWalkDemo", "StoppedWalkDemo", "kotlin"),
    "expect": "Four times `open`, and three times `closed`: the walk for the first item has none. After the change, Java has four and four. In Kotlin, it is still four and three. `take(3)` stops after the tea, and it never asks if there is a fourth item."}},
  {"h": "A memento is a copy, and a shared list is none", "body": S5, "uml": UML5, "figure": FIG5,
   "try": {"title": "Let the photo share the list", "minutes": 3,
    "steps": ["Run the command of the box, and read the two lines.",
              "In `save`, write `items` in place of `List.copyOf(items)`. In Kotlin, write it in place of `items.toList()`.",
              "Write the last line that you expect, and run. Then undo the change."],
    "code": demo("MementoDemo", "MementoDemo"),
    "expect": "First `restored: [rye bread] sign=`. With the shared list, `restored: [] sign=`: no bread, no jam."}},
  {"h": "One dispatcher knows who must hear what", "body": S6, "uml": UML6, "figure": FIG6,
   "try": {"title": "Change a rule, and no part", "minutes": 4,
    "steps": ["Run the command of the box, and follow the messages.",
              "Add `dispatcher.on(\"too heavy\", counter)` after the last rule, with a semicolon in Java. Write the new last line that you expect, and run.",
              "Change the 30 of the bike to 5. Write the lines that you expect, and run. Then undo the changes."],
    "code": demo("DispatcherDemo", "DispatcherDemo"),
    "expect": "With the new rule, the counter sends two texts: one for `too heavy`, and one for `packed`. With 5 kg, the bike rides, and nobody says `too heavy`. You changed no class."}}
 ],
 "analogy": "Picture the shop on one day. An inspector comes in with her checklist. At each thing on the shelf she does a different check. That is a visitor.\n\nShe walks along the shelf, one thing at a time, and she does not ask how the shelf is built. That is an iterator.\n\nBefore the autumn sale, the owner takes a photo of the shelf. That is a memento. At the desk, a dispatcher has a telephone, and all the couriers call only her. That is a mediator.\n\nThe picture breaks at the photo. A photo on paper does not change when somebody takes the jam away. A photo in a program does, if it shares the list of the shelf.",
 "in_your_world": "Look for a class in your code whose name ends in `Visitor`. Does your team own all the types that it visits, and are they sealed? Then write one of the visitors as a function with a `switch`, and compare the two.\n\nThen look for a method that returns a lazy `Sequence` or a `Stream` and opens a file or a connection in it. Ask who closes it when the caller reads one item only.",
 "mistake": "The usual mistake is a copy that is not a full copy. `List.copyOf` copies the list, and not the things in it. If a thing in the list can change, the photo changes with it.\n\nPut only immutable things into the state: records in Java, and data classes with `val` in Kotlin. Then a copy of the list is sufficient.",
 "compare": {
  "title": "A gift with fresh food in it",
  "java": {"title": "GoodsJobsDemo.java", "src": jv("GoodsJobsDemo", "static long price(", "};") + "\n}"},
  "kotlin": {"title": "GoodsJobsDemo.kt", "src": kt("GoodsJobsDemo", "private fun price(", "is Gift ->") + "\n}"},
  "note": "The two functions gave the same prices. The paper for fresh food is free, and other paper costs 1.50.\n\nA pattern in Java can have a pattern in it: `Gift(Fresh f, var paper)` tests the thing in the gift and gives it a name. Kotlin tests the type with `is`, and the guard after `if` has the second test.\n\nThe order of the cases is safe in Java, because the compiler finds a case that nothing can get to. Kotlin 2.4.21 gave no message for the same error."
 },
 "worked": {
  "title": "Gift paper, with no visitor",
  "steps": [
   {"say": "The shop starts to sell gifts: other goods with paper around them. The goods are sealed, and each job is a function. Start with the new kind only. Before you read on, write how many errors you expect with the two jobs `price` and `label`.",
    "code": jv("GoodsJobsDemo", "sealed interface Goods", "sealed interface Goods") + "\n" + jv("GoodsJobsDemo", "record Gift(", "record Gift("), "lang": "java",
    "alt_code": kt("GoodsJobsDemo", "private sealed interface ShopGoods", "private sealed interface ShopGoods") + "\n" + kt("GoodsJobsDemo", "private data class Gift(", "private data class Gift("), "alt_lang": "kotlin"},
   {"say": "Two, one for each function. With a visitor, you also change the interface and write `accept`.",
    "code": "GoodsJobsDemo.java:14: error: the switch expression does not cover all possible input values\nGoodsJobsDemo.java:23: error: the switch expression does not cover all possible input values\n2 errors", "lang": "text"},
   {"say": "Write the branches. A gift asks the thing in it for the price, and adds 1.50 for the paper. For fresh food, the paper is free, and this case comes first.",
    "code": jv("GoodsJobsDemo", "case Gift(Fresh f", "case Gift(var inside") + "\n\n" + jv("GoodsJobsDemo", "case Gift(var inside, var paper) -> label", "case Gift(var inside, var paper) -> label"), "lang": "java",
    "alt_code": kt("GoodsJobsDemo", "is Gift if", "is Gift ->") + "\n\n" + kt("GoodsJobsDemo", "is Gift -> \"", "is Gift -> \""), "alt_lang": "kotlin"},
   {"say": "A new job touches no type. Run `./gradlew :patterns:demo -Pmain=workbench.patterns.l10.GoodsJobsDemo`. The last line was `box of 2: 570 cents, things: 2`.",
    "code": jv("GoodsJobsDemo", "static int count(", "};") + "\n}", "lang": "java",
    "alt_code": kt("GoodsJobsDemo", "private fun count(", "is Gift ->") + "\n}", "alt_lang": "kotlin"}
  ]
 },
 "lab": {
  "title": "Pages from the warehouse, and a shelf with undo",
  "minutes": 15,
  "files": ["labs/patterns/src/main/kotlin/workbench/patterns/l10/Paging.kt", "labs/patterns/src/main/kotlin/workbench/patterns/l10/ShelfLayout.kt"],
  "run": "./gradlew :patterns:test --tests 'workbench.patterns.l10.*'",
  "steps": [
   "Run the tests from the `labs` folder. All nine fail.",
   "In `Paging.kt`, write `pagedSequence` with `sequence`: start at cursor 0, and follow `next` until it is `null`. Four tests pass.",
   "In `ShelfLayout`, write a private data class for the photo. Write `save` and `restore` with it, and copy the slots in each one. Seven tests pass.",
   "In `ShelfHistory`, keep the photos in an `ArrayDeque`. Write `checkpoint`, `undo` and `size`.",
   "Run the tests until all nine pass."
  ],
  "hints": [
   "A normal `while` loop and `yieldAll(page.items)` are sufficient. An empty page gives nothing, and the loop goes on.",
   "After `require(m is Photo) { \"...\" }`, Kotlin knows that `m` is a `Photo`. A private class can implement a public interface.",
   "`removeFirst()` drops the oldest photo, and `removeLastOrNull()` gives the newest one, or `null`."
  ],
  "done_when": "All nine tests in `IteratorMementoTest` pass."
 },
 "drill": {
  "title": "An iterator over pages, from memory",
  "minutes": 6,
  "prompt": "Close this page. Write an iterator over pages in Java. A page has `items` and `next`, and `next` is `null` on the last page. It must skip an empty page, and it must get no page before `hasNext`. Then write the same with `sequence` in Kotlin.",
  "answer": {"lang": "java", "src": DJ, "alt": {"lang": "kotlin", "src": DK}}
 },
 "recap": [
  "In a visitor, `accept` picks the kind of goods, and the visitor is the job.",
  "Ask what grows. A visitor makes a new job cheap and a new kind expensive, and methods in the classes do the opposite.",
  "For a closed list of kinds, one function with a `switch` does the job of a visitor, with no `accept`.",
  "An iterator gets a page when the reader needs it. Use `while` in `hasNext`, so that an empty page is not the end.",
  "Each walk over a sequence starts again and can stop early. Let the caller open and close the connection.",
  "A memento is a copy of the state, and a mediator is one object with the rules between many parts."
 ],
 "quiz": [
  {"q": "Your team owns a sealed type with four kinds of goods. Each month you add a job: price, label, weight, tax. A new kind comes one time in two years. Which plan has the least code?",
   "options": ["A visitor with `accept` in each of the four kinds", "One function for each job, with a `switch` over the kinds", "One method for each job in each of the four kinds", "One long list of `instanceof` tests with an `else`"],
   "answer": 1,
   "why": "The jobs grow, so each job must be one piece. A visitor does that too, but it needs the interface and four `accept` methods. With an `else`, the compiler cannot tell you about a new kind."},
  {"q": "An iterator in Java has `if (!current.hasNext() && cursor != null)` in `hasNext`. The pages are tea and jam, then an empty page, then bread. What does a full walk give?",
   "options": ["Tea, jam and bread", "Tea, jam, and then an exception", "Only the bread", "Tea and jam"],
   "answer": 3,
   "why": "After the jam, `hasNext` gets one page, and it is empty, so the answer is false. The walk ends with no error, and nobody sees the bread. A `while` asks for the next page. The demo lost the tea in the same way."},
  {"q": "A function returns `sequence { ... }` that opens a file, gives its lines, and closes the file in a `finally`. The caller takes `first()`. What happens to the file?",
   "options": ["It stays open", "`finally` closes it after the first line", "`first()` closes it, because the walk is done", "The file never opens, because a sequence is lazy"],
   "answer": 0,
   "why": "The reader leaves after one line, and the code after that line never runs. `StoppedWalkDemo` shows `open` with no `closed`. Let the caller open the file with `use`, and give the sequence the open file."},
  {"q": "A dispatcher class routes messages between four parts. Today, it also calculates the delivery price and checks addresses. What do you do?",
   "options": ["Split it into four dispatchers, one for each part", "Let the parts call each other again", "Move the price and the check to the parts that know them", "Make it a singleton, so that only one exists"],
   "answer": 2,
   "why": "A mediator has the rules about who hears what. When it also does the work, each change of the shop is a change there. Move the work out, and keep the routes."},
  {"q": "The shop has undo for \"add 12 loaves\", with a command that takes 12 loaves away. Now it needs undo for \"arrange the shelf by color\". What works for the two?",
   "options": ["A command with its opposite for each action", "A copy of the shelf before each action", "An observer that writes down each action", "A `StateFlow` with the shelf in it"],
   "answer": 1,
   "why": "\"Arrange by color\" has no simple opposite: the old order is gone. A copy from before the action has it. A `StateFlow` keeps only the latest value, and a list of actions does not tell you the old order.",
   "from": "pat-08"}
 ],
 "flashcards": [
  {"front": "Visitor: who picks the kind, and who has the code of the job?", "back": "`accept` in the goods picks the kind. The visitor has the code, with one method for each kind."},
  {"front": "What is the expression problem?", "back": "Kinds are rows and jobs are columns. A plan makes a new row cheap or a new column cheap, and not the two."},
  {"front": "When do you still need a visitor?", "back": "When a library gives you one, or when other teams add kinds in code that you do not compile."},
  {"front": "Why `while` and not `if` in `hasNext` of an iterator over pages?", "back": "An empty page is not the end. With `if`, the walk stops there, and the items after it are lost."},
  {"front": "You call `count()` and then `first()` on a sequence. What runs two times?", "back": "The full start of the walk. A sequence keeps no item. Keep the items with `toList()`."},
  {"front": "When does a `finally` in `sequence` not run?", "back": "When the reader stops early. Let the caller open and close the connection."},
  {"front": "Why copy the list in `save` and again in `restore`?", "back": "The first copy keeps later changes out of the photo. The second one lets you use the photo again."}
 ],
 "terms": [
  {"term": "Visitor", "plain": "A class for one job, with one method for each kind of thing."},
  {"term": "Double dispatch", "plain": "Two types choose the code: the kind of the thing, and the job."},
  {"term": "Expression problem", "plain": "One plan makes new kinds cheap, and the other makes new jobs cheap."},
  {"term": "Iterator", "plain": "An object that gives the items of a list one at a time."},
  {"term": "Cold sequence", "plain": "A sequence that does all its work again for each walk."},
  {"term": "Memento", "plain": "A copy of the state of an object, which only that object can read."},
  {"term": "Mediator", "plain": "One object with the rules of who must hear what. The parts do not know each other."}
 ],
 "explain_back": {
  "prompt": "A colleague wants a visitor for the sealed goods of the shop, \"so that we can add jobs and not touch the classes\". Say what you do, and when you agree with the colleague.",
  "answer": "The goods are sealed and they are ours, so one function with a `switch` is sufficient for each job. It touches no class, and the compiler tells us when a function forgets a kind. A visitor has the same cost for a new kind, and it needs an interface and `accept` in each class too. I agree if the list of kinds is open, for example when other teams add kinds in code that we do not compile. I also agree if a library gives us the visitor, such as `ElementVisitor`."
 },
 "deeper": {
  "minutes": 6,
  "body": "Can a `sequence` wait for the network? No. Its block can pause only with `yield` and `yieldAll`. A call of `delay` in it gave this error with Kotlin 2.4.21: `Restricted suspending functions can invoke member or extension suspending functions only on their restricted coroutine scope.` If each page comes over the network, use `flow` and `emit`. A flow is cold too. The lesson *Flow basics: cold streams and operators* has the details.\n\nAn iterator can also take an item away. Run `./gradlew :patterns:demo -Pmain=workbench.patterns.l10.RemoveInWalkDemo`, or `RemoveInWalkDemoKt`. On the test Mac, `walk.remove()` took the tea out of the list, and the walk went on. With `second.remove(item)` in a `for` loop, the next turn threw a `ConcurrentModificationException`. The iterator knows about its own change, and not about yours.\n\nA memento in memory is gone when the program stops. If you write it to a disk, its form is a promise: a later version of the program must read it. So put a version number in it from the start."
 },
 "sources": [
  {"title": "Pattern matching for Java (design notes)", "url": "https://raw.githubusercontent.com/openjdk/amber-docs/master/site/design-notes/patterns/pattern-matching-for-java.md"},
  {"title": "ElementVisitor (Java SE 25 API)", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.compiler/javax/lang/model/element/ElementVisitor.html"},
  {"title": "Sequences (Kotlin documentation)", "url": "https://kotlinlang.org/docs/sequences.html"},
  {"title": "iterator (Kotlin API)", "url": "https://kotlinlang.org/api/core/kotlin-stdlib/kotlin.sequences/iterator.html"}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/pat10_stage.py)
from pat10_stage import STAGE
L["stage"] = STAGE
save(L, 6)
