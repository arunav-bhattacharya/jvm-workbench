"""Lesson pat-05, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/pat05.py

Each output and each compiler message in this lesson comes from a run or a compile of a lab demo on the test Mac
(Apple M2 Max, 12 cores, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21, Gradle with --offline). The runs are listed in
brief/retrofit/pat-05.md. The isometric scene is in brief/gen/iso/pat-05.js.
"""
import json, pathlib, re, sys, textwrap
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, figure, iso

UNIT = "l05"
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

def nest(s, x, y, w, layers, small=False):
    """Layers around a center, the outer layer first: the wrapper is drawn around the thing that it wraps.
    layers: (name, value after this layer, hue). Returns the y of the bottom."""
    n, top, pad, c = len(layers), 30, 8, " sm" if small else ""
    h = n * top + (n - 1) * pad
    for i, (name, val, hue) in enumerate(layers):
        a = x + i * pad
        s.rect(a, y + i * top, w - 2 * i * pad, h - i * (top + pad), "card " + hue)
    for i, (name, val, hue) in enumerate(layers):
        on, a = " on-acc" if hue == "acc" else "", x + i * pad
        s.text(a + 12, y + i * top + 20, name, "lbl" + c + on, "start")
        if val:
            s.text(a + w - 2 * i * pad - 12, y + i * top + 20, val, "lbl" + c + on, "end")
    return y + h
def two(label, height, wide, draw):
    """Two equal panels: side by side on a wide page, one above the other on a phone. draw(s, side, x, y, w)."""
    if wide:
        s = Svg(700, height, label)
        draw(s, 0, 10, 4, 325), draw(s, 1, 365, 4, 325)
    else:
        s = Svg(340, 2 * height + 14, label)
        draw(s, 0, 10, 4, 320), draw(s, 1, 10, height + 18, 320)
    return s.svg()

# ------------------------------------------------------------------ part 1 (the video is at this index)
S0 = """Give each rule its own small object, and put one object around the other. Then you can add, remove or move a rule, and you change no other rule. Such an object is a **decorator**.

The shop has four rules for the price of a delivery. It takes 0.50 for each kilometer and 2.00 to start. A parcel over 5 kg costs 3.00 more. No delivery costs more than 8.00.

Think of gift paper. The paper goes around the parcel and adds one thing, and a parcel in paper is still a parcel. A decorator has the same interface as the object in it. It asks that object first, and then it does its own small job:

""" + pair(jv("FeeLayers", "record Heavy", "step(inner") + "\n}", kt("FeeLayers", "class Heavy", "step(inner") + "\n}") + """

`inner` is a `Fee`, and `Heavy` is a `Fee` too. So the caller cannot see how many layers there are. The function `step` writes down the value after each layer.

`FeeLayers` sends a parcel of 12 kg over 20 km through two chains. The same four rules are in each chain, and only the place of the cap is different. On """ + MACHINE + """, the demo printed:

```text
cap outside, 12 kg, 20 km: [1000, 1200, 1500, 800]
cap inside, 12 kg, 20 km: [1000, 1200, 800, 1100]
```

Read each line from the left: the object in the center answers first. In the second chain, the cap makes 8.00 from 12.00. Then the rule for heavy parcels adds 3.00. The customer pays 11.00, and the shop promised 8.00 at most.

Both chains compile, and no compiler can find this error. The order of the layers is a part of the behavior, so write a test for it.

Next action: run the box below, and then move one layer."""
L0 = ("Two chains of four rules, for 12 kg over 20 km, drawn as boxes in boxes. Left, the cap is outside: 0.50 for each km gives 10.00, the start gives 12.00, the heavy parcel gives 15.00, and the cap gives 8.00. "
      "Right, the cap is inside: 10.00, 12.00, then the cap gives 8.00, and the heavy parcel outside gives 11.00.")
def draw0(s, side, x, y, w):
    s.text(x + w / 2, y + 14, ["The cap is outside", "The cap is inside"][side], "lbl")
    cap, heavy = ("Cap: 8.00 at most", "8.00"), ("Heavy parcel: + 3.00", ["15.00", "11.00"][side])
    a, b = (cap, heavy) if side == 0 else (heavy, cap)
    nest(s, x, y + 26, w, [(*a, ["sky", "acc"][side]), (*b, "sky"), ("Start: + 2.00", "12.00", "sky"), ("20 km: 0.50 each", "10.00", "peach")])
FIG0 = figure("The same four rules cost 8.00 or 11.00, and the outer layer decides", "A parcel of 12 kg over 20 km. Each box is one rule, and the number is the price after that rule. Read from the center to the outside.",
              two(L0, 182, True, draw0), two(L0, 182, False, draw0), "From `FeeLayers` and its Kotlin twin on the test Mac. The layer in colour comes after the cap, so the cap cannot stop it.")

# ------------------------------------------------------------------ part 2
S1 = """Decide what you want to count, and then pick the order of the layers. An inner decorator sees each attempt. An outer decorator sees one call.

A decorator can add more than a number. In `DecoratorStack`, the booking line of a courier is busy two times, and then it books. `Logging` writes one line for each call that it sees. `Retrying` tries three times at most:

""" + pair(jv("DecoratorStack", "record Logging", "return inner.book") + "\n    }\n}", kt("DecoratorStack", "class Logging", "return inner.book") + "\n    }\n}") + """

Put the two around the same line, in the two possible orders. The demo printed:

```text
Retrying(Logging(line)): BB-1250, log lines: 3
Logging(Retrying(line)): BB-1250, log lines: 1
```

The caller got the same booking. The log is different. In the first stack, `Logging` is in the loop of `Retrying`, so it sees the two busy answers and the booking.

Which order is correct? That depends on the question:

- "How many bookings does the shop make?" Put the log outside.
- "How frequently is the line busy?" Put the log inside.

The JDK has the same plan in `java.io`. `new DataOutputStream(new BufferedOutputStream(new GZIPOutputStream(file)))` has three layers around one file. Each layer is an `OutputStream` and has an `OutputStream` in it. The first one writes typed values such as an `int`, the second one collects bytes, and the third one makes them smaller.

Next action: run the box below, and count the lines for a third stack."""
L1 = ("Two stacks. Left: Retrying is around Logging, and Logging is around the line. The line is busy two times and then books, so the log has three lines. "
      "Right: Logging is around Retrying, and Retrying is around the line. The log has one line.")
def draw1(s, side, x, y, w):
    s.text(x + w / 2, y + 14, ["Logging is inside", "Logging is outside"][side], "lbl")
    log, again = ("Logging", ["sees 3 calls", "sees 1 call"][side], ["acc", "lilac"][side]), ("Retrying", "3 attempts", "sky")
    a, b = (again, log) if side == 0 else (log, again)
    bot = nest(s, x, y + 26, w, [a, b, ("The line", "busy, busy, BB-1250", "stone")])
    for i in range([3, 1][side]):
        cw = (w - 16) / 3
        s.card(x + (i + [0, 1][side]) * (cw + 8), bot + 12, cw, 28, "book 1250", "lilac", "lbl sm")
FIG1 = figure("Inside, the log sees three calls, and outside it sees one", "The same booking with two stacks. Under each stack are the lines in its log.",
              two(L1, 178, True, draw1), two(L1, 178, False, draw1), "From `DecoratorStack` and its Kotlin twin on the test Mac.")

# ------------------------------------------------------------------ part 3
S2 = """In Kotlin, write `by inner`, and the compiler writes each method that only passes a call on. Then override each method that must do more. The object behind `by` never calls your overrides.

Why do you need it? A `Fee` has one method. `MutableMap` has more than ten. A decorator for it in Java has a method for each one, and most of them only pass the call on. Forwarding is the name for that work. Kotlin does it for you:

```kotlin
class CountingSet<E>(private val inner: MutableSet<E> = HashSet()) : MutableSet<E> by inner {
    override fun add(element: E): Boolean { added++; return inner.add(element) }
    override fun addAll(elements: Collection<E>): Boolean { added += elements.size; return inner.addAll(elements) }
}
```

```java
// Java has no `by`. The short way is a subclass.
class CountingSet<E> extends HashSet<E> {
    @Override public boolean add(E e) { added++; return super.add(e); }
    @Override public boolean addAll(Collection<? extends E> c) { added += c.size(); return super.addAll(c); }
}
```

Add three items with one `addAll`. Kotlin printed `added=3`. Java printed `added=6`.

In Java, `HashSet.addAll` calls `add` for each item, and `this.add` is your override. So you count each item two times. With `by`, the object in the field calls its own `add`. It does not know your class.

The same rule has a cost. `CountingMap` overrides only `put`. After one `put` and one `putAll` with two entries, it printed `puts=1, size=3`. The call of `putAll` went to the inner map, and the count missed two entries. Override `putAll` too, and you get `puts=3`.

So which way is better? With a subclass, your number depends on the code of the parent, and a new version can change it. With `by`, it depends only on your class. The Kotlin documentation calls delegation "a good alternative to implementation inheritance".

Next action: run the box below in the two languages."""
L2 = ("One addAll with three items. Left, a subclass of HashSet in Java: your addAll counts 3, HashSet.addAll runs, and it calls your add three times, which counts 3 more. The result is added=6. "
      "Right, by inner in Kotlin: your addAll counts 3, the inner addAll runs, and it calls its own add three times, which counts nothing. The result is added=3.")
def draw2(s, side, x, y, w):
    s.text(x + w / 2, y + 14, ["Java: extends HashSet", "Kotlin: by inner"][side], "lbl")
    rows = [("your addAll", "+ 3", "sky"), (["HashSet.addAll", "inner.addAll"][side], "", "stone"), (["your add, 3 times", "inner.add, 3 times"][side], ["+ 3", ""][side], ["acc", "stone"][side])]
    for i, (name, val, hue) in enumerate(rows):
        yy = y + 26 + i * 54
        s.rect(x + 20, yy, w - 40, 32, "card " + hue)
        on = " on-acc" if hue == "acc" else ""
        s.text(x + 34, yy + 21, name, "lbl" + on, "start")
        s.text(x + w - 34, yy + 21, val or "+ 0", "lbl" + on, "end")
        if i:
            s.line(x + w / 2, yy - 19, x + w / 2, yy - 4, "ln", True)
    s.text(x + w / 2, y + 26 + 3 * 54, ["added = 6", "added = 3"][side], "lbl num")
FIG2 = figure("The parent class calls your `add`, and an inner object does not".replace("`", ""), "One addAll with three items. Each number is what the counter gets at that step.",
              two(L2, 200, True, draw2), two(L2, 200, False, draw2), "From `CountingMapDemoJava` and `CountingMapDemo` on the test Mac. The call of `add` is in `AbstractCollection.addAll` of the JDK source.")

# ------------------------------------------------------------------ part 4
S3 = """Write a dynamic proxy when the same job is necessary for each method of an interface. You write one handler, and the JVM makes the class.

A **proxy** stands in front of an object and has the same interface. It decides if and when a call goes on. Think of a receptionist: the callers use the number of the manager, and the receptionist answers.

`Proxy.newProxyInstance` makes a class while the program runs. Each call on it comes to one method, the invocation handler. This handler repeats a call:

""" + pair(jv("RetryingProxyDemo", "InvocationHandler handler = (proxy, method, args)", "};"),
           "{ _, method, args ->\n" + textwrap.indent(kt("RetryingProxyDemo", "var last: Throwable? = null", "throw last!!"), "    ") + "\n}") + """

`method.invoke(target, args)` calls the real object, the target. The line of the demo is busy two times. The demo printed `book -> BB-1250 after 3 target calls`. The caller made one call.

The important line is in the `catch`. `method.invoke` puts each exception of the target in an `InvocationTargetException`. Take the real one out with `getCause()`. If you throw the wrapper, the caller gets this:

```text
Exception in thread "main" java.lang.reflect.UndeclaredThrowableException
Caused by: java.lang.reflect.InvocationTargetException
Caused by: java.lang.IllegalStateException: line busy
```

Why two wrappers? `InvocationTargetException` is a checked exception, and `book` does not declare it. So the proxy puts it in an unchecked one. Now no `catch (IllegalStateException e)` in the caller works.

Two limits:

1. A proxy of the JDK needs an interface. For a class, it stops with `IllegalArgumentException: ... is not an interface`.
2. The handler repeats each method. A second attempt of an order can be a second order. The worked example repairs that.

Next action: run the box below, and then break the `catch`."""
L3 = ("A sequence with three parties: the caller, the proxy and the courier line. The caller calls book one time. The proxy calls the line: busy. The proxy calls again: busy. The proxy calls a third time, and the line answers BB-1250. The proxy gives BB-1250 to the caller.")
def seq3(wide):
    W = 700 if wide else 340
    s = Svg(W, 264, L3)
    cx, w, c = (W * (0.17 if wide else 0.16), W / 2, W * (0.83 if wide else 0.84)), (150 if wide else 88), "lbl" if wide else "lbl sm"
    for x, name, hue in zip(cx, ("Caller", "Proxy", ("Courier line" if wide else "Line")), ("sky", "acc", "stone")):
        s.line(x, 38, x, 260, "ln-b")
        s.card(x - w / 2, 4, w, 32, name, hue, c)
    def msg(y, a, b, t, reply=False):
        d = 6 if cx[b] > cx[a] else -6
        s.line(cx[a] + d, y, cx[b] - d, y, "ln-r" if reply else "ln", True)
        s.text((cx[a] + cx[b]) / 2, y - 6, t, "cap" if wide else "cap sm")
    msg(62, 0, 1, "book")
    for i, answer in enumerate(("busy", "busy", "BB-1250")):
        msg(92 + i * 52, 1, 2, "book, attempt %d" % (i + 1) if wide else "attempt %d" % (i + 1))
        msg(116 + i * 52, 2, 1, answer, True)
    msg(246, 1, 0, "BB-1250", True)
    return s.svg()
FIG3 = figure("The caller calls one time, and the proxy calls three times", "The calls of `RetryingProxyDemo`, from the top to the bottom. A solid line is a call, and a dashed line is an answer.".replace("`", ""),
              seq3(True), seq3(False), "From `RetryingProxyDemo` and its Kotlin twin on the test Mac: `BB-1250 after 3 target calls`. The caller sees no busy line.")

# ------------------------------------------------------------------ part 5
S4 = """Make each call that the proxy must see go through the proxy. A call that an object makes on itself goes around it.

The stockroom in the demo has two methods. `pickBoth` calls `pick` two times:

""" + pair("class RealStockroom implements Stockroom {\n    public void pick(String item) { }\n    public void pickBoth(String first, String second) { pick(first); pick(second); }   // this.pick()\n}",
           "class RealStockroom : Stockroom {\n    override fun pick(item: String) {}\n    override fun pickBoth(first: String, second: String) { pick(first); pick(second) }   // this.pick()\n}") + """

A proxy in front of it writes down the name of each call. The shop calls `pickBoth("tea", "jam")` on the proxy. Three methods ran, and the demo printed one name:

```text
calls the proxy saw: [pickBoth]
```

`pick(first)` is short for `this.pick(first)`, and `this` is the real stockroom. The name for such a call is self-invocation. It is the same for the retry: an inner call that fails gets no second attempt.

The receptionist does not know that the manager walks to the next office. The proxy is not broken. It is a different object, and it gets only the calls that somebody makes on it.

There are two repairs:

- The caller calls `pick` two times through the proxy. Then the demo printed `[pick, pick]`.
- Put `pick` in its own class, and put a proxy in front of that class too.

Do you use Spring? By default, `@Transactional` works with such a proxy. The Spring documentation says that self-invocation "will bypass the advice". It recommends the second repair: change the code. Not measured on the test Mac.

What is the difference between a decorator and a proxy? The structure is the same, and the purpose is not. A decorator adds behavior, such as a fee. A proxy controls the access: if, when and how frequently the object gets a call.

Next action: run the box below, and make the proxy see each `pick`."""
ISO4 = iso("pat-05", "reception")   # the scene is in brief/gen/iso/pat-05.js
FIG4 = figure("The proxy sees the call from outside, and it misses the two calls inside", "The caller comes to the reception desk. The manager walks to the next office, and nobody at the desk sees it.", ISO4["svg"], ISO4["phone"],
              "From `RetryingProxyDemo` on the test Mac: three methods ran, and the proxy wrote one name.", legend=ISO4["legend"])

# ------------------------------------------------------------------ the record
DJ = """static <T> T logging(Class<T> iface, T target, List<String> log) {
    InvocationHandler handler = (proxy, method, args) -> {
        log.add(method.getName());
        try {
            return method.invoke(target, args);
        } catch (InvocationTargetException e) {
            throw e.getCause();                    // the exception of the target
        }
    };
    return iface.cast(Proxy.newProxyInstance(iface.getClassLoader(), new Class<?>[]{iface}, handler));
}"""
DK = """inline fun <reified T : Any> logging(target: T, log: MutableList<String>): T =
    Proxy.newProxyInstance(T::class.java.classLoader, arrayOf(T::class.java)) { _, method, args ->
        log += method.name
        try {
            method.invoke(target, *(args ?: emptyArray()))
        } catch (e: InvocationTargetException) {
            throw e.cause!!                        // the exception of the target
        }
    } as T"""
def lines(text, a, b):
    rows = text.splitlines()
    return textwrap.dedent("\n".join(rows[a:b]))
from pat05_uml import decorator as _decorator, proxy as _proxy
UML0 = {"title": "Each decorator is a Fee, and it has a Fee",
        "lead": "The roles of Decorator in FeeLayers, as a UML class diagram.",
        "svg": _decorator(True), "phone": _decorator(False),
        "caption": "A dashed line with a hollow triangle means: implements. The field inner of each decorator has the next Fee. The caller sees only Fee, so it cannot count the layers."}

UML3 = {"title": "The JVM makes the proxy class, and you write the handler",
        "lead": "The roles of a dynamic proxy in RetryingProxyDemo, as a UML class diagram.",
        "svg": _proxy(True), "phone": _proxy(False),
        "caption": "A dashed triangle means: implements. A filled diamond means: has. An open arrow means: uses, and a dashed arrow means: makes. The proxy and the target have the same interface, so the caller cannot see the proxy."}

L = {
 "id": "pat-05", "format": 2,
 "title": "Decorator and Proxy",
 "minutes": 65,
 "goal": "By the end, you can stack decorators and say what their order changes. You can also write one proxy for a full interface, give the caller the real exception, and find the calls that a proxy misses.",
 "before": [{"id": "pat-04", "idea": "An adapter gives an object a different interface. A decorator and a proxy keep the interface."},
            {"id": "fp-03", "idea": "A function can take a function and return a new one. A decorator does the same with objects."}],
 "warmup": {
  "q": "A proxy writes down each call on the `Stockroom` of the shop. Through the proxy, you call `pickBoth(\"tea\", \"jam\")`. In the real stockroom, `pickBoth` calls its own method `pick` two times. How many calls does the proxy write down?",
  "options": ["Three: `pickBoth` and each `pick`", "One: only `pickBoth`", "Two: only the two calls of `pick`", "None, because the methods return nothing"],
  "answer": 1,
  "why": "The demo printed `calls the proxy saw: [pickBoth]`. The proxy is a separate object. In the stockroom, `pick(first)` is `this.pick(first)`, and `this` is the real object. Part 5 shows the two paths."
 },
 "sections": [
  {"h": "A decorator adds one rule, and the order decides the price", "body": S0, "uml": UML0, "figure": FIG0,
   "try": {"title": "Move one layer", "minutes": 5,
    "steps": ["Run the command of the box, and find the two lines for 12 kg and 20 km.",
              "In `capInside`, put the layers in this order, from the outside: `Start`, `Cap`, `Heavy`, `PerKm`. Write the four values first, and run.",
              "Undo the change."],
    "code": demo("FeeLayers", "FeeLayers"),
    "expect": "The first run prints `[1000, 1200, 1500, 800]` and `[1000, 1200, 800, 1100]`. After your change, the last line ends with `[1000, 1300, 800, 1000]`. The start price comes after the cap now, so the customer pays 10.00."}},
  {"h": "Inside or outside: what does a log see?", "body": S1, "figure": FIG1,
   "refs": [{"title": "FilterOutputStream (Java SE 25 API)", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/io/FilterOutputStream.html", "kind": "docs"}],
   "try": {"title": "Put a log on each side", "minutes": 4,
    "steps": ["Run the command of the box, and compare the two numbers.",
              "In the second stack, put a second `Logging` around `BusyLine`, with the same `log`. Write the number of lines that you expect, and run.",
              "Undo the change."],
    "code": demo("DecoratorStack", "DecoratorStack"),
    "expect": "The first run ends with 3 log lines for the first stack and 1 for the second. With a log on each side, the second stack writes 4 lines: one from the outside and three from the inside."}},
  {"h": "Kotlin writes the forwarding, and the inner object never calls you", "body": S2, "figure": FIG2,
   "refs": [{"title": "Delegation (Kotlin documentation)", "url": "https://kotlinlang.org/docs/delegation.html", "kind": "docs"}],
   "try": {"title": "Remove one line, and compare the languages", "minutes": 5,
    "steps": ["Run the command of the box, and then run the twin. Compare the two `added` numbers.",
              "In each file, delete the line with `added +=` in `addAll`. Write the two numbers that you expect.",
              "Run the two files again. Then undo the changes."],
    "code": demo("CountingMapDemoJava", "CountingMapDemo", first="kotlin"),
    "expect": "The first run gives `added=3` in Kotlin and `added=6` in Java. Without the line, Kotlin gives `added=0`, because the inner set calls its own `add`. Java gives `added=3`, because `HashSet.addAll` calls your `add`."}},
  {"h": "One handler for each method of an interface", "body": S3, "uml": UML3, "figure": FIG3,
   "refs": [{"title": "java.lang.reflect.Proxy (Java SE 25 API)", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/lang/reflect/Proxy.html", "kind": "docs"}],
   "try": {"title": "Break the retry in two ways", "minutes": 5,
    "steps": ["Run the command of the box. Then change the 3 attempts of `retrying` in `main` to 2, and run again.",
              "Keep the 2 attempts. Replace `last = e.getCause()` with `last = e`. In Kotlin, replace `last = e.cause`.",
              "Write the exception that you expect, and run. Then undo the two changes."],
    "code": demo("RetryingProxyDemo", "RetryingProxyDemo"),
    "expect": "With 2 attempts, the program stops with `IllegalStateException: line busy`, the exception of the line. With `last = e`, it stops with `UndeclaredThrowableException`, and the busy line is the last of the three causes."}},
  {"h": "The calls that a proxy never sees", "body": S4, "figure": FIG4,
   "refs": [{"title": "Proxying mechanisms (Spring Framework documentation)", "url": "https://docs.spring.io/spring-framework/reference/core/aop/proxying.html", "kind": "docs"},
            {"title": "Using @Transactional (Spring Framework documentation)", "url": "https://docs.spring.io/spring-framework/reference/data-access/transaction/declarative/annotations.html", "kind": "docs"}],
   "try": {"title": "Make the proxy see each pick", "minutes": 4,
    "steps": ["In `main`, find the call of `pickBoth` on the tracing proxy.",
              "Put the proxy in a variable, and call `pick(\"tea\")` and `pick(\"jam\")` on it, and not `pickBoth`.",
              "Run the command, and read the last line. Then undo the change."],
    "code": {**demo("RetryingProxyDemo", "RetryingProxyDemo")},
    "expect": "The last line changes from `calls the proxy saw: [pickBoth]` to `calls the proxy saw: [pick, pick]`. Each call now starts outside, so each call goes through the proxy."}}
 ],
 "analogy": "A customer buys a teapot as a present. The clerk puts it in a box, puts paper around the box, and a ribbon around the paper. Each layer adds one thing, and a parcel with three layers is still a parcel. These layers are decorators.\n\nIn the office, the manager has a receptionist. The callers use the number of the manager, and the receptionist answers. She can pass the call on, call again later, or say no. She is the proxy.\n\nThe picture breaks in two places. Paper can only add, but a layer of code can also take away, as the cap does. And a receptionist sees that the manager has a visitor. A proxy sees only the name of the method and its arguments.",
 "in_your_world": "Search your code for a class that implements an interface and has a field of the same interface. That is a decorator or a proxy. Find the place that builds the stack, and ask which test fails if two layers change places.\n\nThen look at your framework. If an annotation such as `@Transactional` does nothing, ask who calls the method. If the caller is a method of the same class, the call does not go through the proxy.",
 "mistake": "The usual mistake is a retry around all the methods of an interface. A question such as \"where is my parcel?\" is safe to repeat. An order is not. In `SafeRetryDemo`, the warehouse took the order, and its answer did not arrive. The proxy tried again, and the warehouse had `[rye bread, rye bread]`.\n\nMark the methods that are safe to repeat, and let the handler read the mark. The worked example does it in three steps.",
 "compare": {
  "title": "A decorator for an interface with three methods",
  "java": {"title": "DeskDecorator.java", "src": jv("DeskDecorator", "static final class CountingDesk", "public String cancel") + "\n}"},
  "kotlin": {"title": "DeskDecorator.kt", "src": kt("DeskDecorator", "class CountingDesk", "override fun book") + "\n}"},
  "note": "The two count the bookings and pass the other calls on. You can run them: `DeskDecorator` and `DeskDecoratorKt`.\n\nAdd a fourth method, `move`, to the interface. Java stops the build: `CountingDesk is not abstract and does not override abstract method move(String)`. Kotlin compiles, and `by` passes the new method on.\n\nWhich one is better? Java makes you decide for each new method. Kotlin decides for you: the new method gets no count. Know which one you have."
 },
 "worked": {
  "title": "Make a retry safe for an order",
  "steps": [
   {"say": "A colleague puts the retry proxy around the order line of the shop. The warehouse takes the first order, but its answer does not arrive. Before you read on, say how many loaves of bread the customer gets.",
    "code": jv("SafeRetryDemo", "public String place(String item)", "return \"order \"") + "\n}", "lang": "java",
    "alt_code": kt("SafeRetryDemo", "override fun place(item", "return \"order ${") + "\n}", "alt_lang": "kotlin"},
   {"say": "Two. `SafeRetryDemo` (run `./gradlew :patterns:demo -Pmain=workbench.patterns.l05.SafeRetryDemo`) printed `order 2, the warehouse has [rye bread, rye bread]`. A retry is correct only for a call that you can repeat with no new effect. The word for that is idempotent. Mark those methods in the interface.",
    "code": jv("SafeRetryDemo", "@Retention(RetentionPolicy.RUNTIME)", "@interface SafeToRepeat {}") + "\n\n" + jv("SafeRetryDemo", "interface OrderLine", "@SafeToRepeat String status") + "\n}", "lang": "java",
    "alt_code": kt("SafeRetryDemo", "@Retention(AnnotationRetention.RUNTIME)", "annotation class SafeToRepeat") + "\n\n" + kt("SafeRetryDemo", "interface OrderLine", "@SafeToRepeat fun status") + "\n}", "alt_lang": "kotlin"},
   {"say": "Let the handler read the mark. The `Method` that the handler gets is the method of the interface, so the mark on the interface is sufficient. Now the order has one attempt. The demo printed `no answer, the warehouse has [rye bread], status: ordered`. The caller sees the error and asks for the status.",
    "code": "InvocationHandler handler = (proxy, method, args) -> {\n    int attempts = method.isAnnotationPresent(SafeToRepeat.class) ? max : 1;\n    // the same loop as before, with `attempts`\n};", "lang": "java",
    "alt_code": "{ _, method, args ->\n    val attempts = if (method.isAnnotationPresent(SafeToRepeat::class.java)) max else 1\n    // the same loop as before, with `attempts`\n}", "alt_lang": "kotlin"},
   {"say": "Can an order be safe to repeat too? Yes, if the caller gives it a number, and the warehouse knows each number. The demo printed `order 7781 after 2 calls, the warehouse has {7781=rye bread}`. The caller must pick the number. If the retry loop makes it, each attempt has a new number, and the warehouse sees new orders.",
    "code": jv("SafeRetryDemo", "interface NumberedLine", "interface NumberedLine") + "\n\n" + jv("SafeRetryDemo", "public String place(String number", "return \"order \" + number") + "\n}", "lang": "java",
    "alt_code": kt("SafeRetryDemo", "interface NumberedLine", "interface NumberedLine") + "\n\n" + kt("SafeRetryDemo", "override fun place(number", "return \"order $number\"") + "\n}", "alt_lang": "kotlin"}
  ]
 },
 "lab": {
  "title": "A chain of fees, and a proxy that measures time",
  "minutes": 15,
  "files": ["labs/patterns/src/main/java/workbench/patterns/l05/DeliveryFee.java", "labs/patterns/src/main/java/workbench/patterns/l05/TimingProxy.java"],
  "run": "./gradlew :patterns:test --tests 'workbench.patterns.l05.*'",
  "steps": [
   "Run the tests from the `labs` folder. All twelve fail. The first error is `ExceptionInInitializerError`, because the test class makes a fee in a static field.",
   "In `DeliveryFee`, write `perKm` and the three default methods. Each one returns a lambda: `d -> cents(d) + fixedCents`. Run again: six tests pass.",
   "In `TimingProxy.wrap`, write the handler and the call of `Proxy.newProxyInstance`. Read the clock before and after `method.invoke`, and give the name and the time to the sink.",
   "Catch `InvocationTargetException`. Tell the sink that the call failed, and throw `e.getCause()`.",
   "Pass the methods of `Object` on with no report, and run the tests until all twelve pass."
  ],
  "hints": [
   "In a default method, `cents(d)` is `this.cents(d)`: the fee that you put a layer around. The lambda keeps it. In `FeeLayers`, the field `inner` does this job.",
   "A parcel of exactly 5,000 g is not heavy. A test checks it.",
   "`method.getDeclaringClass() == Object.class` is true for `toString`, `equals` and `hashCode`. The name for the sink is `iface.getSimpleName() + \".\" + method.getName()`."
  ],
  "done_when": "All twelve tests in `DecoratorProxyTest` pass, and you can say why `bookTwice` gives one line."
 },
 "drill": {
  "title": "A proxy from memory",
  "minutes": 5,
  "prompt": "Close this page. Write `static <T> T logging(Class<T> iface, T target, List<String> log)`. In Kotlin, write `inline fun <reified T : Any> logging(target: T, log: MutableList<String>): T`. The proxy adds the name of each method to `log` and passes the call on. The caller must get the exception of the target with no wrapper.",
  "answer": {"lang": "java", "src": DJ, "alt": {"lang": "kotlin", "src": DK}}
 },
 "recap": [
  "A decorator has the same interface as the object in it. It adds one thing and passes the call on, and the outer layer decides last.",
  "A decorator inside a retry sees each attempt. Outside the retry, it sees one call.",
  "Kotlin writes the forwarding with `by`. The inner object never calls your overrides, so override each method that must do more.",
  "A dynamic proxy sends each call of an interface to one handler. Take the real exception out of `InvocationTargetException`.",
  "A proxy sees only the calls that somebody makes on it. A call through `this` goes around it."
 ],
 "quiz": [
  {"q": "A fee has these layers, from the inside: 0.50 for each km, start 2.00, cap 8.00, heavy parcel 3.00. What does a parcel of 12 kg over 20 km cost?",
   "options": ["8.00", "11.00", "15.00", "12.00"],
   "answer": 1,
   "why": "10.00 for the kilometers and 2.00 to start make 12.00. The cap makes 8.00, and then the outer layer adds 3.00. The demo printed `[1000, 1200, 800, 1100]`. With the cap as the outer layer, the price is 8.00."},
  {"q": "`class LoggedBook(private val inner: OrderBook) : OrderBook by inner` overrides only `write` and logs one line in it. In the real book, `writeAll` calls its own `write` for each order. You call `logged.writeAll` with three orders. How many log lines do you get?",
   "options": ["3", "1", "0", "It depends on the JDK"],
   "answer": 2,
   "why": "`by` passes `writeAll` to the inner book, and that book calls its own `write`. It is the same as `putAll` in the demo, which the count missed. Override `writeAll` too."},
  {"q": "An invocation handler has only the line `return method.invoke(target, args);`. The target throws `IllegalArgumentException`. What does the caller get?",
   "options": ["`IllegalArgumentException`", "`InvocationTargetException`", "Nothing, because the proxy keeps it", "`UndeclaredThrowableException`"],
   "answer": 3,
   "why": "`invoke` puts the exception in a checked `InvocationTargetException`. The method of the interface does not declare that one, so the proxy puts it in an `UndeclaredThrowableException`. Catch it and throw `getCause()`."},
  {"q": "You must measure the time of each method of six interfaces, with about forty methods in all. The rule is the same for each one. What do you write?",
   "options": ["One dynamic proxy with one handler", "A decorator class for each interface", "Kotlin `by` with one override for each method", "An adapter for each interface"],
   "answer": 0,
   "why": "One rule for each method of many interfaces is the case for a proxy: one handler, written one time. The decorators and the `by` classes have forty copies of the same code. An adapter changes the interface, and you do not want that."},
  {"q": "Which of these classes is an adapter, and not a decorator?",
   "options": ["`TimedStore`, a `Store` with a `Store` in it", "`BufferedInputStream`, with an `InputStream` in it", "`OldStore`, a `Store` with an `OldProgram` in it", "`CountingSet`, a `MutableSet` with a `MutableSet` in it"],
   "answer": 2,
   "why": "An adapter changes the interface: the program of the warehouse has its own words, and the shop sees a `Store`. The other three have the same interface outside and inside.",
   "from": "pat-04"}
 ],
 "flashcards": [
  {"front": "What makes a wrapper a decorator?", "back": "It has the same interface as the object in it. It adds one thing and passes the call on."},
  {"front": "A retry is around a log, and the line is busy two times. How many log lines?", "back": "Three. The inner layer sees each attempt. With the log outside, there is one line."},
  {"front": "`CountingMap : MutableMap by inner` overrides `put`. What does it count after one `put` and a `putAll` with two entries?", "back": "1. `putAll` goes to `inner`, and `inner` never calls your `put`."},
  {"front": "A subclass of `HashSet` counts in `add` and in `addAll`. You add three items with `addAll`. What is the count?", "back": "6. `HashSet.addAll` calls your `add` for each item."},
  {"front": "Why does a handler throw `e.getCause()`?", "back": "`method.invoke` puts the exception of the target in an `InvocationTargetException`. If it comes out, the caller gets an `UndeclaredThrowableException`."},
  {"front": "What is self-invocation?", "back": "A call that an object makes on itself, through `this`. It does not go through a proxy."},
  {"front": "Decorator or Proxy: what is the difference?", "back": "The purpose. A decorator adds behavior. A proxy controls if, when and how frequently the object gets a call."}
 ],
 "terms": [
  {"term": "Decorator", "plain": "An object around an object with the same interface. It adds one thing and passes the call on."},
  {"term": "Forwarding", "plain": "A method that only passes its call to an inner object."},
  {"term": "Class delegation (`by`)", "plain": "Kotlin code that makes the compiler write the forwarding methods of an interface."},
  {"term": "Proxy", "plain": "An object in front of an object with the same interface. It decides if and when a call goes on."},
  {"term": "Dynamic proxy", "plain": "A proxy class that `java.lang.reflect.Proxy` makes while the program runs."},
  {"term": "Invocation handler", "plain": "The one method that gets each call on a dynamic proxy, with the method and its arguments."},
  {"term": "Target", "plain": "The real object behind a proxy."},
  {"term": "Self-invocation", "plain": "A call that an object makes on itself, through `this`."}
 ],
 "explain_back": {
  "prompt": "A colleague puts a timing proxy in front of the stockroom and says: \"I see `pickBoth` in the times, but never `pick`. The proxy is broken.\" Explain what occurs, and give two repairs.",
  "answer": "The proxy is a separate object in front of the real stockroom. It gets only the calls that somebody makes on it. The shop calls `pickBoth` on the proxy, so that call has a time. In the stockroom, `pick(first)` is `this.pick(first)`, and `this` is the real object, so the two calls go around the proxy. Either the caller calls `pick` two times through the proxy, or `pick` moves to its own class with its own proxy."
 },
 "deeper": {
  "minutes": 5,
  "body": "A read-only collection is a decorator that throws. `Collections.unmodifiableList` passes each read on, and it throws on a write. It is a view: a change of the list behind it shows in the view. For a copy that does not change, use `List.copyOf`. Paste these lines into `jshell`:\n\n```java\nvar shopping = new ArrayList<>(List.of(\"tea\"));\nvar view = Collections.unmodifiableList(shopping);\nvar copy = List.copyOf(shopping);\nshopping.add(\"jam\");\nview            // [tea, jam]\ncopy            // [tea]\nview.add(\"rye\") // UnsupportedOperationException\n```\n\n```kotlin\nval shopping = mutableListOf(\"tea\")\nval view: List<String> = shopping      // the same object, and no wrapper\nval copy = shopping.toList()\nshopping += \"jam\"                      // view: [tea, jam], copy: [tea]\n(view as MutableList).add(\"rye\")       // it works\n```\n\nThe type `List` of Kotlin is only a promise of the compiler. No object controls the access.\n\nLibraries use these patterns too. These three facts come from documentation, and not from a run:\n\n- Resilience4j calls its functions decorators, and it says that you can stack more than one. So the order of a retry and a circuit breaker is the question of part 2.\n- Spring makes a subclass when a class has no interface. A subclass cannot override a `final` method, and Kotlin classes are `final`. The plugin `kotlin-spring` opens the classes with a Spring annotation.\n- Quarkus catches the calls through `this` too. Its documentation calls this a non-standard feature."
 },
 "sources": [
  {"title": "Delegation (Kotlin documentation)", "url": "https://kotlinlang.org/docs/delegation.html"},
  {"title": "Proxying mechanisms (Spring Framework documentation, source)", "url": "https://raw.githubusercontent.com/spring-projects/spring-framework/main/framework-docs/modules/ROOT/pages/core/aop/proxying.adoc"},
  {"title": "All-open compiler plugin (Kotlin documentation)", "url": "https://kotlinlang.org/docs/all-open-plugin.html"},
  {"title": "CDI reference: intercepted self-invocation (Quarkus documentation, source)", "url": "https://raw.githubusercontent.com/quarkusio/quarkus/main/docs/src/main/asciidoc/cdi-reference.adoc"},
  {"title": "Resilience4j README", "url": "https://raw.githubusercontent.com/resilience4j/resilience4j/master/README.adoc"}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/pat05_stage.py)
from pat05_stage import STAGE
L["stage"] = STAGE
save(L, 6)
