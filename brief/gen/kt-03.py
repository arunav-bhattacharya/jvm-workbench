"""Lesson kt-03, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/kt-03.py

Each output and each compiler message in this lesson comes from a run or a compile of a lab demo on the test Mac
(Apple M2 Max, 12 cores, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21, Gradle with --offline). The runs are listed in
brief/retrofit/kt-03.md.
"""
import json, pathlib, re, sys, textwrap
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, compare, figure, sequence

UNIT = "l03"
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
S0 = """Write `by` after an interface, and the compiler writes each method of the interface for you. Each method calls another object.

A print shop has an interface `Printer` and a class `Laser`. The front desk is also a `Printer`, but it prints nothing itself. It gives each document to a laser. In Java, you write this step by hand. In Kotlin, you write `by printer`:

""" + pair(jv("ClassDelegationDemoJava", "static final class FrontDeskJava", "// reads the current field") + "\n    }\n}", kt("ClassDelegationDemo", "class FrontDesk(", "class FrontDesk(")) + """

This is class delegation. For a wide interface, it saves you many lines, and you override only the methods that you change.

Now change the printer of the desk while the program runs. On """ + MACHINE + """, `ClassDelegationDemo` printed:

```text
flyer.pdf printed on laser-1
after swap, printer = Laser(laser-2): flyer.pdf printed on laser-1
```

The property has the new printer, and the document still went to the old one. Why? `javap` lists the private parts of a class file. It shows two fields:

```text
private final Printer $$delegate_0;
private Printer printer;
```

The constructor puts the same `Laser` into the two fields. The new `print` uses only `$$delegate_0`, and this field is `final`. The swap changes the field `printer`. The compiler gives no warning.

The Java class reads its field at each call, so there the swap works. The demo printed `laser-2` for it.

What do you do about this? If the target never changes, write `private val printer`, so nobody can try a swap. If it must change, write the methods by hand.

Next action: run the box below, and find the two fields."""
L0 = ("The FrontDesk object has two fields. The method print uses the field $$delegate_0, and an arrow goes from this field to laser-1. The swap changes the field printer, and an arrow goes from this field to laser-2. No arrow goes from print to laser-2.")
def desk0(wide):
    s = Svg(700, 152, L0) if wide else Svg(340, 152, L0)
    (a, aw), (f, fw), (c, cw) = ((10, 130), (230, 240), (560, 130)) if wide else ((4, 78), (103, 134), (258, 78))
    s.rect(f, 8, fw, 136, "card")
    s.text(f + fw / 2, 30, "FrontDesk object" if wide else "FrontDesk", "lbl")
    for i, (act, fld, to, hue) in enumerate((("print()", "$$delegate_0", "laser-1", "acc"), ("a swap", "printer", "laser-2", "sky"))):
        y = 44 + i * 50
        s.card(a, y, aw, 36, act, "peach"), s.card(f + 8, y, fw - 16, 36, fld, hue), s.card(c, y, cw, 36, to, "mint")
        s.line(a + aw + 4, y + 18, f - 5, y + 18, "ln", True), s.line(f + fw + 4, y + 18, c - 5, y + 18, "ln", True)
    return s.svg()
FIG0 = figure("The swap changes one field, and print() uses the other one", "The desk after `desk.printer = Laser(\"laser-2\")`.".replace("`", ""),
              desk0(True), desk0(False), "From `javap` and the output of `ClassDelegationDemo` on the test Mac.")

# ------------------------------------------------------------------ part 2
S1 = """Do not expect that a class with `by` behaves like the object in it. Two things stay different: its identity, and the calls that the inner object makes itself.

**Equality.** The compiler writes only the methods of the interface. `equals`, `hashCode` and `toString` come from the class `Any`, so the new class has its own ones. In the demo, `Tags` is a set with `by inner`. Two `Tags` objects with the same two words gave this:

```text
a = workbench.kotlin.l03.demo.Tags@6cd8737
a == b: false, a.size = 2, "rush" in a: true
```

Two sets with the same elements must be equal, so `Tags` breaks the rule of `Set`. Override the three methods, and let them call `inner`.

**Own calls.** A desk can print one document, or a list of documents. `printAll` in `LaserDesk` calls `printOne` for each document. You want to count the documents, so you override `printOne`:

""" + pair(jv("OwnCallsDemoJava", "@Override public void printOne(String document) { count++; inner", "// by hand"), kt("OwnCallsDemo", "class CountingDesk(", "override fun printOne(document: String) { count++; inner") + "\n}") + """

`OwnCallsDemo` printed three documents with `printAll`:

```text
by:          3 documents, count = 0
inheritance: 3 documents, count = 3
```

With `by`, `printAll` goes to the inner desk. The inner desk calls its own `printOne`. It does not know your class, so your override does not run. A subclass is the same object, so there the override runs.

This is not an error of Kotlin. The Java wrapper by hand also gave 0. It is also a good property: your class needs only the interface, and not the inside of `LaserDesk`. But you must know it. To count here, override `printAll` too.

Next action: run the box below, and repair the count."""
L1 = ("One call of printAll on two objects. Left, with by: printAll goes to the inner LaserDesk, and the inner desk calls its own printOne. Your override of printOne is at the side, and no arrow goes to it. Right, with inheritance: printAll of LaserDesk calls the override of printOne, and the count goes up.")
def d1(s, x, y, sub):
    s.card(x + 60, y, 200, 34, "printAll(3 documents)", "peach")
    s.line(x + 160, y + 38, x + 160, y + 63, "ln", True)
    s.card(x + 60, y + 68, 200, 46, "LaserDesk", "stone", sub="printAll")
    s.card(x + 4, y + 154, 150, 46, "LaserDesk", "stone", sub="printOne")
    s.card(x + 166, y + 154, 150, 46, "Your override", "acc" if sub else "sky", sub="count goes up" if sub else "count stays 0")
    tx = x + (241 if sub else 79)
    s.line(tx, y + 118, tx, y + 149, "ln", True)
A1, B1 = ("With by", lambda s, x, y: d1(s, x, y, False)), ("With inheritance", lambda s, x, y: d1(s, x, y, True))
FIG1 = figure("With by, the inner desk calls its own method, and not your override", "One call of printAll on a class that overrides printOne.",
              compare(L1, 208, A1, B1, True), compare(L1, 208, A1, B1, False), "From `OwnCallsDemo` on the test Mac: the count is 0 with `by`, and 3 with inheritance.")

# ------------------------------------------------------------------ part 3 (the video belongs here)
S2 = """The same word `by` does a different job after a property. Then each read and each write of the property is a call of another object. That object is the delegate.

The shop must log each change of an order. You do not want the log code in each setter. Put it in one small class. `by Audited("NEW")` then connects the property to an object of this class:

""" + pair(jv("PropertyDelegateDemoJava", "static final class OrderJava", "void setStatus") + "\n}", kt("PropertyDelegateDemo", "class Audited<T>", "var copies") + "\n}") + """

In Java, you write the two methods for each property by hand. In Kotlin, the compiler writes them. The delegate needs only two functions with fixed names: `getValue` for a read and `setValue` for a write. A `val` needs only `getValue`.

`setValue` gets three things: the object that has the property, a description of the property, and the new value. The description is a `KProperty`, and `property.name` is the name in your code. So the log has the correct name also after you rename the property.

What is in the class file? The demo lists the fields of `Order`:

```text
KProperty[] $$delegatedProperties
Audited status$delegate
Audited copies$delegate
```

There is no field `status` of the type `String`. There is one field for each delegate, and one static array with the descriptions. `getStatus()` reads the field `status$delegate` and calls `getValue`. Nobody looks for a name while the program runs.

Java sees `getStatus()` and `setStatus(String)`, and nothing more. That is good for libraries. It also hides something: a setter that logs looks the same as a plain setter.

If the delegate has no `setValue`, a `var` does not compile. For `var x: Int by lazy { 3 }`, the compiler says `Type 'Lazy<Int>' has no method 'setValue(Order, KMutableProperty1<*, *>, Int)'`.

Next action: run the box below, and add a third property."""
P2 = [(("Your code", "Your code"), "sky"), (("Order", "Order"), "stone"), (("The Audited object", "Audited"), "lilac")]
R2 = [("call", 0, 1, ("order.status = \"PRINTING\"", "status = ...")), ("call*", 1, 2, "setValue"), ("note", 2, ("logs NEW -> PRINTING", "logs it"), "butter"),
      ("note", 2, ("keeps PRINTING", "keeps it"), "butter"), ("call", 0, 1, ("order.status", "status")), ("call", 1, 2, "getValue"),
      ("reply", 2, 1, "PRINTING"), ("reply", 1, 0, "PRINTING")]
L2 = ("A sequence with three parties: your code, the Order and the Audited object. Your code writes the status. The Order calls setValue of the Audited object. The Audited object logs the change from NEW to PRINTING and keeps the new value. Then your code reads the status. The Order calls getValue, and the value PRINTING comes back to your code.")
FIG2 = figure("Order keeps no status: it asks its Audited object each time", "One write and one read of a property with a delegate.",
              sequence(L2, P2, R2, True), sequence(L2, P2, R2, False), "From `PropertyDelegateDemo` and `javap` on the test Mac. `setValue` and `getValue` also get the order and the `KProperty`.")

# ------------------------------------------------------------------ part 4
S3 = """Use `by lazy` on an object that you make one time. On an object that you make a million times, use a getter.

`by lazy` is the delegate that you see most. It computes the value at the first read and keeps it. The lesson on lazy initialization shows its lock. This part shows its price.

`LazyCostDemo` has a page with a size, in four ways. Here are three of them:

""" + pair(jv("LazyCostDemoJava", "static final class HandLazyPage", "return s;") + "\n    }\n}", kt("LazyCostDemo", "class FieldPage", "class LazyPage")) + """

The demo makes 100,000 pages and keeps them. Nobody reads a size. Each of three runs on the test Mac gave the same bytes for each page:

| The size is | Bytes for each page |
|---|---|
| a getter | 16 |
| a field | 24 |
| `by lazy` | 64 |
| a lazy field by hand in Java | 24 |

The constructor makes two more objects for `by lazy`: the `Lazy` object, and the lambda, because it uses `number`. You pay for them also when nobody reads the value. `LazyThreadSafetyMode.NONE` removes the lock, but not the objects: 64 bytes too.

There is also a cost at each read. The getter calls `Lazy.getValue()` through an interface. For a `Double`, it then gets the number out of its object.

So, for the settings of the app, `by lazy` is right. There is one object, and 40 bytes are nothing. For a page, compute the value in the constructor if you always read it. Use a getter if you almost never read it.

One thing helps you: `lazy` does not keep an exception. In `LazyDemo`, the first read failed with `paper catalogue timed out`. The second read ran the code again and gave 4.99. The third read used the kept value.

Use `NONE` only for an object that one thread uses. The documentation says that this mode gives no guarantees between threads.

Next action: run the box below, and read each size one time."""
ROWS3 = [("by lazy", 64, "64 bytes", "stone"), ("by lazy, no lock", 64, "64 bytes", "stone"), ("field", 24, "24 bytes", "sky"), ("getter", 16, "16 bytes", "mint")]
L3 = "Bars of the bytes for each page when nobody reads the size. By lazy: 64. By lazy with no lock: 64. A field: 24. A getter: 16."
FIG3 = figure("A page with by lazy needs 64 bytes before anyone reads the value", "The bytes of new objects for each page.",
              bars(ROWS3, 64, L3, 0, True), bars(ROWS3, 64, L3, 0, False), "From `LazyCostDemo` on the test Mac, with 100,000 pages for each bar. Three runs gave the same numbers.")

# ------------------------------------------------------------------ part 5
S4 = """Look in the standard library before you write a delegate. Four of them are ready:

| After `by` | What it does |
|---|---|
| `Delegates.observable(first) { ... }` | calls you after each write |
| `Delegates.vetoable(first) { ... }` | asks you before each write; `false` keeps the old value |
| a `Map` | reads the value with the property name as the key |
| `Delegates.notNull()` | throws an exception if you read before the first write |

`StdDelegatesDemo` has the first three. The Java twin writes the same by hand:

""" + pair(jv("StdDelegatesDemoJava", "void setOwner", "if (copies <= 100)") + "\n}", kt("StdDelegatesDemo", "// observable", "Delegates.vetoable") + "\n\n" + "// in PrinterConfig(settings: Map<String, Any?>)\n" + kt("StdDelegatesDemo", "val host", "val port").replace("                  // reads settings[\"host\"]", "").replace("                     // reads settings[\"port\"]", "")) + """

The demo writes 500 copies, and then 50. It printed `copies after veto: 1` and `copies after ok: 50`. The 500 is gone, with no exception and no message. If the caller must know about it, write a setter that throws.

The map has a different danger. The program builds `PrinterConfig` with no key `port`, and nothing occurs. The exception comes at the read: `Key port is missing in the map.` A wrong type also comes late. With the text `"80"` for `port`, the read gave a `ClassCastException`.

When do you need `notNull`? For a number that gets its value later. `lateinit var size: Int` does not compile: `'lateinit' modifier is not allowed on properties of primitive types.`

How can a `Map` be a delegate? It is an ordinary JDK class. The two functions do not have to be in the class of the delegate. Kotlin has `getValue` for `Map` as an extension function, and you can write one for your own types.

Next action: run the box below, and make the limit smaller."""

# ------------------------------------------------------------------ part 6
S5 = """Check a setting when the program starts, and not when the first customer needs it. `provideDelegate` is the place for this check.

`val timeoutMs: Long by settings` finds a missing key at the first read. For a setting, that can be late at night, with the first long job.

An object after `by` can have a function with the name `provideDelegate`. The compiler calls it one time for each property, in the constructor of the class. What it gives back is the delegate. So it can check first, and then give a delegate that is correct:

""" + pair(jv("ShopConfigDemoJava", "static final class EarlyConfigJava", "timeoutMs = required") + "\n    }\n}", kt("ShopConfigDemo", "inline fun <reified T>", "val timeoutMs: Long by settings.required()") + "\n}") + """

`PropertyDelegateProvider` is a small interface with only this function. `property.name` gives the key, so you write the name one time. `ReadOnlyProperty` is an interface with only `getValue`.

`ShopConfigDemo` uses the same map for two classes. The key `timeoutMs` is not in it:

```text
LateConfig is built
at the read:  Key timeoutMs is missing in the map.
at the build: missing key 'timeoutMs'
at the build: key 'timeoutMs' has the value 2000, and not a Long
```

The last line is a second test, with a text in place of a number. `value is T` finds it, because the function is `inline` with a `reified` type. The delegate of the map finds this only at the read.

In Java, you write the same check in the constructor, with one line for each key.

A warning about all delegates: they put code behind a property that looks plain. A reader of `config.timeoutMs` does not see a check, a log or a lock. Use a delegate when the same rule is on many properties. For one property, a setter is easier to read.

Next action: run the box below, and then do the lab. There you write a delegate and its `provideDelegate`."""
L5 = ("The same missing key in two classes. Left, by settings: the arrow goes from start the program to build the config, and on to the first read, and the exception is there. Right, by settings.required(): the arrow goes from start the program to build the config, and the exception is there. No arrow goes to the first read.")
def d5(s, x, y, early):
    s.card(x + 60, y, 200, 34, "Start the program", "peach")
    s.line(x + 160, y + 38, x + 160, y + 59, "ln", True)
    s.card(x + 60, y + 64, 200, 46, "Build the config", "acc" if early else "sky", sub="exception: missing key" if early else "no problem")
    if not early:
        s.line(x + 160, y + 114, x + 160, y + 139, "ln", True)
    s.card(x + 60, y + 144, 200, 46, "First read of the key", "stone" if early else "sky", sub="never" if early else "exception: missing key")
A5, B5 = ("by settings", lambda s, x, y: d5(s, x, y, False)), ("by settings.required()", lambda s, x, y: d5(s, x, y, True))
FIG5 = figure("With provideDelegate, a missing key stops the program at the start", "The same map with no key timeoutMs, in two classes.",
              compare(L5, 198, A5, B5, True), compare(L5, 198, A5, B5, False), "From `ShopConfigDemo` on the test Mac. The two classes are `LateConfig` and `EarlyConfig`.")

# ------------------------------------------------------------------ the record
L = {
 "id": "kt-03", "format": 2,
 "title": "Delegation: class delegation and delegated properties",
 "minutes": 65,
 "goal": "By the end, you can say which object gets a call with `by`, and which calls it does not get. You can read the fields of a delegated property, and say what `by lazy` costs. You can also write a delegate that checks a setting at the start.",
 "before": [{"id": "pat-05", "idea": "A decorator has the same interface as the object in it. It passes calls on and changes some of them."},
            {"id": "jmm-05", "idea": "`by lazy` computes a value at the first read. By default, one thread computes it under a lock."},
            {"id": "gen-08", "idea": "An `inline` function with a `reified` type parameter can test `value is T`."}],
 "warmup": {
  "q": "`class FrontDesk(var printer: Printer) : Printer by printer`. You build it with `Laser(\"laser-1\")`. Then you set `desk.printer = Laser(\"laser-2\")`. Which printer does `desk.print(\"flyer.pdf\")` use?",
  "options": ["laser-2, because `by printer` reads the property each time", "It does not compile, because the property is a `var`", "laser-1, because the desk keeps the first object", "It throws an exception at the swap"],
  "answer": 2,
  "why": "The constructor copies the object into a hidden field, `$$delegate_0`. The new `print` uses only this field, and the swap changes only the property. The line reads as if it follows the property, and the compiler gives no warning. So many people choose the first line."
 },
 "sections": [
  {"h": "Class delegation keeps the first object", "body": S0, "figure": FIG0,
   "refs": [{"title": "Delegation (Kotlin documentation)", "url": "https://kotlinlang.org/docs/delegation.html", "kind": "docs"}],
   "try": {"title": "Change the printer, and see no change", "minutes": 4,
    "steps": ["Run the command of the box. Then run this command in `labs`: `javap -p -cp kotlin/build/classes/kotlin/demo workbench.kotlin.l03.demo.FrontDesk`. Find the two fields.",
              "Run the Java twin. It changes the printer of a Java desk, and then of the Kotlin desk. Which one uses `laser-2`?",
              "In the Kotlin file, change `var printer` to `private val printer`. Read the compiler message, and undo the change."],
    "code": demo("ClassDelegationDemo"),
    "expect": "The Kotlin demo prints `printed on laser-1` two times. `javap` shows `$$delegate_0` and `printer`. In the twin, the Java desk uses `laser-2` and the Kotlin desk uses `laser-1`. The last change stops the build at the swap."}},
  {"h": "A wrapper is not the object in it", "body": S1, "figure": FIG1,
   "try": {"title": "Repair the count", "minutes": 4,
    "steps": ["Run the command of the box, and then the Java twin. The wrapper by hand gives the same number as `by`.",
              "Add this line to `CountingDesk`, and run: `override fun printAll(documents: List<String>) { documents.forEach { printOne(it) } }`. Then undo the change."],
    "code": demo("OwnCallsDemo"),
    "expect": "First `count = 0` for the wrapper and `count = 3` for the subclass, in Kotlin and in Java. With the new line, the wrapper also gives 3."}},
  {"h": "A delegated property is a hidden field and two calls", "body": S2, "figure": FIG2,
   "refs": [{"title": "Delegated properties (Kotlin documentation)", "url": "https://kotlinlang.org/docs/delegated-properties.html", "kind": "docs"}],
   "try": {"title": "Add a third property", "minutes": 4,
    "steps": ["Run the command of the box. Then read the getter with this command in `labs`: `javap -c -p -cp kotlin/build/classes/kotlin/demo workbench.kotlin.l03.demo.Order`.",
              "Add `var note: String? by Audited(null)` to `Order`, and set it in `main`. How many new fields do you expect? Run, and then undo the change.",
              "Run the Java twin. It calls `setStatus` of the Kotlin `Order`."],
    "code": demo("PropertyDelegateDemo"),
    "expect": "Two changes and three fields. `getStatus` reads `status$delegate` and the array, calls `Audited.getValue`, and casts to `String`. The note adds one line to the log and one field, `note$delegate`, and no second array. The twin prints the same log lines."}},
  {"h": "What by lazy costs", "body": S3, "figure": FIG3,
   "try": {"title": "Read each size", "minutes": 4,
    "steps": ["Run the command of the box, and then the Java twin.",
              "In `pageBytes(\"by lazy\")`, change the lambda to `{ LazyPage(it).also { page -> page.size } }`. Do you expect more bytes? Run, and undo the change.",
              "Run `./gradlew :kotlin:demo -Pmain=workbench.kotlin.l03.demo.LazyDemoKt`. How many times does the initializer run for three reads?"],
    "code": demo("LazyCostDemo"),
    "expect": "16, 24, 64 and 64 bytes. The Java twin gives 16 and 24. The read in step 2 does not change the 64, because `\"A4\"` is a constant and not a new object. `LazyDemo` prints `first read failed: paper catalogue timed out`, and then `initializer ran 2 times` two times."}},
  {"h": "The delegates of the standard library", "body": S4,
   "no_figure": "The part is a list of four delegates with the same property: what each one does. That is a table, and the table is in the text.",
   "try": {"title": "Make the limit smaller", "minutes": 3,
    "steps": ["Run the command of the box.",
              "Change `new <= 100` to `new <= 40`. Write the two lines with `copies` that you expect, and run. Then undo the change.",
              "Change `mapOf(\"host\" to \"laser-1.local\")` to `mapOf<String, Any?>()`, and run. Which line of `main` fails? Undo the change."],
    "code": demo("StdDelegatesDemo"),
    "expect": "With 40, the two lines with `copies` give 1: the two writes are refused. With the empty map, the config is built, and the read of `config.host` fails with `Key host is missing in the map.`"}},
  {"h": "Check at the start with provideDelegate", "body": S5, "figure": FIG5,
   "try": {"title": "Move the failure to the start", "minutes": 3,
    "steps": ["Run the command of the box.",
              "In the last line of `main`, change `\"timeoutMs\"` to `\"timeoutms\"`, and run. At which line of `EarlyConfig` does the program stop? Then undo the change.",
              "Run `StdDelegatesDemo` again. Find the line `binding printerHost`. Is it before or after `built`?"],
    "code": demo("ShopConfigDemo"),
    "expect": "The demo prints the four lines of the text, and then 2000. With the wrong key, the stack trace has `provideDelegate` and `EarlyConfig.<init>`, the constructor. In `StdDelegatesDemo`, `binding printerHost` comes before `built`."}}
 ],
 "analogy": "Picture the front desk of a print shop. You give a document to the clerk, and the clerk gives it to an expert in the back room. That is class delegation. On her first day, the clerk wrote the name of the expert in her book, in ink. A new name on the door does not change her book.\n\nNext to the desk is a cloakroom. You give your coat and get a ticket. With the ticket, you get the coat back. The property is the ticket, and the delegate is the person behind the counter. This person can write each coat in a book. This person can also refuse a wet coat.\n\n`by lazy` is a person who goes to the store room only when you ask the first time.\n\n`provideDelegate` is a person who checks your ticket when you come in, and not when you want to go home.\n\nThe picture breaks in one place. A cloakroom has one person for all tickets. In a program, each ticket usually gets its own person: one more object for each property of each object.",
 "in_your_world": "Search your code for `by lazy`. For each result, ask how many objects of this class the program makes. One settings object is fine. A class for each row or each request is not.\n\nThen search for `(var` in a class header with `by`. Each one is a swap that does nothing.\n\nAt last, look at the settings of your app. Which missing key do you find only when a customer comes?",
 "mistake": "The usual mistake is `class Counting(inner: Desk) : Desk by inner` with one override, and the belief that each call now goes through it. The calls that the inner object makes itself do not. The count is too small, and no test fails, because the tests call the method directly.\n\nOverride each method that leads to the thing that you count. Write one test that uses the method for many items.",
 "compare": {
  "title": "A log for each change: by hand and with a delegate",
  "java": {"title": "PropertyDelegateDemoJava.java", "src": jv("PropertyDelegateDemoJava", "static final class Box<T>", "void setStatus") + "\n}"},
  "kotlin": {"title": "PropertyDelegateDemo.kt", "src": kt("PropertyDelegateDemo", "class Audited<T>", "var copies") + "\n}"},
  "note": "The two keep the value in a helper object, and the two print each change. The cost is the same: one more object for each property.\n\nIn Java, each new property needs a field, a getter, a setter and its name as a text. If you rename the property, the text stays the same, and the log is wrong.\n\nIn Kotlin, a new property is one line. The name comes from the compiler."
 },
 "worked": {
  "title": "Settings that fail at the start",
  "steps": [
   {"say": "The shop reads two settings from a map. A map is a delegate, so each property is one line. Which line finds a missing key?",
    "code": kt("ShopConfigDemo", "class LateConfig", "val timeoutMs: Long by settings") + "\n}", "lang": "kotlin",
    "alt_code": jv("ShopConfigDemoJava", "static final class LateConfigJava", "long timeoutMs()") + "\n}", "alt_lang": "java"},
   {"say": "The read finds it, and not the constructor. In Kotlin, the message has the key. In Java, you get only a `NullPointerException`.",
    "code": kt("ShopConfigDemo", "val late = ", "try { late"), "lang": "kotlin",
    "alt_code": jv("ShopConfigDemoJava", "LateConfigJava late = ", "try { late"), "alt_lang": "java"},
   {"say": "Write a provider. It runs in the constructor. Line 1 of it checks the key, line 3 checks the type, and the last line gives the delegate.",
    "code": kt("ShopConfigDemo", "inline fun <reified T>", "ReadOnlyProperty { _, _ -> value }") + "\n    }", "lang": "kotlin",
    "alt_code": jv("ShopConfigDemoJava", "private static <T> T required", "return type.cast") + "\n}", "alt_lang": "java"},
   {"say": "Use it with `by`. The name of the property is the key, so you do not write it again.",
    "code": kt("ShopConfigDemo", "class EarlyConfig", "val timeoutMs: Long by settings.required()") + "\n}", "lang": "kotlin",
    "alt_code": jv("ShopConfigDemoJava", "EarlyConfigJava(Map", "timeoutMs = required") + "\n}", "alt_lang": "java"},
   {"say": "Build it with the key missing, and then with a text. The two fail in the constructor: `missing key 'timeoutMs'`, and `key 'timeoutMs' has the value 2000, and not a Long`.",
    "code": "EarlyConfig(partial)\nEarlyConfig(partial + (\"timeoutMs\" to \"2000\"))", "lang": "kotlin",
    "alt_code": "new EarlyConfigJava(partial);\nnew EarlyConfigJava(Map.of(\"printerHost\", \"laser-1.local\", \"timeoutMs\", \"2000\"));", "alt_lang": "java"}
  ]
 },
 "lab": {
  "title": "A delegate that records each change",
  "minutes": 15,
  "files": ["labs/kotlin/src/main/kotlin/workbench/kotlin/l03/Recorded.kt", "labs/kotlin/src/main/kotlin/workbench/kotlin/l03/PrintJob.kt"],
  "run": "./gradlew :kotlin:test --tests 'workbench.kotlin.l03.*'",
  "steps": [
   "Run the tests from the `labs` folder. All six fail. In five of them, `provideDelegate` throws the error while a `PrintJob` is built.",
   "In `Recorded.kt`, write `getValue` and `setValue` (TODO 1 and 2). Record a change only if the value is different. The six tests still fail, because no `PrintJob` can be built.",
   "Write `recorded` (TODO 3). Check the name, add it to `tracked`, and return a `Recorded`. Run again: four tests pass.",
   "In `PrintJob.kt`, write the delegate of `paperSize` (TODO 4) and the two delegates of `PrinterProfile` (TODO 5).",
   "Run the tests until all six pass."
  ],
  "hints": [
   "In `setValue`, the parameter `value` hides the property. Compare with `if (value != this.value)`, add `Change(property.name, this.value, value)`, and then write `this.value = value`.",
   "`PropertyDelegateProvider { _, property -> ... }`: use `check(property.name !in tracked) { \"...\" }`. The last line of the lambda is the `Recorded`. In the lambda, `this` is the `ChangeLog`.",
   "For `paperSize`, use `Delegates.vetoable(\"A4\") { _, _, new -> ... }` with `Regex(\"A[0-6]\")`. For the profile, delete `get() = TODO(...)` and write `by settings`."
  ],
  "done_when": "All six tests in `DelegationTest` and `JobFromJavaTest` pass. The Java test uses only `setStatus` and `setCopies`, and the log still has the changes."
 },
 "drill": {
  "title": "A delegate with limits, from memory",
  "minutes": 5,
  "prompt": "Close this page. Write `class Clamped(min: Int, max: Int, initial: Int)` as a `ReadWriteProperty<Any?, Int>`. It keeps each value between `min` and `max`. Use it in `var copies: Int by Clamped(1, 100, initial = 1)`. Then write the Java setter that does the same. What is in `copies` after `copies = 500`?",
  "answer": {"lang": "kotlin", "src": "class Clamped(private val min: Int, private val max: Int, initial: Int) : ReadWriteProperty<Any?, Int> {\n    private var value = initial.coerceIn(min, max)\n\n    override fun getValue(thisRef: Any?, property: KProperty<*>): Int = value\n\n    override fun setValue(thisRef: Any?, property: KProperty<*>, value: Int) {\n        this.value = value.coerceIn(min, max)\n    }\n}\n\nclass PrintOrder {\n    var copies: Int by Clamped(1, 100, initial = 1)   // after copies = 500: 100\n}",
             "alt": {"lang": "java", "src": "final class PrintOrder {\n    private int copies = 1;\n\n    int getCopies() { return copies; }\n\n    void setCopies(int copies) {\n        this.copies = Math.clamp(copies, 1, 100);   // after setCopies(500): 100\n    }\n}"}}
 },
 "recap": [
  "`: Printer by printer` writes the methods of the interface, and they use the object from the constructor. A later swap has no effect.",
  "`equals`, `hashCode` and `toString` do not go to the inner object, and the inner object never calls your overrides.",
  "A delegated property is a hidden field, such as `status$delegate`, and calls of `getValue` and `setValue`.",
  "`by lazy` made each page 64 bytes before anyone read the value. A getter needed 16.",
  "`observable` calls you after a write, `vetoable` asks you before it, and a `Map` gives the value at the read.",
  "`provideDelegate` runs in the constructor, so a missing setting stops the program at the start."
 ],
 "quiz": [
  {"q": "What does this print?\n\n```kotlin\nclass FrontDesk(var printer: Printer) : Printer by printer\n\nval desk = FrontDesk(Laser(\"laser-1\"))\ndesk.printer = Laser(\"laser-2\")\nprintln(desk.print(\"flyer.pdf\"))\n```",
   "options": ["`flyer.pdf printed on laser-1`", "`flyer.pdf printed on laser-2`", "Nothing, because the swap does not compile", "An `IllegalStateException`"],
   "answer": 0,
   "why": "`print` uses the hidden field `$$delegate_0`, and this field never changes. The swap changes only the property `printer`. The Java class by hand prints `laser-2`, because it reads its field at each call."},
  {"q": "`class Order { var status: String by Audited(\"NEW\") }`. Which fields are in the class file?",
   "options": ["A `String status`, and a static `Audited` for all orders", "Only a `String status`, because the compiler copies the delegate into the getter", "No field, because the compiler makes the delegate at each read", "An `Audited status$delegate`, and a static array of `KProperty`"],
   "answer": 3,
   "why": "Each `Order` has its own `Audited` object in the field `status$delegate`. The array has the descriptions for `getValue` and `setValue`, one time for the class. The `String` is in the `Audited` object."},
  {"q": "The shop makes two million `Page` objects each day. Each has `val summary: String by lazy { describe(this) }`. Only 1 of 100 pages needs the summary. What is the best change?",
   "options": ["Leave it, because `lazy` has no cost before the first read", "`val summary: String get() = describe(this)`", "`by lazy(LazyThreadSafetyMode.NONE)`, because then there is no `Lazy` object", "`@Volatile` on the property"],
   "answer": 1,
   "why": "The constructor makes the `Lazy` object and the lambda for each page. `LazyCostDemo` measured 64 bytes in place of 16. `NONE` gave the same 64: it removes only the lock. The getter makes nothing until somebody calls it."},
  {"q": "`class PrinterConfig(settings: Map<String, Any?>) { val port: Int by settings }`. The map has no key `port`. When do you see the problem?",
   "options": ["At compile time", "When you build the `PrinterConfig`", "At the first read of `port`", "Never: `port` is 0"],
   "answer": 2,
   "why": "The getter looks in the map at each read. It throws `NoSuchElementException: Key port is missing in the map.` To see the problem at the build, check the key in `provideDelegate`."},
  {"q": "Two threads read `val rules by lazy { download() }` for the first time, at the same moment. What occurs?",
   "options": ["`download()` runs one time, and the two threads get the same value", "`download()` runs two times, and each thread keeps its own value", "The second thread gets an exception", "One thread can read `null`"],
   "answer": 0,
   "why": "The default mode is `SYNCHRONIZED`. One thread computes the value under a lock, and the other one waits. With `PUBLICATION`, the code can run two times, but all threads still get one value.",
   "from": "jmm-05"}
 ],
 "flashcards": [
  {"front": "`class FrontDesk(var printer: Printer) : Printer by printer`. After a swap of `printer`, who gets the calls?", "back": "The first printer. It is in the hidden field `$$delegate_0`."},
  {"front": "Which three methods does `by` not pass on?", "back": "`equals`, `hashCode` and `toString`. They come from `Any`, and not from the interface."},
  {"front": "Your wrapper overrides `printOne`. The inner object calls `printOne` in `printAll`. Does your override run?", "back": "No. The inner object calls its own method."},
  {"front": "Which functions must a delegate for a `var` have?", "back": "`getValue` and `setValue`. For a `val`, only `getValue`."},
  {"front": "What does `by lazy` cost before the first read?", "back": "A `Lazy` object, and a lambda if it uses the object. The page in the demo had 64 bytes in place of 16."},
  {"front": "`observable` or `vetoable`: which one can refuse a value?", "back": "`vetoable`. Its lambda runs before the write, and `false` keeps the old value."},
  {"front": "When does `provideDelegate` run?", "back": "One time for each property, in the constructor of the object."}
 ],
 "terms": [
  {"term": "Class delegation", "plain": "`class A(x: I) : I by x`. The compiler writes the methods of `I`, and each one calls `x`."},
  {"term": "Delegated property", "plain": "A property with `by`. A different object does each read and each write."},
  {"term": "Delegate", "plain": "The object that does the work for a class or for a property."},
  {"term": "KProperty", "plain": "The description of a property. A delegate gets it, and can read the name from it."},
  {"term": "Lazy", "plain": "The delegate of the standard library that computes a value at the first read and keeps it."},
  {"term": "Vetoable", "plain": "A delegate that asks your lambda before each write."},
  {"term": "provideDelegate", "plain": "A function that makes the delegate for a property in the constructor, and can check something first."}
 ],
 "explain_back": {
  "prompt": "A colleague asks: \"What does the compiler make from `var status: String by Audited(\"NEW\")`, and what does Java see?\" Say it in your own words.",
  "answer": "The class gets a hidden field, `status$delegate`, with an `Audited` object. There is no field with the `String`. The getter calls `getValue` on this object, and the setter calls `setValue`. The two also give it the order and a `KProperty`, so that the delegate knows the name of the property. The `KProperty` objects are in one static array for the class. Java sees only `getStatus()` and `setStatus(String)`. It cannot see that there is a delegate, but the log still gets each change."
 },
 "deeper": {
  "minutes": 5,
  "body": "A delegated property does not always get a hidden field. One useful case is a rename. You want the new name `pageCount`, and old code still uses `pages`:\n\n```java\npublic int getPageCount() { return pageCount; }\n@Deprecated public int getPages() { return pageCount; }\n```\n\n```kotlin\nvar pageCount: Int = 0\n\n@Deprecated(\"Use pageCount\", ReplaceWith(\"pageCount\"))\nvar pages: Int by this::pageCount\n```\n\nOn the test Mac, a class with these two properties had `getPages` and `setPages`, but no field `pages$delegate`. A write of 12 to `pages` gave 12 in `pageCount`.\n\nThe documentation lists more cases with no field: a named `object`, `this`, a constant, an enum entry, and some `val` properties of the same module. Not measured on the test Mac.\n\nYou can also make a delegate from a class that is not yours. A `ResourceBundle` of the JDK keeps the texts of an app. With this extension function, `val greeting: String by messages` reads the text with the key `greeting`, and it printed `Welcome` in a test:\n\n```java\nString greeting() { return messages.getString(\"greeting\"); }\n```\n\n```kotlin\noperator fun ResourceBundle.getValue(thisRef: Any?, property: KProperty<*>): String =\n    getString(property.name)\n```"
 },
 "sources": [
  {"title": "Delegation (Kotlin documentation)", "url": "https://kotlinlang.org/docs/delegation.html"},
  {"title": "Delegated properties (Kotlin documentation)", "url": "https://kotlinlang.org/docs/delegated-properties.html"}
 ]
}

# the stage: the lesson in steps, at the top of the page (brief/gen/kt03_stage.py)
from kt03_stage import STAGE
L["stage"] = STAGE
save(L, 5)
