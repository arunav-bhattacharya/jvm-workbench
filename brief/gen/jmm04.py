"""Lesson jmm-04, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/jmm04.py

Each number in this lesson comes from a run on the test Mac (Apple M2 Max, 12 cores, macOS 27.0.1,
OpenJDK 25.0.5), or from a source that the text links. The runs are listed in brief/retrofit/jmm-04.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, figure

lab = "labs/jmm/src"
P = "java/workbench/jmm/l04"
K = "kotlin/workbench/jmm/l04"
read = lambda p: (ROOT / p).read_text()
demo = lambda name: f"./gradlew :jmm:demo -Pmain=workbench.jmm.l04.{name}"
def kt(name):
    """The Kotlin twin of a Java demo: Foo.kt with a top-level main, class FooKt."""
    return {"lang": "kotlin", "title": f"{name}.kt", "src": read(f"{lab}/demo/{K}/{name}.kt"),
            "run": demo(f"{name}Kt"), "file": f"{lab}/demo/{K}/{name}.kt"}
def jv(name):
    return {"lang": "java", "title": f"{name}.java", "src": read(f"{lab}/demo/{P}/{name}.java"),
            "run": demo(name), "file": f"{lab}/demo/{P}/{name}.java", "alt": kt(name)}
def pair(java, kotlin):
    """A Java fence and its Kotlin twin, side by side, as the validator expects."""
    return f"```java\n{java}\n```\n\n```kotlin\n{kotlin}\n```"

JLS = "https://docs.oracle.com/javase/specs/jls/se25/html/jls-17.html"
JLS12 = "https://docs.oracle.com/javase/specs/jls/se25/html/jls-12.html#jls-12.4.2"
JUC = "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/concurrent/package-summary.html#MemoryVisibility"
JCS = "https://github.com/openjdk/jcstress/blob/master/jcstress-samples/src/main/java/org/openjdk/jcstress/samples/jmm/basic/BasicJMM_08_Finals.java"
TIER = "https://docs.oracle.com/en/java/javase/25/vm/java-hotspot-virtual-machine-performance-enhancements.html"
C2SRC = "https://github.com/openjdk/jdk/blob/jdk-25%2B36/src/hotspot/share/opto/macro.cpp#L1595"

# ------------------------------------------------------------------ part 1
C0 = pair('''RateCard card = new RateCard("EUR", fees);   // 1. make the object, 2. run the constructor
registry.current = card;                     // 3. publish: store the reference''',
          '''val card = RateCard("EUR", fees)             // 1. make the object, 2. run the constructor
registry.current = card                      // 3. publish: store the reference''')

S0 = f"""Do not give an object to a second thread through a plain field. The second thread can get the reference before the fields that the constructor wrote.

A shop pays a fee for each card payment, and the program keeps the fees in a `RateCard`. A loader thread makes a new card when the fees change, and request threads read the current card. To publish an object is to store its reference where a second thread can find it:

{C0}

The JVM makes the object with each field at its default value: `null` or 0. The constructor writes the real values. Then the loader stores the reference. In the loader thread, the three steps run in this order.

A request thread gets no such promise. Nothing links its read of `current` to the writes of the loader, so the code has a data race. The request thread can see the write of step 3 before a write of step 2. Then it gets a card that is not `null`, with a field that is still `null` or 0. This lesson calls such a card a half-built object.

`HalfBuiltDemo` counts them. In each round, a loader publishes 2,097,152 cards, one at a time. A request thread waits for each reference, and then it reads the four fields at once. One launch on the test Mac printed:

```text
round 1: half-built cards  plain reference:     1   volatile reference: 0   final fields: 0
round 2: half-built cards  plain reference:     0   volatile reference: 0   final fields: 0
round 3: half-built cards  plain reference:     3   volatile reference: 0   final fields: 0
round 4: half-built cards  plain reference:     0   volatile reference: 0   final fields: 0
round 5: half-built cards  plain reference:     0   volatile reference: 0   final fields: 0
each round: 2,097,152 cards
one half-built card: currency=null visa=120 mc=135 amex=300
```

Three launches gave 15 rounds with a plain reference. The request thread got 7 half-built cards of about 31 million, and no round gave more than 3. One of them was `currency=null visa=0 mc=135 amex=300`: a real card with no currency and a VISA fee of 0.

The bug is rare, and no exception reports it. The two other columns showed 0 in each round.

Next action: run the box below, and read the last line of the output."""

def order(wide):
    label = ("Two columns. Left, the loader in the order of its code: 1, make the card with each field null or 0. 2, run the "
             "constructor, which writes the fields. 3, write the reference to current. Right, what a request thread can see: "
             "first step 3, so current is not null. Then it reads currency and gets null. It sees step 2 after its read.")
    left = [("1. make the card", "fields: null or 0"), ("2. constructor", "writes the fields"), ("3. write current", "the reference")]
    right = [("sees step 3", "current: not null"), ("reads currency", "gets null"), ("sees step 2", "after its read")]
    if wide:
        s = Svg(700, 212, label)
        s.text(175, 16, "The loader, in the order of its code", "cap mute")
        s.text(525, 16, "What a request thread can see", "cap mute")
        for i in range(3):
            y = 28 + i * 64
            s.card(45, y, 260, 46, left[i][0], "sky", sub=left[i][1])
            s.card(395, y, 260, 46, right[i][0], "acc" if i == 1 else "stone", sub=right[i][1])
            if i < 2:
                s.line(175, y + 48, 175, y + 62, "ln", head=True)
                s.line(525, y + 48, 525, y + 62, "ln", head=True)
        return s.svg()
    s = Svg(340, 196, label)
    s.text(85, 14, "The loader", "cap sm mute")
    s.text(255, 14, "A request thread", "cap sm mute")
    for i in range(3):
        y = 24 + i * 58
        s.card(5, y, 160, 46, left[i][0], "sky", sub=left[i][1])
        s.card(175, y, 160, 46, right[i][0], "acc" if i == 1 else "stone", sub=right[i][1])
    return s.svg()

FIG0 = figure("The request thread can see the reference before the write of currency",
              "Left: the three steps of the loader, in the order of its code. Right: one order in which a request thread can see them.",
              order(True), order(False),
              "On the test Mac, one card of `HalfBuiltDemo` arrived as `currency=null visa=120 mc=135 amex=300`. Seven cards of about 31 million arrived half-built.")

# ------------------------------------------------------------------ part 2
S1 = f"""Run the same file with only the C1 compiler, and the count goes from 3 to hundreds. A test run with no half-built card proves nothing.

HotSpot, the JVM of the standard JDK, has two JIT compilers. C1 compiles fast, and C2 optimizes the code that runs most. The flag `-XX:TieredStopAtLevel=1` keeps C2 off. On the test Mac, one launch with this flag printed:

```text
round 1: half-built cards  plain reference:   154   volatile reference: 0   final fields: 0
round 2: half-built cards  plain reference:   327   volatile reference: 0   final fields: 0
round 3: half-built cards  plain reference:   355   volatile reference: 0   final fields: 0
round 4: half-built cards  plain reference:    49   volatile reference: 0   final fields: 0
round 5: half-built cards  plain reference: 1,183   volatile reference: 0   final fields: 0
```

Three launches gave 15 rounds, with 38 to 1,183 half-built cards in a round. Two other settings gave the opposite result:

- With only C2 (`-XX:-TieredCompilation`), 15 rounds gave no half-built card.
- With only the interpreter (`-Xint`), 5 rounds gave none.

What do these runs show? The code has the same data race in each run. The setting changes only how frequently the race shows. With the default setting, HotSpot uses the two compilers. Its [documentation]({TIER}) says that the C1 code of a method runs first, and the C2 code comes later.

Why 0 with C2? A probable cause is in the [source of C2]({C2SRC}). Its comment says that C2 adds a barrier after the first writes of a new object. The barrier keeps the processor from a swap of those writes with the write of the reference. This is a detail of one compiler. The Java Language Specification does not promise it.

A second computer gives a second result. jcstress is the tool of OpenJDK for stress tests of code with threads. Its sample [BasicJMM_08_Finals]({JCS}) does the same test with four `int` fields. Its comment records these results:

- On an x86 computer: 18,306 half-built objects in about 219 million samples.
- On a 64-bit ARM computer: 10,345 in about 600 million samples.

The numbers are small in each test, and only one fix makes them zero on each computer: safe publication.

Next action: run the box below, and compare the counts of the two commands."""

rows1 = [("C1 only", 1183, "1,183", "sky"), ("Default: C1 and C2", 3, "3", "sky"),
         ("C2 only", 0, "0", "mint"), ("Interpreter only", 0, "0", "mint")]
aria1 = ("Bars: the highest number of half-built cards in one round of 2,097,152 cards. With only the C1 compiler: 1,183. "
         "With the default setting: 3. With only the C2 compiler: 0. With only the interpreter: 0.")
FIG1 = figure("With only the C1 compiler, one round gave 1,183 half-built cards, and with only C2 no round gave one",
              "The highest count of half-built cards in one round of 2,097,152 cards, for four settings of the JVM.",
              bars(rows1, 1200, aria1, accent=0), bars(rows1, 1200, aria1, accent=0, wide=False),
              "Runs of `HalfBuiltDemo` on the test Mac: 15 rounds for each of the first three settings, and 5 rounds with the interpreter. Your counts will be different.")

# ------------------------------------------------------------------ part 3
C2 = pair('''class RateCardRegistry {
    static final RateCard DEFAULT = new RateCard("EUR", Map.of("VISA", 120L));             // a static initializer
    private volatile RateCard current = DEFAULT;                                          // a volatile field
    private final ConcurrentMap<String, RateCard> byCurrency = new ConcurrentHashMap<>();  // a concurrent map

    void publish(RateCard card) {
        current = card;                           // a volatile write: the release
        byCurrency.put(card.currency(), card);    // put is also a release
    }

    RateCard current() {
        return current;                           // a volatile read of the same field: the acquire
    }
}''', '''class RateCardRegistry {
    companion object {
        val DEFAULT = RateCard("EUR", mapOf("VISA" to 120L))         // a static initializer
    }
    @Volatile private var current: RateCard = DEFAULT                 // a volatile field
    private val byCurrency = ConcurrentHashMap<String, RateCard>()   // a concurrent map

    fun publish(card: RateCard) {
        current = card                            // a volatile write: the release
        byCurrency[card.currency] = card          // put is also a release
    }

    fun current(): RateCard = current             // a volatile read of the same field: the acquire
}''')

S2 = f"""Publish each shared object through a link, and the reader gets the reference and the fields together. This is safe publication. The book [Java Concurrency in Practice](https://jcip.net/) lists four ways:

- Make the object in a static initializer, for example `static final RateCard DEFAULT = new RateCard(...)`.
- Store the reference in a `volatile` field or in an `AtomicReference`.
- Store the reference in a `final` field of an object that is itself safely built.
- Store the reference in a field that a lock guards, or pass it through a class of `java.util.concurrent`.

Why do these ways work? Three of them are links of happens-before:

- The JVM guards the initialization of a class with a lock. Each thread that uses the class takes that lock first, as the [specification]({JLS12}) says.
- A `volatile` write happens-before each later read of the same field.
- A `put` into a concurrent collection happens-before the `get` that returns the element, as the [package documentation]({JUC}) says.

A link carries each write that came before it, so the writes of the constructor arrive with the reference. The `final` field is a different promise, and the next part gives it.

This registry uses three of the ways:

{C2}

The second column of `HalfBuiltDemo` is the `volatile` way: a card with plain fields behind a `volatile` reference. It showed 0 half-built cards in each round of each run for this lesson, also with only C1.

The two sides must use the link. A `synchronized` method `publish` with a plain getter gives the reader no link, because the reader takes no lock.

Which way fits? For a value that the program replaces, use a `volatile` field or an `AtomicReference`. For a constant, use `static final`.

The limit: a link covers the writes before the publication. If the loader changes the card later, each change needs a link of its own.

Next action: do the box below, and write `safe` or `not safe` for each of its four cases."""

def chain(wide):
    label = ("A chain of four steps. The loader thread writes the fields of the card. Then it writes the volatile field current: "
             "this is the release. The request thread reads the volatile field current: this is the acquire. Then it reads "
             "currency and gets EUR. The link from the volatile write to the volatile read carries the writes of the fields.")
    if wide:
        s = Svg(700, 104, label)
        s.text(174, 16, "loader thread", "cap mute").text(526, 16, "request thread", "cap mute")
        cards = [("write the fields", "currency = EUR", "sky"), ("write current", "volatile: release", "acc"),
                 ("read current", "volatile: acquire", "mint"), ("read currency", "gets EUR", "mint")]
        for i, (t, sub, hue) in enumerate(cards):
            x = 10 + i * 176
            s.card(x, 28, 152, 46, t, hue, sub=sub)
            if i < 3:
                s.line(x + 155, 51, x + 173, 51, "ln", head=True)
        s.text(350, 94, "the link", "cap mute")
        return s.svg()
    s = Svg(340, 250, label)
    cards = [("write the fields", "loader thread", "sky"), ("volatile write of current", "loader thread: the release", "acc"),
             ("volatile read of current", "request thread: the acquire", "mint"), ("read currency: EUR", "request thread", "mint")]
    for i, (t, sub, hue) in enumerate(cards):
        y = 6 + i * 62
        s.card(50, y, 240, 46, t, hue, sub=sub)
        if i < 3:
            s.line(170, y + 48, 170, y + 60, "ln", head=True)
    return s.svg()

FIG2 = figure("The volatile write of the reference carries the writes of the constructor to the reader",
              "The four steps of a safe publication through a `volatile` field, in the order of the happens-before chain.",
              chain(True), chain(False),
              "On the test Mac, the `volatile` reference of `HalfBuiltDemo` gave 0 half-built cards in each round, also with only the C1 compiler.")

# ------------------------------------------------------------------ part 4
C3 = pair('''final class Quote {
    private final String scheme;            // final: correct, also through a data race
    private final Map<String, Long> fees;   // final: the map and its entries, as of the freeze
    private long hits;                      // plain: a reader in a data race can see 0

    Quote(String scheme, Map<String, Long> fees) {
        this.scheme = scheme;
        this.fees = Map.copyOf(fees);       // a copy that nobody can change
    }
}''', '''class Quote(scheme: String, fees: Map<String, Long>) {
    private val scheme = scheme             // val: a final field, correct also through a data race
    private val fees = fees.toMap()         // val: the map and its entries, as of the freeze
    private var hits = 0L                   // var: a plain field, and a reader in a data race can see 0
}''')

S3 = f"""Make each field of a shared object `final`, and no reader gets the object half-built. This is true also when the reference goes through a data race.

The [Java Language Specification]({JLS}#jls-17.5) gives the promise. A thread that gets the reference only after the constructor ends is sure to see the correct values of the `final` fields. The thread also sees each object or array behind a `final` field, at least as new as it was at that time. The specification calls the end of the constructor the freeze of the `final` fields.

A fee quote with the two kinds of field:

{C3}

The third column of `HalfBuiltDemo` is this promise at work: a card with four `final` fields behind a plain reference. It showed 0 half-built cards in each round. That includes the rounds with only C1, where the card with plain fields gave up to 1,183.

The jcstress sample gives the same result. With four `final` fields, its comment records only two results on x86 and on ARM: no object, or the complete object.

Where do `final` fields come from? A record component compiles to a `final` field, and so does a Kotlin `val`. A Kotlin `var` gives a plain field. The box below shows them in the compiled classes.

The promise has two conditions:

- No thread gets the reference before the constructor ends. The last part of this lesson shows how a constructor breaks this condition.
- No code changes the map after the freeze. The caller still holds the original map, so the constructor makes a copy.

Next action: run the box below, and find the word `final` in the output of `javap`."""

def anatomy(wide):
    label = ("Three fields of the class Quote, and what a reader sees of each field through a data race. The final field scheme: "
             "the value that the constructor set. The final field fees: the map and its entries, as they were at the freeze. "
             "The plain field hits: 0 or the real count, with no promise.")
    if wide:
        s = Svg(700, 162, label)
        s.text(350, 16, "A field of Quote, and what a reader sees of it through a data race", "cap mute")
        cols = [("scheme", "final String", "sky", "the value of the field", "as the constructor set it", "mint"),
                ("fees", "final Map", "sky", "the map and its entries", "as they were at the freeze", "mint"),
                ("hits", "plain long", "acc", "0, or the real count", "no promise", "stone")]
        for i, (f, fs, fh, r, rs, rh) in enumerate(cols):
            x = 10 + i * 232
            s.card(x, 28, 216, 46, f, fh, sub=fs)
            s.line(x + 108, 76, x + 108, 100, "ln", head=True)
            s.card(x, 104, 216, 46, r, rh, sub=rs)
        return s.svg()
    s = Svg(340, 176, label)
    rows = [("scheme", "final", "sky", "the value", "set by the constructor", "mint"),
            ("fees", "final", "sky", "map and entries", "as of the freeze", "mint"),
            ("hits", "plain", "acc", "0, or the count", "no promise", "stone")]
    for i, (f, fs, fh, r, rs, rh) in enumerate(rows):
        y = 6 + i * 58
        s.card(8, y, 110, 46, f, fh, sub=fs)
        s.line(120, y + 23, 138, y + 23, "ln", head=True)
        s.card(142, y, 190, 46, r, rh, sub=rs)
    return s.svg()

FIG3 = figure("The promise covers the two final fields and the map behind one of them, and not the plain field",
              "The three fields of `Quote`, and what a reader sees of each field when the reference goes through a data race.",
              anatomy(True), anatomy(False),
              "The rule is section 17.5 of the Java Language Specification. On the test Mac, a card with four `final` fields was complete in each round of `HalfBuiltDemo`.")

# ------------------------------------------------------------------ part 5
C4 = pair('''public record RateCard(String currency, Map<String, Long> feesByScheme) {
    public RateCard { feesByScheme = Map.copyOf(feesByScheme); }   // final fields, and a copy of the map
}

class RateCardRegistry {
    private volatile RateCard current;                // the reference arrives

    void publish(RateCard next) { current = next; }   // a new card, and one volatile write
    RateCard current() { return current; }
}''', '''class RateCard(val currency: String, feesByScheme: Map<String, Long>) {
    val feesByScheme: Map<String, Long> = feesByScheme.toMap()   // final fields, and a copy of the map
}

class RateCardRegistry {
    @Volatile private var current: RateCard? = null   // the reference arrives

    fun publish(next: RateCard) { current = next }    // a new card, and one volatile write
    fun current(): RateCard? = current
}''')

S4 = f"""Keep the reference `volatile`, also when the object behind it is immutable. The `final` fields make the card complete. They do not bring the reference to a reader.

In `WaitForCardDemo`, the card is a record, so each of its fields is `final`. A request thread loops until the plain field `current` is not `null`. The loader publishes a card after 1 second. On the test Mac, each of three runs ended with:

```text
loader published a card for EUR
request thread still waiting 3 s later? true
```

The request thread never got the card. This is the fault of the plain stop flag in the lesson on the loop that never stops. Nothing links the write of the reference to the reads of the loop.

With the reference in a `volatile` field, the request thread got the card and stopped in three runs of three:

```text
request thread (volatile reference) got RateCard[currency=EUR, feesByScheme={{VISA=120}}] after 3,100,892,477 spins
```

So a shared object has two questions. Is it complete when a reader gets it? Does the reference arrive? The figure gives the answers for the four mixes of a plain or `volatile` reference with plain or `final` fields.

The mix that answers yes to the two questions is an immutable object behind a `volatile` reference. An immutable object is one that no code can change after its constructor ends. To change a fee, the loader builds a new card and replaces the reference with one `volatile` write:

{C4}

Each call of `current()` then gives one complete version of the card. A request thread calls it one time for each payment, and it uses that version to the end of the payment.

Next action: run the box below, and then run it with the `volatile` reference."""

def mixes(wide):
    label = ("Grid with two rows. A card with plain fields: behind a plain reference it can be half-built and can stay unseen. "
             "Behind a volatile reference it is complete at first, and a later change needs a link. A card with final fields: "
             "behind a plain reference it is complete, but it can stay unseen. Behind a volatile reference it is complete, and it arrives.")
    if wide:
        s = Svg(700, 150, label)
        for x, t in ((125, "Behind a plain reference"), (350, "The card has"), (575, "Behind a volatile reference")):
            s.text(x, 18, t, "cap mute")
        rows = [("plain fields", ("can be half-built", "and can stay unseen", "stone"), ("complete at first", "a later change needs a link", "stone")),
                ("final fields", ("complete", "but it can stay unseen", "stone"), ("complete, and it arrives", "the safe mix", "acc"))]
        for i, (mid, l, r) in enumerate(rows):
            y = 30 + i * 58
            s.card(10, y, 230, 46, l[0], l[2], sub=l[1])
            s.card(265, y, 170, 46, mid, "sky")
            s.card(460, y, 230, 46, r[0], r[2], sub=r[1])
        return s.svg()
    s = Svg(340, 180, label)
    s.text(85, 14, "Plain reference", "cap sm mute").text(255, 14, "Volatile reference", "cap sm mute")
    rows = [("a card with plain fields", ("half-built", "or never seen", "stone"), ("complete", "until it changes", "stone")),
            ("a card with final fields", ("complete", "or never seen", "stone"), ("complete", "and it arrives", "acc"))]
    for i, (mid, l, r) in enumerate(rows):
        y = 22 + i * 80
        s.text(170, y + 14, mid, "cap sm mute")
        s.card(5, y + 22, 160, 46, l[0], l[2], sub=l[1])
        s.card(175, y + 22, 160, 46, r[0], r[2], sub=r[1])
    return s.svg()

FIG4 = figure("Only final fields behind a volatile reference give a card that is complete and that arrives",
              "The four mixes of a plain or `volatile` reference with plain or `final` fields, and what a request thread gets.",
              mixes(True), mixes(False),
              "On the test Mac, an immutable card went out through a plain reference. The request thread still waited 3 seconds later, in three runs of three.")

# ------------------------------------------------------------------ part 6
C5A = pair('''HeartbeatSender(String endpointName) {
    Thread beat = new Thread(this::sendHeartbeat, "heartbeat");
    beat.start();                            // `this` goes to a second thread here
    this.endpoint = resolve(endpointName);   // the final field gets its value about 50 ms later
}''', '''init {
    thread(name = "heartbeat") { sendHeartbeat() }   // `this` goes to a second thread here
    endpoint = resolve(endpointName)                 // the val gets its value about 50 ms later
}''')
C5B = pair('''private HeartbeatSender(String endpointName) {
    this.endpoint = resolve(endpointName);                        // fields only
}

static HeartbeatSender start(String endpointName) {
    HeartbeatSender sender = new HeartbeatSender(endpointName);   // 1. build the object
    new Thread(sender::sendHeartbeat, "heartbeat").start();       // 2. then start the thread
    return sender;
}''', '''class HeartbeatClient private constructor(endpointName: String) {
    val endpoint: String = resolve(endpointName)                  // properties only

    companion object {
        fun start(endpointName: String): HeartbeatClient {
            val sender = HeartbeatClient(endpointName)            // 1. build the object
            thread(name = "heartbeat") { sender.sendHeartbeat() } // 2. then start the thread
            return sender
        }
    }
}''')

S5 = f"""Let a constructor set fields, and nothing more. Start a thread or register a listener after the constructor returns.

`this` is the reference to the object that the constructor builds. If the constructor gives `this` to other code, that code sees an object with fields that are not set. The name of this fault is an escape of `this`. It occurs when a constructor does one of these things:

- It registers the object as a listener.
- It starts a thread that uses the object.
- It gives out a lambda or an inner class that holds `this`.
- It calls a method that a subclass can override.

`ThisEscapeDemo` has the second case. A heartbeat is a short message that says "this program still runs". The constructor starts the heartbeat thread, and then it looks up the address:

{C5A}

On the test Mac, each of three runs printed:

```text
heartbeat thread sends to: null
constructor finished, endpoint = https://head-office.example.com
```

The field is `final`, and the heartbeat thread still read `null`. The promise for `final` fields starts at the end of the constructor, and `this` left before that. The Kotlin twin printed the same `null` for a `val` of the type `String`, which permits no `null`.

The fault needs no second thread. In the lab, `FraudMonitor` registers itself on an event bus, and the bus calls it back at once. On the test Mac, the test failed with a `NullPointerException` from inside the constructor.

The fix is a private constructor and a factory method. A factory method is a static method that builds an object and returns it:

{C5B}

With this change, three runs printed the real address in the line of the heartbeat thread.

Is a move of the `start()` call to the last line of the constructor enough? No. The constructor of a subclass runs after that line. The specification also gives its promise for `final` fields only if no thread gets the reference before the constructor ends.

Next action: run the box below, and then move the start of the thread out of the constructor."""

def early(wide):
    label = ("Timeline. The constructor starts the heartbeat thread, then looks up the address during a sleep of 50 milliseconds, "
             "and then writes the field endpoint. The heartbeat thread reads endpoint during the lookup, and it gets null.")
    if wide:
        s = Svg(700, 200, label)
        s.text(350, 16, "the constructor, on the main thread", "cap mute")
        s.card(50, 26, 180, 46, "start the thread", "sky")
        s.card(260, 26, 180, 46, "look up the address", "sky", sub="a sleep of 50 ms")
        s.card(470, 26, 180, 46, "write endpoint", "sky")
        s.text(350, 100, "the heartbeat thread", "cap mute")
        s.card(260, 110, 180, 46, "read endpoint", "acc", sub="gets null")
        s.line(140, 74, 254, 130, "ln", head=True)
        s.line(50, 174, 650, 174, "ln", head=True)
        s.text(350, 192, "time", "cap mute")
        return s.svg()
    s = Svg(340, 200, label)
    s.text(85, 14, "The constructor", "cap sm mute").text(255, 14, "Heartbeat thread", "cap sm mute")
    s.card(5, 24, 160, 46, "start the thread", "sky")
    s.card(5, 84, 160, 46, "look up address", "sky", sub="a sleep of 50 ms")
    s.card(5, 144, 160, 46, "write endpoint", "sky")
    s.card(175, 84, 160, 46, "read endpoint", "acc", sub="gets null")
    return s.svg()

FIG5 = figure("The heartbeat thread reads endpoint while the constructor still looks up the address",
              "The steps of the constructor of `HeartbeatSender` and the one step of the heartbeat thread, in the order of time.",
              early(True), early(False),
              "On the test Mac, the heartbeat thread printed `null` in three runs of three. The lookup is a sleep of 50 ms in the demo.")

# ------------------------------------------------------------------ the record
L = {
 "id": "jmm-04",
 "format": 2,
 "title": "Safe publication, final fields and escaping this",
 "minutes": 70,
 "goal": "By the end, you can give an object to other threads so that each thread gets it complete. You can say what `final` fields promise, and you can keep `this` inside a constructor.",
 "before": [
  {"id": "jmm-01", "idea": "A loop that reads a plain field can get the old value in each pass, because the JIT compiler reads the field one time."},
  {"id": "jmm-02", "idea": "A read is sure to see a write of a second thread only through a happens-before link. One link is a `volatile` write and a later read of the same field."},
  {"id": "jmm-03", "idea": "A `volatile` reference covers the reference, and not the object behind it."}
 ],
 "warmup": {
  "q": "A loader thread runs `registry.current = new RateCard()` 2,097,152 times, each time on a new registry with a plain field `current`. A request thread reads the four plain fields of each card when it gets the reference. In how many cards does it find a field that is still `null` or 0?",
  "options": ["In none: the constructor ends before the loader stores the reference", "In 0 to 3 cards", "In about half of the cards", "In each card, until the loader thread ends"],
  "answer": 1,
  "why": "On the test Mac, 15 rounds of `HalfBuiltDemo` gave 0 to 3 half-built cards in a round, and 7 in total. With only the C1 compiler, a round gave 38 to 1,183. Nothing links the writes of the constructor to the reads of the request thread, so the reference can arrive first. Your counts can be different."
 },
 "sections": [
  {"h": "A reader can get an object before its fields", "body": S0, "figure": FIG0,
   "try": {"title": "Count the half-built cards", "minutes": 4,
    "steps": ["Read `HalfBuiltDemo`, and find the three fields of the class `Registry`.",
              "Run the command of the box two times from the `labs` folder.",
              "Read the last line of each launch. It shows one half-built card, if the launch found one."],
    "code": jv("HalfBuiltDemo"),
    "expect": "The columns `volatile reference` and `final fields` show 0 in each round. The column `plain reference` shows 0 in most rounds. On the test Mac, three launches gave 0 to 3 half-built cards in a round, and 7 in total. A launch with no half-built card is also a normal result, because the bug is rare. Your counts can be different."}},
  {"h": "A clean test run proves nothing: the count depends on the JIT compiler", "body": S1, "figure": FIG1,
   "refs": [{"title": "jcstress sample BasicJMM_08_Finals, with its recorded results", "url": JCS, "kind": "read"}],
   "try": {"title": "Run the demo with one compiler", "minutes": 4,
    "steps": ["Run the first command of the box from the `labs` folder. It uses only the C1 compiler.",
              "Run the second command. It uses only the C2 compiler.",
              "Write the highest count of the column `plain reference` for each command."],
    "code": {"lang": "bash", "title": "One Java file, two JVM flags", "src": "java -XX:TieredStopAtLevel=1 jmm/src/demo/java/workbench/jmm/l04/HalfBuiltDemo.java\njava -XX:-TieredCompilation jmm/src/demo/java/workbench/jmm/l04/HalfBuiltDemo.java\n"},
    "expect": "With only C1, each round shows half-built cards. On the test Mac, 15 rounds gave 38 to 1,183. With only C2, 15 rounds gave 0. The two other columns show 0 with each command. Your counts can be different, and a count above 0 with only C2 is also a legal result."}},
  {"h": "Four safe ways to publish an object", "body": S2, "figure": FIG2,
   "refs": [{"title": "Memory Consistency Properties (java.util.concurrent, Java SE 25 API)", "url": JUC, "kind": "docs"}],
   "try": {"title": "Safe or not safe?", "minutes": 3,
    "steps": ["Case 1: `static final RateCard DEFAULT = new RateCard(...)`, and each thread reads `DEFAULT`.",
              "Case 2: `private RateCard current;`. A loader thread sets it, and request threads read it.",
              "Case 3: `private volatile RateCard current;`. A loader thread sets it, and request threads read it.",
              "Case 4: `cards.put(id, card)` on a `ConcurrentHashMap`, and request threads call `cards.get(id)`."],
    "expect": "Case 1 is safe: the JVM guards the initialization of a class with a lock. Case 2 is not safe: no link exists, so a reader can get a half-built card, or no card. Case 3 is safe: a `volatile` write, and then a `volatile` read of the same field. Case 4 is safe: the `put` happens-before the `get` that returns the card."}},
  {"h": "Final fields arrive complete, also through a data race", "body": S3, "figure": FIG3,
   "refs": [{"title": "Java Language Specification, section 17.5: final Field Semantics", "url": JLS + "#jls-17.5", "kind": "docs"}],
   "try": {"title": "Find final in the compiled classes", "minutes": 4,
    "steps": ["Run the two commands of the box one time, so that Gradle compiles the Java demo and its Kotlin twin.",
              "Write which fields you expect to be `final`.",
              "From the `labs` folder, run `javap -p 'jmm/build/classes/java/demo/workbench/jmm/l04/FinalFieldsDemo$Quote.class'`. Then run it for `FinalFieldsDemo$MutableQuote.class`.",
              "Run `javap -p jmm/build/classes/kotlin/demo/workbench/jmm/l04/KQuote.class`. Then run it for `KMutableQuote.class`."],
    "code": jv("FinalFieldsDemo"),
    "expect": "The record `Quote` and the Kotlin class `KQuote` each show `private final java.lang.String scheme;` and `private final long feeCents;`. `MutableQuote` and `KMutableQuote` show the same two fields with no `final`, and the Kotlin class also has two setters. `javap` is the JDK tool that prints the content of a compiled class."}},
  {"h": "Final fields do not deliver the reference", "body": S4, "figure": FIG4,
   "try": {"title": "Wait for an immutable card", "minutes": 4,
    "steps": ["Read `WaitForCardDemo`, and write your guess: does the request thread get the card?",
              "Run the command of the box from the `labs` folder.",
              "Add `-Pargs=volatile` to the command, and run it again. Now the request thread reads a `volatile` reference."],
    "code": jv("WaitForCardDemo"),
    "expect": "The first run ends with `request thread still waiting 3 s later? true`. With `-Pargs=volatile`, the request thread prints the card and the number of its spins, and the last line ends with `false`. On the test Mac, three runs of each case gave these results, with about 3.1 billion spins."}},
  {"h": "A constructor that gives out this shows the object too early", "body": S5, "figure": FIG5,
   "try": {"title": "Start a thread too early, then fix it", "minutes": 5,
    "steps": ["Read `ThisEscapeDemo`, and write the two lines that you expect. Then run the command of the box.",
              "Move the two lines of the thread from the constructor into a new method `start()`.",
              "In `main`, call `sender.start()` after the line that prints the endpoint. Run the demo again."],
    "code": jv("ThisEscapeDemo"),
    "expect": "The first run prints `heartbeat thread sends to: null`, and then the line of the constructor with the real address. After the change, the heartbeat thread prints `https://head-office.example.com`. On the test Mac, three runs of each version gave these results. `start()` happens-before each action of the new thread, so the thread sees the field."}}
 ],
 "analogy": "You write a letter of three pages, put the pages in an envelope, and give the envelope to a courier. A plain field is a courier who can deliver the envelope before the pages are in it. A `volatile` field is a seal: the person who opens the seal finds each page that was inside when you closed it. `final` fields are pages that the factory glued into the envelope, so the pages are there after each kind of delivery. Glue does not deliver the envelope: that is the job of the seal. The picture breaks at the courier: a real one cannot carry a page that does not exist, and a processor can deliver the reference first.",
 "in_your_world": "You publish an object each time a refresh thread replaces a configuration, a price list or a set of feature flags that request threads read. Make that object immutable, and keep the reference in a `volatile` field or in an `AtomicReference`. You meet the escape of `this` in a constructor that registers a listener, starts a scheduler or passes `this::onEvent` to a client library. Spring and Jakarta EE give a place for that work: a method with the annotation `@PostConstruct`. Their documentation says that the framework calls it after it built the object. No run for this lesson tested a framework.",
 "mistake": "The usual mistake is this sentence: \"The constructor ran before the assignment, so the object is complete.\" The sentence is true for the thread that runs the two lines, and a second thread has no link to those writes. The fault shows as a `null` or a 0 in a small number of reads of many millions. A test run frequently shows nothing. On the test Mac, a run with only C2 gave no half-built card in 15 rounds. Search your code for a shared field that holds an object and is not `final` and not `volatile`.",
 "compare": {
  "title": "An immutable rate card in Java and in Kotlin",
  "java": {"title": "RateCard.java", "src": "public final class RateCard {\n    private final String currency;\n    private final Map<String, Long> feesByScheme;\n\n    public RateCard(String currency, Map<String, Long> feesByScheme) {\n        this.currency = currency;\n        this.feesByScheme = Map.copyOf(feesByScheme);   // a copy that nobody can change\n    }\n\n    public String currency() { return currency; }\n    public Map<String, Long> feesByScheme() { return feesByScheme; }   // safe to give out\n}"},
  "kotlin": {"title": "RateCard.kt", "src": "class RateCard(val currency: String, feesByScheme: Map<String, Long>) {\n    // a private copy, behind a read-only type\n    val feesByScheme: Map<String, Long> = feesByScheme.toMap()\n}"},
  "note": "The two classes have final fields and a copy of the map, so the two get the promise for `final` fields. Kotlin needs three lines, because a Kotlin class is final by default, and a `val` compiles to a private final field with a getter. The difference is the map. `Map.copyOf` of Java returns a map that no code can change. The `Map` type of Kotlin is a read-only view. `toMap()` gives a new map that no other code holds, and a cast to `MutableMap` can still change it.\n\nIf the object goes to code that you do not control, build the copy with `java.util.Map.copyOf`. On the test Mac, the Kotlin twins of the four demos gave the same results as the Java demos."
 },
 "worked": {
  "title": "Publish the delivery settings of a shop",
  "steps": [
   {"say": "A shop has a delivery fee, and delivery is free above a threshold. A helper thread gets new settings from the head office each minute, and each till thread reads them. Sometimes a till uses the new fee with the old threshold, a pair that the head office never set. Find the two faults before you read the next step.",
    "code": "public class DeliverySettingsHolder {\n    private DeliverySettings settings = new DeliverySettings();   // 1. an object that changes, in a plain field\n\n    void refresh(HeadOffice office) {                              // the helper thread, each minute\n        Settings s = office.fetch();\n        settings.setFeeCents(s.feeCents());                        // 2. changed in place,\n        settings.setFreeAboveCents(s.freeAboveCents());            //    one field at a time\n    }\n\n    public DeliverySettings current() { return settings; }         // 3. each till reads it\n}",
    "lang": "java", "alt_lang": "kotlin",
    "alt_code": "class DeliverySettingsHolder {\n    private var settings = DeliverySettings()                      // 1. an object that changes, in a plain property\n\n    fun refresh(office: HeadOffice) {                              // the helper thread, each minute\n        val s = office.fetch()\n        settings.feeCents = s.feeCents                             // 2. changed in place,\n        settings.freeAboveCents = s.freeAboveCents                 //    one field at a time\n    }\n\n    fun current(): DeliverySettings = settings                     // 3. each till reads it\n}"},
   {"say": "The first fault: the helper changes one shared object in place, one field at a time. A till can read between the two writes, and then it gets the new fee with the old threshold. The second fault: the fields are plain, and no link goes from the helper thread to the tills. A lock around `refresh` does not help a till that takes no lock.", "code": "", "lang": ""},
   {"say": "Make the settings immutable, build a new object in each refresh, and publish it with one `volatile` write. Each till then gets one complete version.",
    "code": "public record DeliverySettings(long feeCents, long freeAboveCents) {}   // 1. immutable: final fields, no setters\n\npublic class DeliverySettingsHolder {\n    private volatile DeliverySettings settings = new DeliverySettings(499, 5_000);\n\n    void refresh(HeadOffice office) {\n        Settings s = office.fetch();\n        settings = new DeliverySettings(s.feeCents(), s.freeAboveCents());   // 2. build a new object, 3. publish it\n    }\n\n    public DeliverySettings current() { return settings; }                  // 4. one complete version for each read\n}",
    "lang": "java", "alt_lang": "kotlin",
    "alt_code": "data class DeliverySettings(val feeCents: Long, val freeAboveCents: Long)   // 1. immutable: only val properties\n\nclass DeliverySettingsHolder {\n    @Volatile\n    private var settings = DeliverySettings(499, 5_000)\n\n    fun refresh(office: HeadOffice) {\n        val s = office.fetch()\n        settings = DeliverySettings(s.feeCents, s.freeAboveCents)   // 2. build a new object, 3. publish it\n    }\n\n    fun current(): DeliverySettings = settings                     // 4. one complete version for each read\n}"},
   {"say": "A stress test for this lesson ran the two versions on the test Mac, with a helper that changes the settings with no pause. In place, a till got a mixed pair in 9,735 to 33,457 of 10,000,000 reads, in nine runs. With a new immutable object for each change, the count was 0 in nine runs. A real helper changes the settings one time each minute, so a mixed pair is much more rare there, and it is still possible.", "code": "", "lang": ""},
   {"say": "Why the two changes together? The record makes each version complete, and a till can still loop on an old reference. The `volatile` field delivers the reference, and an object that changes behind it can still change under a till. One habit completes the fix: a till calls `current()` one time for each sale, and it uses that version to the end of the sale.", "code": "", "lang": ""}
  ]
 },
 "lab": {
  "title": "Fix an escape of this and an unsafe publication",
  "minutes": 15,
  "files": [f"{lab}/main/{P}/RateCard.java", f"{lab}/main/{P}/RateCardRegistry.java", f"{lab}/main/{P}/FraudMonitor.java"],
  "run": "./gradlew :jmm:test --tests 'workbench.jmm.l04.*'",
  "steps": [
   "Read the three classes. `RateCard` holds the fees of one currency, `RateCardRegistry` holds the current card, and `FraudMonitor` listens on an `EventBus`.",
   "Run the tests, and read the messages. On the test Mac, all six tests failed, and two of them had a `NullPointerException` from the constructor of `FraudMonitor`.",
   "Make `RateCard` immutable: a final class, final fields, and `Map.copyOf` in the constructor. Then publish the card safely in `RateCardRegistry`.",
   "Fix `FraudMonitor`: the constructor sets only fields, and `create` registers the complete monitor on the bus.",
   "Run the tests three times, and write the result of each run."
  ],
  "hints": [
   "`Map.copyOf` makes a copy that no code can change, so `feesByScheme()` can return the field.",
   "The `final` fields of `RateCard` do not help the reader that waits in `awaitFirst()`. In `WaitForCardDemo`, a reader of a plain reference still waited after 3 seconds. Make `current` a `volatile` field.",
   "In `create`, build the monitor first, then call `bus.register(monitor)`, and then return the monitor. Keep the public constructor of `RateCard` and each public method."
  ],
  "done_when": "All six tests in `SafePublicationTest` pass in three runs in sequence."
 },
 "drill": {
  "title": "Write an immutable fee schedule from memory",
  "minutes": 5,
  "prompt": "Close this page. Write the class `FeeSchedule` with a currency and a list of fees. It must be immutable, and safe to share also through a data race. Then write a holder that publishes the newest schedule to request threads. Then compare your code with the answer, and say what breaks with no copy of the list.",
  "answer": {"lang": "java", "src": "public final class FeeSchedule {              // final: no subclass can add a field that changes\n    private final String currency;            // final fields: complete, also through a data race\n    private final List<Fee> fees;\n\n    public FeeSchedule(String currency, List<Fee> fees) {\n        this.currency = currency;\n        this.fees = List.copyOf(fees);        // a copy: the caller cannot change this list\n    }\n\n    public String currency() { return currency; }\n    public List<Fee> fees() { return fees; }  // nobody can change it, so it is safe to give out\n}\n\npublic final class FeeScheduleHolder {\n    private volatile FeeSchedule current;     // volatile: each new schedule arrives\n\n    public void replace(FeeSchedule next) { current = next; }\n    public FeeSchedule current() { return current; }\n}\n\n// With no copy, the caller still holds the list and can change it under each reader.",
             "alt": {"lang": "kotlin", "src": "class FeeSchedule(val currency: String, fees: List<Fee>) {   // final by default\n    val fees: List<Fee> = java.util.List.copyOf(fees)   // a copy: the caller cannot change this list\n}\n\nclass FeeScheduleHolder {\n    @Volatile\n    var current: FeeSchedule? = null          // volatile: each new schedule arrives\n        private set\n\n    fun replace(next: FeeSchedule) { current = next }\n}\n\n// With no copy, the caller still holds the list and can change it under each reader."}}
 },
 "recap": [
  "A plain field gives no link, so a reader can get the reference before the fields that the constructor wrote.",
  "The bug is rare, and its count changes with the JIT compiler. A test run with no half-built object proves nothing.",
  "Publish through a link: a static initializer, a `volatile` field or an `AtomicReference`, a lock, or a class of `java.util.concurrent`.",
  "A reader sees `final` fields as the constructor set them, also through a data race, if no thread got the reference before the constructor ended.",
  "`final` fields do not deliver the reference. Use an immutable object behind a `volatile` reference, and replace the full object.",
  "A constructor sets fields and nothing more. Start a thread or register a listener in a factory method, after the constructor returns."
 ],
 "quiz": [
  {"q": "`registry.current` is a plain field. The loader stores a `RateCard` in which each field is `final`. What can a request thread that reads `registry.current` get?",
   "options": ["`null` or a complete card, and it can get `null` in each pass of a loop", "A card with a currency that is still `null`", "The newest card in each read, because the fields of the card are `final`", "A `ClassCastException`, because the card is half-built"],
   "answer": 0,
   "why": "`final` fields make the card complete for each thread that gets the reference. They do not deliver the reference. On the test Mac, a thread that looped on such a plain field still waited 3 seconds after the publication."},
  {"q": "Which of these publishes a new `RateCard` safely to request threads that call `current()`?",
   "options": ["A plain field, with a `synchronized` method `publish` and a plain getter", "A plain field, written after `Thread.sleep(100)`", "A `volatile` field", "A plain field that holds a `HashMap` with the card in it"],
   "answer": 2,
   "why": "The `volatile` write in `publish` and the `volatile` read in `current()` are a link. The `synchronized` method gives the reader no link, because the reader takes no lock. A `sleep` and a plain `HashMap` give no link."},
  {"q": "A constructor sets each of its `final` fields, and its last line is `bus.register(this)`. Is that safe?",
   "options": ["Yes: each field has its value before the call", "Yes: `final` fields make each publication safe", "No: `register` throws an exception when it gets `this` from a constructor", "No: the constructor did not end, so no promise holds yet"],
   "answer": 3,
   "why": "The promise for `final` fields starts at the end of the constructor, and `this` left before that. The constructor of a subclass also runs after that line. Build the object first, and register it in a factory method."},
  {"q": "A team tests a registry with a plain field on a server, and no test finds a half-built object. What does that show?",
   "options": ["The registry is safe on that processor type", "Almost nothing: the count depends on the compiler", "The JIT compiler repaired the data race", "The registry is safe when the test ran for more than one minute"],
   "answer": 1,
   "why": "On the test Mac, the same code gave no half-built card in 15 rounds with only C2. With only C1, each round gave 38 to 1,183. The data race is the same in each run. Only safe publication removes it."},
  {"q": "A field is `volatile Map<String, Rule> rules`, and it holds a `HashMap`. A refresh thread calls `rules.put(k, v)`, and request threads call `rules.get(k)`. Is that safe?",
   "options": ["Yes: the field is `volatile`, so each access of the map is safe", "No: `put` does not write the `volatile` field", "Yes, if the map has fewer than 16 entries", "No, but only on a computer with an ARM processor"],
   "answer": 1,
   "why": "`volatile` covers the reference in the field. `put` does not write that field, so no link exists, and a `HashMap` is not safe for use by two threads. Build a new map and publish it with one `volatile` write, or use a `ConcurrentHashMap`.",
   "from": "jmm-03"}
 ],
 "flashcards": [
  {"front": "An object goes to a second thread through a plain field. What can a reader that gets the reference find in it?", "back": "Default values (0, `false`, `null`) in the fields that are not `final`. The reference can arrive before the writes of the constructor."},
  {"front": "What do `final` fields promise?", "back": "A thread that gets the reference after the constructor ended sees the `final` fields as the constructor set them. It sees the objects behind them also. This is true through a data race."},
  {"front": "Do `final` fields make the reference visible to other threads?", "back": "No. A reader that loops on a plain field can wait with no end. Publish the reference through a `volatile` field."},
  {"front": "Name the four safe ways to publish an object.", "back": "A static initializer. A `volatile` field or an `AtomicReference`. A `final` field of a safely built object. A lock, or a class of `java.util.concurrent`."},
  {"front": "A constructor calls `bus.register(this)`. What is the fix?", "back": "The constructor sets only fields. A static factory method builds the object, then registers it, and then returns it."},
  {"front": "What does a Kotlin `val` compile to?", "back": "A private final field with a getter. A `var` gives a field that is not final, with a getter and a setter."},
  {"front": "Is `this.fees = fees;` enough for an immutable class with a list?", "back": "No. The caller still holds the list and can change it. Use `List.copyOf(fees)`."}
 ],
 "terms": [
  {"term": "Publish", "plain": "To store the reference to an object where a second thread can find it."},
  {"term": "Safe publication", "plain": "A publication in which the reader gets the reference and the state of the object together, through a happens-before link or through `final` fields."},
  {"term": "Half-built object", "plain": "An object that a thread gets before it sees the writes of the constructor. Books call it a partially constructed object."},
  {"term": "Freeze", "plain": "The end of a constructor. From that point, the `final` fields have the promise of the memory model."},
  {"term": "Immutable object", "plain": "An object that no code can change after its constructor ends: a final class, final fields, and copies of inputs that can change."},
  {"term": "Escape of this", "plain": "A constructor gives the reference to its object to other code before the constructor ends."},
  {"term": "Factory method", "plain": "A static method that builds an object, completes its setup, and returns it."}
 ],
 "explain_back": {
  "prompt": "`FraudMonitor` had only `final` fields, and the event that the bus sent again still caused a `NullPointerException` in it. Explain why. Then say why a move of `register` to the end of the constructor is not the correct fix.",
  "answer": "The constructor gave `this` to the bus before it set its fields, and the bus called `accept` at once. At that time, `flagged` was `null` and `limitCents` was 0, so `flagged.add` threw the exception. The `final` fields did not help, because their promise starts when the constructor ends. With `register` as the last line, this test with one thread passes. But a thread that gets the monitor from the bus still gets it before the constructor ended, and the constructor of a subclass runs later. The correct fix is a constructor that sets only fields, and a factory method that registers the complete object."
 },
 "deeper": {
  "minutes": 8,
  "body": "Three more facts are useful after the rules are clear.\n\nThe first fact: why did C2 show no half-built card? The [source of C2](" + C2SRC + ") has a comment in the function `expand_initialize_membar`. It says that C2 adds a `MemBarStoreStore` barrier after the writes that initialize an object. Then those writes cannot change places with a later write that makes the object reachable for other threads. The comment names JVM threads, such as the threads of a concurrent garbage collector, as one reason.\n\nC1 code on the test Mac showed no such protection. No run for this lesson read the machine code, so this cause is probable and not proved.\n\nThe second fact: the promise for `final` fields covers the state at the freeze. A later change of an object behind a `final` field gets no promise. So an object that no code changes after its publication, but that has setters, still needs a safe publication. Only an immutable object is safe through each kind of publication.\n\nThe third fact: reflection can change a `final` field. Reflection is the part of Java that lets code read and change classes and fields while the program runs. [JEP 500](https://openjdk.org/jeps/500), delivered in JDK 26, makes the JVM print a warning when deep reflection changes a `final` field. Its text says that a later release will refuse such a change by default."
 },
 "sources": [
  {"title": "Java Language Specification, chapter 17: Threads and Locks (17.5, final field semantics)", "url": JLS},
  {"title": "jcstress sample BasicJMM_08_Finals of OpenJDK", "url": JCS},
  {"title": "Java Concurrency in Practice, Goetz et al., section 3.5 on safe publication", "url": "https://jcip.net/"},
  {"title": "HotSpot C2 source, macro.cpp (JDK 25): expand_initialize_membar", "url": C2SRC},
  {"title": "JEP 500: Prepare to Make Final Mean Final", "url": "https://openjdk.org/jeps/500"}
 ]
}
out = ROOT / "content/lessons/jmm-04.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
