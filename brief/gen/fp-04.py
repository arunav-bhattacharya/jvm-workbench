"""Lesson fp-04, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/fp-04.py

Each output and each compiler message in this lesson comes from a run or a compile of a lab demo on the test Mac
(Apple M2 Max, 12 cores, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21, Gradle with --offline). The runs are listed in
brief/retrofit/fp-04.md.
"""
import json, pathlib, re, sys, textwrap
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, figure

UNIT = "l04"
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
S0 = """Give each result of a report its own `val`. One loop that makes four results hides an error, and the test of a normal day does not show it.

It is the end of a baking day. Five cookies are on two trays. Three are golden, one is raw, and one is burnt. A person took a bite of 10 g from one of them. The report has four results: the golden grams, the grams for each flavor without the bites, the burnt ones, and the largest golden cookie.

""" + pair(kt("ReportLoop", "var golden = 0", "Status.RAW -> {}") + "\n    }\n}", jv("ReportLoop", "int golden = 0;", "case RAW -> { }") + "\n    }\n}") + """

Each line of the loop can change each result. To check `largest`, you must read all of it. Here is the same report with collection operations:

""" + pair(kt("ReportLoop", "val goldenCookies", "val largest"), jv("ReportLoop", "List<Cookie> goldenCookies", ".map(Cookie::id).orElse(null)")) + """

Each line now says what it computes, and no line can change the result of a different line. `ReportLoop` prints the two reports. On the test Mac (Apple M2 Max, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21), they were equal on the normal day. Then it ran with two other days.

On a day with no cookies, `cookies.first()` stopped the loop:

```text
chain: golden=0 net={} burnt=[] largest=null
loop:  threw java.util.NoSuchElementException: List is empty.
```

On a day that starts with a raw cookie of 99 g, the loop gave a wrong name, and no error:

```text
chain: golden=125 net={oat=85, chocolate=30} burnt=[c4] largest=c3
loop:  golden=125 net={oat=85, chocolate=30} burnt=[c4] largest=c0
```

`c0` is the raw one. The loop starts `largest` with the first cookie of the day, and does not check its status. The chain has no such line. `maxByOrNull` sees only golden cookies, and gives `null` for an empty list.

Next action: run the box below three times, with the three days."""
L0 = ("A comparison of the loop and the chain for the largest golden cookie. Normal day: c3 and c3. Day with no cookies: the loop throws, the chain gives null. "
      "Day with a raw cookie first: the loop gives c0, which is wrong, and the chain gives c3.")
R0 = [("normal day", [("c3", "mint"), ("c3", "mint")]), ("no cookies", [("throws", "stone"), ("null", "mint")]), ("raw cookie first", [(("c0, the raw one", "c0, raw"), "acc"), ("c3", "mint")])]
FIG0 = figure("The loop gives the raw cookie as the largest golden cookie, with no error",
              "The result `largest` of the two reports, for three days.",
              grid(L0, ["The loop", "The chain"], R0, True, left=170), grid(L0, ["The loop", "The chain"], R0, False),
              "From `ReportLoop` on the test Mac, the same in each of three runs, with the arguments `empty` and `raw`.")

# ------------------------------------------------------------------ part 2
S1 = """Use one operation for one job, and read the chain from the top to the bottom. Each operation returns a new collection, and the first list does not change.

- `map` changes each element: `cookies.map { it.grams }` gives `[45, 90, 50, 80, 30]`.
- `filter` keeps the elements that pass a test.
- `mapNotNull` changes each element, and removes each `null`. The bites of the day are `[10]`.
- `flatMap` makes a list from each element, and joins the lists. Two trays become one list of cookies.

Other operations give one answer: `sumOf`, `count`, `any`, `all` and `maxByOrNull`. Some of them stop early. `any { it.grams > 75 }` stopped after 2 of the 5 cookies.

""" + pair(kt("Operations", 'println("mapNotNull:', 'println("mapNotNull:') + "\n" + kt("Operations", 'println("any / all:', 'println("any / all:'),
           jv("Operations", 'System.out.println("mapNotNull:', 'System.out.println("mapNotNull:') + "\n" + jv("Operations", 'System.out.println("any / all:', "allMatch")) + """

With plain `map`, the bites are `[null, null, 10, null, null]`. A `sum()` of that list does not compile. The wrong line gave `None of the following candidates is applicable`.

Java and Kotlin have almost the same names, but they do the work in a different order. `EagerSteps` prints a line for each step of `filter` and then `map`. Kotlin printed five `filter` lines, and then three `map` lines. Java printed `filter c1`, `map c1`, `filter c2`, `filter c3`, `map c3`, and went on in this way.

Kotlin operations on a `List` are eager: each one finishes the full list, and makes a new list. A Java stream is lazy: nothing runs before the last operation, and then each element goes through all the steps. For a day of cookies, this is not important. For a chain of five steps on a million rows, the lists in between cost memory. The lesson on sequences shows the lazy form in Kotlin.

Keep side effects out of `map` and `filter`. A `filter` that also adds to a counter is a hidden output again. Put the effect at the end, in the shell of your program.

Next action: do the box below, and write each line before you run it."""
L1 = ("The order of the first five steps in two languages. Kotlin list: filter c1, filter c2, filter c3, filter c4, filter c5. "
      "Java stream: filter c1, map c1, filter c2, filter c3, map c3.")
R1 = [("step 1", [("filter c1", "sky"), ("filter c1", "sky")]), ("step 2", [("filter c2", "sky"), ("map c1", "acc")]), ("step 3", [("filter c3", "sky"), ("filter c2", "sky")]),
      ("step 4", [("filter c4", "sky"), ("filter c3", "sky")]), ("step 5", [("filter c5", "sky"), ("map c3", "mint")])]
FIG1 = figure("A Kotlin list finishes `filter` first, and a Java stream takes one cookie through all the steps",
              "The first five of eight steps of `filter` and then `map`, for five cookies.",
              grid(L1, ["Kotlin list: eager", "Java stream: lazy"], R1, True, left=110), grid(L1, ["Kotlin list", "Java stream"], R1, False),
              "From the lines that `EagerSteps` and its Java twin printed on the test Mac, the same in each of three runs. After step 5, Kotlin starts with `map c1`.")

# ------------------------------------------------------------------ part 3 (the video is at this index)
S2 = """When a loop makes one result, write it as a `fold`: a start, and one step. Use a named operation such as `sumOf` first, if one fits.

A cookie jar is on a kitchen scale, and the scale shows 200 g. Each golden cookie goes in, without its bite. The raw and the burnt ones stay out. What does the scale show at the end?

""" + pair(kt("JarFold", "fun addCookie", "Status.RAW, Status.BURNT -> jar") + "\n}\n\n" + kt("JarFold", "fun jarGrams", "fun jarGrams"), jv("JarFold", "static int addCookie", "case RAW, BURNT -> jar") + "\n    };\n}\n\n" + jv("JarFold", "static int jarGrams", "return cookies.stream().reduce") + "\n}") + """

`fold` takes the two parts of the loop: the start value, and the step. The step gets the result so far and one element, and gives the next result. The value that goes from one step to the next is the accumulator. On the test Mac, the demo printed each value of it:

```text
each step:   [200, 245, 245, 285, 285, 315]
no cookies:  200
```

The second 245 is the raw cookie, and the second 285 is the burnt one. The loop in the demo also gave 315.

Is the loop with a `var` wrong? No. The source of `fold` in Kotlin is that loop, in three lines. `fold` is inline, so your lambda is copied into it. The `var` is now in one place, and no other line can change it. `sumOf` and `count` are the same kind of loop, with a name that says more.

`reduce` has no start value. It starts with the first element, and an empty list has none. These lines are from `EmptyTraps`, for an empty list:

```text
fold(0) { a, b -> a + b }        0
reduceOrNull { a, b -> a + b }   null
reduce { a, b -> a + b }         throws java.lang.UnsupportedOperationException: Empty collection can't be reduced.
first()                          throws java.util.NoSuchElementException: List is empty.
```

In Java, `reduce` with no start value gives an `Optional`, and it was `Optional.empty` here.

A day with no cookies is a normal day. So use `fold`, `sumOf`, or a name with `OrNull`. Keep `reduce` and `first()` for a list that must not be empty.

Next action: run the box below, and change the start value."""
def stop(s, x1, y1, x2, y2):
    """A link that does not get through: a line with a bar at its end."""
    s.line(x1, y1, x2, y2)
    s.line(*((x2 - 9, y2, x2 + 9, y2) if x1 == x2 else (x2, y2 - 9, x2, y2 + 9)))
def fig2(wide):
    label = ("A flow of one number through five steps. It starts at 200. c1 is golden and goes in: 245. c2 is raw and stays out: 245. c3 is golden and goes in: 285. "
             "c4 is burnt and stays out: 285. c5 is golden and goes in: 315.")
    values, cookies = ["200", "245", "245", "285", "285", "315"], ["c1 golden", "c2 raw", "c3 golden", "c4 burnt", "c5 golden"]
    if wide:
        s, d = Svg(700, 136, label), 124
        for i, v in enumerate(values):
            s.card(10 + i * d, 86, 60, 42, v, "acc" if i == 5 else "butter")
        for i, c in enumerate(cookies):
            x = 10 + i * d + 92
            s.card(x - 46, 8, 92, 30, c, "peach", "lbl sm").line(x - 26, 107, x + 25, 107, "ln", True)
            s.line(x, 44, x, 98, "ln", True) if "golden" in c else stop(s, x, 44, x, 66)
        return s.svg()
    s, d = Svg(340, 398, label), 72
    for i, v in enumerate(values):
        s.card(60, 4 + i * d, 80, 32, v, "acc" if i == 5 else "butter")
    for i, c in enumerate(cookies):
        y = 4 + i * d + 52
        s.card(186, y - 15, 104, 30, c, "peach").line(100, y - 15, 100, y + 14, "ln", True)
        s.line(180, y, 108, y, "ln", True) if "golden" in c else stop(s, 180, y, 152, y)
    return s.svg()
FIG2 = figure("`fold` carries one number from cookie to cookie",
              "The number on the scale in grams, from the start to the end. A golden cookie goes into the step. The raw one and the burnt one stay out, and the number does not change.",
              fig2(True), fig2(False),
              "From the line `each step` of `JarFold` on the test Mac. The number is the accumulator.")

# ------------------------------------------------------------------ part 4
S3 = """Use `groupBy` when a key can have many elements, and `associateBy` only when each key comes one time. The second one loses data with no message.

Reports often need a map: the grams for each flavor, or the cookie for each id. `groupBy` puts the elements of each key into a list. `associateBy` keeps one element for each key:

""" + pair("""val byFlavor = cookies.groupBy({ it.flavor }, { it.id })
// {oat=[c1, c3], chocolate=[c2, c5], ginger=[c4]}
val oneEach = cookies.associateBy({ it.flavor }, { it.id })
// {oat=c3, chocolate=c5, ginger=c4}""", """Map<String, List<String>> byFlavor = cookies.stream().collect(
        Collectors.groupingBy(Cookie::flavor, Collectors.mapping(Cookie::id, Collectors.toList())));
// {oat=[c1, c3], ginger=[c4], chocolate=[c2, c5]}
Map<String, String> oneEach = cookies.stream().collect(Collectors.toMap(Cookie::flavor, Cookie::id));
// throws IllegalStateException: Duplicate key oat (attempted merging values c1 and c3)""") + """

Look at `oneEach`. In Kotlin, `c1` and `c2` are gone, and there is no message. The last element of a key wins. Java throws. For a key that must be unique, such as an id, an error is better than a lost cookie. So check for repeated keys before you call `associateBy`:

`cookies.groupingBy { it.id }.eachCount().filterValues { it > 1 }` gives each repeated id. In the demo, the same line with the flavor gave `[oat, chocolate]`. The lab has this check.

The order of the keys is different too. Kotlin gave the flavors in the order of their first cookie. The documentation in its source promises this order. Java used a `HashMap`, and gave `ginger` before `chocolate`. Its documentation promises nothing about the map. Give `LinkedHashMap::new` to `groupingBy`, and the order is the same as in Kotlin.

Two more operations are useful here:

- `groupingBy { it.flavor }.fold(0) { sum, c -> sum + c.grams }` gives one number for each key, and makes no lists. The result was `{oat=95, chocolate=120, ginger=80}`.
- `partition` makes two lists with one test: `val (golden, rest) = cookies.partition { it.status == Status.GOLDEN }`.

Next action: run the box below, and find the line that loses two cookies."""
L3 = ("A comparison of three ways to make a map with one value for the key oat, which has the cookies c1 and c3. Kotlin groupBy: both are in the map. "
      "Kotlin associateBy: only c3, with no message. Java toMap: an exception.")
R3 = [("Kotlin groupBy", [("c1 and c3", "mint"), ("none is lost", "mint")]), ("Kotlin associateBy", [("only c3", "stone"), (("c1 is lost, no message", "c1 lost, silent"), "acc")]),
      ("Java toMap", [("no map", "stone"), ("an exception", "stone")])]
FIG3 = figure("`associateBy` loses a cookie with no message, and Java's `toMap` throws",
              "Two cookies have the flavor oat: `c1` and `c3`. The result of three operations for that key.",
              grid(L3, ["In the map for oat", "What you see"], R3, True, left=170), grid(L3, ["In the map", "What you see"], R3, False),
              "From `DuplicateKeys` and its Java twin on the test Mac, the same in each of three runs.")

# ------------------------------------------------------------------ the record
CK = kt("ReportLoop", "val goldenCookies", "val largest") + "\n\n" + kt("JarFold", "fun jarGrams", "fun jarGrams")
CJ = jv("ReportLoop", "List<Cookie> goldenCookies", ".map(Cookie::id).orElse(null)") + "\n\n" + jv("JarFold", "static int jarGrams", "return cookies.stream().reduce") + "\n}"
DK = """val golden = cookies.filter { it.status == Status.GOLDEN }
val total = golden.sumOf { it.grams }
val perFlavor = golden.groupBy { it.flavor }.mapValues { (_, cs) -> cs.sumOf { it.grams } }
val heaviest = golden.maxByOrNull { it.grams }          // null on a day with no golden cookie
val jar = golden.fold(200) { sum, c -> sum + c.grams }

val repeated = cookies.groupingBy { it.id }.eachCount().filterValues { it > 1 }.keys
require(repeated.isEmpty()) { "duplicate cookie ids: $repeated" }
val byId = cookies.associateBy { it.id }"""
DJ = """List<Cookie> golden = cookies.stream().filter(c -> c.status() == Status.GOLDEN).toList();
int total = golden.stream().mapToInt(Cookie::grams).sum();
Map<String, Integer> perFlavor = golden.stream().collect(Collectors.groupingBy(
        Cookie::flavor, LinkedHashMap::new,             // this argument keeps the order of the flavors
        Collectors.summingInt(Cookie::grams)));
Optional<Cookie> heaviest = golden.stream().max(Comparator.comparingInt(Cookie::grams));
int jar = golden.stream().reduce(200, (sum, c) -> sum + c.grams(), Integer::sum);

Map<String, Cookie> byId = cookies.stream()
        .collect(Collectors.toMap(Cookie::id, c -> c));   // throws when an id comes two times"""
L = {
 "id": "fp-04", "format": 2,
 "title": "Collections without loops: map, filter, fold and friends",
 "minutes": 55,
 "goal": "By the end, you can change a loop with many results into one chain for each result. You can write a `fold`, and you can find the operations that fail on an empty list or lose a repeated key.",
 "before": [{"id": "fp-03", "idea": "A higher-order function takes a function. `inline` copies the lambda into the caller, so there is no lambda object."},
            {"id": "fp-01", "idea": "A side effect is a thing that a call does in addition to the return of its value."}],
 "warmup": {
  "q": "On a day with no cookies, the list of weights is empty. What does `weights.reduce { a, b -> a + b }` do in Kotlin?",
  "options": ["It returns 0", "It returns `null`", "It does not compile", "It throws an exception"],
  "answer": 3,
  "why": "`reduce` starts with the first element, and an empty list has none. `EmptyTraps` printed `UnsupportedOperationException: Empty collection can't be reduced.` With `fold(0)`, the result is 0, and with `reduceOrNull`, it is `null`."
 },
 "sections": [
  {"h": "One loop, four results, and two hidden errors", "body": S0, "figure": FIG0,
   "try": {"title": "Three days, and two reports", "minutes": 4,
    "steps": ["Run the command of the box from the `labs` folder. Compare the two lines.",
              "Add `-Pargs=empty` to the command. Write which report will fail, and run.",
              "Change the argument to `-Pargs=raw`, and run. Compare the two values of `largest`.",
              "Find the line of `reportLoop` that causes the two errors."],
    "code": demo("ReportLoop"),
    "expect": "The normal day gives two equal lines, with `largest=c3`. With `empty`, the chain gives zeros and `null`, and the loop throws `NoSuchElementException: List is empty.` With `raw`, the loop gives `largest=c0`, and the chain gives `c3`. The cause is `var largest = cookies.first()`."}},
  {"h": "One operation, one job", "body": S1, "figure": FIG1,
   "refs": [{"title": "Collection transformations (Kotlin documentation)", "url": "https://kotlinlang.org/docs/collection-transformations.html", "kind": "docs"}],
   "try": {"title": "Write each line before you run it", "minutes": 5,
    "steps": ["Open `Operations.kt` and `SampleDay.kt`. Write the output of the first six lines.",
              "Run the command of the box, and compare.",
              "Remove the slashes of the wrong line, and read the message. Then put them back.",
              "Run `./gradlew :functional:demo -Pmain=workbench.functional.l04.demo.EagerStepsKt`. Then run its twin `EagerStepsJava`, and compare the order."],
    "code": demo("Operations"),
    "expect": "The lines start with `[45, 90, 50, 80, 30]`, `[c1, c3, c5]` and `[10]`. The wrong line gives `None of the following candidates is applicable`, because `sum` needs numbers that are not null. Kotlin prints five `filter` lines and then three `map` lines. Java prints `map c1` directly after `filter c1`."}},
  {"h": "`fold` is the loop that you write", "body": S2, "figure": FIG2,
   "refs": [{"title": "Aggregate operations (Kotlin documentation)", "url": "https://kotlinlang.org/docs/collection-aggregate.html", "kind": "docs"}],
   "try": {"title": "A different start, and an empty day", "minutes": 4,
    "steps": ["Run the command of the box, and read the line `each step`.",
              "In that line, change `runningFold(200)` to `runningFold(0)`. Write the six numbers, and run.",
              "Undo the change. Run `./gradlew :functional:demo -Pmain=workbench.functional.l04.demo.EmptyTrapsKt`.",
              "Count the lines with `throws`."],
    "code": demo("JarFold"),
    "expect": "With the start 0, the numbers are `[0, 45, 45, 85, 85, 115]`. `EmptyTraps` has three lines with `throws`: `reduce`, `first()` and `maxOf`. The other five give 0 or `null`. The Java twin gives 0, 0, three times `Optional.empty`, and two exceptions."}},
  {"h": "From a list to a map, with no lost key", "body": S3, "figure": FIG3,
   "refs": [{"title": "Grouping (Kotlin documentation)", "url": "https://kotlinlang.org/docs/collection-grouping.html", "kind": "docs"},
            {"title": "Collectors (Java SE 25 API)", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/stream/Collectors.html", "kind": "docs"}],
   "try": {"title": "Find the line that loses data", "minutes": 4,
    "steps": ["Run the command of the box. Write which cookies are not in the line `associateBy`.",
              "Read the line `repeated`, and find the code that makes it.",
              "Run the Java twin. Compare the order of the keys in `groupingBy` and `in order`.",
              "In the twin, find the argument of `toMap` that makes it keep the last value."],
    "code": demo("DuplicateKeys"),
    "expect": "`associateBy` gives `{oat=c3, chocolate=c5, ginger=c4}`, so `c1` and `c2` are lost. The line `repeated` gives `[oat, chocolate]`. Java gives `oat, ginger, chocolate` from a `HashMap`, and `oat, chocolate, ginger` from a `LinkedHashMap`. The argument is `(a, b) -> b`."}}
 ],
 "analogy": "Picture the end of a baking day. A jar is on a kitchen scale, and the scale shows 200 g. A cook takes the cookies from the plate, one at a time. A golden one goes into the jar. A raw or burnt one stays out.\n\nThe 200 is the start value, the rule of the cook is the step, and the number on the scale is the accumulator. The last number is the result. This is `fold`.\n\nThe picture breaks in one place. A scale shows only a number. The accumulator of a `fold` can be each type of value: a list, a map, or a function.",
 "in_your_world": "Reports, invoices and statistics in service code are often one loop with five `var`s. Change one result at a time: write the chain, compare it with the loop in a test, and then remove the line from the loop. Two searches find the usual errors: `.first()` and `.reduce {` on a list that can be empty, and `associateBy` on a key that is not unique.",
 "mistake": "The usual mistake is to think that a chain is fast because it is short. A `filter` inside a `flatMap` is still two loops. In `MatchReviews`, a chain of that form made 20,000,000 comparisons for 10,000 recipes and 2,000 reviews.\n\nCount the work, and not the lines. The example at the end of this lesson makes one map first, and then it needs one lookup for each review.",
 "compare": {
  "title": "The report of the day, and the jar, in Kotlin and Java",
  "java": {"title": "Java twins of the demos", "src": CJ}, "kotlin": {"title": "From the Kotlin demos", "src": CK},
  "note": "The ideas are the same, and the two demos printed the same report.\n\nKotlin puts the operations on the collection. Java needs `stream()` before them, and `toList()` or `collect` at the end. A Kotlin chain on a list is eager, and a Java stream is lazy.\n\nFor a result that can be absent, Kotlin has a name with `OrNull`, and Java gives an `Optional`. For a repeated key, `associateBy` keeps the last element, and `toMap` throws. For the order of the groups, Java needs `LinkedHashMap::new`."
 },
 "worked": {
  "title": "Match reviews to recipes, with 12,000 steps and not 20,000,000",
  "steps": [
   {"say": "A recipe site has 10,000 recipes and 2,000 reviews. Each review has the id of its recipe. This chain finds the pairs. Before you read on, calculate how many times it compares two ids.",
    "code": kt("MatchReviews", "fun matchSlow", "reviews.filter") + "\n    }", "lang": "kotlin", "alt_code": jv("MatchReviews", "static List<Match> matchSlow", ".toList();") + "\n}", "alt_lang": "java"},
   {"say": "For each recipe, the inner `filter` looks at each review: 10,000 times 2,000 is 20,000,000. The demo counted the same number. Make one map from id to recipe, and then do one lookup for each review.",
    "code": kt("MatchReviews", "fun matchFast", "return reviews.mapNotNull") + "\n}", "lang": "kotlin", "alt_code": jv("MatchReviews", "static List<Match> matchFast", ".toList();") + "\n}", "alt_lang": "java"},
   {"say": "The two forms found the same 1,667 pairs. In the third round on the test Mac, the slow form took 15.0 to 16.6 ms. The fast form took 1.5 to 1.7 ms. In Java, it took 42 ms and 0.4 ms. But 2,000 reviews went in. Where are the other 333?",
    "code": kt("MatchReviews", "val (matched, orphans)", "println(\"matched"), "lang": "kotlin", "alt_code": jv("MatchReviews", "Map<Boolean, List<Review>> split", "System.out.println(\"matched"), "alt_lang": "java"},
   {"say": "Their recipe is not in the list. `mapNotNull` removed them, with no message. Use `partition`, and put the reviews with no recipe into the report. Here the ids are unique. If they are not, check for repeated ids before `associateBy`.",
    "code": kt("MatchReviews", "fun matchAndReport", "return known.map") + "\n}", "lang": "kotlin", "alt_code": jv("MatchReviews", "static Map<Boolean, List<Review>> knownAndOrphans", "return reviews.stream()") + "\n}", "alt_lang": "java"}
  ]
 },
 "lab": {
  "title": "Write the report of the baking day with no loop",
  "minutes": 15,
  "files": ["labs/functional/src/main/kotlin/workbench/functional/l04/Report.kt", "labs/functional/src/main/kotlin/workbench/functional/l04/Cookies.kt"],
  "run": "./gradlew :functional:test --tests 'workbench.functional.l04.*'",
  "steps": [
   "Run the tests from the `labs` folder. On the test Mac, twelve of twelve failed with `NotImplementedError`. Then read `bakeReportLoop` in `Cookies.kt`, and do not change it.",
   "In `Report.kt`, write `allCookies`, `goldenGrams`, `nibbledGrams` and `burntIds`. Each comment names the operations.",
   "Write `netByFlavor` and `largestGolden`. Then write `jarGrams` with `fold` and a `when`.",
   "Write `indexById`. It finds the repeated ids first, and throws with `require`. Then it calls `associateBy`.",
   "Write `bakeReport` from these functions, with `indexById` first. Run the tests again, until all twelve pass."
  ],
  "hints": [
   "`mapValues { (_, cs) -> cs.sumOf { ... } }` takes the key and the list of each group. The `_` is a key that you do not use.",
   "`require(condition) { message }` throws `IllegalArgumentException` when the condition is false. `joinToString()` puts a comma and a space between the ids.",
   "`it.nibbledGrams ?: 0` changes an absent bite into 0."
  ],
  "done_when": "All twelve tests in `BakeReportTest` pass, and `Report.kt` has no `for` and no `var`."
 },
 "drill": {
  "title": "Write the report from memory",
  "minutes": 5,
  "prompt": "Close this page. You have `cookies: List<Cookie>` with `id`, `flavor`, `grams` and `status`. Write the golden grams, the golden grams for each flavor, and the heaviest golden cookie. Write the jar that starts at 200, with `fold`. Then write a map from id to cookie that refuses a repeated id. In Java, which line needs one more argument to keep the order of the flavors?",
  "answer": {"lang": "kotlin", "src": DK, "alt": {"lang": "java", "src": DJ}}
 },
 "recap": [
  "Give each result its own chain. In a loop with four results, each line can change each result.",
  "`map` changes, `filter` keeps, `mapNotNull` changes and removes `null`, and `flatMap` joins lists.",
  "`fold` is a loop with a start value and a step. `reduce` has no start value, so it throws for an empty list.",
  "`groupBy` keeps all the elements of a key. `associateBy` keeps only the last one, with no message.",
  "A Kotlin chain on a list finishes one step before the next. A chain inside a chain is still two loops."
 ],
 "quiz": [
  {"q": "On a day with no cookies, what does `cookies.filter { it.status == Status.GOLDEN }.sumOf { it.grams }` give?",
   "options": ["0", "`null`", "`NoSuchElementException`", "`UnsupportedOperationException`"],
   "answer": 0,
   "why": "`sumOf` starts at 0, so an empty list gives 0. `ReportLoop` with the argument `empty` printed `golden=0` for the chain. The two exceptions come from `first()` and `reduce`, which need an element."},
  {"q": "`c1` and `c3` are both oat. What does `listOf(c1, c3).associateBy { it.flavor }` give?",
   "options": ["`IllegalStateException: Duplicate key oat`", "A map with `oat` and the list of the two cookies", "A map with `oat` and `c3`, and no message", "A map with `oat` and `c1`, and no message"],
   "answer": 2,
   "why": "`associateBy` keeps the last element of a key. `DuplicateKeys` printed `oat=c3`. The exception comes from `Collectors.toMap` in Java, and the list of two cookies comes from `groupBy`."},
  {"q": "You want the bites of the day as a `List<Int>`. Most cookies have `nibbledGrams = null`. Which call do you use?",
   "options": ["`map { it.nibbledGrams }`", "`mapNotNull { it.nibbledGrams }`", "`filter { it.nibbledGrams != null }`", "`flatMap { it.nibbledGrams }`"],
   "answer": 1,
   "why": "`mapNotNull` gave `[10]`. `map` gives a list with four `null` values, of the type `List<Int?>`. `filter` gives cookies, and not bites. `flatMap` needs a collection from its lambda, and `nibbledGrams` is a number."},
  {"q": "The flavors come in the order ginger, oat, ginger, chocolate. What is the order of the keys of Kotlin's `groupBy { it.flavor }`?",
   "options": ["chocolate, ginger, oat", "oat, ginger, chocolate", "It can change from run to run", "ginger, oat, chocolate"],
   "answer": 3,
   "why": "The keys keep the order in which they first came. The documentation of `groupBy` promises it, and the demo used a `LinkedHashMap`. Java's `groupingBy` makes no such promise, and it used a `HashMap`."},
  {"q": "`cookies.filter { it.grams > minGrams }` runs on a `List`, and the lambda captures `minGrams`. Why does the Kotlin compiler make no lambda object?",
   "options": ["`filter` is `inline`, so its loop and your lambda are copied into the caller", "The compiler keeps one object for each capturing lambda", "`minGrams` is a `val`, and a `val` needs no object", "The JIT compiler removes it at the first call"],
   "answer": 0,
   "why": "An inline function has no lambda object: the compiler copies the two bodies. In `InlineCost`, the inline form allocated 0 bytes from the first calls. The other form allocated 56 bytes for each call at the start.",
   "from": "fp-03"}
 ],
 "flashcards": [
  {"front": "What are the two arguments of `fold`?", "back": "The start value, and the step: a lambda that takes the result so far and one element, and gives the next result."},
  {"front": "What does `fold` give for an empty list, and what does `reduce` do?", "back": "`fold` gives its start value. `reduce` throws: `Empty collection can't be reduced.`"},
  {"front": "What does `associateBy` do with a repeated key?", "back": "It keeps the last element, with no message. Java's `toMap` throws `Duplicate key`."},
  {"front": "How do you find the repeated ids of a list?", "back": "`cookies.groupingBy { it.id }.eachCount().filterValues { it > 1 }.keys`."},
  {"front": "In which order does `filter` and then `map` run on a Kotlin list?", "back": "`filter` for all the elements, and then `map` for all that are left. A Java stream takes one element through the two steps."},
  {"front": "How do you keep the order of the groups in Java?", "back": "Give `LinkedHashMap::new` to `Collectors.groupingBy`."},
  {"front": "When is `mapNotNull` better than `map`?", "back": "When the lambda can give `null`, and you want only the values: `cookies.mapNotNull { it.nibbledGrams }`."}
 ],
 "terms": [
  {"term": "Fold", "plain": "A loop as a function: it takes a start value and a step, and gives one result."},
  {"term": "Accumulator", "plain": "The value that goes from one step of a `fold` to the next."},
  {"term": "Reduce", "plain": "A `fold` that starts with the first element, so it needs a list with at least one element."},
  {"term": "Predicate", "plain": "A function that gives true or false, such as the lambda of `filter`."},
  {"term": "Eager", "plain": "Each operation does all its work at once, and makes a new collection."},
  {"term": "Lazy", "plain": "Nothing runs before the last operation asks for a result."},
  {"term": "Stream", "plain": "In Java, a lazy chain of operations that you make from a collection with `stream()`."}
 ],
 "explain_back": {
  "prompt": "A person on your team says: \"The report works with the loop, so a chain is only a question of style.\" Explain what the chain changes for a day with no cookies, and for a day that starts with a raw cookie.",
  "answer": "The loop starts `largest` with the first cookie of the day. With no cookies, there is no first cookie, so the loop throws. With a raw cookie of 99 g in the first place, no golden one is heavier, so the report names a raw cookie, with no error. In the chain, `largest` is one line: it takes the golden cookies, and then `maxByOrNull`. It sees only golden cookies, and it gives `null` for an empty list. I can check that line alone, because no other line can change its result. The chain is not faster, and it does not prevent each error. `associateBy`, for example, can lose a repeated key."
 },
 "deeper": {
  "minutes": 4,
  "body": "`runningFold` is a `fold` that gives each value of the accumulator. Its result has one element more than the list, because it starts with the start value. It is useful for a running total, such as the weight of a tray after each cookie.\n\nThree more operations are often useful. `chunked(2)` cuts a list into groups of two, and the last group can be smaller: the demo gave `[[c1, c2], [c3, c4], [c5]]`. `windowed(3)` gives each group of three neighbors: `[c1, c2, c3]`, then `[c2, c3, c4]`, then `[c3, c4, c5]`. `zip` makes pairs from two lists, and stops at the end of the shorter one. The demo paired five cookies with two boxes, and got two pairs. Three cookies were lost with no message, so compare the sizes first.\n\nJava got similar operations for streams in JDK 24: `Gatherers.scan`, `Gatherers.windowFixed` and `Gatherers.windowSliding`. Not measured on the test Mac, because the labs compile for Java 21. Source: the documentation in the source of JDK 25."
 },
 "sources": [
  {"title": "Collection transformations (Kotlin documentation)", "url": "https://kotlinlang.org/docs/collection-transformations.html"},
  {"title": "Aggregate operations (Kotlin documentation)", "url": "https://kotlinlang.org/docs/collection-aggregate.html"},
  {"title": "Grouping (Kotlin documentation)", "url": "https://kotlinlang.org/docs/collection-grouping.html"},
  {"title": "Collectors (Java SE 25 API)", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/stream/Collectors.html"},
  {"title": "Gatherers (Java SE 25 API)", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/stream/Gatherers.html"}
 ]
}
save(L, 5.6)
