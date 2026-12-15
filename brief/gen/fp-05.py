"""Lesson fp-05, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/fp-05.py

Each output, each number and each compiler message in this lesson comes from a run or a compile of a lab demo on the
test Mac (Apple M2 Max, 12 cores, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21, Gradle with --offline). The runs are
listed in brief/retrofit/fp-05.md.
"""
import json, pathlib, re, sys, textwrap
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, figure

UNIT = "l05"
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
S0 = """Before you write a chain on a list, ask how many elements you need. A `List` chain does each step for all the elements, also when you want only the first result.

A recipe app has a book with 1,000,000 recipes. Each evening, it suggests one. A matching service gives each recipe a score from 0 to 100, and the app takes the first recipe with 90 or more. This is the search:

""" + pair("""val found = book
    .map { it to match(it) }           // match is one call of the service
    .filter { it.second >= 90 }
    .map { it.first }
    .firstOrNull()""", """List<Scored> all = BOOK.stream()
        .map(r -> new Scored(r, match(r)))   // match is one call of the service
        .toList();                           // a list after the step, as in Kotlin
RecipeCard found = all.stream().filter(s -> s.score() >= 90)
        .map(Scored::recipe).findFirst().orElse(null);""") + """

The answer is correct: recipe number 518. But how many calls did it need? `ScanCount` counts them. On the test Mac (Apple M2 Max, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21), these were the counts:

```text
List chain             scored 1,000,000  found id 518
Sequence chain         scored       518  found id 518
firstOrNull { }        scored       518  found id 518
```

Calculate the cost for a service that takes 2 ms for each call. 518 calls take 1 second. 1,000,000 calls take 33 minutes. The chain reads well and gives the correct result, so a test does not find this error.

The cause is the order of the work. Kotlin operations on a `List` are eager. The first `map` scores the full book and makes a list of 1,000,000 pairs. Then `filter` makes a second list. Only at the end, `firstOrNull` looks at one element.

The smallest fix is one operation in place of four: `book.firstOrNull { match(it) >= 90 }`. It is one loop, and it stops at the first match. When you need more than one step, use a sequence.

For a short chain on some hundred elements, a `List` is a good choice. You can stop the debugger after each step and look at a real list.

Next action: run the box below, and count the lines that start with `filter`."""
FIG0 = figure("The `List` chain asks 1,000,000 times for an answer at number 518",
              "The calls of the matching service in one search, for three forms.",
              bars([("List chain", 1_000_000, "1,000,000", "sky"), ("Sequence chain", 518, "518", "mint"), ("firstOrNull { }", 518, "518", "mint")], 1_000_000,
                   "Bars for the calls of the matching service. List chain 1,000,000. Sequence chain 518. firstOrNull with a lambda 518.", 0, True),
              bars([("List chain", 1_000_000, "1,000,000", "sky"), ("Sequence chain", 518, "518", "mint"), ("firstOrNull { }", 518, "518", "mint")], 1_000_000,
                   "Bars for the calls of the matching service. List chain 1,000,000. Sequence chain 518. firstOrNull with a lambda 518.", 0, False),
              "From the lines of `ScanCount` on the test Mac, the same in each of three runs. The Java twin printed the same counts.")

# ------------------------------------------------------------------ part 2 (the video is at this index)
S1 = """Put `asSequence()` before the first step, and each element goes through all the steps before the next element starts. A sequence is a lazy chain: it does no work before a result is necessary.

Think of a kitchen with two helpers and a lunchbox for two cookies. Helper 1 looks at the colour of a cookie. Helper 2 weighs it. In a list chain, helper 1 looks at all five cookies, and only then helper 2 starts. In a sequence, one cookie goes to helper 1, then to helper 2, and then into the lunchbox. When the lunchbox is full, nobody takes the next cookie.

""" + pair(kt("OrderDemo", "val lazy = tray.asSequence()", ".take(2)"), jv("OrderDemo", "var stream = TRAY.stream()", ".limit(2);")) + """

`OrderDemo` printed this order for the sequence:

```text
built TakeSequence, nothing has run yet
filter c1
map c1
filter c2
filter c3
map c3
lunchbox [45, 50]
```

That is five calls, and the list chain made eight. No step looked at `c4` and `c5`.

What starts the work? `map`, `filter` and `take` are intermediate operations: on a sequence, they only add a step to the plan. `toList`, `first`, `sum` and `count` are terminal operations: they ask for elements. The first line shows it. After `take(2)`, there was a plan and no work.

How does it stop? Each step is a small object around the step before it, such as the `TakeSequence` in the output. The terminal operation asks the last object for one element, and that object asks the one before it. `TakeSequence` stops after two. So no request reaches the tray again.

A Java stream has the same order, and the twin printed the same lines.

One kind of step needs all the elements: a sort. With `sortedBy` before `firstOrNull`, the service still got 518 calls. But the sequence read all 1,000,000 recipes first. No helper can find the lightest cookie from one cookie.

Next action: run the box below, and then add one `toList()` in the wrong place."""
def stop(s, x1, y1, x2, y2):
    """A link that does not get through: a line with a bar at its end."""
    s.line(x1, y1, x2, y2)
    s.line(*((x2 - 9, y2, x2 + 9, y2) if x1 == x2 else (x2, y2 - 9, x2, y2 + 9)))
def fig1(wide):
    label = ("Three cookies go through the steps of a sequence, one after the other. c1: filter, map, and 45 goes into the lunchbox. c2: filter, and it stops. c3: filter, map, and 50 goes into the lunchbox. "
             "The lunchbox for two is full, so no step looks at c4 and c5.")
    col = [(10, 60), (160, 110), (360, 110), (560, 130)] if wide else [(10, 42), (74, 68), (164, 54), (242, 88)]
    s, g = Svg(700 if wide else 340, 216, label), 7 if wide else 5
    bx, bw = col[3]
    s.rect(bx, 8, bw, 146, "card acc")
    s.text(bx + bw / 2, 32, "45", "lbl num on-acc").text(bx + bw / 2, 86, "lunchbox full" if wide else "full", "lbl on-acc").text(bx + bw / 2, 140, "50", "lbl num on-acc")
    link = lambda a, b, y: s.line(sum(col[a]) + g, y, col[b][0] - g, y, "ln", True)
    for i, c in enumerate(["c1", "c2", "c3"]):
        y = 8 + i * 54
        s.card(*(col[0][0], y), col[0][1], 38, c, "peach").card(col[1][0], y, col[1][1], 38, "filter", "mint")
        link(0, 1, y + 19)
        if c == "c2":
            x = sum(col[1]) + g
            stop(s, x, y + 19, x + (34 if wide else 12), y + 19)
            s.text(x + (46 if wide else 20), y + 24, "it stops", "cap" if wide else "cap sm", "start")
            continue
        s.card(col[2][0], y, col[2][1], 38, "map", "mint")
        link(1, 2, y + 19); link(2, 3, y + 19)
    s.card(10, 174, col[0][1], 34, "c4", "ghost", "cap mute").card(16 + col[0][1], 174, col[0][1], 34, "c5", "ghost", "cap mute")
    s.text(160 if wide else 112, 196, "no step looks at them", "cap", "start")
    return s.svg()
FIG1 = figure("Each cookie goes through all the steps, and `c4` never starts",
              "The cookies of `OrderDemo` in the order of the output, one row for each cookie. The lunchbox is `take(2)`, and it keeps the grams of two cookies.",
              fig1(True), fig1(False),
              "From one run of `OrderDemo` on the test Mac: five calls for the sequence, and eight for the list chain.")

# ------------------------------------------------------------------ part 3
S2 = """Use `sequence { }` when each element costs work to make, such as a page from a website. The block makes the next element only when the caller asks for it.

A recipe site shows its search results in pages of three. You want the first recipe under 30 minutes. How many pages do you need? You cannot know before you read them.

""" + pair("""val results = sequence {
    for (page in 1..3) yieldAll(fetchPage(page))   // fetchPage is one web request
}
results.first { it.minutes < 30 }""", """Stream<SearchResult> results = Stream.iterate(1, page -> page <= 3, page -> page + 1)
        .flatMap(page -> fetchPage(page).stream());   // fetchPage is one web request
results.filter(r -> r.minutes() < 30).findFirst();""") + """

In the block, `yield(x)` gives one element to the caller, and `yieldAll(list)` gives each element of a list. `Paging` printed two requests and no third one:

```text
fetching page 1 on the thread main
fetching page 2 on the thread main
SearchResult(title=R2-1, minutes=25)
```

How can a `for` loop stop in the middle? The block is a suspend function: a function that can pause, and go on later. At each `yield` it pauses, and the caller gets the element. When the caller asks again, the block goes on after the `yield`. The output shows that this needs no second thread. The block runs on the thread of the caller.

The block can pause only with `yield` and `yieldAll`. With `delay(10)` in it, the compiler stopped: `Restricted suspending functions can invoke member or extension suspending functions only on their restricted coroutine scope.` For a source that waits, use a `Flow` from the coroutines track.

`generateSequence` makes each element from the one before it, and stops at `null`. This line makes the serving buttons of the app, `[1, 2, 4, 8, 16]`:

""" + pair(kt("Paging", "val servings", "val servings"), jv("Paging", "List<Integer> servings", "List<Integer> servings")) + """

`takeIf` gives the value if the test passes, and `null` if not. Without it, the sequence has no end. That is correct only when a later step stops, such as `take(5)`.

A lazy source has one trap: a file. A sequence from `bufferedReader().use { it.lineSequence() }` leaves the block, and the block closes the file. `ClosedFile` then got `java.io.IOException: Stream closed`. Do the work inside the block with `useLines { }`.

Next action: run the box below, and then ask for a recipe that does not exist."""
def pages(wide):
    label = ("The results of three pages. Page 1: 45, 40 and 35 minutes. Page 2: 30 minutes, then 25 minutes, the result. "
             "The third result of page 2 was not read. Page 3 was not fetched.")
    rows = [("page 1", [("45 min", "sky"), ("40 min", "sky"), ("35 min", "sky")]), ("page 2", [("30 min", "sky"), ("25 min", "acc"), ("not read", "stone")]),
            ("page 3", [("not fetched", "stone")] * 3)]
    return grid(label, [("First result", "First"), ("Second result", "Second"), ("Third result", "Third")], rows, wide, left=90)
FIG2 = figure("The search stops at the fifth result, so page 3 is never fetched",
              "The minutes of each result that the search read, in the order of the pages.",
              pages(True), pages(False),
              "From `Paging` on the test Mac. The first result under 30 minutes has 25 minutes. The block paused there and did not go on.")

# ------------------------------------------------------------------ part 4
S3 = """If you need the values two times, call `toList()` one time and use the list. A second read of a sequence does all the work again, and a second read of a Java stream fails.

`Reuse` has a basket with three items. Its `map` prints a line for each item:

""" + pair(kt("Reuse", "val weights", "count ="), """Stream<Integer> weights = basket.stream()
        .map(i -> { System.out.println("  weigh " + i.name()); return i.grams(); });
System.out.println("sum = " + weights.mapToInt(Integer::intValue).sum());
System.out.println("count = " + weights.count());   // throws""") + """

In Kotlin, there were six `weigh` lines: three for `sum()`, and three more for `count()`. A sequence is a recipe, and not a tray of cookies. Each terminal operation follows the recipe from the start, with its side effects.

In Java, there were three lines, and then this:

```text
IllegalStateException: stream has already been operated upon or closed
```

Java tells you about the second read. Kotlin does not, so the cost can be hidden. If the `map` calls a service, you pay two times.

Some Kotlin sequences also permit only one read. They come from a source that cannot start again, such as an iterator. The second read of `iterator().asSequence()` gave `This sequence can be consumed only once.` The documentation says the same for `generateSequence { }` with no start value.

What can a Java stream do that a sequence cannot?

- `parallelStream()` divides the work between threads. A sequence has no such form.
- `mapToLong` and `IntStream` keep numbers as primitives. A sequence of `Long` holds objects.

In Kotlin code, you can call `stream()` on each collection when you need one of these.

But more threads are not always faster. In `SumCostJava`, a sum of 600,000 values took 0.83 to 0.84 ms with one thread. The parallel form took 1.40 to 1.52 ms. Divide the work only when you measured that it helps.

Next action: run the box below, and count the `weigh` lines in Kotlin and in Java."""
L3 = ("A comparison of the first and the second read. Kotlin List: the values, then the same values with no work. Kotlin sequence: the work runs, then the work runs again. "
      "Sequence from an iterator: the work runs, then an exception. Java stream: the work runs, then an exception.")
R3 = [("a List", [("the values", "mint"), ("the same values", "mint")]), ("a sequence", [("3 lines", "sky"), (("3 more lines, no message", "3 more lines"), "acc")]),
      (("a sequence from an iterator", "a sequence from an iterator"), [("the values", "sky"), ("an exception", "stone")]), ("a Java stream", [("3 lines", "sky"), ("an exception", "stone")])]
FIG3 = figure("The second read of a sequence does the work again, with no message",
              "The result of the first and the second terminal operation, for four sources.",
              grid(L3, ["First read", "Second read"], R3, True, left=215), grid(L3, ["First read", "Second read"], R3, False),
              "From `Reuse` and its Java twin on the test Mac, the same in each of three runs. A line is one `weigh` line.")

# ------------------------------------------------------------------ part 5
S4 = """Use a sequence when the end of the chain can stop early. If each element is necessary, use one operation, such as `sumOf`.

`SumCost` adds the grams of the golden batches in a list of 1,000,000. No form can stop early. These are the median times of three runs on the test Mac, and the bytes that one sum allocates:

```text
for loop                       0.86 to 0.88 ms           24 bytes
sumOf                          0.88 to 0.91 ms           24 bytes
List: filter, map, sum         9.68 to 12.0 ms   26,524,512 bytes
Sequence: filter, map, sum     2.46 to 2.62 ms          152 bytes
Sequence, after more lambdas   12.5 to 14.4 ms   14,400,152 bytes
```

Your times can be different, and they change with the load of the computer. The bytes were the same in each run.

The `List` chain makes two lists, and one `Long` object for each of the 600,000 golden batches. `sumOf` has no list and no object. It is inline, so it is the same loop as the first line.

Why does the last line differ from the line before it? The code is the same. A sequence step calls your lambda through an interface, and the result of `map` is an object. In the fourth line, the program had only one such chain, and the JIT compiler removed the objects. Then the demo ran three more chains with other lambdas. After that, the 600,000 objects were back: 24 bytes for each one.

A large program has many lambdas. So do not count on the fourth line.

This is the rule:

1. Can one operation do it? Use `sumOf`, `count { }`, `any { }` or `firstOrNull { }`.
2. Can the end stop early, or does each element cost work to make? Use a sequence.
3. Do you need many threads or primitive numbers? Measure a Java stream.
4. For all other chains, use the `List`.

Next action: run the box below, and compare the bytes of the two sequence lines."""
B4 = [("List: filter, map, sum", 26_524_512, "26,524,512", "sky"), ("Sequence, after more lambdas", 14_400_152, "14,400,152", "lilac"), ("Sequence: filter, map, sum", 152, "152", "lilac"), ("sumOf", 24, "24", "mint")]
L4 = "Bars for the bytes that one sum allocates. List chain 26,524,512. Sequence after more lambdas 14,400,152. Sequence 152. sumOf 24."
FIG4 = figure("If no step stops early, `sumOf` needs 24 bytes and the `List` chain needs 26.5 MB",
              "The bytes that one sum over 1,000,000 batches allocates.",
              bars(B4, 26_524_512, L4, 0, True), bars(B4, 26_524_512, L4, 0, False),
              "From `SumCost` on the test Mac, the same in each of three runs. Each run warms up the code 100 times before it measures.")

# ------------------------------------------------------------------ the record
CK = """val found = book.asSequence()
    .map { it to match(it) }
    .filter { it.second >= 90 }
    .map { it.first }
    .firstOrNull()                       // null when there is no match

val servings = generateSequence(1) { (it * 2).takeIf { next -> next <= 16 } }"""
CJ = """RecipeCard found = BOOK.stream()
        .map(r -> new Scored(r, match(r)))
        .filter(s -> s.score() >= 90)
        .map(Scored::recipe)
        .findFirst().orElse(null);       // findFirst gives an Optional

List<Integer> servings = Stream.iterate(1, n -> n <= 16, n -> n * 2).toList();"""
DK = """fun <T> paged(fetch: (Int) -> List<T>): Sequence<T> = sequence {
    var page = 1
    while (true) {
        val items = fetch(page++)      // runs only when the caller wants more
        if (items.isEmpty()) break     // an empty page is the end
        yieldAll(items)                // pauses here between two items
    }
}"""
DJ = """static <T> Stream<T> paged(IntFunction<List<T>> fetch) {
    return Stream.iterate(1, page -> page + 1)       // 1, 2, 3 and more, one at a time
            .map(fetch::apply)                       // one fetch for each page
            .takeWhile(items -> !items.isEmpty())    // an empty page is the end
            .flatMap(List::stream);
}"""
L = {
 "id": "fp-05", "format": 2,
 "title": "Sequences: lazy pipelines, and where Java Streams fit",
 "minutes": 65,
 "goal": "By the end, you can say in which order a `List` chain and a sequence run their lambdas, and how many elements each one reads. You can choose between a list, a sequence and a Java stream, and you can write a lazy source of pages with `sequence { }`.",
 "before": [{"id": "fp-04", "idea": "A Kotlin chain on a list is eager: each operation finishes the full list, and makes a new list. A Java stream is lazy."},
            {"id": "fp-03", "idea": "`map` and `filter` on a list are `inline`, so their lambdas are not objects."}],
 "warmup": {
  "q": "A book has 1,000,000 recipes, and number 518 is the first good match. How many times does `book.map { it to match(it) }.filter { it.second >= 90 }.firstOrNull()` call `match`?",
  "options": ["518 times", "1 time", "1,000,000 times", "2,000,000 times"],
  "answer": 2,
  "why": "`map` on a list finishes the full list before `filter` starts. `ScanCount` counted 1,000,000 calls for this form. With `asSequence()` after `book`, it counted 518."
 },
 "sections": [
  {"h": "A list chain does each step for all the elements", "body": S0, "figure": FIG0,
   "try": {"title": "Write the order before you run it", "minutes": 4,
    "steps": ["Open `OrderDemo.kt`. Write the order of the lines that you expect from the list and from the sequence.",
              "Run the command of the box from the `labs` folder, and compare.",
              "In the list chain, move `.take(2)` to the line after `tray`. Write how many `filter` lines you expect, and run.",
              "Undo the change."],
    "code": demo("OrderDemo"),
    "expect": "The list chain prints `filter c1` to `filter c5`, then `map c1`, `map c3`, `map c5`. The sequence prints five lines, and no line for `c4` and `c5`. The two lunchboxes are `[45, 50]`. With `take(2)` first, there are two `filter` lines and one `map` line, and the lunchbox is `[45]`. A step in a different place can ask a different question."}},
  {"h": "A sequence takes one element through all the steps", "body": S1, "figure": FIG1,
   "refs": [{"title": "Sequences (Kotlin documentation)", "url": "https://kotlinlang.org/docs/sequences.html", "kind": "docs"}],
   "try": {"title": "Count the calls for a book of 1,000,000 recipes", "minutes": 5,
    "steps": ["Read `ScanCount.kt`. For each line of `main`, write how many recipes it scores.",
              "Run the command of the box, and compare.",
              "In the line `Sequence chain`, add `.toList()` before `.firstOrNull()`. Write the new number, and run.",
              "Undo the change. Run the Java twin, and compare the counts."],
    "code": demo("ScanCount"),
    "expect": "The list chain scores 1,000,000, and the other three score 518. The line with `sortedBy` also pulls 1,000,000 recipes out of the book. With `toList()` in the sequence, the count is 1,000,000 again, because `toList()` asks for each element. Java gives 1,000,000, 518 and 518."}},
  {"h": "Make each element when someone asks for it", "body": S2, "figure": FIG2,
   "refs": [{"title": "Sequences from chunks (Kotlin documentation)", "url": "https://kotlinlang.org/docs/sequences.html#from-chunks", "kind": "docs"}],
   "try": {"title": "Fetch only the pages that you read", "minutes": 4,
    "steps": ["Run the command of the box. Count the lines with `fetching`.",
              "Change `first { it.minutes < 30 }` to `firstOrNull { it.minutes < 1 }`. Write which pages it will fetch, and run.",
              "Undo the change. Run `./gradlew :functional:demo -Pmain=workbench.functional.l05.demo.ClosedFileKt`.",
              "Find the line of `ClosedFile.kt` that closes the file too early."],
    "code": demo("Paging"),
    "expect": "The first run fetches pages 1 and 2, and prints `SearchResult(title=R2-1, minutes=25)`. With `< 1`, no recipe is correct, so it fetches three pages and prints `null`. `ClosedFile` prints `java.io.IOException: Stream closed`, and then `[PANCAKES, WAFFLES]` from `useLines`. The line with `use` closes the file. In Java, the message is `source already consumed or closed`."}},
  {"h": "The second read: a sequence runs again, a stream fails", "body": S3, "figure": FIG3,
   "refs": [{"title": "java.util.stream (Java SE 25 API)", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/stream/package-summary.html", "kind": "docs"}],
   "try": {"title": "Read two times", "minutes": 4,
    "steps": ["Read `Reuse.kt`. Write how many `weigh` lines you expect.",
              "Run the command of the box, and then run the Java twin.",
              "In `Reuse.kt`, remove `.asSequence()` from the line `weights`. Write the new number of lines, and run.",
              "Undo the change."],
    "code": demo("Reuse"),
    "expect": "Kotlin prints six `weigh` lines, `sum = 950` and `count = 3`. The second read of `once` gives `This sequence can be consumed only once.` Java prints three lines and then the exception. Without `asSequence()`, `weights` is a list, and there are three lines in total."}},
  {"h": "If no step stops early, use one operation", "body": S4, "figure": FIG4,
   "try": {"title": "Compare the bytes of five forms", "minutes": 4,
    "steps": ["Run the command of the box. It takes some seconds.",
              "Find the form with the most bytes, and the form with the fewest.",
              "Compare the two lines that start with `Sequence`. Find the code in `main` that runs between them.",
              "Run the Java twin, and compare `mapToLong` with `map`."],
    "code": demo("SumCost"),
    "expect": "On the test Mac, the list chain allocated 26,524,512 bytes, and `sumOf` allocated 24. The sequence went from 152 bytes to 14,400,152 after three more chains. In Java, the stream with `mapToLong` allocated 336 bytes, and the stream with `map` and `reduce` allocated 14,400,312. Your times will be different."}}
 ],
 "analogy": "Picture a kitchen with a plate of five cookies, two helpers, and a lunchbox for two. Helper 1 looks at the colour, and helper 2 weighs. A list chain gives helper 1 the full plate first. A sequence gives helper 1 one cookie, and that cookie goes on to helper 2 before the next one leaves the plate.\n\nThe plate is the list, each helper is an intermediate operation, and the lunchbox is the end that asks. When it is full, the work stops.\n\nThe picture breaks in one place. After the work, the cookies are in the lunchbox. A sequence keeps nothing: if you ask a second time, the helpers do all the work again.",
 "in_your_world": "Look for a chain that ends in `first`, `firstOrNull`, `any` or `take`, with a `map` before it that calls a database or a service. That is the place where a list chain costs the most. A cursor of a database, pages from an API and the lines of a large file are lazy sources. Close each of them after the last read, and not before it.",
 "mistake": "The usual mistake is to write `asSequence()` in each chain, because \"lazy is faster\". A sequence makes one object for each step and calls each lambda through an interface. In `SumCost`, the sequence took 2.5 ms, and `sumOf` took 0.9 ms.\n\nAsk first: can the end of this chain stop early? If not, look for one operation that does the job.",
 "compare": {
  "title": "The search and the serving buttons, in Kotlin and Java",
  "java": {"title": "A Java stream", "src": CJ}, "kotlin": {"title": "A Kotlin sequence", "src": CK},
  "note": "The two searches have the same order of work, and each one made 518 calls.\n\nThe differences are at the ends. `firstOrNull` gives `null` when there is no match, and `findFirst` gives an `Optional`. You can read the sequence again, and then all the steps run again. The stream throws.\n\nIn Kotlin, a list and a sequence have operations with the same names. So you can remove `asSequence()`, and the code still compiles, but it is eager. In Java, a collection has no `map`, so each chain is a lazy stream."
 },
 "worked": {
  "title": "Find 20 unknown ingredients in 2,000,000 lines",
  "steps": [
   {"say": "The app has 2,000,000 ingredient lines and a table with calories. Show the first 20 lines with an ingredient that is not in the table. Before you read on, calculate how many `Check` objects this chain makes.",
    "code": kt("UnknownFood", "fun unknownEager", ".take(n)"), "lang": "kotlin", "alt_code": jv("UnknownFood", "static List<Check> unknownEager", "return all.stream()") + "\n}", "alt_lang": "java"},
   {"say": "It makes 2,000,000, one for each line. Ask the question of this lesson: can the end stop early? Yes, at 20. So make the chain lazy. The demo then read 20,000 lines and made 20,000 checks, because one line in 1,000 is unknown.",
    "code": kt("UnknownFood", "fun unknownLazy", ".toList()"), "lang": "kotlin", "alt_code": jv("UnknownFood", "static List<Check> unknownLazy", ".toList();") + "\n}", "alt_lang": "java"},
   {"say": "Only 20 of these checks are in the report. Do the cheap test first, and make the object after it. Now the chain reads 20,000 lines and makes 20 checks.",
    "code": kt("UnknownFood", "fun unknownCheapTestFirst", ".toList()"), "lang": "kotlin", "alt_code": jv("UnknownFood", "static List<Check> unknownCheapTestFirst", ".toList();") + "\n}", "alt_lang": "java"},
   {"say": "Then someone asks for the 20 heaviest unknown lines. The sort needs each line, so the demo read all 2,000,000. The sequence still works, but it cannot stop early here. That cost comes from the question, and not from the code.",
    "code": kt("UnknownFood", "fun unknownHeaviest", ".toList()"), "lang": "kotlin", "alt_code": jv("UnknownFood", "static List<Check> unknownHeaviest", ".toList();") + "\n}", "alt_lang": "java"}
  ]
 },
 "lab": {
  "title": "Score only the necessary recipes, and fetch pages one at a time",
  "minutes": 15,
  "files": ["labs/functional/src/main/kotlin/workbench/functional/l05/RecipeSearch.kt", "labs/functional/src/main/kotlin/workbench/functional/l05/ResultPages.kt"],
  "run": "./gradlew :functional:test --tests 'workbench.functional.l05.*'",
  "steps": [
   "Run the tests from the `labs` folder. On the test Mac, seven of nine failed: six with `NotImplementedError`, and one because `firstMatch` makes too many calls.",
   "Change `firstMatch`, so that it scores no recipe after the first match. Keep its signature.",
   "Write `firstMatchesFor`. A recipe that is not vegetarian must not go to the service, and the search stops at `n` matches.",
   "In `ResultPages.kt`, write `allResults` with `sequence { }`. It starts at page 0, and stops at the first empty page.",
   "Run the tests again, until all nine pass. Read the last test, and say what a second read of a sequence does."
  ],
  "hints": [
   "For `firstMatch`, one word before the first `map` is sufficient. One `firstOrNull` with the test in its lambda is also correct.",
   "In `firstMatchesFor`, put the cheap filter before the filter that calls the service. Put `take(n)` after the two.",
   "In `sequence { }`, a `while (true)` loop is correct: `break` at an empty page, and `yieldAll(page)` for the others."
  ],
  "done_when": "All nine tests in `LazyPipelinesTest` pass."
 },
 "drill": {
  "title": "A source of pages from memory",
  "minutes": 5,
  "prompt": "Close this page. Write `fun <T> paged(fetch: (Int) -> List<T>): Sequence<T>`. It asks for page 1, then 2, then 3, and it stops at the first empty page. Then write the Java form that gives a `Stream<T>`. Does your code fetch a page before a terminal operation runs?",
  "answer": {"lang": "kotlin", "src": DK, "alt": {"lang": "java", "src": DJ}}
 },
 "recap": [
  "A `List` chain finishes each step for all the elements, and makes a new list for each step.",
  "A sequence takes one element through all the steps, and does nothing before a terminal operation asks.",
  "`sequence { }` and `generateSequence` make an element when the caller asks. Keep a file open until the last read.",
  "A second terminal operation runs a sequence again from the start. A Java stream throws an exception.",
  "Use a sequence when the end can stop early. If not, use one operation such as `sumOf`. A sort always reads all the elements."
 ],
 "quiz": [
  {"q": "`score` is a slow call. Which line stops the calls at the first recipe with 90 or more?",
   "options": ["`book.map { score(it) }.first { it >= 90 }`", "`book.asSequence().map { score(it) }.toList().first { it >= 90 }`", "`book.asSequence().map { score(it) }.first { it >= 90 }`", "`book.asSequence().map { score(it) }.sorted().first { it >= 90 }`"],
   "answer": 2,
   "why": "Each step must be lazy up to an end that can stop. `map` on a list scores all the recipes. `toList()` asks for each element. `sorted()` must read each score before it can give the first one."},
  {"q": "`val w = items.asSequence().map { log(it); it.grams }` has five items. The code calls `w.sum()` and then `w.max()`. How many times does `log` run?",
   "options": ["5 times", "10 times", "0 times, because `w` is lazy", "5 times, and then `max()` throws"],
   "answer": 1,
   "why": "Each terminal operation runs the sequence from the start: five calls for `sum()`, and five for `max()`. Call `toList()` one time if you need the values again. An exception comes from a Java stream, or from a sequence that permits one read."},
  {"q": "A report adds the grams of all 1,000,000 golden batches. Which form allocated the fewest bytes on the test Mac?",
   "options": ["`filter { }.map { }.sum()` on the list", "`asSequence().filter { }.map { }.sum()`", "`stream().filter().map().reduce()` in Java", "`sumOf { if (it.golden) it.grams.toLong() else 0L }`"],
   "answer": 3,
   "why": "`sumOf` is inline: one loop, with no list and no objects. It allocated 24 bytes. Nothing in this chain can stop early, so a sequence does not help. The list chain allocated 26.5 MB."},
  {"q": "The basket can be empty. What does `basket.asSequence().map { it.grams }.reduce { a, b -> a + b }` do for an empty basket?",
   "options": ["It throws `UnsupportedOperationException`", "It returns 0", "It returns `null`", "It returns an empty sequence"],
   "answer": 0,
   "why": "`reduce` starts with the first element, and there is none: `Empty sequence can't be reduced.` The rule is the same for a list and a sequence. `fold(0)` and `sum()` give 0, and `reduceOrNull` gives `null`.",
   "from": "fp-04"},
  {"q": "Each page has 3 recipes. How many pages does `sequence { for (p in 1..10) yieldAll(site.page(p)) }.take(5).toList()` fetch?",
   "options": ["1", "2", "5", "10"],
   "answer": 1,
   "why": "Page 1 gives three recipes, and page 2 gives the fourth and the fifth. Then `take(5)` asks for no more, so the block does not go on to page 3. `toList()` starts the work."}
 ],
 "flashcards": [
  {"front": "What does `list.filter { }.map { }` allocate?", "back": "A new list for each step, and an object for each number in a `List<Long>`. The lambdas are inline, so they are not objects."},
  {"front": "When does a sequence do its work?", "back": "When a terminal operation asks: `toList`, `first`, `sum`, `count`. `map` and `filter` only add a step to the plan."},
  {"front": "In which order does `asSequence().filter { }.map { }` run?", "back": "One element at a time: filter 1, map 1, filter 2, and then the next element."},
  {"front": "Why does `sortedBy` in a sequence read all the elements?", "back": "It cannot give the smallest element before it knows all of them."},
  {"front": "What does a second terminal operation do on a sequence, and on a Java stream?", "back": "The sequence runs all its steps again. The stream throws `IllegalStateException`."},
  {"front": "How does `sequence { }` pause between two elements?", "back": "The block is a suspend function. `yield` pauses it until the caller asks again, on the same thread."},
  {"front": "When is a sequence a good choice?", "back": "When the end can stop early, or when each element costs work to make. For a sum of all elements, use `sumOf`."}
 ],
 "terms": [
  {"term": "Sequence", "plain": "A lazy chain in Kotlin: each element goes through all the steps before the next one starts."},
  {"term": "Eager", "plain": "Each step does all its work at once, and keeps the result in a new collection."},
  {"term": "Lazy", "plain": "No work before someone asks for a result, and then only the necessary work."},
  {"term": "Intermediate operation", "plain": "A step such as `map` or `filter` that only adds to the plan of a sequence or a stream."},
  {"term": "Terminal operation", "plain": "A call such as `toList`, `first` or `sum` that asks for elements, so that the chain runs."},
  {"term": "Suspend function", "plain": "A function that can pause in the middle, and go on later from the same place."}
 ],
 "explain_back": {
  "prompt": "A person on your team wrote `asSequence()` in each collection chain of the app, \"because sequences are faster\". Explain what a sequence changes, and when it helps.",
  "answer": "A sequence changes the order of the work. A list chain finishes one step for all the elements, and makes a list, before the next step starts. A sequence does nothing until a terminal operation asks, and then it takes one element through all the steps. So it helps when the end can stop early, like `first` or `take`: the search in the recipe book made 518 calls, and the list chain made 1,000,000. It also helps when each element costs work to make, such as a page. If each element is necessary, it does not save work, and one `sumOf` is faster. And if I read a sequence two times, it does all the work two times. I keep `asSequence()` only in the chains that can stop."
 },
 "deeper": {
  "minutes": 4,
  "body": "`TransformingSequence` is the class behind `map` in Kotlin 2.4.21. Its iterator has two short functions. `hasNext()` asks the iterator of the step before. `next()` takes one element from that iterator, and calls your lambda with it. You can write the same thing by hand in Java in six lines, with an `Iterator`.\n\n`takeWhile { }` stops at the first element that fails a test. `take(n)` stops after a number. The two are useful with an endless `generateSequence`.\n\nJava streams got gatherers in JDK 24: `Gatherers.windowFixed`, `windowSliding` and `scan`. They are similar to `chunked`, `windowed` and `runningFold`, which Kotlin has on a list and on a sequence. Not measured on the test Mac, because the labs compile for Java 21. Source: the documentation in the source of JDK 25."
 },
 "sources": [
  {"title": "Sequences (Kotlin documentation)", "url": "https://kotlinlang.org/docs/sequences.html"},
  {"title": "Sequences.kt in the standard library of Kotlin 2.4.21", "url": "https://github.com/JetBrains/kotlin/blob/v2.4.21/libraries/stdlib/src/kotlin/collections/Sequences.kt"},
  {"title": "java.util.stream (Java SE 25 API)", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/stream/package-summary.html"},
  {"title": "Gatherers (Java SE 25 API)", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/stream/Gatherers.html"}
 ]
}
save(L, 6.0)
