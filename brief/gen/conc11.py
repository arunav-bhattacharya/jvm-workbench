"""Lesson conc-11, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/conc11.py

Each number in this lesson comes from a run on the test Mac (Apple M2 Max, 12 cores, macOS 27.0.1,
OpenJDK 25.0.5). The runs are listed in brief/retrofit/conc-11.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, flow, compare, figure

lab = "labs/concurrency/src"
P = "java/workbench/concurrency/l11"
K = "kotlin/workbench/concurrency/l11"
read = lambda p: (ROOT / p).read_text()
demo = lambda name: f"./gradlew :concurrency:demo -Pmain=workbench.concurrency.l11.{name}"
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

API = "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java"
JLS = "https://docs.oracle.com/javase/specs/jls/se25/html/jls-17.html"

# ------------------------------------------------------------------ part 1: the snapshot (the video)
S0 = f"""Build a new immutable map for each price change, and publish it with one write. Then no read sees half of a change.

A race needs two things: state that threads share, and state that changes. Take one of the two away, and nothing is left to lock. This part takes away the change.

The shop keeps its prices in one map. A refresher thread writes new prices, and the till threads read them:

{pair('''private final Map<String, Long> prices = new ConcurrentHashMap<>();

void refresh(Map<String, Long> fresh) {
    prices.putAll(fresh);              // one price at a time, while the tills read
}

Long price(String item) {
    return prices.get(item);
}''', '''private val prices = ConcurrentHashMap<String, Long>()

fun refresh(fresh: Map<String, Long>) {
    prices.putAll(fresh)               // one price at a time, while the tills read
}

fun price(item: String): Long? = prices[item]''')}

A `ConcurrentHashMap` makes each `put` and each `get` safe. A refresh is four puts, and a till can read between them. `SnapshotSwap` counts these reads. Each refresh moves four prices to one new version number. For one second, `main` reads all four prices again and again. On the test Mac (Apple M2 Max, 12 cores, JDK 25), one run printed:

```text
reads of all four prices: 4,960,119
  one map, changed in place:      716,563 reads saw two versions
  immutable map, one write:       0 reads saw two versions
new immutable maps in one second: 787,637
```

About one read in seven saw a price list that did not exist at any time. In three runs, 11% to 14% of the reads saw two versions. Each call was thread-safe, and the result was wrong.

The third line is the fix:

{pair('''private volatile Map<String, Long> prices = Map.of();

void refresh(Map<String, Long> fresh) {
    prices = Map.copyOf(fresh);        // build the full map, then one write
}

Long price(String item) {
    return prices.get(item);           // no lock
}''', '''@Volatile private var prices: Map<String, Long> = emptyMap()

fun refresh(fresh: Map<String, Long>) {
    prices = java.util.Map.copyOf(fresh)   // build the full map, then one write
}

fun price(item: String): Long? = prices[item]   // no lock''')}

The refresher builds the new map where no till can see it. `Map.copyOf` gives a map that no code can change. One write to the `volatile` field publishes it, and each later read of the field sees the new map. A till gets the old map or the new map, and never a mix: 0 reads in three runs.

One rule for the reader: a till that needs two prices from one version reads the field one time, into a local variable.

Is a new map for each change slow? The refresher built 787,637 to 1,354,200 new maps in one second. A real price list changes much less frequently.

Next action: run the box below, and write the two counts that you expect."""

rows0 = [("All reads", 4_960_119, "4,960,119", "stone"), ("Two versions, one map", 716_563, "716,563", "sky"),
         ("Two versions, snapshot", 0, "0", "mint")]
aria0 = ("Bars: in one second, main read all four prices 4,960,119 times. With one map that is changed in place, "
         "716,563 reads saw two versions. With an immutable map that is replaced in one write, 0 reads saw two versions.")
FIG0 = figure("716,563 reads saw two versions in the shared map, and 0 reads with the immutable map",
              "Reads of all four prices in one second, and the reads that saw prices of two versions.",
              bars(rows0, 4_960_119, aria0, accent=1), bars(rows0, 4_960_119, aria0, accent=1, wide=False),
              "One run of `SnapshotSwap` on the test Mac. In three runs, 11% to 14% of the reads of the shared map saw two versions. Your numbers will be different.")

# ------------------------------------------------------------------ part 2: an immutable object
S1 = f"""Give a shared object no method that changes it. The word `final` on a field does not make a constant.

The shop adds a delivery fee of 300 cents to each online order. The fee is in a `static final` field:

{pair('''class MutableMoney {
    private long cents;
    MutableMoney add(MutableMoney other) {   // changes this object, and returns it
        this.cents += other.cents;
        return this;
    }
}
static final MutableMoney FEE = new MutableMoney(300);

long total = FEE.add(orderAmount).cents();''', '''class MutableMoney(var cents: Long) {
    fun add(other: MutableMoney): MutableMoney {   // changes this object, and returns it
        cents += other.cents
        return this
    }
}
val FEE = MutableMoney(300)

val total = FEE.add(orderAmount).cents''')}

`FeeConstant` adds the fee to three orders of 1,000 cents each. On the test Mac, it printed:

```text
mutable class, order 1: total 1,300   fee now 1,300
mutable class, order 2: total 2,300   fee now 2,300
mutable class, order 3: total 3,300   fee now 3,300
record,        order 1: total 1,300   fee now 300
record,        order 2: total 1,300   fee now 300
record,        order 3: total 1,300   fee now 300
```

`final` fixes the reference: the field always points to the same object. The object changed three times, and the third customer paid 3,300 cents. This bug needs only one thread. With more threads, the `+=` also loses updates.

An object is immutable when no code can change it after its constructor ends. Each thread can then read it at any time, with no lock. Four rules make a class immutable:

- Each field is `final`, and the constructor sets it.
- The class has no setter. A method for a new value returns a new object.
- The class copies each part that can change, and it does not give such a part out.
- The constructor does not give `this` to other code.

A Java record has only `final` fields, and so has a Kotlin data class with `val` properties:

{pair('''record Money(long cents) {
    Money add(Money other) {                 // a new object for each result
        return new Money(cents + other.cents);
    }
}''', '''data class Money(val cents: Long) {
    fun add(other: Money) = Money(cents + other.cents)   // a new object for each result
}''')}

The `record` lines of the output show the result: each total is 1,300, and the fee stays at 300.

`final` fields have one more guarantee, in [section 17.5 of the Java Language Specification]({JLS}). A thread that gets the object after its constructor ended sees the correct values of its `final` fields. A field that is not `final` has no such guarantee.

Next action: run the box below, and read the fee after each order."""

def fee(record):
    """The final field, its object and three orders. A solid arrow changes the object, and a dashed arrow only reads it."""
    def draw(s, x, y):
        s.card(x, y, 112, 46, "FEE", "sky", sub="static final")
        s.line(x + 115, y + 23, x + 146, y + 23, "ln", True)
        s.card(x + 152, y, 168, 46, "300 cents" if record else "3,300 cents", "lilac" if record else "acc", sub="no change" if record else "it was 300")
        for i, total in enumerate(("1,300", "1,300", "1,300") if record else ("1,300", "2,300", "3,300")):
            m, o = x + 50 + i * 110, x + 190 + i * 46
            s.card(m - 50, y + 108, 100, 46, f"order {i + 1}", "mint" if record else "stone", sub=("new: " if record else "pays ") + total)
            if record:
                s.line(o, y + 49, m, y + 102, "ln-r", True)
            else:
                s.line(m, y + 105, o, y + 52, "ln", True)
        s.text(x + 160, y + 178, "add() makes a new object" if record else "add() changes the object", "cap")
    return draw

aria1 = ("Two panels. In each one, the static final field FEE points to one object, and three orders use it. With the mutable class, each order "
         "changes the object, so 300 cents became 3,300, and the orders pay 1,300, 2,300 and 3,300. With the record, each order only reads the object, "
         "which stays at 300, and gets a new object with 1,300.")
FIG1 = figure("The final field keeps its object, but three orders changed the amount in it to 3,300",
              "The fee after three orders, in cents. A solid arrow changes the object, and a dashed arrow only reads it.",
              compare(aria1, 184, ("Mutable class", fee(False)), ("Record", fee(True))),
              compare(aria1, 184, ("Mutable class", fee(False)), ("Record", fee(True)), wide=False),
              "`FeeConstant` on the test Mac, with one thread. Three runs printed the same lines.")

# ------------------------------------------------------------------ part 3: shallow records
S2 = f"""Copy each list and each array in the constructor of a record, and copy an array again when you return it. A `final` field fixes the reference, and the list behind it can still change.

A customer asks for a price quote for bread with two tiers: one price for 1 to 9 loaves, and a lower price for more. The quote also has a signature: some bytes that show who made it. It is a record:

{pair('''record Quote(String item, List<String> tiers, byte[] signature) {}

List<String> tiers = new ArrayList<>(List.of("1 to 9 loaves at 2.50"));
Quote quote = new Quote("bread", tiers, signature);
tiers.add("10 or more at 0.01");          // the caller changes its own list''', '''data class Quote(val item: String, val tiers: List<String>, val signature: ByteArray)

val tiers = mutableListOf("1 to 9 loaves at 2.50")
val quote = Quote("bread", tiers, signature)
tiers.add("10 or more at 0.01")           // the caller changes its own list''')}

`ShallowRecord` makes this quote. Then the caller changes its list and its array, and a reader writes into the array that `signature()` returns. On the test Mac, the demo printed:

```text
shallow: [1 to 9 loaves at 2.50, 10 or more at 0.01]  signature [0, 0, 7]
deep:    [1 to 9 loaves at 2.50]  signature [7, 7, 7]
unmodifiableList view: [1 to 9 loaves at 2.50, 10 or more at 0.01]
```

The first quote now sells bread at one cent, and two bytes of its signature changed. No field of the record got a new value. This is shallow immutability: `final` references to objects that can change.

The fix is a defensive copy. The compact constructor of a record has no parameter list, and it runs before the fields are set:

{pair('''record Quote(String item, List<String> tiers, byte[] signature) {
    Quote {
        tiers = List.copyOf(tiers);         // the field gets the copy
        signature = signature.clone();
    }

    @Override
    public byte[] signature() {
        return signature.clone();           // a reader gets a copy
    }
}''', '''class Quote(val item: String, tiers: List<String>, signature: ByteArray) {
    val tiers: List<String> = java.util.List.copyOf(tiers)   // the property gets the copy
    private val sig = signature.copyOf()
    val signature: ByteArray get() = sig.copyOf()             // a reader gets a copy
}''')}

Three details decide if the copy works:

- `List.copyOf` makes a copy that no code can change. `Collections.unmodifiableList` makes a view of the list of the caller, and the third line of the output shows the new tier through it.
- An array has no read-only form. Clone it in the constructor and in the accessor.
- The elements must be immutable too. `String`, `BigDecimal`, `Instant` and `Integer` are immutable. `Date` and each array are not.

Kotlin has one more trap. Its `List` type is a read-only interface, not an immutable list. The Kotlin twin of the demo adds a tier to the data class through a cast to `MutableList`. A data class cannot copy its constructor parameters, because they are its properties. So the Kotlin fix is a plain class with a separate property.

Next action: run the box below, and write the three lines that you expect."""

def shallow(wide):
    label = ("Grid with three rows. Row 1: the caller adds to its list. Row 2: the caller writes its array. Row 3: a reader "
             "writes the array that the quote returned. With no copy, each of the three changes the quote. With copies, no row changes it.")
    if wide:
        s = Svg(700, 178, label)
        cols, w, jw = (125, 350, 575), 170, 216
        heads, yes, no = ("Record with no copy", "Who writes", "Record with copies"), "quote changed", "no change"
        jobs = ("caller adds to its list", "caller writes its array", "reader writes the array")
    else:
        s = Svg(340, 178, label)
        cols, w, jw = (52, 170, 288), 84, 128
        heads, yes, no = ("No copy", "Who writes", "Copies"), "changed", "same"
        jobs = ("caller: list", "caller: array", "reader: array")
    for x, t in zip(cols, heads):
        s.text(x, 18, t, "cap mute" if wide else "cap sm mute")
    for i, job in enumerate(jobs):
        y = 30 + i * 50
        s.card(cols[0] - w / 2, y, w, 38, yes, "acc" if i == 0 else "stone")
        s.card(cols[1] - jw / 2, y, jw, 38, job, "sky")
        s.card(cols[2] - w / 2, y, w, 38, no, "mint")
    return s.svg()

FIG2 = figure("The caller added a tier to its own list, and the record with no copy got that tier",
              "Three writes from outside the quote, and what each write did to the two records.",
              shallow(True), shallow(False),
              "`ShallowRecord` on the test Mac. The record with no copy showed `10 or more at 0.01` and the signature `[0, 0, 7]`. The record with copies kept one tier and `[7, 7, 7]`.")

# ------------------------------------------------------------------ part 4: confinement
S3 = f"""Keep state that changes on one thread, and it needs no lock. This is confinement: only one thread can reach the state.

The simplest form is a local variable. A local variable is on the stack of one thread, and no other thread can see it. An object that a method makes and stores in no field is safe:

{pair('''String receiptLine(String item, int cents) {
    StringBuilder sb = new StringBuilder();      // on the stack of this thread only
    sb.append(item).append(';').append(cents);
    return sb.toString();                        // only the immutable String leaves
}''', '''fun receiptLine(item: String, cents: Int): String = buildString {   // the builder is local to this call
    append(item).append(';').append(cents)
}                                                                    // only the immutable String leaves''')}

`LocalBuilder` shows the difference. Eight threads each make 100,000 receipt lines. First, all threads use one `StringBuilder` in a static field. Then each call makes its own builder. On the test Mac, one run printed:

```text
one shared builder: 800,000 lines, 49,937 wrong, 0 exceptions
a local builder   : 800,000 lines, 0 wrong, 0 exceptions
```

In three runs, the shared builder gave 39,317 to 49,937 wrong lines, and no exception. The local builder gave 0 wrong lines each time. A local object stays safe while you keep two rules. Do not store it in a field, and do not give it to a second thread.

The second form is thread confinement. One thread owns some state, and each other thread asks that thread to do the work. A usual design is one writer thread with a queue. Each other thread puts a message into the queue, and only the writer thread touches the file. Many toolkits for user interfaces use the same design: one thread draws on the screen.

The limit of confinement: the compiler does not check it. One line that stores the builder in a field ends the confinement, and no warning comes.

Next action: run the box below, and write the number of wrong lines that you expect."""

def builders(local):
    """Three threads at the same places in the two panels. local: each thread has its own builder."""
    def draw(s, x, y):
        for i in range(3):
            m = x + 46 + i * 114
            s.card(m - 46, y, 92, 34, "thread", "sky")
            s.line(m, y + 37, m if local else x + 160 + (i - 1) * 34, y + 77, "ln", True)
            if local:
                s.card(m - 46, y + 82, 92, 34, "builder", "mint")
        if not local:
            s.card(x + 90, y + 82, 140, 34, "one builder", "acc")
        s.text(x + 160, y + 142, "0 wrong lines" if local else "49,937 wrong lines", "lbl num")
    return draw

aria3 = ("Two panels with three threads. With one builder in a static field, all threads append to one builder: 49,937 wrong lines. "
         "With a local builder, each thread has its own builder: 0 wrong lines.")
FIG3 = figure("All threads reach the shared builder, and only one thread reaches a local builder",
              "Three of the eight threads, and the `StringBuilder` that each one can reach.",
              compare(aria3, 148, ("Builder in a static field", builders(False)), ("Builder in a local variable", builders(True))),
              compare(aria3, 148, ("Builder in a static field", builders(False)), ("Builder in a local variable", builders(True)), wide=False),
              "One run of `LocalBuilder` on the test Mac: eight threads made 800,000 lines. In three runs, the shared builder gave 39,317 to 49,937 wrong lines. Your number will be different.")

# ------------------------------------------------------------------ part 5: hand over through a queue
S4 = f"""After you put an object into a queue, do not use it again. The object now belongs to the thread that takes it.

Work moves between threads, and the object of the work moves with it. In a kitchen, a waiter writes a ticket and clips it to the rail. The cook takes the ticket, and from then on only the cook reads it. In code, the rail is a `BlockingQueue`:

{pair('''List<String> ticket = new ArrayList<>();         // the waiter thread owns it
ticket.add("soup");
ticket.add("bread");
rail.put(ticket);                                // now the cook thread owns it
// the waiter does not use ticket after this line''', '''val ticket = ArrayList<String>()                 // the waiter thread owns it
ticket.add("soup")
ticket.add("bread")
rail.put(ticket)                                 // now the cook thread owns it
// the waiter does not use ticket after this line''')}

The queue does two jobs. It moves the ticket, and it makes the ticket visible. The [API page of `BlockingQueue`]({API}/util/concurrent/BlockingQueue.html) gives the guarantee. The actions of a thread before the `put` happen-before the actions of the thread that takes the element. So the cook sees the full ticket with no lock.

The duty is on the side of the waiter. `HandOff` has a waiter that saves paper. With `-Pargs=reuse`, the waiter clears one list and fills it again for the next order, and the cook can still read that list. Each ticket has 100 numbered dishes, and the cook checks each ticket. On the test Mac, the two modes printed:

```text
new ticket each time: 5,000 tickets handed over, 0 damaged
one ticket, reused: 5,000 tickets handed over, 1,833 damaged
```

In six runs with `reuse`, 1,131 to 2,578 of the 5,000 tickets were damaged. With a new ticket each time, three runs gave 0.

The list that the waiter uses again is state that two threads share and that changes. The two things of a race are back. The queue is thread-safe, and that does not help: it guards the hand-over, not the object.

Next action: run the box below with no argument, and then with `-Pargs=reuse`."""

def handoff(wide):
    label = ("Flow with three steps. The waiter thread writes the ticket and owns it. The call rail.put moves the ticket to the "
             "BlockingQueue. The cook thread takes the ticket, and from then on the cook owns it.")
    if wide:
        s = Svg(700, 110, label)
        s.card(20, 30, 190, 50, "Waiter thread", "sky", sub="writes the ticket")
        s.line(210, 55, 245, 55, "ln", head=True)
        s.card(255, 30, 190, 50, "BlockingQueue", "lilac", sub="rail.put(ticket)")
        s.line(445, 55, 480, 55, "ln", head=True)
        s.card(490, 30, 190, 50, "Cook thread", "acc", sub="owns the ticket now")
        s.text(115, 100, "does not use it again", "cap mute")
        return s.svg()
    s = Svg(340, 236, label)
    s.card(60, 8, 220, 50, "Waiter thread", "sky", sub="writes the ticket")
    s.text(170, 74, "does not use it again", "cap sm mute")
    s.line(170, 80, 170, 96, "ln", head=True)
    s.card(60, 104, 220, 50, "BlockingQueue", "lilac", sub="rail.put(ticket)")
    s.line(170, 154, 170, 170, "ln", head=True)
    s.card(60, 178, 220, 50, "Cook thread", "acc", sub="owns the ticket now")
    return s.svg()

FIG4 = figure("After put(), the ticket belongs to the cook thread",
              "The path of one ticket, and the thread that owns it at each step.",
              handoff(True), handoff(False),
              "In `HandOff` on the test Mac, a waiter that used one list again damaged 1,131 to 2,578 of 5,000 tickets in six runs. A new list for each ticket damaged 0.")

# ------------------------------------------------------------------ part 6: ThreadLocal on a pool thread
S5 = f"""Do not leave a value in a `ThreadLocal` on a pool thread. The next task on that thread reads it.

A `ThreadLocal<T>` gives each thread its own value for one variable. Services use it for the context of a request. The handler stores the current user one time, and code far down in the calls reads it with `USER.get()`. No method needs a parameter for the user. Many logging libraries keep the fields of a request in the same way.

Where is the value? Each `Thread` object has its own map from `ThreadLocal` to value, and `get()` looks in the map of the current thread. The value stays there while the thread lives. A thread pool uses each of its threads for one request after the other, so a pool thread lives long.

This handler sets the user only when the request has one:

{pair('''static final ThreadLocal<String> USER = new ThreadLocal<>();

String handle(String user) {
    if (user != null) USER.set(user);
    return "request(" + user + ") ran as " + USER.get();
}''', '''val USER = ThreadLocal<String>()

fun handle(user: String?): String {
    if (user != null) USER.set(user)
    return "request($user) ran as ${{USER.get()}}"
}''')}

`ThreadLocalBleed` runs six requests on a pool of one thread. On the test Mac, three runs printed the same first lines:

```text
no remove():
  request(alice) on pool-1-thread-1 ran as alice
  request(null) on pool-1-thread-1 ran as alice
  request(bob) on pool-1-thread-1 ran as bob
  request(null) on pool-1-thread-1 ran as bob
  request(null) on pool-1-thread-1 ran as bob
  request(carol) on pool-1-thread-1 ran as carol
```

The first request with no user ran as alice, and the next two ran as bob. In a real service, one customer then sees the data of a second customer.

A pool of one thread shows the bug in each run. A larger pool hides it, because a request with no user must come to a thread that served a user before. So a test with only some requests can pass.

Next action: run the box below, and read who each request with no user ran as."""

def bleed(wide):
    label = ("Six requests in sequence on one pool thread. Request 1 has the user alice and ran as alice. Request 2 has no user "
             "and ran as alice. Request 3 has the user bob and ran as bob. Requests 4 and 5 have no user and ran as bob. "
             "Request 6 has the user carol and ran as carol.")
    reqs = [("1: alice", "ran as alice", "sky"), ("2: no user", "ran as alice", "acc"), ("3: bob", "ran as bob", "sky"),
            ("4: no user", "ran as bob", "stone"), ("5: no user", "ran as bob", "stone"), ("6: carol", "ran as carol", "sky")]
    if wide:
        s = Svg(700, 146, label)
        s.text(350, 16, "in sequence, on one pool thread", "cap mute")
        for i, (a, b, hue) in enumerate(reqs):
            s.card(30 + (i % 3) * 220, 28 + (i // 3) * 58, 200, 46, a, hue, sub=b)
        return s.svg()
    s = Svg(340, 190, label)
    s.text(170, 16, "in sequence, on one pool thread", "cap sm mute")
    for i, (a, b, hue) in enumerate(reqs):
        s.card(10 + (i % 2) * 165, 26 + (i // 2) * 54, 155, 46, a, hue, sub=b)
    return s.svg()

FIG5 = figure("The request with no user ran as alice, the user of the request before it",
              "Six requests on a pool of one thread, in sequence, with a handler that calls no `remove()`.",
              bleed(True), bleed(False),
              "`ThreadLocalBleed` on the test Mac. Three runs printed the same lines. Requests 4 and 5 ran as bob.")

# ------------------------------------------------------------------ part 7: remove() and scoped values
S6 = f"""Call `remove()` in a `finally` block after each `set()`. Then the pool thread goes back with no value.

{pair('''void handle(String user) {
    if (user != null) USER.set(user);
    try {
        process();                   // code in this call reads USER.get()
    } finally {
        USER.remove();               // the pool thread goes back with no value
    }
}''', '''fun handle(user: String?) {
    if (user != null) USER.set(user)
    try {
        process()                    // code in this call reads USER.get()
    } finally {
        USER.remove()                // the pool thread goes back with no value
    }
}''')}

The second half of the output of `ThreadLocalBleed` uses this handler. On the test Mac, it printed:

```text
remove() in finally:
  request(alice) on pool-2-thread-1 ran as alice
  request(null) on pool-2-thread-1 ran as null
  request(bob) on pool-2-thread-1 ran as bob
  request(null) on pool-2-thread-1 ran as null
  request(null) on pool-2-thread-1 ran as null
  request(carol) on pool-2-thread-1 ran as carol
after set(null): null
after remove():  guest
```

Each request with no user ran as `null`.

Use `remove()`, not `set(null)`. The last two lines use a `ThreadLocal.withInitial(() -> "guest")`. After `set(null)`, the thread keeps an entry with the value `null`. After `remove()`, the entry is gone, and `get()` gives the initial value again.

One more case is a call in a call. If the inner call removes the value, the outer call loses its user. Code that can nest saves the previous value, and puts it back in the `finally` block. `TenantScope` in the lab needs this.

JDK 25 has a tool with no step to forget: a scoped value, from [JEP 506](https://openjdk.org/jeps/506). A scoped value has its value for one call, and for all code that this call runs. After the call returns, the value is gone.

{pair('''static final ScopedValue<String> USER = ScopedValue.newInstance();   // JDK 25

void handle(String user) {
    ScopedValue.where(USER, user).run(() -> process());   // the value is there only in this call
}''', '''val USER: ScopedValue<String> = ScopedValue.newInstance()            // JDK 25

fun handle(user: String) {
    ScopedValue.where(USER, user).run {{ process() }}       // the value is there only in this call
}''')}

The class `ScopedValue` is in the API from JDK 25 on. The labs compile for JDK 21, so the labs use `ThreadLocal`.

A `ThreadLocal` has a second use: one copy for each thread of an object that is not thread-safe, such as a `SimpleDateFormat`. Prefer an immutable class there. One `DateTimeFormatter` serves all threads.

The limit of this lesson: some state is shared and changes by its nature, such as a bank balance. That state still needs a lock or an atomic class.

Next action: read the second half of the output of the box of the part before this one, and then start the lab."""

def cleared(wide):
    label = ("One pool thread in four stages, with its value under each. set alice: the value is alice. The request runs: the value is alice. "
             "remove in the finally block: no value. The next request has no user and reads null.")
    return flow(label, [("set(alice)", "value: alice", "sky"), ("request runs", "value: alice", "sky"), ("remove()", ("finally: no value", "in finally: no value"), "acc"),
                        ("next request", ("no user: null", "it has no user, and reads null"), "mint")], wide)

FIG6 = figure("remove() in finally sends the thread back to the pool with no value",
              "One pool thread, and the value of its `ThreadLocal` at each stage.",
              cleared(True), cleared(False),
              "`ThreadLocalBleed` on the test Mac, in three runs. With no `remove()`, 3 of 3 requests with no user ran as an earlier user. With `remove()`, each of the three ran as `null`.")

# ------------------------------------------------------------------ code of the other blocks
J_W0 = """class Settings {
    private LocalTime opensAt;
    private List<String> offers = new ArrayList<>();

    void setOpensAt(LocalTime t) { opensAt = t; }
    void setOffers(List<String> o) { offers = o; }
    LocalTime opensAt() { return opensAt; }
    List<String> offers() { return offers; }
}

// the refresher thread, one time each minute:
settings.setOpensAt(newTime);
settings.setOffers(newOffers);"""
K_W0 = """class Settings {
    var opensAt: LocalTime? = null
    var offers: MutableList<String> = ArrayList()
}

// the refresher thread, one time each minute:
settings.opensAt = newTime
settings.offers = newOffers"""
J_W1 = """public record Settings(LocalTime opensAt, List<String> offers) {
    public Settings {
        offers = List.copyOf(offers);          // a copy that no code can change
    }
}"""
K_W1 = """class Settings(val opensAt: LocalTime, offers: List<String>) {
    val offers: List<String> = java.util.List.copyOf(offers)   // a copy that no code can change
}"""
J_W2 = """class Shop {
    private volatile Settings current = new Settings(LocalTime.of(9, 0), List.of());

    void refresh(LocalTime opensAt, List<String> offers) {
        current = new Settings(opensAt, offers);   // build the full object, then one write
    }

    String banner() {
        Settings s = current;                      // read the field one time
        return "open from " + s.opensAt() + ", offers: " + s.offers();
    }
}"""
K_W2 = """class Shop {
    @Volatile private var current = Settings(LocalTime.of(9, 0), emptyList())

    fun refresh(opensAt: LocalTime, offers: List<String>) {
        current = Settings(opensAt, offers)            // build the full object, then one write
    }

    fun banner(): String {
        val s = current                                // read the field one time
        return "open from ${s.opensAt}, offers: ${s.offers}"
    }
}"""
J_CMP = """public record Receipt(String till, List<Line> lines) {
    public Receipt {
        lines = List.copyOf(lines);      // the field gets the copy
    }
}"""
K_CMP = """class Receipt(val till: String, lines: List<Line>) {
    val lines: List<Line> = java.util.List.copyOf(lines)   // a plain parameter, copied into a property
}
// a data class cannot do this: its constructor parameters are its properties"""
J_DRILL = """public record Order(String customer, List<LineItem> items, String note) {
    public Order {
        items = List.copyOf(items);                   // copy in: no code can change this list
    }

    public Order withNote(String newNote) {
        return new Order(customer, items, newNote);   // a new object with the same items
    }
}"""
K_DRILL = """class Order(val customer: String, items: List<LineItem>, val note: String) {
    val items: List<LineItem> = java.util.List.copyOf(items)   // copy in: no code can change this list

    fun withNote(newNote: String) = Order(customer, items, newNote)   // a new object with the same items
}"""

# ------------------------------------------------------------------ the record
L = {
 "id": "conc-11",
 "format": 2,
 "title": "Don't share: immutability, confinement, ThreadLocal",
 "minutes": 65,
 "goal": "By the end, you can make an object that no thread can change, and publish a new version of it with one write. You can keep state on one thread, hand an object over through a queue, and clean a `ThreadLocal` on a pool thread.",
 "before": [
  {"id": "conc-03", "idea": "A thread-safe map makes each call atomic, and a second thread can still run between two calls."},
  {"id": "conc-01", "idea": "Each thread has its own stack, and all threads share the objects on the heap."},
  {"id": "conc-09", "idea": "A `BlockingQueue` moves work between threads: `put` adds an element, and `take` waits for one."}
 ],
 "warmup": {
  "q": "A record is the short form of a Java class with `final` fields. Take `record Quote(String item, List<String> tiers) {}`. A caller makes a quote from an `ArrayList` of tiers. Then the caller adds one more tier to that `ArrayList`. What does `quote.tiers()` show?",
  "options": ["Only the first tiers, because a record is immutable", "The new tier too", "Nothing: the `add` of the caller throws `UnsupportedOperationException`", "Only the first tiers, because the record made a copy"],
  "answer": 1,
  "why": "On the test Mac, `ShallowRecord` printed the new tier `10 or more at 0.01` in the quote. The field of the record is `final`, so it always points to the same list. That list is the list of the caller, and the caller can change it. `List.copyOf` in the compact constructor stops this."
 },
 "sections": [
  {"h": "Swap one immutable map, and no read sees half of a change", "body": S0, "figure": FIG0,
   "try": {"title": "Count the reads of half a refresh", "minutes": 3,
    "steps": ["Read `SnapshotSwap`, and find the two ways in which the refresher publishes a version.",
              "Write the number of reads with two versions that you expect for each way.",
              "Run the command of the box from the `labs` folder, three times."],
    "code": jv("SnapshotSwap"),
    "expect": "The map that is changed in place shows two versions in many reads. In three runs on the test Mac, that was 501,545 to 834,477 reads, or 11% to 14%. The immutable map shows 0 in each run. Your numbers will be different, and they change with the load of the computer."}},
  {"h": "An immutable object has no method that changes it", "body": S1, "figure": FIG1,
   "refs": [{"title": "Java Language Specification, section 17.5: final field semantics", "url": JLS, "kind": "read"}],
   "try": {"title": "Change a constant", "minutes": 3,
    "steps": ["Read the two `add` methods in `FeeConstant`.",
              "Write the fee that you expect after the third order, for each class.",
              "Run the command of the box."],
    "code": jv("FeeConstant"),
    "expect": "With the mutable class, the totals are 1,300, 2,300 and 3,300, and the fee is 3,300 at the end. With the record, each total is 1,300, and the fee stays at 300. On the test Mac, three runs printed the same lines."}},
  {"h": "A record with a list is only shallow", "body": S2, "figure": FIG2,
   "try": {"title": "Change a record from outside", "minutes": 4,
    "steps": ["Read `ShallowRecord`: `ShallowQuote` keeps the list and the array of the caller, and `DeepQuote` copies them.",
              "Write the three lines that you expect.",
              "Run the command of the box.",
              "Run the Kotlin twin, `ShallowRecordKt`, and read its fourth line."],
    "code": jv("ShallowRecord"),
    "expect": "The shallow quote shows the new tier and the signature `[0, 0, 7]`. The deep quote shows one tier and `[7, 7, 7]`. The `unmodifiableList` view shows the new tier too. The Kotlin twin prints a fourth line: `shallow after a cast` has a third tier, `added through a cast`."}},
  {"h": "Confinement: state that one thread owns", "body": S3, "figure": FIG3,
   "try": {"title": "Share one StringBuilder", "minutes": 3,
    "steps": ["Read `sharedLine` and `localLine` in `LocalBuilder`.",
              "Write the number of wrong lines that you expect for each one.",
              "Run the command of the box three times."],
    "code": jv("LocalBuilder"),
    "expect": "The shared builder gives tens of thousands of wrong lines of 800,000: 39,317 to 49,937 in three runs on the test Mac, with 0 exceptions. The local builder gives 0 wrong lines in each run. Your number will be different."}},
  {"h": "Hand an object over through a queue, and do not use it again", "body": S4, "figure": FIG4,
   "refs": [{"title": "BlockingQueue (Java SE 25 API)", "url": f"{API}/util/concurrent/BlockingQueue.html", "kind": "docs"}],
   "try": {"title": "Use a ticket again", "minutes": 3,
    "steps": ["Read `HandOff`, and find the line that clears the ticket.",
              "Run the command of the box.",
              "Run it three times with `-Pargs=reuse` at the end, and write the three numbers."],
    "code": jv("HandOff"),
    "expect": "With a new ticket each time, 0 tickets are damaged. With `reuse`, many of the 5,000 tickets are damaged, and the number changes: 1,131 to 2,578 in six runs on the test Mac. Your numbers will be different."}},
  {"h": "A pool thread keeps its ThreadLocal value", "body": S5, "figure": FIG5,
   "refs": [{"title": "ThreadLocal (Java SE 25 API)", "url": f"{API}/lang/ThreadLocal.html", "kind": "docs"}],
   "try": {"title": "Run a request as the wrong user", "minutes": 3,
    "steps": ["Read `leaky` and `clean` in `ThreadLocalBleed`.",
              "For each request with no user, write the user that you expect.",
              "Run the command of the box, and compare the two halves of the output."],
    "code": jv("ThreadLocalBleed"),
    "expect": "With no `remove()`, the three requests with no user run as alice, bob and bob. With `remove()` in a `finally` block, they run as `null`. The last two lines are `after set(null): null` and `after remove():  guest`. On the test Mac, three runs printed the same lines."}},
  {"h": "Clear the value in finally, or use a scoped value", "body": S6, "figure": FIG6,
   "refs": [{"title": "JEP 506: Scoped Values", "url": "https://openjdk.org/jeps/506", "kind": "read"}]}
 ],
 "analogy": "A shop has a price board over the counter. Ten customers read it at the same time, and no customer waits, because no person writes on the board while they read. For new prices, the owner prints a new board and changes the boards in one move. That is the immutable map in a `volatile` field. The picture breaks at the old board. The owner throws it away, and in the program a thread can still read the old map after the change.",
 "in_your_world": "You meet this in each service that reads settings, prices or feature flags much more frequently than it changes them. Keep such data in an immutable object behind one `volatile` field. You meet shallow records in each data class that carries a list between layers. Search your code for `ThreadLocal`, and find the `remove()` for each `set(`. Logging contexts and security contexts are thread-local values on pool threads, so a framework or your code must clear them after each request.",
 "mistake": "The usual mistake is to trust the word `final` or the word `record`. A `final` field fixes the reference, and the list or the array behind it can still change. The bug shows as a value that changes after you stored it, frequently far from the code that changed it. Copy each list with `List.copyOf` in the constructor. Clone each array in the constructor and in the accessor, or use an immutable type.",
 "compare": {
  "title": "A deeply immutable value in Java and Kotlin",
  "java": {"title": "Java record", "src": J_CMP},
  "kotlin": {"title": "Kotlin class", "src": K_CMP},
  "note": "The two classes compile to a class with `final` fields. The difference is the place of the copy. The compact constructor of a Java record can give a parameter a new value before the fields are set. A Kotlin data class cannot do that, because its constructor parameters are its properties. So the Kotlin form is a plain class with a separate property. The Kotlin `List` type is a read-only interface, and `java.util.List.copyOf` gives a list that no code can change."
 },
 "worked": {
  "title": "Make the settings of a shop safe to share",
  "steps": [
   {"say": "Each request thread reads the settings of the shop, and a refresher thread changes them one time each minute. Read this class. What can a request see while the refresher works, and who can change the list of offers?",
    "code": J_W0, "lang": "java", "alt_code": K_W0, "alt_lang": "kotlin"},
   {"say": "A request can run between the two setters. It then sees the new time with the old offers. The fields are not `final` and not `volatile`, so a request has no guarantee that it sees a new value. The caller of `setOffers` keeps its list, and each caller of `offers()` gets the same list, so each of them can change the offers.", "code": "", "lang": ""},
   {"say": "First make the settings immutable. The record has `final` fields and no setter, and the compact constructor copies the list.",
    "code": J_W1, "lang": "java", "alt_code": K_W1, "alt_lang": "kotlin"},
   {"say": "Then publish each new version with one write to a `volatile` field. A reader reads the field one time, into a local variable. It then uses one version for the full request. This is the form of `SnapshotSwap`, where 0 reads saw two versions.",
    "code": J_W2, "lang": "java", "alt_code": K_W2, "alt_lang": "kotlin"}
  ]
 },
 "lab": {
  "title": "An immutable quote, and a tenant scope that cleans up",
  "minutes": 15,
  "files": [f"{lab}/main/{P}/FxQuote.java", f"{lab}/main/{P}/TenantScope.java"],
  "run": "./gradlew :concurrency:test --tests 'workbench.concurrency.l11.*'",
  "steps": [
   "Read `FxQuote` and `TenantScope`, and run the tests. On the test Mac, all six tests failed before the fix.",
   "Give `FxQuote` a compact constructor that copies `tiers` with `List.copyOf` and clones `signature`.",
   "Override `signature()`, so that it returns a clone of the array.",
   "Fix `TenantScope.runAs`: save the previous value, set the new one, and put the previous value back in a `finally` block.",
   "Run the tests three times, and write the result of each run."
  ],
  "hints": [
   "`FxQuote` is a price quote for a change of money from one currency into a second one. A tenant is the customer company that a request works for.",
   "In a compact constructor, give the parameter a new value: `tiers = List.copyOf(tiers);`. Do not write `this.tiers`.",
   "In `runAs`, a tenant of `null` means no tenant: call `remove()` for it. In the `finally` block, call `remove()` if the previous value was `null`."
  ],
  "done_when": "All six tests in `DontShareTest` pass in three runs in sequence."
 },
 "drill": {
  "title": "Write an immutable order from memory",
  "minutes": 4,
  "prompt": "Close this page. In an empty file, write an immutable `Order` with a customer name, a list of line items and a note. Add `withNote(String)`, which returns a changed copy. Then compare your code with the answer. Can the list of the caller, or the list that you return, change your order?",
  "answer": {"lang": "java", "src": J_DRILL, "alt": {"lang": "kotlin", "title": "Kotlin", "src": K_DRILL}}
 },
 "recap": [
  "A race needs state that is shared and that changes. Publish a new immutable map with one write to a `volatile` field, and no read sees half of a change.",
  "An immutable object has `final` fields and no method that changes it. A `final` field alone does not make a constant.",
  "A record is shallow: copy each list with `List.copyOf`, and clone each array on the way in and on the way out.",
  "State in a local variable belongs to one thread, and it needs no lock.",
  "After `put`, an object belongs to the thread that takes it. Do not use it again.",
  "On a pool thread, each `ThreadLocal.set` needs a `remove()` in a `finally` block."
 ],
 "quiz": [
  {"q": "A constructor stores `this.items = Collections.unmodifiableList(items);`. Later the caller adds an item to its own `items` list. What does the list of the object show?",
   "options": ["Only the first items, because the list is a copy", "Nothing new: the `add` of the caller is ignored", "The `add` of the caller throws `UnsupportedOperationException`", "The new item too, because the list is a view"],
   "answer": 3,
   "why": "`unmodifiableList` stops a change through that one reference. It still reads the list of the caller, so the change shows. In `ShallowRecord`, the view showed the new tier. `List.copyOf` makes a copy that no code can change."},
  {"q": "The price list of a shop is replaced as a whole each 5 minutes, and it is read 5,000 times in a second. Which design is the smallest correct one?",
   "options": ["A `ReentrantReadWriteLock` around a `HashMap`", "A `volatile` field with an immutable map, replaced in one write", "A `ConcurrentHashMap`, refreshed with `clear()` and `putAll()`", "A `synchronized` getter and a `synchronized` refresh method"],
   "answer": 1,
   "why": "A reader of the `volatile` field gets one full version and takes no lock. A read-write lock is also correct, and it is more code with one more thing to forget. With `clear()` and `putAll()`, a reader sees an empty map or half of a refresh, as the shared map in `SnapshotSwap` showed.",
   "from": "conc-07"},
  {"q": "A handler on a pool thread runs `if (tenant != null) TENANT.set(tenant);` and then the work. It calls no `remove()`. A request with no tenant comes to a thread that served `acme` before. What does `TENANT.get()` return?",
   "options": ["`acme`", "`null`, because each task starts with an empty map", "The initial value of the `ThreadLocal`", "It throws `IllegalStateException`"],
   "answer": 0,
   "why": "The value stays in the map of the thread while the thread lives. In `ThreadLocalBleed`, the request with no user ran as alice. Call `remove()` in a `finally` block."},
  {"q": "A producer thread fills a list, calls `queue.put(list)`, and then calls `list.clear()` to use the list for the next batch. The consumer sometimes gets an empty batch. What is the cause?",
   "options": ["The queue is too small for the batches", "`put` does not make the elements visible to the consumer", "The producer changes an object that the consumer now owns", "The consumer must lock the queue before `take`"],
   "answer": 2,
   "why": "The queue hands over the object, not a copy. After `put`, the two threads share the list, and the producer changes it. In `HandOff`, a list that was used again damaged 1,131 to 2,578 of 5,000 tickets. Make a new list for each batch."},
  {"q": "A class has the field `static final Money FEE`, and `Money.add` runs `this.cents += other.cents; return this;`. Code calls `FEE.add(amount)` for each order. What is the fee after three orders of 1,000 cents, if it starts at 300?",
   "options": ["300, because the field is `final`", "3,300", "1,300", "The second call throws an exception"],
   "answer": 1,
   "why": "`final` fixes the reference, not the object. Each `add` changes the one object that `FEE` points to. `FeeConstant` printed 3,300 after the third order. Make `add` return a new object."}
 ],
 "flashcards": [
  {"front": "Which four rules make a class immutable?", "back": "All fields `final` and set in the constructor. No setter. Each part that can change is copied in, and not given out. `this` does not leave the constructor."},
  {"front": "What does the Java Language Specification guarantee for `final` fields?", "back": "A thread that gets the object after its constructor ended sees the correct values of its `final` fields."},
  {"front": "Is a record with a `List` component immutable?", "back": "Only shallow. Copy the list in the compact constructor: `items = List.copyOf(items);`."},
  {"front": "`Collections.unmodifiableList(list)` or `List.copyOf(list)`?", "back": "`unmodifiableList` is a read-only view: a later change of the owner shows through it. `List.copyOf` is a copy that no code can change."},
  {"front": "How do you share data that changes rarely, with no lock?", "back": "Build a new immutable object, and publish it with one write to a `volatile` field. A reader reads the field one time."},
  {"front": "A task on a pool thread calls `ThreadLocal.set` and no `remove()`. What is the result?", "back": "The value stays on the thread. The next task on that thread reads it, if that task sets no value of its own."},
  {"front": "What makes it safe to pass an object that can change through a `BlockingQueue`?", "back": "The `put` happens-before the `take`, so the taker sees the full object. The giver must not use the object again."}
 ],
 "terms": [
  {"term": "Immutable object", "plain": "An object that no code can change after its constructor ends. Threads can share it with no lock."},
  {"term": "Shallow immutability", "plain": "`final` references to objects that can still change, such as a record with an `ArrayList`."},
  {"term": "Defensive copy", "plain": "A copy of an argument or of a return value, so that no other code can change your object through it."},
  {"term": "Snapshot", "plain": "One full immutable version of some data. A new version replaces it with one write."},
  {"term": "Confinement", "plain": "State that only one thread can reach."},
  {"term": "Hand-over", "plain": "To pass an object to a second thread, for example through a queue, and not use it again."},
  {"term": "ThreadLocal", "plain": "A variable with one value for each thread. The value stays while the thread lives, or until `remove()`."},
  {"term": "Scoped value", "plain": "A value for one call and the code that this call runs. It is gone when the call returns."}
 ],
 "explain_back": {
  "prompt": "A teammate wants to put a lock around the settings of the shop. A refresher replaces the settings each minute, and each request reads them. Explain the design that you prefer, and why it is safe.",
  "answer": "I make the settings an immutable record, with `final` fields and a copied list, and I keep the current record in a `volatile` field. The refresher builds a full new record and writes it to the field in one step. Each request reads the field one time and uses that record. It is safe because nothing that a reader can reach changes, and the `volatile` write makes the new record visible to each later read."
 },
 "deeper": {
  "minutes": 10,
  "body": f"The source of the JDK shows where a `ThreadLocal` value lives. Each `Thread` has a `ThreadLocalMap`. The comment of that class says that the keys are weak references to the `ThreadLocal` objects. It also says that an entry with a dead key goes away for sure only when the table has no room left. So a value can stay on a pool thread long after the last use of its `ThreadLocal`. `remove()` deletes the entry at once.\n\nAn [`InheritableThreadLocal`]({API}/lang/InheritableThreadLocal.html) gives a new thread the values of its parent thread at the moment of its creation. It does not help with a pool, because a pool thread is made before the request that gives it work.\n\nA scoped value fixes the design, not only the clean-up. [JEP 506](https://openjdk.org/jeps/506) gives the reasons. A scoped value has no `set` method, so code far down in the calls cannot change the value. Its life ends when `run` returns, also after an exception.\n\nOne rule of immutable objects is easy to break: `this` must not leave the constructor. A constructor that registers `this` as a listener gives the object out before the guarantee for `final` fields starts. [Section 17.5 of the specification]({JLS}) gives the guarantee only to a thread that gets the reference after the constructor ended. Build the object first, and register it after that."
 },
 "sources": [
  {"title": "Java Language Specification, chapter 17, section 17.5: final field semantics", "url": JLS},
  {"title": "ThreadLocal (Java SE 25 API)", "url": f"{API}/lang/ThreadLocal.html"},
  {"title": "BlockingQueue (Java SE 25 API)", "url": f"{API}/util/concurrent/BlockingQueue.html"},
  {"title": "JEP 506: Scoped Values", "url": "https://openjdk.org/jeps/506"}
 ]
}
out = ROOT / "content/lessons/conc-11.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
