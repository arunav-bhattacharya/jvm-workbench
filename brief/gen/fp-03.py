"""Lesson fp-03, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/fp-03.py

Each output and each compiler message in this lesson comes from a run or a compile of a lab demo on the test Mac
(Apple M2 Max, 12 cores, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21, Gradle with --offline). The runs are listed in
brief/retrofit/fp-03.md.
"""
import json, pathlib, re, sys, textwrap
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, figure, sequence

UNIT = "l03"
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

# ------------------------------------------------------------------ part 1 (the video is at this index)
S0 = """Pass the work in as a function, and write the loop one time. Then each call that can fail uses the same loop.

Three places in a recipe app fetch something from a slow site. Each place has the same retry loop, and only one line is different. A person corrects an error in one of the three loops, and the other two keep it.

The first idea is a function with the fetched page as a plain argument. It does not work. Java and Kotlin compute an argument before the call, so the fetch runs before the loop starts. In the demo `Retry`, the site has a timeout on its first two calls. `retryValue(3, site.fetch("pancakes"))` stopped at `site timeout on call 1`. The loop did not start.

Think of a friend in the kitchen. You do not give the friend a dinner. You give a card, and the friend does the work on it, again if it fails. Here the card is a lambda:

""" + pair(kt("Retry", "fun <T> retry(times", "throw IllegalStateException(\"gave up") + "\n}", jv("Retry", "static <T> T retry(int times", "throw new IllegalStateException(\"gave up") + "\n}") + """

The type `() -> T` says: no input, one result. `retry` calls `block` when it wants, and as many times as it wants. A function that takes a function, or returns one, is a higher-order function.

When the last argument is a lambda, Kotlin lets you write it after the parentheses: `retry(3) { site.fetch("pancakes") }`. This is a trailing lambda. `timed` in the demo is a second such function. It prints the time of any work. On the test Mac (Apple M2 Max, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21), `timed` around `retry` printed:

```text
  attempt 1 failed: site timeout on call 1
  attempt 2 failed: site timeout on call 2
  fetch with retry took 1.62 ms
retry: page:pancakes, calls: 3
```

The time was between 1.54 and 1.63 ms in four runs, and yours will differ.

Java uses a `Supplier<T>`, and calls it with `get()`. `get()` has no `throws`, so work with a checked exception does not compile. The wrong line of the twin gave `unreported exception IOException; must be caught or declared to be thrown`. Use a `Callable<T>` for such work.

The friend does not read the card, and that is the limit. The demo retries work that takes an egg and then fails one time. It took two eggs for one egg. Retry only work that is safe to do again.

Next action: run the box below, and count the calls to the site."""
L0 = ("A sequence of three parties: your code, retry, and the recipe site. Your code gives retry a lambda that fetches the page. retry calls the site: call 1 gives a timeout, call 2 gives a timeout, "
      "and call 3 gives page:pancakes. retry gives the page to your code.")
P0 = [("your code", "sky"), ("retry", "mint"), (("the recipe site", "site"), "lilac")]
R0 = [("call*", 0, 1, ("the lambda, one time", "the lambda")), ("call", 1, 2, "call 1"), ("reply", 2, 1, "timeout"), ("call", 1, 2, "call 2"), ("reply", 2, 1, "timeout"),
      ("call", 1, 2, "call 3"), ("reply", 2, 1, "page:pancakes"), ("reply", 1, 0, "page:pancakes")]
FIG0 = figure("You give the work one time, and `retry` calls it until it answers",
              "One call of `retry(3) { site.fetch(\"pancakes\") }`. Read from the top to the bottom.",
              sequence(L0, P0, R0, True), sequence(L0, P0, R0, False),
              "From `Retry` on the test Mac: `retry: page:pancakes, calls: 3`. In the picture of the friend, the lambda is the card that you give.")

# ------------------------------------------------------------------ part 2
S1 = """Give one argument now, and get a function that waits for the other argument. Use this when one value stays the same for many calls.

A jug gives milliliters, and a scale gives grams. The ingredient stays the same while you measure, and the volume changes. So `gramsFor` takes the ingredient, and returns a converter:

""" + pair(kt("GramsFor", "fun gramsFor(", "return { ml") + "\n}", jv("GramsFor", "static Function<Integer, Integer> gramsFor(", "return ml ->") + "\n}") + """

`gramsFor("honey")` is a function. `gramsFor("honey")(250)` is 355 g. You can give the converter to `map`, and `listOf(100, 250, 1_000).map(honey)` gave `[142, 355, 1420]`. To fix some of the arguments is partial application.

Look at the place of the lookup. It is outside the lambda, so it runs one time, when you make the converter. The place also decides when an error comes. `gramsForLate` in the demo has the lookup inside the lambda:

```text
gramsFor("sand"): Key sand is missing in the map.
gramsForLate("sand"): no error
gramsForLate("sand")(250): Key sand is missing in the map.
```

Build the converters when the app starts. Then a wrong name stops the start, and not the dinner.

Currying is a related idea. A function with two arguments becomes a chain of functions with one argument each: `curriedGrams("flour")(500)` is 265. In Kotlin, you seldom need it. A lambda such as `{ ml -> grams("milk", ml) }` fixes an argument in one line, and it reads better.

Next action: run the box below, and find the line where `sand` gives no error."""
L1 = ("A comparison of two functions for the unknown ingredient sand. gramsFor, with the lookup outside the lambda: an error when you make the converter. "
      "gramsForLate, with the lookup in the lambda: no error when you make it, and an error at the first use.")
R1 = [("gramsFor", [("error", "mint"), ("not reached", "stone")]), ("gramsForLate", [("no error", "stone"), ("error", "acc")])]
FIG1 = figure("A lookup in the lambda hides the error until the first use",
              "The ingredient `sand` is not in the table. The two moments when an error can come.",
              grid(L1, ["You make the converter", "You measure 250 ml"], R1, True, left=160), grid(L1, ["You make it", "You measure"], R1, False),
              "From `GramsFor` on the test Mac, the same in each of three runs. The error is `NoSuchElementException` in Kotlin.")

# ------------------------------------------------------------------ part 3
S2 = """Join two functions into one with `andThen`, and write the order of the steps in one line. `f andThen g` runs `f` first, and then gives its result to `g`. To join functions in this way is composition.

A recipe gives the sugar for four people. You cook for six, you like ten percent less, and the bag has only 250 g:

""" + pair(kt("Compose", "infix fun", "infix fun") + "\n\n" + kt("Compose", "val forSixGuests", "val atMostTheBag") + "\n\nval sugar = forSixGuests andThen tenPercentLess andThen atMostTheBag",
           jv("Compose", "FOR_SIX_GUESTS =", "AT_MOST_THE_BAG =") + "\n\nFunction<Integer, Integer> sugar =\n        FOR_SIX_GUESTS.andThen(TEN_PERCENT_LESS).andThen(AT_MOST_THE_BAG);") + """

In Java, `andThen` and `compose` are methods of `Function`. The Kotlin standard library has none for function types. The wrong line of the demo gave `Unresolved reference 'compose' on receiver of type '(Int) -> Int'.` So the first line above is your own `andThen`, in one line of code. `infix` lets you write it between its two functions.

The order is a part of the result. On the test Mac:

```text
recipe says 100 g -> 135 g   (cap first: 135 g)
recipe says 200 g -> 250 g   (cap first: 270 g)
```

For 200 g, the correct order gives 300, 270, 250. With the cap first, it gives 200, 300, 270, and the bag does not have 270 g. The test with 100 g does not show the error.

A list of steps can become one function too. Start with the function that returns its input, and join each step to it with `fold`. The cook can then save the steps, and change them with no new code. The example at the end of this lesson does that.

The types must fit: the result type of `f` is the input type of `g`. The compiler checks each joint.

Next action: do the box below, and put the cap first in the list."""
L2 = ("Two paths for 200 grams of sugar. Cap last: 200, then 300 for six guests, then 270 with ten percent less, then 250 after the cap. "
      "Cap first: 200, then 200 after the cap, then 300 for six guests, then 270 with ten percent less.")
R2 = [("cap last", [("300", "mint"), ("270", "mint"), ("250", "mint")]), ("cap first", [("200", "stone"), ("300", "stone"), ("270", "acc")])]
FIG2 = figure("With the cap first, the result is 270 g, and the bag has 250 g",
              "The grams after each of the three steps, for a recipe that says 200 g.",
              grid(L2, ["After step 1", "After step 2", "After step 3"], R2, True, left=120), grid(L2, ["Step 1", "Step 2", "Step 3"], R2, False),
              "The last column is from `Compose` on the test Mac. The other two columns are calculated from the three functions.")

# ------------------------------------------------------------------ part 4
S3 = """Keep the answers of a slow function, but only when the function is pure. A function that returns such a function is `memoize`.

""" + pair(kt("Memoize", "fun <A : Any, R : Any> memoize(", "return { a -> cache.computeIfAbsent") + "\n}", jv("Memoize", "static <A, R> Function<A, R> memoize(", "return a -> cache.computeIfAbsent") + "\n}") + """

`memoize` takes a function, and returns one with the same type. The lambda captures `cache`, so each memoized function has its own map. The caller sees no difference, except the time.

The demo has a food table with a search time of 50 ms. It asks five times, for two foods:

```text
plain     [389, 304, 389, 389, 304], lookups: 5, 275 ms
memoized  [389, 304, 389, 389, 304], lookups: 2, 110 ms
```

The answers are the same, with two lookups in place of five. Your times will differ.

Now the trap. `eggsIn("fridge")` reads a number that changes. The memoized form gave 6. Then a person made an omelette with four eggs. The memoized form gave 6 again, and the correct answer was 2.

A saved answer is correct only when the function gives the same answer each time. That is the first rule of a pure function.

Can many threads use one memoized function? The map decides that. `computeIfAbsent` is one step for each key. Eight threads asked for `oats` at the same moment, and the table had one lookup. With "look, and then store" in two steps, it had eight lookups.

This cache has two limits. It keeps each answer until the program ends, so a function with many different arguments fills the memory. A cache library with a maximum size is better there. And the function must not call its own memoized form. `sumTo(20)` in the demo stopped with `IllegalStateException: Recursive update`.

Next action: run the box below, and compare the two lines with eight threads."""
L3 = ("A sequence of three parties: the caller, the memoized function with its map, and the food table. The caller asks for oats. The memoized function does one lookup of 50 ms, gets 389, stores it, and returns 389. "
      "The caller asks for oats again, and 389 comes from the map, with no lookup.")
P3 = [("the caller", "sky"), (("memoized, with a map", "memoized"), "butter"), (("the food table", "food table"), "lilac")]
R3 = [("call", 0, 1, "oats"), ("call", 1, 2, ("a lookup, 50 ms", "50 ms")), ("reply", 2, 1, "389"), ("note", 1, "stores 389", ""), ("reply", 1, 0, "389"),
      ("call", 0, 1, "oats again"), ("reply*", 1, 0, ("389 from the map", "from the map"))]
FIG3 = figure("The second question for the same food gets its answer from the map",
              "Two questions for `oats`. Read from the top to the bottom. The second question does not go to the food table.",
              sequence(L3, P3, R3, True), sequence(L3, P3, R3, False),
              "From `Memoize` on the test Mac: five questions for two foods had 2 lookups and 110 ms, in place of 5 lookups and 275 ms.")

# ------------------------------------------------------------------ part 5
S4 = """Write `inline` before a small Kotlin function that takes a lambda. The compiler then copies the body of the function and the body of the lambda into the caller. There is no lambda object, and no Ref box.

`InlineCost` has one function in two forms. The bodies are the same:

```kotlin
""" + kt("InlineCost", "fun <T> measured(", "return result") + """
}

inline fun <T> measuredInline(block: () -> T): T { ... }   // the same body
```

```java
// Java has no `inline` word. Each lambda is an object for javac.
static <T> T measured(Supplier<T> block) {
    long start = System.nanoTime();
    T result = block.get();
    lastNanos = System.nanoTime() - start;
    return result;
}
```

Each caller changes a local `total` in the lambda. The demo counted the bytes that the thread allocates in the first 1,000 calls:

```text
with a lambda object: 56 bytes for each call
inline:               0 bytes for each call
with a lambda object, after 5,000,000 calls: 0 bytes for each call
```

The 56 bytes are the lambda and the box of `total`. After many calls, the JIT compiler removed them. So `inline` is a promise of the compiler, from the first call. Without it, you hope for the JIT compiler.

`inline` also changes `return`. `forEach` and `repeat` are inline, so a `return` in their lambda leaves the function around it. `firstHeavy` uses that: it looked at 50 and 250, and did not look at 30. This is a non-local return. With `return@forEach`, you leave only the lambda, and the loop goes on. In a lambda of `measured`, which is not inline, the plain `return` gave `'return' is prohibited here.`

In Java, `return` in a `forEach` lambda always leaves only the lambda. Look for this difference when you move code from Java to Kotlin.

Do not write `inline` on each function. The compiler copies the body to each call, so a large body makes large class files. It also cannot help when you store the lambda, as `memoize` does: an object is then necessary.

Next action: run the box below, and then look for the `Ref` box in the bytecode."""
L4 = ("Three bars on one scale: bytes allocated for each call. With a lambda object, 56 bytes. Inline, 0 bytes. "
      "With a lambda object after 5 million calls, 0 bytes.")
B4 = [("lambda object", 56, "56 bytes", "stone"), ("inline", 0, "0 bytes", "mint"), ("lambda, later", 0, "0 bytes", "stone")]
FIG4 = figure("An inline function allocates nothing, from the first call",
              "Bytes for each call. The last bar is the form with a lambda object after 5,000,000 calls.",
              bars(B4, 56, L4, 0, True), bars(B4, 56, L4, 0, False),
              "From `InlineCost` on the test Mac, the same in each of three runs. The JVM counted the bytes for one thread.")

# ------------------------------------------------------------------ the record
# InlineCost has no Java twin, because Java has no `inline`.
INLINE = {"lang": "kotlin", "solo": True, "title": "InlineCost.kt", "src": read(f"{SRC}/demo/{P}/InlineCost.kt"), "run": run("InlineCostKt"), "file": f"{SRC}/demo/{P}/InlineCost.kt"}
CK = kt("Compose", "infix fun", "infix fun") + "\n\n" + kt("GramsFor", "fun gramsFor(", "return { ml") + "\n}\n\n" + kt("Memoize", "fun <A : Any, R : Any> memoize(", "return { a -> cache.computeIfAbsent") + "\n}\n\n" + kt("ReturnFromLambda", "fun firstHeavy", "return null") + "\n}"
CJ = "// `andThen` is a method of java.util.function.Function.\n\n" + jv("GramsFor", "static Function<Integer, Integer> gramsFor(", "return ml ->") + "\n}\n\n" + jv("Memoize", "static <A, R> Function<A, R> memoize(", "return a -> cache.computeIfAbsent") + "\n}\n\n" + jv("ReturnFromLambda", "static Integer firstHeavy", "return null") + "\n}"
DK = kt("Retry", "fun <T> retry(times", "throw IllegalStateException(\"gave up") + "\n}\n\n" + kt("Compose", "infix fun", "infix fun") + "\n\n// `return block()` is in the lambda of `repeat`. It leaves `retry`, because `repeat` is inline."
DJ = jv("Retry", "static <T> T retry(int times", "throw new IllegalStateException(\"gave up") + "\n}\n\n// Java has `andThen` in java.util.function.Function. Your own form:\nstatic <A, B, C> Function<A, C> andThen(Function<A, B> first, Function<B, C> next) {\n    return a -> next.apply(first.apply(a));\n}"
L = {
 "id": "fp-03", "format": 2,
 "title": "Higher-order functions: functions in, functions out",
 "minutes": 60,
 "goal": "By the end, you can write a function that takes the work as a lambda, and one that returns a function. You can join steps with `andThen`, keep the answers of a pure function, and choose `inline`.",
 "before": [{"id": "fp-02", "idea": "A function type such as `(Int) -> Int` is a type like `Int`. A lambda that captures a variable is a new object, and a captured `var` goes into a Ref box."},
            {"id": "fp-01", "idea": "A pure function gives the same answer for the same arguments, and changes nothing."}],
 "warmup": {
  "q": "A site has a timeout on its first two calls. You write `retryValue(3, site.fetch(\"pancakes\"))`, and `page` is a parameter of the type `String`. How many calls does the site get?",
  "options": ["Three, because the loop tries three times", "Two, and then the program stops", "One, and the loop does not start", "None, because the fetch waits for the loop"],
  "answer": 2,
  "why": "An argument is computed before the call. So the fetch runs one time, throws, and the loop does not start. The demo printed `retryValue: site timeout on call 1, calls: 1`. The loop needs the work, and not its result."
 },
 "sections": [
  {"h": "Pass in the work, and not its result", "body": S0, "figure": FIG0,
   "refs": [{"title": "Higher-order functions and lambdas (Kotlin documentation)", "url": "https://kotlinlang.org/docs/lambdas.html", "kind": "docs"}],
   "try": {"title": "Count the calls to the site", "minutes": 4,
    "steps": ["Run the command of the box from the `labs` folder. Compare the number of calls of `retryValue` and `retry`.",
              "Change `retry(3) { site.fetch` to `retry(2) { site.fetch`. Write what the program will do, and run.",
              "Undo the change. In the last block, change `eggsTaken == 1` to `eggsTaken <= 2`, and run.",
              "Undo that change too."],
    "code": demo("Retry"),
    "expect": "The first run gives 1 call for `retryValue` and 3 calls for `retry`. With `retry(2)`, the program stops with `IllegalStateException: gave up after 2 attempts`, and the cause is `site timeout on call 2`. With `eggsTaken <= 2`, the last line is `eggs taken for one egg: 3`."}},
  {"h": "Return a function that waits for the rest", "body": S1, "figure": FIG1,
   "try": {"title": "Find the late error", "minutes": 3,
    "steps": ["Run the command of the box, and read the last three lines.",
              "Add `\"sand\" to 1_600` to `WEIGHT_PER_LITER`. Write how the last three lines change, and run.",
              "Undo the change."],
    "code": demo("GramsFor"),
    "expect": "The first run gives an error for `gramsFor(\"sand\")`, no error for `gramsForLate(\"sand\")`, and an error for `gramsForLate(\"sand\")(250)`. With `sand` in the table, each of the three lines ends with `no error`."}},
  {"h": "Join two functions into one", "body": S2, "figure": FIG2,
   "refs": [{"title": "Function (Java SE 25 API)", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/function/Function.html", "kind": "docs"}],
   "try": {"title": "Change the order of the steps", "minutes": 4,
    "steps": ["Run the command of the box, and read the last line.",
              "In the list `steps`, move `atMostTheBag` to the first place. Write the new value, and run.",
              "Undo the change. Remove the slashes of the line `val wrong`, and read the message.",
              "Put the slashes back."],
    "code": demo("Compose"),
    "expect": "The first run ends with `fromList(200) = 250`. With the cap first, it is 270: 200, then 300, then 270. The wrong line gives `Unresolved reference 'compose' on receiver of type '(Int) -> Int'.` In Java, `TEN_PERCENT_LESS.compose(FOR_SIX_GUESTS)` compiles, because `Function` has that method."}},
  {"h": "Keep the answers of a pure function", "body": S3, "figure": FIG3,
   "refs": [{"title": "ConcurrentHashMap (Java SE 25 API)", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/concurrent/ConcurrentHashMap.html", "kind": "docs"}],
   "try": {"title": "A fast answer, and an old answer", "minutes": 4,
    "steps": ["Run the command of the box. Read the two lines with the food table.",
              "Find the line where the memoized answer is wrong. Say which rule of a pure function `eggsIn` breaks.",
              "Change the second `\"oats\"` in the list `foods` to `\"rice\"`. Write the two numbers of lookups, and run.",
              "Undo the change."],
    "code": demo("Memoize"),
    "expect": "The first run gives 5 lookups and 2 lookups. The wrong answer is `after the omelette, memoized: 6, correct: 2`: the result of `eggsIn` depends on more than its argument. With `rice`, the plain form has 5 lookups, and the memoized form has 3."}},
  {"h": "`inline` removes the lambda object", "body": S4, "figure": FIG4,
   "refs": [{"title": "Inline functions (Kotlin documentation)", "url": "https://kotlinlang.org/docs/inline-functions.html", "kind": "docs"}],
   "try": {"title": "Look for the box in the bytecode", "minutes": 5,
    "steps": ["Run the command of the box, and read the three lines with bytes.",
              "Run `javap -p -c -cp functional/build/classes/kotlin/demo workbench.functional.l03.demo.InlineCostKt`.",
              "Compare `totalWithLambda` and `totalInlined`. Look for `Ref$LongRef` and `invokedynamic`.",
              "Run `./gradlew :functional:demo -Pmain=workbench.functional.l03.demo.ReturnFromLambdaKt`, and find the number that `firstHeavy` does not look at."],
    "code": INLINE,
    "expect": "The bytes are 56, 0 and 0. `totalWithLambda` has `new kotlin/jvm/internal/Ref$LongRef` and `invokedynamic`. `totalInlined` has none of them: it has two `ladd` instructions between two calls of `nanoTime`. `firstHeavy` does not look at 30."}}
 ],
 "analogy": "Picture a friend who is good in the kitchen. You give a recipe card, and the friend does the work on it. If it burns, the friend tries again. You can also ask for a changed card: the same recipe, for six people. The friend does not need to know what the recipe makes.\n\nThe card is a function, and the friend is a higher-order function. `retry` does the work on the card. `gramsFor` and `memoize` give you a new card.\n\nThe picture breaks in one place. A real friend reads the card, and stops when a second try is a bad idea. `retry` does not read it. It takes a second egg, and it does not ask.",
 "in_your_world": "You use such functions each day. Examples are the retry of a client library, a transaction template, and a filter of a web framework. The sign for a new one is two blocks of code that are the same except for one call. Before you write your own retry for a service, look at the library that you have. A retry in production also needs a wait time between the tries, and a list of the errors that are safe to try again.",
 "mistake": "The usual mistake is to write `memoize` or `retry` around work that is not safe for it. The code compiles, and the first tests pass. `eggsIn` gave an old answer, and the egg of the demo was taken two times.\n\nBefore you pass a function in, ask one question about it: what occurs when it runs zero times, or two times? `memoize` can run it zero times, and `retry` can run it three times. When the answer is \"a second payment\", do not pass it in.",
 "compare": {
  "title": "Functions in and functions out, in Kotlin and Java",
  "java": {"title": "Java twins of the demos", "src": CJ}, "kotlin": {"title": "From the Kotlin demos", "src": CK},
  "note": "The ideas are the same. Java has `andThen` and `compose` in `Function`, and Kotlin needs one line of your own.\n\nJava has a different interface for each form: `Supplier`, `Function`, and `Callable` for checked exceptions. Kotlin writes `() -> T` and `(A) -> R`, and has no checked exceptions.\n\nKotlin has `inline`, and Java does not. So a `return` in the lambda of `forEach` leaves the function in Kotlin, and only the lambda in Java. In Java, `firstHeavy` is a loop."
 },
 "worked": {
  "title": "Make one function from the saved steps of a cook",
  "steps": [
   {"say": "A cook saves adjustments as rows: a kind and a number. The app needs one function for each ingredient. It makes the function one time at the start, and calls it for each measurement. Before you read on, write the type of that function.",
    "code": kt("SavedSteps", "data class Row", "Row(\"atMost\"") + "\n)", "lang": "kotlin", "alt_code": jv("SavedSteps", "record Row", "new Row(\"atMost\""), "alt_lang": "java"},
   {"say": "It is `(Int) -> Int`: milliliters in, grams out. Make one such function from each row. Each branch returns a lambda, so nothing is weighed at this point. An unknown kind is an error in the saved data, and it throws here.",
    "code": kt("SavedSteps", "fun toStep", "else -> throw") + "\n}", "lang": "kotlin", "alt_code": jv("SavedSteps", "toStep(Row row)", "default -> throw") + "\n    };\n}", "alt_lang": "java"},
   {"say": "Join them. Start with the converter of the ingredient, and join each step with `andThen`. The rows with 10 percent less, at least 10 g and at most 300 g become one function.",
    "code": kt("SavedSteps", "fun measure", "rows.map"), "lang": "kotlin", "alt_code": jv("SavedSteps", "measure(String ingredient", "return rows.stream()") + "\n}", "alt_lang": "java"},
   {"say": "Use it. On the test Mac, 250 ml of honey gave 300 g, 5 ml gave 10 g, and 100 ml gave 127 g. A row with the wrong name `doble` gave `unknown kind doble` when the program made the function, before the first measurement.",
    "code": kt("SavedSteps", "val honey", "for (ml in"), "lang": "kotlin", "alt_code": jv("SavedSteps", "Function<Integer, Integer> honey", "for (int ml"), "alt_lang": "java"}
  ]
 },
 "lab": {
  "title": "Join measuring steps, and keep the answers of a lookup",
  "minutes": 15,
  "files": ["labs/functional/src/main/kotlin/workbench/functional/l03/Pipeline.kt", "labs/functional/src/main/kotlin/workbench/functional/l03/Memo.kt"],
  "run": "./gradlew :functional:test --tests 'workbench.functional.l03.*'",
  "steps": [
   "Run the tests from the `labs` folder. On the test Mac, ten of ten failed with `NotImplementedError`. Read the four finished functions at the top of `Pipeline.kt`.",
   "Write `andThen` and `compose`. Each body is one lambda.",
   "Write `pipeline` with `fold`. Its start is `{ x: T -> x }`, so an empty list changes nothing.",
   "Write `gramsFor`, with the lookup outside the lambda. Then write `weighOut` and `curried`.",
   "Write `memoize` in `Memo.kt`. Run the tests again, until all ten pass."
  ],
  "hints": [
   "In an extension on a function type, `this` is the function. So the body of `andThen` is `{ a -> next(this(a)) }`.",
   "`requireNotNull(GRAMS_PER_LITRE[ingredient]) { \"unknown ingredient $ingredient\" }` gives the weight, or throws `IllegalArgumentException` with that message.",
   "`cache.computeIfAbsent(a) { f(it) }` calls `f` only when the key is not in the map."
  ],
  "done_when": "All ten tests in `HigherOrderTest` pass."
 },
 "drill": {
  "title": "Write `retry` and `andThen` from memory",
  "minutes": 5,
  "prompt": "Close this page. Write `retry(times, block)`: it calls `block` until it returns, not more than `times` times. Then it throws an `IllegalStateException` with the last error as its cause. Write `andThen` for two functions. Why can a lambda in `retry` contain `return block()` in Kotlin?",
  "answer": {"lang": "kotlin", "src": DK, "alt": {"lang": "java", "title": "RetryJava.java", "src": DJ}}
 },
 "recap": [
  "A higher-order function takes a function, or returns one. Pass in the work, and the loop decides how many times it runs.",
  "A function that returns a function can fix one argument now. Put the lookup outside the lambda, and an error comes early.",
  "`f andThen g` runs `f` first. The order of the steps changes the result.",
  "`memoize` keeps the answers of a pure function. For a function that reads a changing number, it gives old answers.",
  "`inline` copies the lambda into the caller, so there is no object. A `return` in that lambda leaves the caller."
 ],
 "quiz": [
  {"q": "`val a = atMost(250) andThen add(25)` and `val b = add(25) andThen atMost(250)`. What are `a(240)` and `b(240)`?",
   "options": ["250 and 265", "265 and 250", "265 and 265", "250 and 250"],
   "answer": 1,
   "why": "`andThen` runs its left function first. `a` keeps 240, and then adds 25: 265. `b` adds 25, and then cuts 265 to 250. The order of the steps is a part of the function."},
  {"q": "`gramsFor(ingredient)` does its lookup outside the lambda that it returns. A recipe has the wrong name `\"hony\"`. When does the error come?",
   "options": ["At the first measurement", "When the code compiles", "At no time: the weight is 0", "When the program calls `gramsFor(\"hony\")`"],
   "answer": 3,
   "why": "The lookup runs when you make the converter. In `GramsFor`, `gramsFor(\"sand\")` gave `Key sand is missing in the map.` With the lookup in the lambda, the error came at the first measurement."},
  {"q": "Which function is safe for `memoize`?",
   "options": ["`gramsPerCup(ingredient)`, from a fixed table in a book", "`eggsLeft(fridge)`, which counts the eggs of this moment", "`butterPrice(shop)`, from the web site of the shop", "`nextJarNumber(shelf)`, which gives a new number at each call"],
   "answer": 0,
   "why": "Only `gramsPerCup` gives the same answer for the same argument each time. The eggs and the price change, so a saved answer becomes wrong. A memoized `nextJarNumber` gives the same number again and again."},
  {"q": "`fun <T> timed(block: () -> T): T` is not `inline`. You write `var n = 0; timed { n++ }`. What does the compiler make at this call?",
   "options": ["Nothing more: Kotlin copies short lambdas by itself", "A compile error, because the lambda changes `n`", "A lambda object, and a Ref box for `n`", "A copy of `n` for the lambda"],
   "answer": 2,
   "why": "Without `inline`, the lambda is an object and the captured `var` goes into a box. In `InlineCost`, the two were 56 bytes for each call. With `inline`, the bytecode had neither of them."},
  {"q": "Two threads call a memoized function with the same new key at the same moment. The cache is a `ConcurrentHashMap` with `computeIfAbsent`. How many times does the slow function run for this key?",
   "options": ["One time", "Two times, one for each thread", "One or two times, by luck", "Zero times: the second thread throws"],
   "answer": 0,
   "why": "`computeIfAbsent` is one step for each key, and the second thread waits for the answer of the first. In `Memoize`, eight threads caused one lookup. With a look and a store in two steps, they caused eight.",
   "from": "conc-09"}
 ],
 "flashcards": [
  {"front": "What is a higher-order function?", "back": "A function that takes a function as a parameter, or returns a function."},
  {"front": "Why does `retry(3, site.fetch(x))` with a plain `String` parameter not retry?", "back": "The argument is computed before the call. The fetch runs one time, and the loop gets only its result."},
  {"front": "What is partial application?", "back": "You give some of the arguments now, and get a function of the others: `gramsFor(\"honey\")`."},
  {"front": "In `f andThen g`, which function runs first?", "back": "`f`. Its result is the input of `g`."},
  {"front": "Which functions are safe for `memoize`?", "back": "Pure functions. For each other function, a saved answer can be old."},
  {"front": "What does `inline` remove from a call with a lambda?", "back": "The lambda object, and the Ref box of a captured `var`. The compiler copies the two bodies into the caller."},
  {"front": "What does a plain `return` do in the lambda of Kotlin's `forEach`?", "back": "It leaves the function around the `forEach`. `return@forEach` leaves only the lambda."}
 ],
 "terms": [
  {"term": "Higher-order function", "plain": "A function that takes a function, or returns one."},
  {"term": "Trailing lambda", "plain": "In Kotlin, a last argument that is a lambda, written after the parentheses: `retry(3) { ... }`."},
  {"term": "Partial application", "plain": "To give some of the arguments now, and get a function that takes the others."},
  {"term": "Currying", "plain": "To change a function with two arguments into a chain of functions with one argument each."},
  {"term": "Composition", "plain": "To join two functions into one. The result of the first is the input of the second."},
  {"term": "Memoize", "plain": "To keep the answers of a function, so that each different argument is computed one time."},
  {"term": "Inline function", "plain": "A Kotlin function whose body, with the body of its lambda, is copied into each caller."},
  {"term": "Non-local return", "plain": "A `return` in a lambda that leaves the function around it. It is possible only with an inline function."}
 ],
 "explain_back": {
  "prompt": "A person on your team puts `memoize` around `currentStock(productId)`, because the call takes 50 ms. Explain what goes wrong, and which function is a good choice for `memoize`.",
  "answer": "`memoize` keeps the first answer for each product until the program ends. The stock changes with each sale, so after the first call the answer is old, and no error tells us. It is the same as the eggs of the demo: 6 from the cache, and 2 in the fridge. Only a pure function is safe, because its answer for one argument does not change. A conversion table is a good choice. For the stock, we can use a cache with a short life, and we must then accept an answer that is some seconds old. The map also needs `computeIfAbsent`, so that many threads do not do the same slow call."
 },
 "deeper": {
  "minutes": 4,
  "body": "Why does `sumTo(20)` fail, when `sumTo(3)` gives 6? The documentation of `computeIfAbsent` says that the function must not change the same map while it runs. `sumTo(20)` breaks this rule: inside its first call, it asks the map for 19, and then for 18.\n\nWith few keys, the map did not find the error. With 20 keys, it did, and it threw `Recursive update`. So a test with small numbers passes. Compute such a function with a loop, or store the answers outside `computeIfAbsent`.\n\nThe JIT compiler removed the 56 bytes after many calls, because the lambda did not leave the method. This is escape analysis. When `measured` gets lambdas from many callers, the JIT compiler can stop doing it. That last sentence is not measured here: the demo has one caller for each form.\n\nWhen you need `andThen`, `curried` and `memoize` in many files, a library can be better than your own copies. Arrow is one such library for Kotlin. This lab does not use it, so compare its functions with yours before you add it."
 },
 "sources": [
  {"title": "Higher-order functions and lambdas (Kotlin documentation)", "url": "https://kotlinlang.org/docs/lambdas.html"},
  {"title": "Inline functions (Kotlin documentation)", "url": "https://kotlinlang.org/docs/inline-functions.html"},
  {"title": "Function (Java SE 25 API)", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/function/Function.html"},
  {"title": "ConcurrentHashMap (Java SE 25 API)", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/concurrent/ConcurrentHashMap.html"}
 ]
}
save(L, 5.5)
