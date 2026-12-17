"""Lesson pat-04, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/pat04.py

Each output and each compiler message in this lesson comes from a run or a compile of a lab demo on the test Mac
(Apple M2 Max, 12 cores, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21, Gradle with --offline). The runs are listed in
brief/retrofit/pat-04.md. The isometric scene is in brief/gen/iso/pat-04.js.
"""
import json, pathlib, re, sys, textwrap
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, figure, iso, sequence

UNIT = "l04"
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

# ------------------------------------------------------------------ part 1 (the video is at this index)
S0 = """Write one class that translates between your code and a program that you cannot change. That class is an adapter. The words of the other program stop there.

The shop books deliveries with the old library of a courier company. The library wants XML, which is text with tags. It answers in XML, and it throws `IOException` when the office of the courier is closed.

Do not call it from each part of the shop. Write an interface in your own words first. This interface is a **port**:

```java
interface Courier { String book(String address, int grams); }
```

```kotlin
fun interface Courier { fun book(address: String, grams: Int): String }
```

Then write the adapter. It implements the port, and it has the old library in a field:

""" + pair(jv("XmlAdapterDemo", "record OldCourierAdapter", "throw new CourierUnavailable") + "\n        }\n    }\n}", kt("XmlAdapterDemo", "class OldCourierAdapter", "throw CourierUnavailable") + "\n        }\n    }\n}") + """

The adapter translates three things: the request, the answer and the error. Most people forget the error. On """ + MACHINE + """, the demo printed:

```text
booked, ref R-2500
caller sees CourierUnavailable: courier unreachable
```

What occurs with no `catch`? Java stops the build with `unreported exception IOException`, because the port does not declare it. Kotlin has no checked exceptions, so it compiles the same error. Then the demo printed this:

```text
caller sees IOException: courier office closed: 503
```

The error of the courier went through your port. Now each caller must know about the courier. In Kotlin, you must find this leak, and the compiler does not help.

For a port with one method, a lambda is sufficient. `Courier { _, grams -> "QUICK-$grams" }` is an adapter, and it is a good fake for a test.

Next action: run the box below, and then delete the `catch` in each language."""
def talk(wide):
    label = ("The shop, the adapter and the library of the courier talk in turns. The shop calls book with an address and 2500 grams. The adapter sends a parcel tag in XML to the library. The library answers with an ok tag that has the "
             "reference R-2500. The adapter gives the text R-2500 to the shop. When the office is closed, the library throws an IOException, and the adapter throws CourierUnavailable to the shop.")
    return sequence(label, [("The shop", "sky"), ("The adapter", "mint"), ("The courier library", "stone")] if wide else [("Shop", "sky"), ("Adapter", "mint"), ("Library", "stone")],
                    [("call", 0, 1, ("book(address, 2500)", "book()")), ("call", 1, 2, ("<parcel grams='2500' ...>", "<parcel ...>")), ("reply", 2, 1, ("<ok ref='R-2500'/>", "<ok ref=...>")),
                     ("reply", 1, 0, "R-2500"), ("reply", 2, 1, ("or an IOException", "IOException")), ("reply*", 1, 0, ("CourierUnavailable", "our exception"))], wide)

FIG0 = figure("The adapter translates the request, the answer and the error",
              "Two bookings, from the top to the bottom: one with an answer, and one with an error. A dashed line is what comes back.",
              talk(True), talk(False),
              "From `XmlAdapterDemo`. The message in colour is `CourierUnavailable`, the translation that Kotlin lets you forget.")

# ------------------------------------------------------------------ part 2
S1 = """Use a function as the adapter when you only change data from one form to another. You need no port and no class.

A supplier sends its price list as rows with its own names: `qty`, `unit` and `avail`. One of its units is the pound, `LB`. The shop wants its own `Product`, with grams. In Kotlin, write an extension function on the type of the supplier. In Java, write a static method:

```kotlin
fromSupplier.map { it.toProduct() }
```

```java
fromSupplier.stream().map(ExtensionAdaptersJava::toProduct).toList();
```

The full function is in the section "Java and Kotlin" of this lesson. The demo printed:

```text
Product(code=T-1001, grams=2500, inStock=true)
Product(code=T-1002, grams=680, inStock=true)
Product(code=T-1003, grams=10000, inStock=false)
```

The second row had 1.5 pounds. No other part of the shop must know that pounds exist.

An extension function lets you call your own function as if it were a method of the class of the supplier. It does not change that class. `javap` shows what it is: a static method, `toProduct(SupplierItem)`. So the two languages have the same adapter, and only the call is different.

Two rules:

1. Keep the function near the code that talks to the supplier. In a general file such as `Utils.kt`, all the code sees the type of the supplier.
2. Use it for data only. An extension function cannot implement a port, and a test cannot replace it with a fake. For a call to a different program, write a port and an adapter.

What about a unit that you do not know? Throw. The function has an `else` that stops with `unknown unit OZ`. A wrong weight is worse than an error.

Next action: run the box below, and write the grams of the new row first."""
def fields(wide):
    label = ("One row of the supplier and the product of the shop, field by field. The code T-1002 goes to code. The quantity 1.5 and the unit LB go together into one field: 680 grams. avail Y goes to inStock true. "
             "No field of the product has a unit.")
    W, w, h, st = (700, 220, 34, 44) if wide else (340, 138, 34, 44)
    s = Svg(W, 206, label)
    lx, rx = (40, 440) if wide else (6, 196)
    s.text(lx + w / 2, 18, "The row of the supplier" if wide else "SupplierItem", "cap").text(rx + w / 2, 18, "The product of the shop" if wide else "Product", "cap")
    for i, t in enumerate(("code = T-1002", "qty = 1.5", "unit = LB", "avail = Y")):
        s.card(lx, 30 + i * st, w, h, t, "peach")
    for r, t, hue in ((0, "code = T-1002", "sky"), (1.5, "grams = 680", "acc"), (3, "inStock = true", "sky")):
        s.card(rx, 30 + r * st, w, h, t, hue)
    cy = lambda r: 30 + r * st + h / 2
    for a, b in ((0, 0), (1, 1.5), (2, 1.5), (3, 3)):
        s.line(lx + w + 3, cy(a), rx - 6, cy(b) + (b - a) * -8, "ln", True)
    if wide:
        s.text(350, 40, "toProduct()", "cap sm mute")
    return s.svg()

FIG1 = figure("One function changes pounds to grams, and pounds stop there",
              "The second row of the price list, and the product that `toProduct()` makes from it. Two fields of the supplier become one field of the shop.",
              fields(True), fields(False),
              "From `ExtensionAdapters` and its Java twin on the test Mac. 1.5 pounds is 680.4 grams, and the function rounds it. The other two rows are 2.5 KG and 10 KG.")

# ------------------------------------------------------------------ part 3
S2 = """Put a job with more than one step behind one method. That class is a facade. It owns the order of the steps, and the repair after a failure.

An order in the shop has three steps: reserve the product, book a van, and tell the customer. The website, the phone line and the shop counter all take orders. If each one does the three steps itself, you get three versions, and each has its own errors. One class with one method ends that:

""" + pair(jv("FrontDeskDemo", "String order(String product", "return booking;") + "\n}", kt("FrontDeskDemo", "fun order(product", "return booking") + "\n}") + """

Think of the reception in a hotel. You want to leave early. You ask the desk one time. The desk takes a lunch box from the kitchen, books a taxi and calls your room. You do not know the number of the kitchen.

The important lines are in the `catch`. `FrontDeskDemo` sends one order to Mill Lane, and one to Gull Island, where no van goes:

```text
booking: V-flour
failed: no van goes to Gull Island; still reserved: [flour]
```

The sugar for Gull Island is back in the stock. Without the `catch`, the line ended with `[flour, sugar]`. Then the shop has sugar that nobody can buy.

Why does the desk reserve first? If it books the van first, a van can come for flour that the shop does not have. The facade is the one place that makes this decision, and you can test it.

A facade must stay small. It calls the parts in the correct order, and it does no other work: no change of units, and no codes of a different program. If it has forty methods, divide it by job, such as one desk for orders and one for returns.

Next action: run the box below, and then remove the `catch`."""
ISO2 = iso("pat-04", "reception")   # the scene is in brief/gen/iso/pat-04.js
FIG2 = figure("The guest asks one time, and the desk does the three steps", "A facade is a reception desk: one request in, and the steps in the correct order.", ISO2["svg"], ISO2["phone"],
              "The steps of `FrontDesk.order`: reserve the stock, book a van, tell the customer. If no taxi comes, the desk gives the lunch box back.", legend=ISO2["legend"])

# ------------------------------------------------------------------ part 4
S3 = """Let the code of the shop know only ports, and write one adapter for each outside program. Then you can replace such a program, and the code of the shop does not change.

`PortsDemo` has one desk and one port, `Store`. Two programs can hold the stock:

- The old one answers with a text: `00|H4711` for a hold, and `51|` for no stock.
- The new one answers with a number, and -1 for no stock. It throws `TimeoutException` when it is slow.

Each has its own adapter. The desk gets three possible answers, in the words of the shop:

""" + pair(jv("PortsDemo", "sealed interface Answer", "record Closed") + "\n}", kt("PortsDemo", "sealed interface Answer", "data object Closed") + "\n}") + """

The same desk worked with the two programs, and with a lambda for a test. Three of the seven lines:

```text
old program, 60 kg flour: refused, no stock
new program, 60 kg flour: refused, no stock
new program, 1 kg tea: try again later
```

`51|` and -1 became the same answer. The timeout became "try again later". No code and no exception of the two programs came to the desk.

This plan has the name ports and adapters, or hexagonal architecture. Alistair Cockburn described it. The code of your business is in the middle. Adapters are at the edge, one for each outside program, and a facade is often the door for the callers.

A layer of adapters that keeps the model of an outside program out of your code has a second name: anti-corruption layer. It comes from Eric Evans and his book *Domain-Driven Design*.

How do you find a hole in it? Search your code for the words of the outside program. If you find `"51"` or `TimeoutException` outside the adapter, the translation is not complete.

Next action: run the box below, and then find each class that knows the code 00."""
ISO3 = iso("pat-04", "ports")   # the scene is in brief/gen/iso/pat-04.js
FIG3 = figure("The desk knows only its port, and each outside program has its own adapter at the edge",
              "The order desk in the middle, and two programs outside it. The door in front of each program is its adapter: it changes the words of the program into an answer of the shop.",
              ISO3["svg"], ISO3["phone"],
              "From `PortsDemo`, for 60 kg of flour: `51|` and -1 became the same answer, `NoStock`. A hold is `00|H4711` or 13711, and the desk gets `Held`. A test puts a lambda behind the same port.", legend=ISO3["legend"])

# ------------------------------------------------------------------ the record
DJ = """interface DistrictOf { Optional<String> district(String postcode); }

record PostcodeDistricts(PostcodeClient client) implements DistrictOf {
    @Override
    public Optional<String> district(String postcode) {
        try {
            String raw = client.lookup(postcode);                  // their format: "Mill Lane;OLD TOWN"
            String[] parts = raw.split(";", 2);
            return parts.length < 2 || parts[1].isBlank() ? Optional.empty() : Optional.of(parts[1].trim());
        } catch (LookupException e) {
            return Optional.empty();                               // their error stops here
        }
    }
}"""
DK = """fun interface DistrictOf { fun district(postcode: String): String? }

class PostcodeDistricts(private val client: PostcodeClient) : DistrictOf {
    override fun district(postcode: String): String? =
        try {
            client.lookup(postcode)                                // their format: "Mill Lane;OLD TOWN"
                .split(';', limit = 2)
                .getOrNull(1)
                ?.trim()
                ?.takeIf { it.isNotEmpty() }
        } catch (e: LookupException) {
            null                                                   // their error stops here
        }
}"""
from pat04_uml import adapter as _adapter, facade as _facade, ports as _ports
UML0 = {"title": "The shop knows only the port, and the adapter has the outside program",
        "lead": "The roles of Adapter in XmlAdapterDemo, as a UML class diagram.",
        "svg": _adapter(True), "phone": _adapter(False),
        "caption": "A dashed line with a hollow triangle means: implements. A filled diamond means: has a field. A dashed open arrow means: throws. No word of the old client goes past the adapter."}
UML2 = {"title": "Each caller makes one call, and the facade does the steps in order",
        "lead": "The roles of Facade in FrontDeskDemo, as a UML class diagram.",
        "svg": _facade(True), "phone": _facade(False),
        "caption": "An open arrow means: uses. The numbers show the order of the steps. Step 3 gives the stock back when the van fails."}
UML3 = {"title": "The desk knows one port, and each outside program has its own adapter",
        "lead": "Ports and adapters in PortsDemo, as a UML class diagram.",
        "svg": _ports(True), "phone": _ports(False),
        "caption": "A dashed line with a hollow triangle means: implements. A filled diamond means: has a field. The codes on a line stay in that adapter."}

L = {
 "id": "pat-04", "format": 2,
 "title": "Adapter and Facade",
 "minutes": 55,
 "goal": "By the end, you can put an outside program behind an adapter, so that its types, codes and exceptions stay there. You can also put a job with more than one step behind a facade that repairs a failure.",
 "before": [{"id": "pat-02", "idea": "A sealed result has one type for each answer. A `switch` on it has no `default`."},
            {"id": "pat-01", "idea": "An object gets what it needs through its constructor, so a test can give it a fake."}],
 "warmup": {
  "q": "Your Kotlin class implements `fun interface Courier { fun book(address: String, grams: Int): String }`. In it, you call an old library that throws `IOException`, and you write no `try`. The office of the courier is closed. What occurs?",
  "options": ["The code does not compile", "The caller of `book` gets the `IOException`", "Kotlin puts the `IOException` in a `RuntimeException`", "`book` returns an empty text"],
  "answer": 1,
  "why": "Kotlin has no checked exceptions, so the code compiles, and the exception goes through your interface. In Java, the same class does not compile. Part 1 shows the two results."
 },
 "sections": [
  {"h": "One class translates, and the rest of your code does not know", "body": S0, "uml": UML0, "figure": FIG0,
   "refs": [{"title": "Exceptions (Kotlin documentation)", "url": "https://kotlinlang.org/docs/exceptions.html", "kind": "docs"}],
   "try": {"title": "Delete the catch, and see who complains", "minutes": 5,
    "steps": ["Run the command of the box, and read the three lines.",
              "In the Java file, delete the `try` and the `catch` in `OldCourierAdapter.book`, and keep the two lines of the `try`. Write what you expect, and run.",
              "Do the same in the Kotlin twin, and run it. Then undo the two changes."],
    "code": demo("XmlAdapterDemo", "XmlAdapterDemo"),
    "expect": "The first run ends with `lambda adapter: QUICK-990`. Without the `catch`, Java stops: `unreported exception IOException; must be caught or declared to be thrown`. Kotlin compiles, with no warning, and prints `caller sees IOException: courier office closed: 503`."}},
  {"h": "For data, a function is the adapter", "body": S1, "figure": FIG1,
   "refs": [{"title": "Extensions (Kotlin documentation)", "url": "https://kotlinlang.org/docs/extensions.html", "kind": "docs"}],
   "try": {"title": "Half a pound of tea", "minutes": 4,
    "steps": ["Run the command of the box, and read the row in pounds.",
              "Add the row `SupplierItem(\"T-1004\", \"0.5\", \"LB\", \"N\")` to the list (in Java, with `new`). Write its grams, and run.",
              "Change `LB` in your row to `OZ`, and run again. Then undo the changes."],
    "code": demo("ExtensionAdaptersJava", "ExtensionAdapters", first="kotlin"),
    "expect": "The new row gives `grams=227` and `inStock=false`, because half a pound is 226.8 grams. With `OZ`, the program stops with `IllegalStateException: unknown unit OZ`."}},
  {"h": "One call for a job with three steps", "body": S2, "uml": UML2, "figure": FIG2,
   "try": {"title": "Remove the repair", "minutes": 5,
    "steps": ["Run the command of the box, and read the last line.",
              "Delete the `try` and the `catch` around the booking of the van, and keep the booking. Write the new last line, and run.",
              "Undo it. In Java only, rename the component `notifier` of the record to `notify`, also in `order`, and run. Read the error, and undo it."],
    "code": demo("FrontDeskDemo", "FrontDeskDemo"),
    "expect": "The first run ends with `still reserved: [flour]`. Without the `catch`, it ends with `[flour, sugar]`. The new name gives `illegal record component name notify`: each Java object already has a method `notify()`."}},
  {"h": "A new outside program is one new adapter", "body": S3, "uml": UML3, "figure": FIG3,
   "refs": [{"title": "Hexagonal architecture (Alistair Cockburn)", "url": "https://alistair.cockburn.us/hexagonal-architecture", "kind": "read"},
            {"title": "Anti-corruption layer pattern (Azure Architecture Center)", "url": "https://learn.microsoft.com/en-us/azure/architecture/patterns/anti-corruption-layer", "kind": "read"}],
   "try": {"title": "One desk, two programs and a fake", "minutes": 4,
    "steps": ["Run the command of the box, and compare the lines of the two programs.",
              "Search the file for the code `\"00`. Count the classes that use it, and do not count `OldProgram`.",
              "Add a fourth answer to `Answer`: `record Partly(int kilos) implements Answer {}`, or `data class Partly(val kilos: Int) : Answer`. Run, and read which class the compiler names. Then undo it."],
    "code": demo("PortsDemo", "PortsDemo"),
    "expect": "Seven lines. 60 kg of flour gives `refused, no stock` from the two programs. One class uses the code 00: `OldStore`, the adapter of the old program. With the fourth answer, the build stops in the desk: `the switch expression does not cover all possible input values`. The two adapters still compile."}}
 ],
 "analogy": "Picture a hotel in a different country. The socket in the wall does not fit your charger. You put a travel plug between them. The socket stays the same, and the charger stays the same. The travel plug is the adapter.\n\nIn the morning, you want to leave early. You go to the reception desk and ask one time. The desk takes a lunch box from the kitchen, books a taxi, and calls your room. If no taxi comes, the desk gives the lunch box back. The desk is the facade.\n\nThe picture breaks in one place. A travel plug fits, or it does not. An adapter in code can fit and still be wrong: it translates the answers, and it lets the errors through.",
 "in_your_world": "Pick one outside program that your service calls. Search your code for its package name, its error codes and its exception classes. Each file that you find, and that is not the adapter, has a leak.\n\nThen look at the job that has the most steps in your service. Who calls the steps? If two controllers each have the list of steps, they need one facade. Look at the `catch` in it, and ask which step it must undo.",
 "mistake": "The usual mistake is an adapter that catches the exception and puts it in a `RuntimeException`. Then a caller reads `getCause()` and looks for the class of the outside program. The type changed, but the caller still knows the program.\n\nGive the caller an answer in your own words: `CourierUnavailable`, or a type of a sealed result. Keep the old exception as the cause, only for the log.",
 "compare": {
  "title": "The function that adapts the rows of the supplier",
  "java": {"title": "ExtensionAdaptersJava.java", "src": jv("ExtensionAdaptersJava", "record SupplierItem", "record Product") + "\n\n" + jv("ExtensionAdaptersJava", "static Product toProduct", 'item.avail()') + "\n}"},
  "kotlin": {"title": "ExtensionAdapters.kt", "src": kt("ExtensionAdapters", "class SupplierItem", "data class Product") + "\n\n" + kt("ExtensionAdapters", "fun SupplierItem.toProduct", "inStock = avail") + "\n    )\n}"},
  "note": "In the class file, the two are the same: a static method with the row as its first parameter.\n\nThe call is different. Kotlin has `item.toProduct()`, and your editor offers it after `item.`. Java has `toProduct(item)`.\n\nThe two have a last branch that throws. The units come as text from a different company, so the compiler cannot list them. That is the case where a `default` is correct."
 },
 "worked": {
  "title": "Put a map service behind a port",
  "steps": [
   {"say": "The price of a delivery is 2.00, plus 0.50 for each kilometer. The pricer asks a map service of a different company. Before you read on, count the things in this class that belong to the map service.",
    "code": jv("DistanceDemo", "static final class OldPricer", "return 200") + "\n    }\n}", "lang": "java",
    "alt_code": kt("DistanceDemo", "class OldPricer", "return 200") + "\n    }\n}", "alt_lang": "kotlin"},
   {"say": "There are three: the client class, the format of the text, and the exception. In `DistanceDemo` (run `./gradlew :patterns:demo -Pmain=workbench.patterns.l04.DistanceDemo`), the caller of this class saw `RouteException: no road, code 404`. Write the port first, in the words of the shop: places in, and kilometers or nothing out.",
    "code": jv("DistanceDemo", "interface Distances", "return km.isPresent()") + "\n    }\n}", "lang": "java",
    "alt_code": kt("DistanceDemo", "fun interface Distances", "distances.km(") + "\n}", "alt_lang": "kotlin"},
   {"say": "Move the three things into the adapter. Why does it return nothing, and not throw? The port promises \"kilometers or nothing\". The pricer decides what that means.",
    "code": jv("DistanceDemo", "record MapDistances", "return OptionalDouble.empty()") + "\n        }\n    }\n}", "lang": "java",
    "alt_code": kt("DistanceDemo", "class MapDistances", "null") + "\n        }\n}", "alt_lang": "kotlin"},
   {"say": "Put the parts together. The demo gave 410 cents for 4.2 km, and no price for Gull Island. A test of the pricer needs no map service, only a lambda. It gave 400 cents for 4 km.",
    "code": "Pricer pricer = new Pricer(new MapDistances(new RouteClient()));\npricer.priceCents(\"12 Mill Lane\");   // OptionalLong[410]\npricer.priceCents(\"Gull Island\");    // OptionalLong.empty\n\nnew Pricer((from, to) -> OptionalDouble.of(4.0)).priceCents(\"12 Mill Lane\");   // a test: OptionalLong[400]", "lang": "java",
    "alt_code": "val pricer = Pricer(MapDistances(RouteClient()))\npricer.priceCents(\"12 Mill Lane\")   // 410\npricer.priceCents(\"Gull Island\")    // null\n\nPricer { _, _ -> 4.0 }.priceCents(\"12 Mill Lane\")   // a test: 400", "alt_lang": "kotlin"}
  ]
 },
 "lab": {
  "title": "An adapter for the old warehouse, and a desk for orders",
  "minutes": 15,
  "files": ["labs/patterns/src/main/java/workbench/patterns/l04/WarehouseAdapter.java", "labs/patterns/src/main/java/workbench/patterns/l04/OrderDesk.java"],
  "run": "./gradlew :patterns:test --tests 'workbench.patterns.l04.*'",
  "steps": [
   "Run the tests from the `labs` folder. On the test Mac, ten of ten failed. Then read `OldWarehouseSystem.java`, `Warehouse.java` and `Units.java`, and do not change them.",
   "Write `WarehouseAdapter.reserve`: translate the arguments, call `old.hold`, and translate the answer with a `switch`. A `WarehouseException` becomes `Unavailable`. Run again: five tests pass.",
   "Write `OrderDesk.place` as a `switch` on the result, with no `default`. For `Reserved`, write into the order book first, and then send the message.",
   "Put a `try` around the message only. A mail server that is down must not cancel an order.",
   "Run the tests again, until all ten pass."
  ],
  "hints": [
   "`raw.split(\"\\\\|\", -1)` divides the answer at the `|`. The two backslashes are necessary, because `split` takes a regular expression.",
   "The codes from the warehouse are text, so this one `switch` needs a `default`. It gives `Refused(\"warehouse code \" + code)`.",
   "In a `switch` expression, `yield` gives the value of a block with more than one line."
  ],
  "done_when": "All ten tests in `AdapterFacadeTest` pass, and `OrderDesk` has no code of the warehouse."
 },
 "drill": {
  "title": "An adapter from memory",
  "minutes": 5,
  "prompt": "Close this page. An outside class `PostcodeClient` has the method `lookup(postcode)`. It returns a text such as `\"Mill Lane;OLD TOWN\"`, and it throws `LookupException`. Your port is `DistrictOf`, with one method: a postcode in, and a district or nothing out. Write the port and the adapter. A text with no district gives nothing, and the exception must not come out.",
  "answer": {"lang": "java", "src": DJ, "alt": {"lang": "kotlin", "src": DK}}
 },
 "recap": [
  "An adapter makes a program that you cannot change fit your own interface, the port.",
  "It translates the request, the answer and the error. Kotlin does not warn you when you forget the error.",
  "For data, one function is sufficient: an extension function in Kotlin, a static method in Java.",
  "A facade gives one call for a job with more than one step. It owns the order, and the repair after a failure.",
  "Your code knows only ports. Then a new outside program is one new adapter."
 ],
 "quiz": [
  {"q": "An adapter catches `WarehouseException` and throws a `RuntimeException` with it as the cause. The desk reads `getCause() instanceof WarehouseException` to decide if it tries again. What is wrong?",
   "options": ["Nothing, because the exception is unchecked now", "A `RuntimeException` cannot have a checked exception as its cause", "The desk still knows the old warehouse program", "The warehouse program must decide if the desk tries again"],
   "answer": 2,
   "why": "The type changed, but the desk still names the class of the warehouse program. With a new warehouse, the desk must change. Give it an answer in your own words, such as `Unavailable`."},
  {"q": "Which line is correct for an adapter in Kotlin?",
   "options": ["An `IOException` in it can go through your port, and the code compiles", "The compiler makes you catch the checked exceptions of a Java library", "An extension function can implement your port", "A lambda cannot implement a `fun interface`"],
   "answer": 0,
   "why": "Kotlin has no checked exceptions. In the demo, the caller saw `IOException: courier office closed: 503`. An extension function is a static method, so it cannot implement an interface. And a lambda can implement a `fun interface`."},
  {"q": "A facade reserves the stock and then books a van. The van company says no. What must the facade do?",
   "options": ["Return the booking with an empty number", "Give the stock back, and then report the failure", "Try each van company in the country", "Tell the caller to give the stock back"],
   "answer": 1,
   "why": "The facade owns the repair. In the demo without it, the sugar stayed in the list: `still reserved: [flour, sugar]`. If the caller must do it, each caller needs the same code, and one of them forgets it."},
  {"q": "The shop gets a new warehouse program. It throws `TimeoutException` where the old one threw `WarehouseException`. The code has ports and adapters. What do you write?",
   "options": ["A new `catch` in the desk, and one in each caller", "A new port with the new exception in it", "An `if` in the old adapter that asks which program runs", "One new adapter, and nothing in the desk"],
   "answer": 3,
   "why": "The desk never saw the old exception, so it does not change. In `PortsDemo`, the same desk worked with the two programs. The new adapter made `Closed` from the timeout."},
  {"q": "The shop has an adapter for each of its two couriers. The type `Courier` is an enum. Where do you pick the adapter?",
   "options": ["In one factory, with a `switch` and no `default`", "In each caller, with an `if` on the weight", "In the desk, with a search in the address", "In each adapter, which first asks if the parcel is for it"],
   "answer": 0,
   "why": "To pick a class is the job of a factory. With no `default`, a third courier is a compiler error in that one place. Give the result to the desk through its constructor.",
   "from": "pat-02"}
 ],
 "flashcards": [
  {"front": "What does an adapter translate?", "back": "The request, the answer and the error. The words of the outside program stay in the adapter."},
  {"front": "What is a port?", "back": "An interface in your own words. Your code depends on it, and an adapter implements it."},
  {"front": "A Kotlin adapter has no `catch` for an `IOException`. Does it compile?", "back": "Yes, with no warning. The exception goes to the caller. Java stops the build."},
  {"front": "What is an extension function in the class file?", "back": "A static method. Its first parameter is the object in front of the dot."},
  {"front": "What does a facade own?", "back": "The order of the steps, and the repair after a failure. It has no units and no codes."},
  {"front": "Adapter or Facade: what is the difference?", "back": "An adapter gives one program a different interface. A facade gives a group of parts one simple call."},
  {"front": "How do you find a leak in an adapter?", "back": "Search your code for the codes, types and exceptions of the outside program. Each one outside the adapter is a leak."}
 ],
 "terms": [
  {"term": "Adapter", "plain": "A class or a function that makes an existing thing fit the interface that your code wants."},
  {"term": "Port", "plain": "An interface in your own words, between your code and an outside program."},
  {"term": "Checked exception", "plain": "An exception that Java makes you catch or declare, such as `IOException`. Kotlin has none."},
  {"term": "Extension function", "plain": "A Kotlin function that you call like a method of a type that is not yours."},
  {"term": "Facade", "plain": "One simple call in front of a job with more than one step."},
  {"term": "Ports and adapters", "plain": "A plan for a program. Your code is in the middle and knows only ports. Adapters are at the edge."},
  {"term": "Anti-corruption layer", "plain": "The adapters that keep the model of an outside program out of your code."}
 ],
 "explain_back": {
  "prompt": "Explain to a new colleague why `WarehouseAdapter` returns `Unavailable`, and does not let `WarehouseException` through. Then explain why `OrderDesk` ignores a failed email, but not a failed write to the order book.",
  "answer": "The adapter is the only class that knows the old warehouse program. If its exception comes out, each caller names the class of that program. A new warehouse then changes all of them. So the adapter gives our own answer, `Unavailable`, and the desk makes `RetryLater` from it. In the desk, the stock is already reserved. If the order book fails, nobody knows about that order, so a person must see the error. The email is only a message. If a broken mail server cancels a good order, the customer orders again, and the shop reserves the stock two times."
 },
 "deeper": {
  "minutes": 4,
  "body": "More than one pattern puts a class around an object. The structure is almost the same, so ask what the caller gets:\n\n- Adapter: a different interface for one object.\n- Facade: one new, simple interface for a group of objects.\n- Decorator: the same interface, with more behavior.\n- Proxy: the same interface, with control of the access.\n\nThe lesson on Decorator and Proxy has the last two.\n\nThe JDK has adapters. `Arrays.asList` puts an array behind the interface `List`. It does not copy. Paste these lines into `jshell`:\n\n```java solo\nString[] x = {\"a\", \"b\"};\nvar list = Arrays.asList(x);\nlist.set(0, \"z\");\nx[0]            // \"z\": the array changed\nlist.add(\"c\")   // UnsupportedOperationException: an array cannot grow\n```\n\n `InputStreamReader` makes characters from bytes. Its documentation calls it a \"bridge\", so the names of patterns are not strict."
 },
 "sources": [
  {"title": "Hexagonal architecture (Alistair Cockburn)", "url": "https://alistair.cockburn.us/hexagonal-architecture"},
  {"title": "Anti-corruption layer pattern (Azure Architecture Center)", "url": "https://learn.microsoft.com/en-us/azure/architecture/patterns/anti-corruption-layer"},
  {"title": "Extensions (Kotlin documentation)", "url": "https://kotlinlang.org/docs/extensions.html"},
  {"title": "Exceptions (Kotlin documentation)", "url": "https://kotlinlang.org/docs/exceptions.html"},
  {"title": "InputStreamReader (Java SE 25 API)", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/io/InputStreamReader.html"}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/pat04_stage.py)
from pat04_stage import STAGE
L["stage"] = STAGE
save(L, 5)
