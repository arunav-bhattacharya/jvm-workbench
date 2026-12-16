"""Lesson cap3-01, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/cap3-01.py

Each result in this lesson comes from a run on the test Mac (Apple M2 Max, 12 cores, macOS 27.0.1,
OpenJDK 25.0.5, Kotlin 2.4.21). The runs are listed in brief/retrofit/cap3-01.md.
"""
import json, pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, compare, figure, flow, sequence

lab = "labs/events/src"
UNIT = "l01"
SOL = f"{lab}/solution/kotlin/workbench/events/{UNIT}"
MAIN = f"{lab}/main/kotlin/workbench/events/{UNIT}"
read = lambda p: (ROOT / p).read_text()


def demo(folder, name):
    """The code of a box: a Kotlin demo with its Java twin."""
    run = lambda c: f"./gradlew :events:demo -Pmain=workbench.events.{UNIT}.demo.{folder}.{c}"
    K, J = (f"{lab}/demo/{l}/workbench/events/{UNIT}/demo/{folder}" for l in ("kotlin", "java"))
    return {"lang": "kotlin", "title": f"{name}.kt", "src": read(f"{K}/{name}.kt"), "run": run(f"{name}Kt"), "file": f"{K}/{name}.kt",
            "alt": {"lang": "java", "title": f"{name}Java.java", "src": read(f"{J}/{name}Java.java"), "run": run(f"{name}Java"),
                    "file": f"{J}/{name}Java.java"}}


def pair(kotlin, java):
    """A Kotlin fence and its Java twin, side by side, as the validator expects."""
    return f"```kotlin\n{kotlin}\n```\n\n```java\n{java}\n```"


def same_as(path, snippet):
    """A typed snippet must agree with the lab file: each of its code lines is a line of that file."""
    strip = lambda line: re.sub(r"\s+", " ", line.split("//")[0]).strip()
    have = {strip(l) for l in read(path).splitlines()}
    for line in snippet.splitlines():
        assert not strip(line) or strip(line) in have, f"not in {path}: {line}"
    return snippet


# the stage: the lesson in steps, at the top of the page (brief/gen/cap301_stage.py)
from cap301_stage import STAGE
def write(record):
    record["stage"] = STAGE
    out = ROOT / f"content/lessons/{record['id']}.json"
    out.write_text(json.dumps(record, indent=1, ensure_ascii=False) + "\n")
    print(out)


# ------------------------------------------------------------------ part 1: raw fields (the video is here, index 0)
S0 = """Check each message before any part of the program acts on it. If each part checks for itself, one part can act and the one after it can fail.

The program of this track is for Pedal Post, a courier with cargo bikes. A rider scans a parcel at a door, and the scanner sends three text fields: the type `collected`, the id `PP-7781` and the weight `2500`. Three parts want to know about it: the tracking page, the load board of the bike, and the text messages to the customer.

Such a message is an event: it says what occurred. Over three lessons, you build a small library that gives each event to each part. First comes the model: the types of the events.

What occurs with no model? A handler is a function that reacts to an event. Here each handler gets the raw fields:

```kotlin
fun loadBoard(fields: Map<String, String>) {
    val grams = when (fields["type"]) {
        "collected" -> fields.getValue("grams").toLong()          // a check, deep in a handler
        "delivered" -> -fields.getValue("grams").toLong()
        else -> return
    }
    onTheBikeGrams += grams
}
```

```java
static void loadBoard(Map<String, String> fields) {
    long grams;
    switch (fields.get("type")) {
        case "collected" -> grams = Long.parseLong(fields.get("grams"));     // a check, deep in a handler
        case "delivered" -> grams = -Long.parseLong(fields.get("grams"));
        default -> { return; }
    }
    onTheBikeGrams += grams;
}
```

`StringlyDemo` sends three scans. In the third one, a rider typed the weight in kilograms. The end of the output is:

```text
tracking collected PP-7782
FAILED   java.lang.NumberFormatException: For input string: "2.5"
texts sent: 0
```

There are two bugs. The tracking page shows PP-7782 on the bike, and the load board failed after that. And no text went out, because that handler compares the type with `"deliver"`. No compiler can find this error, because the two sides are only text.

A `try` around the number does not help. The tracking page was first. The check must be in front of all handlers.

Next action: run the box below, and find the line of the tracking page before the failure."""


def desks(door):
    def draw(s, x, y):
        s.card(x + 70, y, 180, 46, "Scan of PP-7782", "peach", sub="grams: 2.5")
        cx = [x + 49, x + 160, x + 271]
        if door:
            s.line(x + 160, y + 50, x + 160, y + 71, "ln", True)
            s.card(x + 70, y + 76, 180, 46, "Door", "acc", sub="refuses it: a reason")
            s.text(x + 160, y + 144, "no handler sees the scan", "cap")
        else:
            for i in range(3):
                s.line(x + 160 + (i - 1) * 60, y + 50, cx[i], y + 151, "ln", True)
        for i, (n, t) in enumerate((("Tracking", "shows it" if not door else "no change"), ("Load", "fails" if not door else "no change"), ("Texts", "not asked" if not door else "no change"))):
            s.card(cx[i] - 49, y + 156, 98, 46, n, "mint" if door else "stone", sub=t)
    return draw


_a0 = ("Two panels with one bad scan and three handlers. Left, raw fields go to each handler: tracking shows the parcel, the load board fails, and the text handler is not asked. "
       "Right, a door in front of the handlers refuses the scan with a reason, and no handler sees it.")
_A, _B = ("Each handler checks", desks(False)), ("One door checks", desks(True))
FIG0 = figure("With a door, no handler acts on a bad scan", "One scan with the weight 2.5, and three handlers.",
              compare(_a0, 210, _A, _B), compare(_a0, 210, _A, _B, wide=False),
              "Left: the third scan of `StringlyDemo`. Right: the program that you build in this lesson.")

# ------------------------------------------------------------------ part 2: the sealed list
S1 = """Write one type for each kind of event, and close the list with `sealed`. Then the compiler knows each event that can exist.

```kotlin
sealed interface ParcelEvent { val parcelId: ParcelId }
data class ParcelBooked(override val parcelId: ParcelId, val weight: Weight) : ParcelEvent
data class DeliveryFailed(override val parcelId: ParcelId, val reason: FailReason) : ParcelEvent

sealed interface Handover : ParcelEvent { val weight: Weight }
data class ParcelCollected(override val parcelId: ParcelId, override val weight: Weight) : Handover
data class ParcelDelivered(override val parcelId: ParcelId, override val weight: Weight) : Handover
```

```java
sealed interface ParcelEvent permits ParcelBooked, DeliveryFailed, Handover { ParcelId parcelId(); }
record ParcelBooked(ParcelId parcelId, Weight weight) implements ParcelEvent {}
record DeliveryFailed(ParcelId parcelId, FailReason reason) implements ParcelEvent {}

sealed interface Handover extends ParcelEvent permits ParcelCollected, ParcelDelivered { Weight weight(); }
record ParcelCollected(ParcelId parcelId, Weight weight) implements Handover {}
record ParcelDelivered(ParcelId parcelId, Weight weight) implements Handover {}
```

`sealed` closes the list of the direct subtypes. In Kotlin, they must be in the same package and the same module. In Java, `permits` gives their names.

Look at the names: `ParcelCollected`, not `CollectParcel`. An event is a fact about the past. A handler cannot refuse it. It can only react.

Each event is a data class or a record with values that do not change. That is important for the lesson "A typed event bus", because each handler gets the same object there. A correction is a new event, and not a change of the old one.

Why is there a type in the middle? In a handover, a parcel goes from one person to a different person. `Handover` covers two events, and it is sealed too. So a handler for `Handover` gets collections and deliveries, and nothing else.

Where does an event with a weight of zero stop? In its own constructor. `ParcelBooked`, `ParcelCollected` and `ParcelDelivered` have an `init` block that refuses it. In the lab, you write these three checks.

Next action: cover the code, and say which of the six types are sealed and which hold values."""


def tree(wide):
    label = ("A tree of types. At the top is ParcelEvent, sealed. Under it are ParcelBooked, DeliveryFailed and Handover. Handover is sealed too, and under it are ParcelCollected and ParcelDelivered.")
    if wide:
        s = Svg(700, 226, label)
        s.card(265, 8, 170, 46, "ParcelEvent", "sky", sub="sealed")
        s.line(310, 58, 125, 85, "ln-b").line(350, 58, 350, 85, "ln-b").line(390, 58, 575, 85, "ln-b")
        s.card(40, 89, 170, 46, "ParcelBooked", "mint", sub="id, weight")
        s.card(490, 89, 170, 46, "DeliveryFailed", "mint", sub="id, reason")
        s.card(265, 89, 170, 46, "Handover", "acc", sub="sealed too")
        s.line(320, 139, 250, 166, "ln-b").line(380, 139, 450, 166, "ln-b")
        s.card(155, 170, 180, 46, "ParcelCollected", "mint", sub="id, weight")
        s.card(365, 170, 180, 46, "ParcelDelivered", "mint", sub="id, weight")
        return s.svg()
    s = Svg(340, 292, label)
    s.card(85, 6, 170, 46, "ParcelEvent", "sky", sub="sealed")
    s.line(130, 56, 84, 75, "ln-b").line(210, 56, 256, 75, "ln-b").line(170, 56, 170, 146, "ln-b")
    s.card(8, 79, 152, 46, "ParcelBooked", "mint", sub="id, weight").card(180, 79, 152, 46, "DeliveryFailed", "mint", sub="id, reason")
    s.card(85, 150, 170, 46, "Handover", "acc", sub="sealed too")
    s.line(140, 200, 88, 226, "ln-b").line(200, 200, 252, 226, "ln-b")
    s.card(8, 230, 152, 46, "ParcelCollected", "mint", sub="id, weight").card(180, 230, 152, 46, "ParcelDelivered", "mint", sub="id, weight")
    return s.svg()


FIG1 = figure("Handover is a closed list in a closed list, and it covers two events", "The types of the model. A dotted line is \"is a kind of\".", tree(True), tree(False),
              "Four types hold values. `ParcelEvent` and `Handover` only close a list.")

# ------------------------------------------------------------------ part 3: the when with no else
S2 = """Write each `when` over an event with no `else`. Then a new event type is a compile error at each place that must know it.

A `when` with a branch for each case is exhaustive. For a sealed type, the compiler has the full list, so it can check this:

```kotlin
fun changesHands(e: ParcelEvent): Boolean = when (e) {
    is Handover -> true                           // one branch for two events
    is ParcelBooked, is DeliveryFailed -> false
}
```

```java
static boolean changesHands(ParcelEvent e) {
    return switch (e) {
        case Handover h -> true;                  // one case for two events
        case ParcelBooked b -> false;
        case DeliveryFailed f -> false;
    };
}
```

Then Pedal Post wants a new event: `ParcelLost`. You add one line to the model, and the compiler answers two times:

```text
'when' expression must be exhaustive. Add the 'is ParcelLost' branch or an 'else' branch.
```

These errors are your list of work. But the message also gives a bad idea: an `else` branch. `ExhaustiveDemo` has three functions over the same type, and only two of them are on the list:

| Function | Its branches | After you add `ParcelLost` |
|---|---|---|
| `summary` | One for each event | Compile error |
| `changesHands` | `Handover`, and the two others | Compile error |
| `label` | Two events and an `else` | Compiles, and a lost parcel is "other" |

`label` does not fail today, and it does not fail tomorrow. It only gives a wrong answer, and no tool tells you.

Which code does not change? A `when` over `Handover`. A lost parcel is not a handover, so the list of `Handover` is the same as before. That is the second advantage of the type in the middle.

In the lab, you also see the opposite. If you add an `else` to a full `when`, the build passes with only a warning: `'when' is exhaustive so 'else' is redundant here.`

Next action: do the steps of the box below, and count the errors."""

# ------------------------------------------------------------------ part 4: value classes
VAL = """@JvmInline
value class Weight(val grams: Long) {
    init { require(grams >= 0) { "weight must not be negative: $grams" } }
}"""
S3 = f"""Give each id and each number its own type. Then you cannot mix them, and a bad value cannot exist.

Read this line: `RawParcel("PP-7781", 40, 2_500)`. The two numbers are grams and centimetres. Is the order correct? No. This parcel weighs 40 grams and is 25 metres long, and the compiler accepts it, because the two are a `Long`.

A value class has one field, and the compiler treats it as a type of its own:

{pair(VAL, '''record Weight(long grams) {
    Weight {
        if (grams < 0) throw new IllegalArgumentException("weight must not be negative: " + grams);
    }
}''')}

`ParcelId` has the same form. Its `init` block accepts only `PP-` and 4 to 12 digits. The block runs each time that code makes a value. So a `ParcelId` that exists is correct, and no code after that must check it.

If you change the order of the arguments now, the compiler stops:

```text
Argument type mismatch: actual type is 'Weight', but 'ParcelId' was expected.
```

What does the new type cost? In Kotlin, almost nothing. `ValuesDemo` prints the fields of `ParcelCollected` as the JVM stores them:

```text
field parcelId: java.lang.String
field weight: long
```

The value classes are gone. In the Java twin, the two fields are `ParcelId` and `Weight`: two more objects for each event. The Kotlin value is an object too when the code uses it as a different type, for example in a `List<ParcelId>` or as a `Weight?`.

A value class has only one field, so a `Weight` has no place for a unit. The unit is in the name of the field: grams. If a partner sends pounds, the program converts them at the door.

In the lab, `Weight` also gets `plus` and `minus`, for the load of a bike.

Next action: run the box below, and compare the two `field` lines with the Java twin."""


def fields_panel(java):
    def draw(s, x, y):
        s.card(x + 70, y, 180, 46, "ParcelCollected", "sky", sub="one object")
        if java:
            s.line(x + 130, y + 50, x + 80, y + 77, "ln", True).line(x + 190, y + 50, x + 240, y + 77, "ln", True)
            s.card(x + 6, y + 82, 146, 46, "ParcelId", "stone", sub="one more object").card(x + 168, y + 82, 146, 46, "Weight", "stone", sub="one more object")
        else:
            s.rect(x + 30, y + 58, 260, 70, "card acc")
            s.text(x + 160, y + 88, "String: PP-7781", "code on-acc").text(x + 160, y + 112, "long: 2500", "code on-acc")
    return draw


_a3 = ("Two panels with one event in memory. Left, Java records: the ParcelCollected object points to a ParcelId object and to a Weight object. "
       "Right, Kotlin value classes: the ParcelCollected object has a String and a long in its own fields.")
_A3, _B3 = ("Java records", fields_panel(True)), ("Kotlin value classes", fields_panel(False))
FIG3 = figure("In Kotlin, the value classes are gone from the event in memory", "The fields of one `ParcelCollected`.",
              compare(_a3, 136, _A3, _B3), compare(_a3, 136, _A3, _B3, wide=False), "The field types come from reflection in `ValuesDemo` and its Java twin. The `String` itself is also an object, in the two forms.")

# ------------------------------------------------------------------ part 5: the door
S4 = """Turn the raw fields into an event in one function, at the door of the program. It returns an event or a reason, and it never throws.

```kotlin
fun parseEvent(fields: Map<String, String>): Parsed = try {
    when (val type = field("type")) {                      // field and weight are small readers in the lab
        "collected" -> Parsed.Ok(ParcelCollected(ParcelId(field("parcelId")), weight()))
        // one branch for each type
        else -> Parsed.Rejected("unknown event type: '$type'")
    }
} catch (e: IllegalArgumentException) {
    Parsed.Rejected(e.message ?: "invalid event")          // a reader or a constructor said no
}
```

```java
static Parsed parse(Map<String, String> fields) {
    try {
        String type = field(fields, "type");
        return switch (type) {
            case "collected" -> new Ok(new ParcelCollected(new ParcelId(field(fields, "parcelId")), weight(fields)));
            // one case for each type
            default -> new Rejected("unknown event type: '" + type + "'");
        };
    } catch (IllegalArgumentException e) {
        return new Rejected(e.getMessage());                // a reader or a constructor said no
    }
}
```

`Parsed` is a small sealed type with two cases. `Ok` has an event. `Rejected` has a reason.

Does the function check the form of the id? No. It calls `ParcelId(...)`, and the constructor checks. The rule is in one place. A second copy in the parser is correct only until someone changes one of them.

Why not throw? The code that reads the scans has a loop. An exception goes out of that loop at the first bad scan. A `Rejected` is a value: the loop writes the reason, counts it, and takes the scan after it. Do not try a bad scan again. It stays bad.

`EdgeDemo` sends six scans. On the test Mac, it printed:

```text
OK        ParcelCollected(parcelId=PP-7781, weight=2500 g)
REJECTED  grams is not a whole number: '2.5'
REJECTED  invalid parcel id: '7781'
REJECTED  weight must not be negative: -500
REJECTED  missing field 'grams'
REJECTED  unknown event type: 'failed'
1 accepted, 5 rejected
```

Two of these reasons come from a constructor: the id and the negative weight.

Behind the door, the code trusts the types. A handler that gets a `ParcelCollected` has a correct id and a weight above zero.

Next action: run the box below, and say for each reason which code found it."""


def door(wide):
    label = ("A decision. The raw fields of a scan go to parseEvent. If a reader and the constructors accept them, the result is Ok with an event, and the handlers get it. "
             "If one of them refuses, the result is Rejected with a reason, and the loop takes the next scan.")
    if wide:
        s = Svg(700, 148, label)
        s.card(10, 50, 170, 48, "Raw fields", "peach", sub="text, not checked")
        s.card(232, 50, 190, 48, "parseEvent()", "acc", sub="the constructors check")
        s.card(480, 8, 210, 48, "Ok", "mint", sub="an event for the handlers").card(480, 92, 210, 48, "Rejected", "stone", sub="a reason for the log")
        s.line(184, 74, 226, 74, "ln", True).line(426, 62, 474, 36, "ln", True).line(426, 86, 474, 112, "ln", True)
        return s.svg()
    s = Svg(340, 222, label)
    s.card(70, 6, 200, 46, "Raw fields", "peach", sub="text, not checked").card(70, 82, 200, 46, "parseEvent()", "acc", sub="the constructors check")
    s.card(8, 164, 156, 48, "Ok", "mint", sub="an event").card(176, 164, 156, 48, "Rejected", "stone", sub="a reason")
    s.line(170, 56, 170, 77, "ln", True).line(130, 132, 92, 159, "ln", True).line(210, 132, 248, 159, "ln", True)
    return s.svg()


FIG4 = figure("Each scan leaves the door as an event or as a reason", "The way of one scan through `parseEvent`.", door(True), door(False),
              "In `EdgeDemo`, one scan of six is `Ok`. The five others each have their own reason, and the loop continues.")

# ------------------------------------------------------------------ part 6: an old program and a new event
S5 = """Keep the `else` at the door, and only there. It protects an old program from a new event.

Pedal Post adds `ParcelLost` to the scanners. Your program does not have this type yet. What occurs when a scan with the type `lost` arrives?

The door gives the answer: `Rejected("unknown event type: 'lost'")`. The `when` in `parseEvent` is over a text, and nobody can list all texts. So it needs an `else`, and that `else` is correct. Nothing fails, and the reason is in the log.

Behind the door, a new type is a different problem. The compiler checks a `when` at the moment when it compiles the file. Can an old `when` meet a type that came later? Yes, if you replace the library file and do not compile your program again.

A test on the test Mac did this. It compiled `fun s(e: E) = when (e) { is E.A -> "a" }` with one subtype. Then it added a second subtype to the library only, and it gave the function an object of that type:

```text
Exception in thread "main" kotlin.NoWhenBranchMatchedException
```

The same test in Java ended with `java.lang.MatchException`. So the compiler puts a hidden `throw` into each exhaustive `when` and `switch`, for a case that it never saw.

With the door, this does not occur for scans. Raw fields go through your own parser, and your own parser knows only your own types.

What is the order of an update, then? First update the programs that read the event. After that, update the program that sends it. Then look at the log for the reason `unknown event type`. It shows you each scan that came too early.

The compiler cannot check the door, so a test must do it. The lab has one: it reads all subtypes of `ParcelEvent` and fails if one of them has no sample.

Next action: send a scan with the type `lost` through the door in the box below."""

KOT = """@JvmInline
value class ParcelId(val value: String) {
    init { require(PATTERN.matches(value)) { "invalid parcel id: '$value'" } }
    override fun toString(): String = value
    companion object { private val PATTERN = Regex("PP-[0-9]{4,12}") }
}

@JvmInline
value class Weight(val grams: Long) {
    init { require(grams >= 0) { "weight must not be negative: $grams" } }
    override fun toString(): String = BigDecimal.valueOf(grams, 3).stripTrailingZeros().toPlainString() + " kg"
}

sealed interface ParcelEvent { val parcelId: ParcelId }
data class ParcelBooked(override val parcelId: ParcelId, val weight: Weight) : ParcelEvent {
    init { require(weight.grams > 0) { "booked weight must be positive: $weight" } }
}
data class DeliveryFailed(override val parcelId: ParcelId, val reason: FailReason) : ParcelEvent

sealed interface Handover : ParcelEvent { val weight: Weight }
data class ParcelCollected(override val parcelId: ParcelId, override val weight: Weight) : Handover { /* the same check */ }
data class ParcelDelivered(override val parcelId: ParcelId, override val weight: Weight) : Handover { /* the same check */ }

fun summary(event: ParcelEvent): String = when (event) {   // no else
    is ParcelBooked -> "${event.parcelId} booked, ${event.weight}"
    is DeliveryFailed -> "${event.parcelId} not delivered: ${event.reason}"
    is ParcelCollected -> "${event.parcelId} collected, ${event.weight}"
    is ParcelDelivered -> "${event.parcelId} delivered, ${event.weight}"
}"""
JAV = """record ParcelId(String value) {
    ParcelId {
        if (!value.matches("PP-[0-9]{4,12}")) throw new IllegalArgumentException("invalid parcel id: '" + value + "'");
    }
    @Override public String toString() { return value; }
}

record Weight(long grams) {
    Weight { if (grams < 0) throw new IllegalArgumentException("weight must not be negative: " + grams); }
    @Override public String toString() {
        return BigDecimal.valueOf(grams, 3).stripTrailingZeros().toPlainString() + " kg";
    }
}

sealed interface ParcelEvent permits ParcelBooked, DeliveryFailed, Handover { ParcelId parcelId(); }
record ParcelBooked(ParcelId parcelId, Weight weight) implements ParcelEvent {
    ParcelBooked { if (weight.grams() <= 0) throw new IllegalArgumentException("booked weight must be positive: " + weight); }
}
record DeliveryFailed(ParcelId parcelId, FailReason reason) implements ParcelEvent {}

sealed interface Handover extends ParcelEvent permits ParcelCollected, ParcelDelivered { Weight weight(); }
record ParcelCollected(ParcelId parcelId, Weight weight) implements Handover { /* the same check */ }
record ParcelDelivered(ParcelId parcelId, Weight weight) implements Handover { /* the same check */ }

static String summary(ParcelEvent e) {
    return switch (e) {                                   // no default
        case ParcelBooked(var id, var weight) -> id + " booked, " + weight;
        case DeliveryFailed(var id, var reason) -> id + " not delivered: " + reason;
        case ParcelCollected(var id, var weight) -> id + " collected, " + weight;
        case ParcelDelivered(var id, var weight) -> id + " delivered, " + weight;
    };
}"""

write({
 "id": "cap3-01", "format": 2, "title": "A sealed event model", "minutes": 63,
 "goal": "By the end, you can write the events of a program as a sealed list of types, and give ids and weights their own type. You can turn raw text into an event in one place, and let the compiler find each place that a new event changes.",
 "before": [
  {"id": "dop-02", "idea": "`sealed` closes the list of the subtypes, so the compiler can check that a `when` has a branch for each of them."},
  {"id": "kt-02", "idea": "A value class has one field. It is its own type for the compiler, and mostly only its field for the JVM."},
  {"id": "dop-04", "idea": "Check data one time, at the edge of the program, and turn it into types that cannot be wrong."}
 ],
 "warmup": {
  "q": "A function reads `when (event) { is ParcelCollected -> \"pickup\"; is ParcelDelivered -> \"drop-off\"; else -> \"other\" }`. A colleague adds the type `ParcelLost` to the sealed interface. What occurs?",
  "options": ["The build fails until the function has a branch for `ParcelLost`", "The build passes, and a lost parcel is \"other\"",
              "The build passes, and the function throws for a lost parcel", "Kotlin adds a branch for the new type"],
  "answer": 1,
  "why": "The `else` branch accepts each type, also one that did not exist when you wrote it. So the compiler has nothing to report. In `ExhaustiveDemo`, the two functions with no `else` gave a compile error for the same change, and the function with the `else` gave none."
 },
 "sections": [
  {"h": "See what raw fields do to three handlers", "body": S0, "figure": FIG0,
   "try": {"title": "Let the raw fields fail", "minutes": 4,
    "steps": ["Read `StringlyDemo`. Write which scan fails, in which handler, and how many texts go out.",
              "Run the command of the box, and compare.",
              "Correct the word in `texts`, and run it again."],
    "code": demo("stringly", "StringlyDemo"),
    "expect": "The third scan prints `tracking collected PP-7782`, and then the `NumberFormatException` of the load board. The last line is `texts sent: 0`. After your correction, it is `texts sent: 1`. The bad scan still gets to the tracking page. The Java twin prints the same lines."}},
  {"h": "Close the list of the events", "body": S1, "figure": FIG1,
   "refs": [{"title": "Sealed classes and interfaces (Kotlin documentation)", "url": "https://kotlinlang.org/docs/sealed-classes.html", "kind": "docs"}]},
  {"h": "Leave out the else", "body": S2,
   "no_figure": "The result is one property of three functions, so it is a table, and the text has it.",
   "try": {"title": "Add an event, and read the list of work", "minutes": 5,
    "steps": ["Run `ExhaustiveDemo`, and look at the column `label`.",
              "Remove the comment marks from the line with `ParcelLost`. Write the names of the functions that you expect in the errors. Run it again.",
              "Do the same in the Java twin. There, also add `ParcelLost` to the `permits` list.",
              "Put the two files back as they were."],
    "code": demo("exhaustive", "ExhaustiveDemo"),
    "expect": "The Kotlin compiler gives the error for `summary` and for `changesHands`. `label` gives none. `javac` gives `the switch expression does not cover all possible input values` for the same two functions."}},
  {"h": "Give ids and weights their own type", "body": S3, "figure": FIG3,
   "refs": [{"title": "Inline value classes (Kotlin documentation)", "url": "https://kotlinlang.org/docs/inline-classes.html", "kind": "docs"}],
   "try": {"title": "Change the order of two arguments", "minutes": 4,
    "steps": ["Run `ValuesDemo`, and read the line of `RawParcel`. Which number is the weight?",
              "Remove the comment marks from the line with the wrong order, and run it again. Read the two errors.",
              "Put the comment marks back, and run the Java twin. Compare its `field` lines."],
    "code": demo("values", "ValuesDemo"),
    "expect": "Kotlin gives two errors, one for each argument. Java gives `incompatible types: Weight cannot be converted to ParcelId`. The fields are `java.lang.String` and `long` in Kotlin, and the two record classes in Java. The two versions refuse the id `7781` and the weight -500."}},
  {"h": "Check each scan one time, at the door", "body": S4, "figure": FIG4,
   "try": {"title": "Six scans at the door", "minutes": 3,
    "steps": ["Read the six scans in `main` of `EdgeDemo`. Write `OK` or the reason for each.",
              "Run the command of the box, and compare.",
              "Change the weight of the second scan to `2500`, and run it again."],
    "code": demo("edge", "EdgeDemo"),
    "expect": "The first run ends with `1 accepted, 5 rejected`. After your change, the last line is `2 accepted, 4 rejected`. No scan stops the loop."}},
  {"h": "Let an old program meet a new event", "body": S5,
   "no_figure": "The part has two facts, one at the door and one behind it. The figure of the door already shows the way of a refused scan.",
   "refs": [{"title": "JEP 441: Pattern Matching for switch", "url": "https://openjdk.org/jeps/441", "kind": "docs"}],
   "try": {"title": "A type that the program does not know", "minutes": 3,
    "steps": ["Open `EdgeDemo` from the box of the part before this one. Add this line to `inbox`: `mapOf(\"type\" to \"lost\", \"parcelId\" to \"PP-7785\", \"grams\" to \"900\"),`.",
              "Write the line that you expect for it, and run the demo.",
              "Remove the line."],
    "expect": "The new line is `REJECTED  unknown event type: 'lost'`, and the demo ends as before, with one more in the count of the rejected scans."}}
 ],
 "analogy": "A courier office gets notes from its riders, in handwriting. With no clerk, a note goes from desk to desk, and each desk reads the handwriting in its own way. With a clerk at the door, each note becomes a printed form. The form has a fixed set of boxes, and the unit is printed next to each box. If a note does not fit, the clerk sends it back with a reason.\n\nThe picture breaks at this point: a clerk can phone the rider and ask \"do you mean 2.5 kilograms?\" The function at the door never guesses. It refuses, and gives the reason.",
 "in_your_world": "Look in your code for a `Map<String, String>`, a JSON tree or a row of a database that goes to more than one function. Each of these functions reads the handwriting for itself. Put one function in front of them that returns a typed value or a reason. A web request, a message from a queue and a row of a table are all raw data. Each of them gets one door.",
 "mistake": "The usual mistake is to add an `else` because the compiler message offers it. The build passes at once, and you lose the one tool that finds each place for a new event. In `ExhaustiveDemo`, the function with the `else` gave \"other\" for a lost parcel, with no error. Write the missing branch, also if it returns the same value as a different branch. Keep an `else` only where the input is text or a number.",
 "compare": {"title": "The event model in Java and in Kotlin", "java": {"title": "Model.java (Java 21)", "src": JAV}, "kotlin": {"title": "Model.kt", "src": KOT},
  "note": "The two versions have the same shape: sealed interfaces for the lists, final types for the values, and the checks in the constructor.\n\nThree things are different. A Kotlin value class is only its field in the event, and a Java record is a second object. Java gives the names of the subtypes in `permits`, and Kotlin uses the rule of the same package and module. A data class has `copy()`, and `copy()` runs the `init` block again: in a test, `collected.copy(weight = Weight.ZERO)` threw the exception. A Java record has no `copy`."},
 "worked": {"title": "Add a new event type from the model to the door", "steps": [
  {"say": "A parcel is lost, and Pedal Post wants a record with its weight. First, find its place in the tree. Nobody gave the parcel to a person, so it is not a `Handover`. It is a direct subtype of `ParcelEvent`, with the same check of the weight.",
   "code": """data class ParcelLost(override val parcelId: ParcelId, val weight: Weight) : ParcelEvent {
    init { require(weight.grams > 0) { "lost weight must be positive: $weight" } }
}""", "lang": "kotlin", "alt_lang": "java", "alt_code": """// and add ParcelLost to the permits list of ParcelEvent
record ParcelLost(ParcelId parcelId, Weight weight) implements ParcelEvent {
    ParcelLost {
        if (weight.grams() <= 0) throw new IllegalArgumentException("lost weight must be positive: " + weight);
    }
}"""},
  {"say": "Compile before you write more code. Each `when` over `ParcelEvent` with no `else` is now an error, and that is your list of work. A `when` over `Handover` still compiles. Add the branch to `summary`.",
   "code": "is ParcelLost -> \"${event.parcelId} lost, ${event.weight}\"", "lang": "kotlin", "alt_lang": "java", "alt_code": "case ParcelLost(var id, var weight) -> id + \" lost, \" + weight;"},
  {"say": "Now the door. Its `when` is over a text, so the compiler says nothing. The test \"every event type has a summary line\" compares its samples with all subtypes of `ParcelEvent`. It fails until someone adds a sample. Then add the branch of the parser too.",
   "code": "\"lost\" -> ParcelLost(ParcelId(field(\"parcelId\")), weight())", "lang": "kotlin", "alt_lang": "java", "alt_code": "case \"lost\" -> new Ok(new ParcelLost(new ParcelId(field(fields, \"parcelId\")), weight(fields)));"},
  {"say": "What is the order of the update? First the programs that read scans, then the scanners. Until a program is new, its door refuses a `lost` scan with the reason `unknown event type: 'lost'`. Which code fails if you turn the order around? None. But each lost parcel before the update is only a line in the log.", "code": "", "lang": ""}
 ]},
 "lab": {"title": "Build the event model and its door", "minutes": 20,
  "files": [f"{MAIN}/Values.kt", f"{MAIN}/Model.kt", f"{MAIN}/Parsing.kt", f"{MAIN}/Summary.kt"],
  "run": "./gradlew :events:test --tests 'workbench.events.l01.*'",
  "steps": [
   "Run the tests: eleven of twelve fail. In `Values.kt`, do TODO 1 and 2: a `require` in each `init`, and `plus` and `minus` with `Math.addExact` and `Math.subtractExact`. Four tests pass.",
   "In `Model.kt`, do TODO 3: three events refuse a weight of zero. Five tests pass.",
   "In `Parsing.kt`, do TODO 4: write `parseEvent`. Its comment has the exact messages. Eleven tests pass.",
   "In `Summary.kt`, do TODO 5: delete the `else`, run the tests, and add the branches that the error asks for. All twelve pass.",
   "Add `else -> \"?\"` to `summary`, and run again. The build passes with only a warning. Delete the `else`."
  ],
  "hints": [
   "`require(condition) { \"message\" }` throws an `IllegalArgumentException` with that message.",
   "In `parseEvent`, write two local functions, `field(name)` and `weight()`, that throw an `IllegalArgumentException`. Then put one `try` around the full `when`.",
   "`FailReason.entries.find { it.name == raw }` gives `null` for a reason that does not exist."
  ],
  "done_when": "All twelve tests in `ModelTest` pass, and `summary` has no `else`."},
 "drill": {"title": "Write the tree from memory", "minutes": 5,
  "prompt": "Close this page and the lab. Write `ParcelEvent`, the sealed `Handover` and the four events. A `String` for the id and a `Long` for the grams are sufficient. Then write `changesHands(e)` with no `else` and one branch for `Handover`. Last, add `ParcelLost`, and say which function must change.",
  "answer": {"lang": "kotlin", "src": """sealed interface ParcelEvent { val parcelId: String }
data class ParcelBooked(override val parcelId: String, val grams: Long) : ParcelEvent
data class DeliveryFailed(override val parcelId: String, val reason: String) : ParcelEvent

sealed interface Handover : ParcelEvent { val grams: Long }
data class ParcelCollected(override val parcelId: String, override val grams: Long) : Handover
data class ParcelDelivered(override val parcelId: String, override val grams: Long) : Handover

fun changesHands(e: ParcelEvent): Boolean = when (e) {
    is Handover -> true
    is ParcelBooked, is DeliveryFailed -> false
}

// ParcelLost : ParcelEvent breaks changesHands: add `is ParcelLost -> false`.
// A when over Handover alone still compiles.""",
   "alt": {"lang": "java", "src": """sealed interface ParcelEvent permits ParcelBooked, DeliveryFailed, Handover { String parcelId(); }
record ParcelBooked(String parcelId, long grams) implements ParcelEvent {}
record DeliveryFailed(String parcelId, String reason) implements ParcelEvent {}

sealed interface Handover extends ParcelEvent permits ParcelCollected, ParcelDelivered { long grams(); }
record ParcelCollected(String parcelId, long grams) implements Handover {}
record ParcelDelivered(String parcelId, long grams) implements Handover {}

static boolean changesHands(ParcelEvent e) {
    return switch (e) {
        case Handover h -> true;
        case ParcelBooked b -> false;
        case DeliveryFailed f -> false;
    };
}

// ParcelLost breaks changesHands: add `case ParcelLost l -> false;`."""}}},
 "recap": [
  "If each handler reads raw fields, one handler acts and the one after it fails on the same bad scan.",
  "A sealed interface closes the list of the events. A sealed type in the middle, such as `Handover`, covers two of them.",
  "With no `else`, a new event is a compile error at each place that must know it.",
  "A value class gives an id or a weight its own type and its own check. In the event, only the field is left.",
  "`parseEvent` is the one door: it returns `Ok` or `Rejected`, and the constructors do the checks.",
  "An old program refuses a new event at the door. Behind the door, an old `when` throws."
 ],
 "quiz": [
  {"q": "You move `ParcelDelivered` to a different package in the same module. It still implements the sealed `Handover`. What occurs?",
   "options": ["It compiles, because the module is the same", "It compiles with a warning, and the `when` needs an `else`", "It compiles if you add it to the `permits` list", "The Kotlin compiler gives an error"],
   "answer": 3, "why": "In Kotlin, a direct subtype of a sealed type must be in the same package and the same module. This rule keeps the list closed. Kotlin has no `permits`.", "from": "dop-02"},
  {"q": "A `List<ParcelId>` holds 10,000 ids. `ParcelId` is a value class with one `String`. What does the list hold when the program runs?",
   "options": ["10,000 `ParcelId` objects, each with a `String`", "10,000 `String` objects and no `ParcelId`", "One `ParcelId` object for all ids", "10,000 fields of a `String` array in the list"],
   "answer": 0, "why": "A value class becomes an object when the code uses it as a different type. A type argument is one of these places. In a field or a parameter of the type `ParcelId`, only the `String` is left.", "from": "kt-02"},
  {"q": "A function has the parameter `e: Handover` and a `when` with a branch for `ParcelCollected` and one for `ParcelDelivered`. Someone adds `ParcelLost : ParcelEvent`. Does the function still compile?",
   "options": ["No, each `when` of the model needs a new branch", "Yes, because the list of `Handover` did not change", "Yes, but it throws for a lost parcel", "Only after you add an `else`"],
   "answer": 1, "why": "`ParcelLost` is not a `Handover`, so it is not in this list. It also cannot arrive here, because the type of the parameter does not accept it. Only a `when` over `ParcelEvent` gets the error.", "from": "dop-03"},
  {"q": "`parseEvent` gets a delivery with `grams` = `\"-500\"`. Which code finds the error?",
   "options": ["An `if (grams < 0)` in `parseEvent`", "The load board, before it subtracts", "The `init` block of `Weight`, and the door makes a `Rejected` of it", "No code: a negative delivery is a collection"],
   "answer": 2, "why": "The rule is in the constructor, one time. Each way to make a `Weight` goes through it. `EdgeDemo` printed `weight must not be negative: -500`, and that is the text of the constructor.", "from": "dop-04"},
  {"q": "Your program was compiled with version 1.4 of the model. Someone replaces only the library file with 1.5, which has `ParcelLost`. New code gives such an event to your `summary`, which has no `else`. What occurs?",
   "options": ["`summary` takes its last branch", "`summary` throws a `NoWhenBranchMatchedException`", "`summary` returns an empty text", "The JVM refuses to load the class `ParcelLost`"],
   "answer": 1, "why": "The compiler checks the `when` only when it compiles the file. For a case that it never saw, it adds a hidden `throw`. A test on the test Mac gave exactly this exception, and the Java test gave a `MatchException`.", "from": "pat-09"}
 ],
 "flashcards": [
  {"front": "Why does a `when` over your own sealed type have no `else`?", "back": "A new subtype is then a compile error at each place that must know it. With an `else`, it gets the wrong answer and no error."},
  {"front": "What does a sealed type in the middle, such as `Handover`, give you?", "back": "One branch or one handler for its events. A new event in a different place of the tree does not change that code."},
  {"front": "What is a `ParcelId` field of an event for the JVM?", "back": "Only a `String`. It becomes a `ParcelId` object in a generic place, such as a `List<ParcelId>`, and as `Any`."},
  {"front": "What does `parseEvent` return for a bad scan?", "back": "`Parsed.Rejected` with a reason. It never throws, so the loop takes the scan after it."},
  {"front": "Where is the check of the form of an id?", "back": "In the `init` block of `ParcelId`. The door calls the constructor and turns its exception into a reason."},
  {"front": "Where is an `else` correct?", "back": "At the door, where the `when` is over a text. It refuses a type that the program does not know."},
  {"front": "In which order do you update the programs for a new event?", "back": "First the programs that read it, then the program that sends it."}
 ],
 "terms": [
  {"term": "Event", "plain": "A message about a thing that occurred, such as a parcel that a rider collected."},
  {"term": "Handler", "plain": "A function that reacts to an event."},
  {"term": "Sealed type", "plain": "A type with a closed list of direct subtypes that the compiler knows."},
  {"term": "Exhaustive when", "plain": "A `when` or a `switch` with a branch for each case, so it needs no `else`."},
  {"term": "Value class", "plain": "A class with one field that is its own type for the compiler."},
  {"term": "Door", "plain": "The one function that turns raw data from outside into a typed value or a reason."}
 ],
 "explain_back": {"prompt": "A colleague says: \"The map of the scanner has everything. Why do we need five types and a parser?\" Answer in your own words, with one bug of the map.",
  "answer": "With the map, each handler checks for itself. In the demo, the weight 2.5 stopped the load board after the tracking page showed the parcel. A wrong word in a comparison sent no text, and nobody saw it. With the model, the list of events is closed. A `when` with no `else` then finds each place that a new event changes. A `ParcelId` and a `Weight` check themselves, and I cannot mix them. One door turns each scan into an event or a reason before a handler acts. Behind it, a handler trusts its event."},
 "deeper": {"minutes": 4, "body": "Events change with time, and old scans can still arrive. So the door is also the place for old names. If a field gets a new name, read the old name there too, and map it to the new type. The model then never holds the history.\n\nIs a new field safe? Yes, if the parser gives it a default value for old scans. A changed name is not safe for a program that did not get the update.\n\nWhy a type `Parsed` of our own, and not `Result` of Kotlin? A `Result` holds an exception on its bad side, and a refused scan is not an exception. With your own sealed type, you can also add a third case later, for example `Ignored` for an event that this program does not want.\n\nWhat about rows from your own database? They are raw data too. A person can correct a row by hand, and a migration can leave a column empty. Turn each row into a map of fields, and send it through the same door.\n\nWhere do refused scans go? In a system with a message broker, they go to a separate queue with the reason. Many teams call it a dead letter queue. Look at it each day, because a full one shows a scanner or a partner that changed its format."},
 "sources": [
  {"title": "Sealed classes and interfaces (Kotlin documentation)", "url": "https://kotlinlang.org/docs/sealed-classes.html"},
  {"title": "Inline value classes (Kotlin documentation)", "url": "https://kotlinlang.org/docs/inline-classes.html"},
  {"title": "JEP 409: Sealed Classes", "url": "https://openjdk.org/jeps/409"},
  {"title": "JEP 441: Pattern Matching for switch", "url": "https://openjdk.org/jeps/441"},
  {"title": "Data Oriented Programming in Java, by Brian Goetz (InfoQ)", "url": "https://www.infoq.com/articles/data-oriented-programming-java/"}
 ]
})
