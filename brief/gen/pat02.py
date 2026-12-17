"""Lesson pat-02, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/pat02.py

Each output and each compiler message in this lesson comes from a run or a compile of a lab demo on the test Mac
(Apple M2 Max, 12 cores, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21, Gradle with --offline). The runs are listed in
brief/retrofit/pat-02.md.
"""
import json, pathlib, re, sys, textwrap
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, compare, figure

UNIT = "l02"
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
S0 = """Write a static factory method when a constructor does not say what it makes, or when it must choose. A static factory method is a static method that returns an object of its type.

You already use them. `List.of`, `Duration.ofMinutes` and `Integer.valueOf` are static factories of the JDK. A constructor makes one new object of exactly its own class. A static factory can do four more things:

- It has a name. `Duration.ofMinutes(2)` and `Duration.ofSeconds(2)` take the same type. Two constructors with one `long` do not compile: `constructor ... is already defined`.
- It can give you an object that exists already. `Integer.valueOf(100)` gave the same object two times.
- It can choose the class from the input.
- It can return a class that did not exist when the factory was written. `DriverManager.getConnection(url)` asks each database driver that it finds at run time.

The third one is the surprise. `FactoriesInTheJdk` asks for the class of each result. On """ + MACHINE + """, it printed:

```text
List.of(1)            -> List12
List.of(1, 2, 3)      -> ListN
EnumSet of TimeUnit   -> RegularEnumSet (7 constants)
EnumSet of scripts    -> JumboEnumSet (171 constants)
```

One method gave two classes. For an enum with 64 constants or fewer, `EnumSet.noneOf` picks `RegularEnumSet`. You cannot write these class names in your own code. A field of the type `RegularEnumSet` does not compile, because the class is not public.

Use the usual names, so that a reader finds your factory: `of`, `from`, `valueOf`, `parse`, `create`. Make the constructor private. Then each object in the program came through your checks. The price is small: a class with only private constructors cannot have a subclass outside its own file.

Next action: run the box below, and write the four class names first."""
def choose(wide):
    label = ("The factory EnumSet.noneOf asks one question: has the enum 64 constants or fewer? Yes: TimeUnit has 7 constants, and the result is a RegularEnumSet. "
             "No: the enum of the scripts has 171 constants, and the result is a JumboEnumSet.")
    if wide:
        s = Svg(700, 164, label)
        s.card(6, 56, 170, 50, "Your code", "sky", sub="EnumSet.noneOf(type)")
        s.line(179, 81, 203, 81, "ln", True)
        s.card(209, 56, 180, 50, "64 or fewer?", "acc", sub="constants of the enum")
        s.line(392, 81, 410, 81, "ln").line(410, 33, 410, 129, "ln").line(410, 33, 509, 33, "ln", True).line(410, 129, 509, 129, "ln", True)
        s.text(456, 25, "yes", "cap").text(456, 121, "no", "cap")
        s.card(515, 8, 179, 50, "RegularEnumSet", "mint", sub="TimeUnit: 7").card(515, 104, 179, 50, "JumboEnumSet", "lilac", sub="the scripts: 171")
        return s.svg()
    s = Svg(340, 236, label)
    s.card(70, 4, 200, 48, "Your code", "sky", sub="EnumSet.noneOf(type)")
    s.line(170, 55, 170, 72, "ln", True)
    s.card(70, 78, 200, 44, "64 or fewer?", "acc", sub="constants of the enum")
    s.line(170, 125, 170, 134, "ln").line(85, 134, 255, 134, "ln").line(85, 134, 85, 172, "ln", True).line(255, 134, 255, 172, "ln", True)
    s.text(97, 157, "yes", "cap sm", "start").text(243, 157, "no", "cap sm", "end")
    s.card(6, 178, 158, 50, "RegularEnumSet", "mint", sub="TimeUnit: 7").card(176, 178, 158, 50, "JumboEnumSet", "lilac", sub="the scripts: 171")
    return s.svg()

FIG0 = figure("The same method gives two different classes",
              "The way of one call of `EnumSet.noneOf`. The factory asks a question about the input, and the answer picks the class.",
              choose(True), choose(False),
              "From `FactoriesInTheJdk` on the test Mac, JDK 25. `List.of` picks a class in the same way: `List12` for one element, and `ListN` for three. A different JDK can use different classes.")

# ------------------------------------------------------------------ part 2 (the video is at this index)
S1 = """Do not write `new` in the code that uses an object, if a different place must decide the class. Let that code ask for the object.

The shop sends a notice when an order leaves. It goes by text message or by email. A test must use a fake messenger that sends nothing. So the code that writes the notice must not pick the messenger.

The pattern Factory Method is the answer of the book of 1994. An abstract class declares a method that makes the object, and each subclass picks the class:

""" + pair(jv("MessengerFactory", "static abstract class NoticesWithHook", "protected Messenger createMessenger()") + "\n}", kt("MessengerFactory", "abstract class NoticesWithHook", "override fun createMessenger") + "\n}") + """

This works. But it needs one subclass for each messenger, only to pick a constructor. A function can do the same job. In Java it is a `Supplier<Messenger>`, and in Kotlin it is a `() -> Messenger`:

""" + pair(jv("MessengerFactory", "record OrderNotices", "String orderLeft(String customer) { return messengers") + "\n}\nnew OrderNotices(SmsMessenger::new);    // the program\nnew OrderNotices(FakeMessenger::new);   // a test",
           kt("MessengerFactory", "class OrderNotices", "fun orderLeft(customer: String) = messengers()") + "\n}\nOrderNotices(::SmsMessenger)    // the program\nOrderNotices(::FakeMessenger)   // a test") + """

Read `FakeMessenger::new` as "call this constructor". Think of a bakery. You ask for a loaf for sandwiches, and you name no recipe. The baker picks the loaf. `OrderNotices` is the customer, and the function is the baker.

The demo made the two forms with the fake messenger, and both printed `fake: nothing sent`.

Which form do you use? Use the function when you only pick a constructor. Keep the subclass when it has more methods to change.

Two names are easy to confuse. A static factory method is a method of a class that gives its own objects. Factory Method is the pattern: the code that uses an object does not pick its class.

Next action: run the box below, and find the two lines that come from a fake."""
def forms(wide):
    label = ("The same job in two forms, with three levels each. With a subclass: NoticesWithHook calls createMessenger, the class FakeNotices exists only to pick a "
             "constructor, and it makes a FakeMessenger. With a function: OrderNotices calls messengers.get, the function FakeMessenger::new picks the constructor, and it "
             "makes a FakeMessenger. The two forms print: fake: nothing sent.")
    def draw(cards):
        def d(s, x, y):
            for i, (t, sub, hue) in enumerate(cards):
                s.card(x + 25, y + i * 76, 270, 50, t, hue, sub=sub)
                if i:
                    s.line(x + 160, y + i * 76 - 23, x + 160, y + i * 76 - 5, "ln", True)
        return d
    last = ("FakeMessenger", "prints: fake: nothing sent", "stone")
    return compare(label, 206, ("A subclass picks the class", draw([("NoticesWithHook", "calls createMessenger()", "sky"), ("class FakeNotices", "a new class for each messenger", "stone"), last])),
                   ("A function picks the class", draw([("OrderNotices", "calls messengers.get()", "sky"), ("FakeMessenger::new", "a function, and no new class", "acc"), last])), wide)

FIG1 = figure("Factory Method needs a subclass for each messenger, and a function does the same job with none",
              "The same notice in two forms, for a test with the fake messenger. The middle card is the code that picks the class.",
              forms(True), forms(False),
              "From `MessengerFactory`: the two forms printed `fake: nothing sent`. `OrderNotices` has no name of a messenger class in it. In Kotlin, the function is `::FakeMessenger`, and the call is `messengers()`.")

# ------------------------------------------------------------------ part 3
S2 = """When data decides the class, write one `switch` in one factory, and give it no `default`. Then the compiler finds each new case for you.

The shop stores the channel of each customer: text message, email, or the fake for a test. One factory changes that value into an object:

""" + pair(jv("MessengerFactory", "static Messenger of(Channel c)", "};") + "\n}", kt("MessengerFactory", "fun of(c: Channel)", "Channel.FAKE ->") + "\n}") + """

Now the shop adds `PIGEON` to the enum. What occurs? The build stopped, and each compiler named the one line that needs a decision:

```text
MessengerFactory.java:14: error: the switch expression does not cover all possible input values
MessengerFactory.kt:12:41 'when' expression must be exhaustive. Add the 'PIGEON' branch or an 'else' branch.
```

The Kotlin message offers two repairs. Take the first one. With an `else` (or a `default`) that gives the fake messenger, the build passed, and the demo printed this:

```text
PIGEON -> fake: nothing sent
```

A real customer gets no notice. No compiler, no test and no log tells you. The `else` made a decision for a case that nobody thought about.

The same rule is good for a sealed type, because the compiler knows each of its subtypes. It is not possible for a `String` or an `int`: the compiler cannot list all the values, so a `default` is necessary. Change such a value into an enum at the edge of your program, and then use a `switch` with no `default`.

Next action: do the box below, and add the pigeon."""
def stop(s, x1, y1, x2, y2):
    """An arrow that does not arrive: a line that ends at a bar."""
    d = 9
    s.line(x1, y1, x2, y2, "ln")
    s.line(x2 - d, y2, x2 + d, y2, "ln") if x1 == x2 else s.line(x2, y2 - d, x2, y2 + d, "ln")


def branches(wide):
    label = ("The switch of the factory with the new constant PIGEON, two times. SMS, EMAIL and FAKE each go to their own messenger. With no default, PIGEON has no branch, and the build stops with an error. "
             "With a default, PIGEON goes to the FakeMessenger, so nothing is sent.")
    def draw(default):
        def d(s, x, y):
            for i, (a, b) in enumerate((("SMS", "SmsMessenger"), ("EMAIL", "EmailMessenger"), ("FAKE", "FakeMessenger"))):
                s.card(x, y + i * 48, 88, 34, a, "stone").card(x + 180, y + i * 48, 140, 34, b, "acc" if default and i == 2 else "mint")
                s.line(x + 91, y + i * 48 + 17, x + 174, y + i * 48 + 17, "ln", True)
            s.card(x, y + 144, 88, 34, "PIGEON", "peach")
            if default:
                s.line(x + 91, y + 161, x + 176, y + 124, "ln", True)
                s.text(x + 250, y + 165, "no error", "cap sm mute")
            else:
                stop(s, x + 91, y + 161, x + 152, y + 161)
                s.card(x + 180, y + 144, 140, 34, "a build error", "bad")
        return d
    return compare(label, 182, ("No default", draw(False)), ("With a default", draw(True)), wide)

FIG2 = figure("A `default` sends the new notice to the fake messenger, with no error",
              "The branches of the factory after the enum got a new constant, `PIGEON`. An arrow is a branch of the `switch`.",
              branches(True), branches(False),
              "From `MessengerFactory` and its Kotlin twin on the test Mac, with the changes of the box. With the `default`, the demo printed `PIGEON -> fake: nothing sent`.")

# ------------------------------------------------------------------ part 4
S3 = """Return a sealed result from a factory that checks its input. Then the caller must handle the bad answer, and the compiler checks it.

The shop delivers in a slot: a day and an hour. A customer types `sat 10`. The constructor of `Slot` is private, so `parse` is the only way in. In Kotlin, that factory is in the companion object, because Kotlin has no `static`. Its result has three types:

""" + pair(jv("CompanionFactoriesJava", "sealed interface SlotResult", "record BadHour") + "\n\n" + jv("CompanionFactoriesJava", "static String describe", "};") + "\n}",
           kt("CompanionFactories", "sealed interface SlotResult", "data class BadHour") + "\n}\n\n" + kt("CompanionFactories", "fun describe", "is SlotResult.BadHour ->") + "\n}") + """

The demo printed one line for each type:

```text
parse("sat 10") -> ok: SAT 10:00
parse("FRI 23") -> we deliver from 8 to 19, not at 23
parse("MOON 9") -> no such day 'MOON'
```

When do you throw, and when do you return a result? A typing error of a customer is an answer, so return it. Throw for an error in the program, or for a thing that is broken.

Kotlin has two more places for a factory:

- `operator fun invoke` in the companion. The call `Fee(250)` looks like a constructor, and it calls your function. In the demo, two calls of `Fee(250)` gave one object, and two calls of `Fee(400)` gave two. Use it rarely, because a reader expects a new object.
- A function at the top of a file with the name of the interface. The Kotlin coding conventions permit it for an abstract return type. `Job()` and `MutableStateFlow(0)` of kotlinx.coroutines are such functions. They gave a `JobImpl` and a `StateFlowImpl`.

Next action: do the box below, and add a fourth type of result."""
def gates(label, rows, wide):
    """A path with questions, from the top to the bottom. rows: (text, small text or None, hue, way out or None).
    A way out is (answer that leaves, text, small text, hue, answer that goes down). Each text can be a pair (wide, phone)."""
    pick = lambda t: t if t is None or isinstance(t, str) else t[0 if wide else 1]
    n = len(rows)
    if wide:
        h, gap = 44, 28
        s = Svg(700, n * (h + gap) - gap + 8, label)
        for i, (t, sub, hue, out) in enumerate(rows):
            y = 4 + i * (h + gap)
            s.card(14, y, 310, h, pick(t), hue, sub=pick(sub))
            if i < n - 1:
                s.line(169, y + h + 3, 169, y + h + gap - 4, "ln", True)
                if out:
                    s.text(181, y + h + 18, out[4], "cap sm", "start")
            if out:
                s.line(328, y + h / 2, 402, y + h / 2, "ln", True)
                s.text(363, y + h / 2 - 7, out[0], "cap sm")
                s.card(408, y, 278, h, pick(out[1]), out[3], sub=pick(out[2]))
        return s.svg()
    s = Svg(340, sum(106 if r[3] else 66 for r in rows) - 22 + 8, label)
    y = 4
    for i, (t, sub, hue, out) in enumerate(rows):
        s.card(10, y, 320, 44, pick(t), hue, sub=pick(sub))
        step = 106 if out else 66
        if out:
            s.line(76, y + 47, 76, y + 74, "ln").line(76, y + 74, 90, y + 74, "ln", True)
            s.card(96, y + 54, 234, 40, f"{out[0]}: {pick(out[1])}", out[3], "lbl sm", sub=pick(out[2]))
            s.text(42, y + 90, out[4], "cap sm", "start")
        if i < n - 1:
            s.line(36, y + 47, 36, y + step - 4, "ln", True)
        y += step
    return s.svg()

def parse(wide):
    label = ("The way of a text through Slot.parse. First question: is the day known? No: the result is BadDay, for the text MOON 9. Second question: is the hour from 8 to 19? "
             "No: the result is BadHour, for FRI 23. Yes to both: the result is Ok, for sat 10. Each way out is a result, and none is an exception.")
    rows = [("Slot.parse(text)", None, "sky", None),
            ("Is the day known?", None, "stone", ("no", "BadDay", "MOON 9 gives the text MOON", "peach", "yes")),
            ("Is the hour from 8 to 19?", None, "stone", ("no", "BadHour", "FRI 23 gives the hour 23", "acc", "yes")),
            ("Ok", "sat 10 gives the slot SAT 10:00", "mint", None)]
    return gates(label, rows, wide)

FIG3 = figure("Each input gives a result with a type, and nothing throws",
              "The two questions of `Slot.parse`. A way to the right is a bad answer of the customer, and it is a result too.",
              parse(True), parse(False),
              "From `CompanionFactories` and its Java twin on the test Mac. The shop delivers from 8 to 19.")

# ------------------------------------------------------------------ part 5
S4 = """When some objects must match, make one choice for the full set. The pattern Abstract Factory is one interface that makes each object of a set.

The shop has two courier companies. Pedal Post goes by bike, and Big Blue Vans has vans. Each company gives two services. A booker books a parcel and gives a reference. A tracker takes a reference and tells you where the parcel is. The reference of one company means nothing to the other one.

If each part of the program picks its own booker and its own tracker, a wrong pair is possible. `CourierFamilies` makes two, and it printed:

```text
wrong pair: PP-o-17-2500 is not from Big Blue Vans
wrong pair: BB-o-17-2500 is not from Pedal Post
```

The repair is one interface for the pair, and one factory that picks the company:

""" + pair(jv("CourierFamilies", "interface CourierServices {", 'case VAN -> new CompanyServices') + "\n        };\n    }\n}", kt("CourierFamilies", "private interface Services {", 'Carrier.VAN -> CompanyServices') + "\n        }\n    }\n}") + """

`ship` gets the interface, and takes the booker and the tracker from it. It never names a company, so it cannot mix two of them. A test gives its own set, `FakeServices`.

You do not need two trees of classes. Each company in the demo is one small class with two settings: a name and the start of its references.

What is cheap, and what is expensive? A new company is cheap: one branch in the factory. A new service is expensive. With a third method, `canceller()`, in the interface, the build gave two errors: one for `CompanyServices` and one for `FakeServices`. Each set must learn the new service.

Do you have one set for the full program? Then pick it one time in `main`, and write no factory.

Next action: run the box below, and then add the third service."""
def families(wide):
    label = ("Two courier companies, each with a booker and a tracker, drawn two times. One choice for the set: the reference PP-o-17-2500 goes from the booker of Pedal Post to the tracker of Pedal Post, "
             "and it finds the parcel. A choice for each part: the same reference goes to the tracker of Big Blue Vans, and it refuses the reference.")
    def draw(wrong):
        def d(s, x, y):
            for c, name in ((0, "Pedal Post"), (170, "Big Blue Vans")):
                s.rect(x + c, y, 150, 166, "card ghost")
                s.text(x + c + 75, y + 20, name, "cap")
            s.card(x + 12, y + 32, 126, 46, "Booker", "sky", sub="PP-o-17-2500").card(x + 182, y + 32, 126, 46, "Booker", "stone")
            s.card(x + 12, y + 110, 126, 46, "Tracker", *(("stone",) if wrong else ("mint",)), sub=None if wrong else "finds it")
            s.card(x + 182, y + 110, 126, 46, "Tracker", "acc" if wrong else "stone", sub="refuses it" if wrong else None)
            s.line(x + 75, y + 81, x + (196 if wrong else 75), y + 105, "ln", True)
        return d
    return compare(label, 170, ("One choice for the set", draw(False)), ("A choice for each part", draw(True)), wide)

FIG4 = figure("A reference is good only at the company that made it",
              "The two companies, each with its booker and its tracker. The arrow is the reference that the booker gave.",
              families(True), families(False),
              "From the first four lines of `CourierFamilies` on the test Mac. A refused reference gives an exception, and `BB-o-17-2500` at Pedal Post gives it too.")

# ------------------------------------------------------------------ the record
DK = """class Email private constructor(val value: String) {
    companion object {
        fun parse(raw: String): EmailResult {
            val parts = raw.trim().split("@")
            return if (parts.size == 2 && parts.all { it.isNotEmpty() }) EmailResult.Ok(Email(raw.trim()))
            else EmailResult.Invalid("expected name@domain")
        }
    }
}

sealed interface EmailResult {
    data class Ok(val email: Email) : EmailResult
    data class Invalid(val reason: String) : EmailResult
}

fun target(raw: String): String = when (val r = Email.parse(raw)) {   // no else
    is EmailResult.Ok -> "send to ${r.email.value}"
    is EmailResult.Invalid -> "skip: ${r.reason}"
}"""
DJ = """final class Email {
    private final String value;
    private Email(String value) { this.value = value; }
    String value() { return value; }

    static EmailResult parse(String raw) {
        String[] parts = raw.trim().split("@", -1);
        return parts.length == 2 && !parts[0].isEmpty() && !parts[1].isEmpty()
                ? new EmailResult.Ok(new Email(raw.trim()))
                : new EmailResult.Invalid("expected name@domain");
    }
}

sealed interface EmailResult {
    record Ok(Email email) implements EmailResult {}
    record Invalid(String reason) implements EmailResult {}
}

static String target(String raw) {
    return switch (Email.parse(raw)) {                                // no default
        case EmailResult.Ok ok -> "send to " + ok.email().value();
        case EmailResult.Invalid bad -> "skip: " + bad.reason();
    };
}"""
from pat02_uml import factory_method as _fm, abstract_factory as _af
UML1 = {"title": "The creator asks for a Messenger, and a subclass or a function picks the class",
        "lead": "The roles of Factory Method in MessengerFactory, as a UML class diagram.",
        "svg": _fm(True), "phone": _fm(False),
        "caption": "A solid line with a hollow triangle means: extends. A dashed line with a hollow triangle means: implements. An open arrow means: uses. OrderNotices gets a Supplier, so it needs no subclass."}
UML4 = {"title": "The client asks one interface, and it gives each object of the set",
        "lead": "The roles of Abstract Factory in CourierFamilies, as a UML class diagram.",
        "svg": _af(True), "phone": _af(False),
        "caption": "A dashed line with a hollow triangle means: implements. An open arrow means: uses or makes. ship() knows only CourierServices, so it cannot mix two companies."}

L = {
 "id": "pat-02", "format": 2,
 "title": "Factory Method and Abstract Factory",
 "minutes": 65,
 "goal": "By the end, you can replace a constructor call with a factory that has a name, checks its input and chooses the class. You can also give a factory as a function, and group objects that must match behind one interface.",
 "before": [{"id": "pat-01", "idea": "A pattern is a name for a problem and the shape of its solution. An object gets what it needs through its constructor."},
            {"id": "fp-03", "idea": "A function can be an argument. `() -> Messenger` is a function that takes nothing and gives a `Messenger`."}],
 "warmup": {
  "q": "`List.of(1)` and `List.of(1, 2, 3)` both return a `List<Integer>`. What does `getClass()` give for the two lists?",
  "options": ["`ArrayList` for the two lists", "One private class for the two lists", "`List`, because the method is in that interface", "Two different classes, `List12` and `ListN`"],
  "answer": 3,
  "why": "`List.of` is a static factory, so it can return each class that it wants. On the test Mac with JDK 25, it gave `List12` for one element and `ListN` for three. A constructor cannot do that: `new X()` always gives an `X`."
 },
 "sections": [
  {"h": "A factory has a name, and it can choose the class", "body": S0, "figure": FIG0,
   "refs": [{"title": "DriverManager (Java SE 25 API)", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.sql/java/sql/DriverManager.html", "kind": "docs"}],
   "try": {"title": "Find the classes behind the factories", "minutes": 4,
    "steps": ["Open the file of the box. Write the class name that you expect for each of the first four lines.",
              "Run the command of the box from the `labs` folder, and compare.",
              "Run the Kotlin twin. Write the three classes that `listOf` gives."],
    "code": demo("FactoriesInTheJdk", "FactoriesInTheJdk"),
    "expect": "`List12` and `ListN`, then `RegularEnumSet` and `JumboEnumSet`. The two lines with `same` give `true`. The Kotlin `listOf` gives `EmptyList`, `Collections$SingletonList` and `Arrays$ArrayList`, for zero, one and three elements. The number of scripts is 171 on JDK 25, and it can be different on yours."}},
  {"h": "Ask for a messenger, and let a function pick the class", "body": S1, "uml": UML1, "figure": FIG1,
   "try": {"title": "The same notice, with two forms of the pattern", "minutes": 4,
    "steps": ["Run the command of the box, and find the last two lines.",
              "In `main`, change `FakeMessenger::new` to `EmailMessenger::new` (in Kotlin, `::EmailMessenger`). Write the new last line, and run.",
              "Make the same change for the subclass form. Count the lines of code that you must change or add. Then undo the changes."],
    "code": demo("MessengerFactory", "MessengerFactory"),
    "expect": "The first run ends with `with a subclass -> fake: nothing sent` and `test notices -> fake: nothing sent`. With `EmailMessenger::new`, the last line is `test notices -> email to anna: your order is on its way`. The function needs one change. The subclass form needs a new class."}},
  {"h": "No default in the switch of a factory", "body": S2, "figure": FIG2,
   "refs": [{"title": "JEP 441: Pattern Matching for switch", "url": "https://openjdk.org/jeps/441", "kind": "docs"}],
   "try": {"title": "Add a pigeon", "minutes": 5,
    "steps": ["Add `PIGEON` to the enum `Channel`, and run the command of the box. Read the error.",
              "Add a last branch that gives the fake messenger: `default -> new FakeMessenger();`, or `else -> FakeMessenger()` in Kotlin. Run again.",
              "Find the line for the pigeon. Then undo the two changes."],
    "code": demo("MessengerFactory", "MessengerFactory"),
    "expect": "The first build stops. Java says `the switch expression does not cover all possible input values`. Kotlin says `'when' expression must be exhaustive. Add the 'PIGEON' branch or an 'else' branch.` With the last branch, the build passes and prints `PIGEON -> fake: nothing sent`."}},
  {"h": "A factory that returns a result, and not an exception", "body": S3, "figure": FIG3,
   "refs": [{"title": "Coding conventions: names of factory functions (Kotlin documentation)", "url": "https://kotlinlang.org/docs/coding-conventions.html", "kind": "docs"},
            {"title": "Sealed classes and interfaces (Kotlin documentation)", "url": "https://kotlinlang.org/docs/sealed-classes.html", "kind": "docs"}],
   "try": {"title": "Let the compiler find the missing case", "minutes": 5,
    "steps": ["Run the command of the box, and read the three lines with `parse`.",
              "Add a fourth type: `data class Closed(val day: String) : SlotResult` in the interface. In Java, add `record Closed(String day) implements SlotResult {}`. Run, and read the error.",
              "Add a branch for `Closed` to `describe`, and no `else`. Run again."],
    "code": demo("CompanionFactoriesJava", "CompanionFactories", first="kotlin"),
    "expect": "The first run gives the three lines of the text, then `true` for the two fees of 250 and `false` for 400. With `Closed`, Kotlin says `Add the 'is Closed' branch or an 'else' branch.` Java says `the switch expression does not cover all possible input values`. With the branch, the program runs again."}},
  {"h": "One choice for a set that must match", "body": S4, "uml": UML4, "figure": FIG4,
   "try": {"title": "A wrong pair, and a third service", "minutes": 5,
    "steps": ["Run the command of the box. Find the two lines with a wrong pair.",
              "Add a third method to the interface: `Runnable canceller();`, or `fun canceller(): () -> Unit` in Kotlin. Write how many errors you expect, and run.",
              "Undo the change. Add `CARGO_BIKE` to the enum of the couriers, and run. Compare the number of errors, and undo it."],
    "code": demo("CourierFamilies", "CourierFamilies"),
    "expect": "The first two lines start with `wrong pair:`, and the other three lines come from a set that matches. The third service gives 2 errors, one for each class that makes a set. The new courier gives 1 error, in the factory. So a new set is cheap, and a new service is expensive."}}
 ],
 "analogy": "Picture a bakery. A customer asks for a loaf for sandwiches. The customer names no recipe and no oven. The baker picks the loaf, and gives it over the counter.\n\nThe customer is the code that uses an object. The baker is the factory, and the loaf is the object. If the bakery has a new oven tomorrow, the customer asks in the same way.\n\nThe picture breaks in one place. A baker who gets a strange order thinks about it, or asks. A factory with a `default` branch does not think. It gives the same loaf for each order that it does not know.",
 "in_your_world": "Search your code for `default ->` and `else ->` in a `switch` or a `when` that makes objects. Each one is a place where a new case goes wrong with no message. If the type is an enum or sealed, delete the branch, and read what the compiler says. In Spring, a method with `@Bean` is a factory method that the framework calls. A choice that depends on one request, such as the weight of a parcel, still needs your own factory.",
 "mistake": "The usual mistake is a factory for each class, with one implementation and one caller. It hides a constructor and gives nothing back.\n\nWrite a factory for one of these reasons:\n\n- The name helps the reader.\n- The input needs a check.\n- The class depends on data, or a test needs a different class.\n\nWith none of them, `new` is correct.",
 "compare": {
  "title": "A checked slot with a result, in Java and Kotlin",
  "java": {"title": "CompanionFactoriesJava.java", "src": jv("CompanionFactoriesJava", "static final class Slot {", "return new Ok(new Slot(day, hour));") + "\n    }\n}"},
  "kotlin": {"title": "CompanionFactories.kt", "src": kt("CompanionFactories", "class Slot private constructor", "else -> SlotResult.Ok") + "\n            }\n        }\n    }\n}"},
  "note": "The shape is the same: a private constructor, one factory, and a sealed result.\n\nThe place of the factory is different. Java has a `static` method. Kotlin has a function in the companion object, and Java code calls it with `Slot.Companion.parse(...)`, if it has no `@JvmStatic`.\n\nJava has no `operator fun invoke`. Its twin of `Fee(250)` is a method with a name: `Fee.of(250)`."
 },
 "worked": {
  "title": "Replace four constructors that look the same",
  "steps": [
   {"say": "An order goes to the door, or the customer collects it in the shop. Each kind can have a note. The old class has four constructors. Before you read on, say what `new OldDelivery(\"o-1\", \"after 5pm\")` makes.",
    "code": jv("DeliveryFactories", "static final class OldDelivery {", "OldDelivery(String orderId, String note)") + "\n}", "lang": "java",
    "alt_code": kt("DeliveryFactories", "private class OldDelivery {", "constructor(orderId: String, note: String)") + "\n}", "alt_lang": "kotlin"},
   {"say": "`DeliveryFactories` printed `collect in the shop, note 'after 5pm'`. Run it with `./gradlew :patterns:demo -Pmain=workbench.patterns.l02.DeliveryFactories`. Only the types of the parameters say it. Give each kind a factory with a name. The two factories return one sealed type.",
    "code": jv("DeliveryFactories", "sealed interface Delivery permits", "static Delivery toDoor") + "\n}", "lang": "java",
    "alt_code": kt("DeliveryFactories", "companion object {", "fun toDoor") + "\n}", "alt_lang": "kotlin"},
   {"say": "Where does the check of the weight go? Put it into the record, so that `new ToDoor(...)` cannot go around it. A call with 0 g gave `a parcel needs a weight`.",
    "code": jv("DeliveryFactories", "record Collect(", "if (grams <= 0)") + "\n    }\n}", "lang": "java",
    "alt_code": kt("DeliveryFactories", "data class Collect(", "init { require") + "\n}", "alt_lang": "kotlin"},
   {"say": "The two kinds need different work. One `switch` with no `default` plans it. The demo gave `shelf behind the till: o-1`, and `van: o-2` for 12,000 g. In Kotlin, named arguments remove a part of the problem: `ToDoor(orderId = \"o-2\", grams = 12_000, note = \"\")`.",
    "code": jv("DeliveryFactories", "static String plan", "};") + "\n}", "lang": "java",
    "alt_code": kt("DeliveryFactories", "private fun plan", "is Delivery.ToDoor ->") + "\n}", "alt_lang": "kotlin"}
  ]
 },
 "lab": {
  "title": "A parcel factory, and a set of services for each courier",
  "minutes": 15,
  "files": ["labs/patterns/src/main/kotlin/workbench/patterns/l02/Parcel.kt", "labs/patterns/src/main/kotlin/workbench/patterns/l02/CourierServices.kt", "labs/patterns/src/main/kotlin/workbench/patterns/l02/Shipping.kt"],
  "run": "./gradlew :patterns:test --tests 'workbench.patterns.l02.*'",
  "steps": [
   "Run the tests from the `labs` folder. On the test Mac, nine of nine failed with `NotImplementedError`. Then read the comments in the three files.",
   "Write `Parcel.parse`. Do the three checks in the order of the comment, and use its exact reasons. Only `parse` calls the private constructor.",
   "Write `CourierServices.forCourier`, with a `when` and no `else`. One private class with three settings can serve the two companies.",
   "Write `Shipping.ship` as a `when` on `Parcel.parse(weight)`. Call `servicesFor` only for a valid parcel.",
   "Run the tests again, until all nine pass."
  ],
  "hints": [
   "`raw.trim().split(\" \")` gives the number and the unit. `toDoubleOrNull()` gives `null` for a text that is not a number.",
   "Multiply the kilograms by 1,000, and then call `roundToInt()`. Do the check `grams <= 0` after that.",
   "`Booker { parcel, orderId -> ... }` makes a booker from a lambda. `require(condition) { message }` throws `IllegalArgumentException`."
  ],
  "done_when": "All nine tests in `FactoryTest` pass, and no `when` has an `else` for a courier."
 },
 "drill": {
  "title": "A factory with a sealed result from memory",
  "minutes": 5,
  "prompt": "Close this page. Write `Email` with a private constructor and a factory `parse(raw)`, in Kotlin or in Java. It returns `Ok(email)` when the trimmed text has one `@` with something on each side. If not, it returns `Invalid(reason)`. Then write a caller with a `when` (or a `switch`) that has no `else`.",
  "answer": {"lang": "kotlin", "src": DK, "alt": {"lang": "java", "src": DJ}}
 },
 "recap": [
  "A static factory has a name, and it can return an existing object or choose the class.",
  "Give the code that uses an object a function that makes it. A constructor reference is the shortest factory.",
  "A `switch` in a factory has no `default`. Then a new case is a compiler error, and not a wrong object.",
  "Return a sealed result for an answer that the caller must handle. Throw for an error in the program.",
  "An abstract factory makes a set that matches. A new set is cheap, and a new kind of object in the set is expensive."
 ],
 "quiz": [
  {"q": "What can a static factory do that a constructor can never do?",
   "options": ["Return a different class for a different input", "Check its arguments and throw an exception", "Be private, so that no other class can call it", "Take a function as an argument"],
   "answer": 0,
   "why": "A constructor always makes a new object of its own class. `List.of` gave `List12` for one element and `ListN` for three. The other three things are possible with a constructor too."},
  {"q": "A factory has `case SMS`, `case EMAIL` and `default -> new FakeMessenger()`. A person adds `POST`, for letters, to the enum. What occurs?",
   "options": ["The build stops at the factory", "The notices by post go to the fake messenger", "The `switch` throws at the first letter", "The notices by post go out as email"],
   "answer": 1,
   "why": "The `default` takes each new constant, so the build passes. In the demo, the new channel printed `fake: nothing sent`. With no `default`, the compiler stops at this line."},
  {"q": "In Kotlin, `Fee(250)` must give the same object each time, and the call must look like a constructor. What do you write?",
   "options": ["A secondary constructor with a cache", "A `data class` with a default argument", "An `init` block that returns the old object", "`operator fun invoke` in the companion object"],
   "answer": 3,
   "why": "A constructor always makes a new object, and an `init` block returns nothing. `operator fun invoke` is a function, so it can return an object that exists. In the demo, `Fee(250) === Fee(250)` gave `true`."},
  {"q": "Your interface makes a booker and a tracker, and you have three sets: bike, van and test. Now each company must also cancel a booking. What changes?",
   "options": ["Only the factory, with one new branch", "Only the set of the van company", "The interface and all three sets", "Nothing: you add one new class"],
   "answer": 2,
   "why": "Each class that makes a set must have the new method. In the demo with two such classes, the compiler gave two errors. A new company is the cheap change: one branch."},
  {"q": "A Kotlin class has `companion object { val cache = loadPrices(); fun of(code: String) = Price(code) }`. When does `loadPrices()` run?",
   "options": ["At the first call of `Price.of(...)`", "At the first read of `cache`, and not before", "At each call of `Price.of(...)`", "At the start of the program, before `main`"],
   "answer": 0,
   "why": "The first use of the class initializes its companion, and each `val` in it. In `FirstUse`, a call of `currency()` built the `val` of the companion. For a load at the first read, write `val cache by lazy { loadPrices() }`.",
   "from": "pat-01"}
 ],
 "flashcards": [
  {"front": "Name three things that a static factory can do, and a constructor cannot.", "back": "It has a name, it can return an object that exists already, and it can choose the class from the input."},
  {"front": "Why does the `switch` in a factory have no `default`?", "back": "A new constant is then a compiler error at the factory. With `default`, the new case gets a wrong object with no message."},
  {"front": "What replaces the subclass of the pattern Factory Method?", "back": "A function that makes the object: `Supplier<Messenger>` or `() -> Messenger`, for example `FakeMessenger::new`."},
  {"front": "Where is the factory of a Kotlin class?", "back": "In its companion object. It can also be a function at the top of a file with the name of the interface, such as `Job()`."},
  {"front": "When does a factory return a sealed result, and when does it throw?", "back": "It returns a result for bad input that the caller must handle. It throws for an error in the program."},
  {"front": "What problem does Abstract Factory solve?", "back": "Objects that must match. One choice gives the full set, so a wrong pair is not possible."},
  {"front": "Abstract Factory: which change is cheap, and which one is expensive?", "back": "A new set is cheap: one branch. A new kind of object is expensive: the interface and each set change."}
 ],
 "terms": [
  {"term": "Static factory method", "plain": "A static method that returns an object of its type. You call it in place of a constructor."},
  {"term": "Factory Method", "plain": "The pattern where the code that uses an object does not pick its class. A subclass or a function picks it."},
  {"term": "Constructor reference", "plain": "A constructor as a function: `FakeMessenger::new` in Java, `::FakeMessenger` in Kotlin."},
  {"term": "Abstract Factory", "plain": "An interface that makes a set of objects that match, with one implementation for each set."},
  {"term": "Sealed result", "plain": "A sealed type with one subtype for each answer. The caller must handle each of them."},
  {"term": "Companion object", "plain": "A Kotlin object that belongs to a class. It is the usual place for the factories of the class."}
 ],
 "explain_back": {
  "prompt": "Explain to a person on your team why `forCourier` has no `else` branch. Then explain why `Shipping` takes a function `(Courier) -> CourierServices`, and does not call `forCourier`.",
  "answer": "With no `else`, the `when` names each courier. When a person adds `CARGO_BIKE`, the build stops at the factory until we decide which company serves it. With an `else`, the new courier gets a wrong company, and nobody sees it. `Shipping` takes a function, so it does not know which companies exist. The program gives it `CourierServices::forCourier`. A test gives it a lambda with a fake set, and checks which courier was asked for."
 },
 "deeper": {
  "minutes": 4,
  "body": "`DriverManager` is a factory for classes that did not exist when it was written. At its first use, it calls `ServiceLoader.load(Driver.class)`. The `ServiceLoader` finds each driver that a jar names in the file `META-INF/services/java.sql.Driver`. Then `getConnection(url)` gives the URL to one driver after another, until one accepts it. If none does, it throws `No suitable driver found for` and the URL.\n\nNot measured on the test Mac, because the labs have no database driver. Source: the source code of `DriverManager` in JDK 25.\n\nYou can use the same mechanism. Write an interface, name each implementation in a file `META-INF/services/<the name of the interface>`, and call `ServiceLoader.load(YourInterface.class)`."
 },
 "sources": [
  {"title": "DriverManager (Java SE 25 API)", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.sql/java/sql/DriverManager.html"},
  {"title": "Coding conventions (Kotlin documentation)", "url": "https://kotlinlang.org/docs/coding-conventions.html"},
  {"title": "Sealed classes and interfaces (Kotlin documentation)", "url": "https://kotlinlang.org/docs/sealed-classes.html"},
  {"title": "JEP 441: Pattern Matching for switch", "url": "https://openjdk.org/jeps/441"},
  {"title": "Using the @Bean annotation (Spring Framework documentation)", "url": "https://docs.spring.io/spring-framework/reference/core/beans/java/bean-annotation.html"}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/pat02_stage.py)
from pat02_stage import STAGE
L["stage"] = STAGE
save(L, 5.5)
