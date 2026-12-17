#!/usr/bin/env python3
"""The story video of kt-02, "Value classes and what they compile to": writes content/story/kt-02.json
(rules: brief/STORY.md).

The plan:
- The place: your cheese dairy, on the morning of a school hike.
- The people: Olive (at the order desk: the compiler, she reads the unit), Stan (he cuts the cheese at the scale:
  the JVM, he sees only a number) and Jerry (a supplier who cannot type the name on the bell: Java).
- The stake: the school class orders 500 slices, the slip shows only 500, and Stan cuts 500 grams.
- The steps of the idea: a value class is a type for the compiler and a long for the JVM (javap: constructor-impl,
  plus, box-impl); what a wrapper costs in memory (24 against 40 bytes, and Grams? is 40); where the object comes back
  (T, Sheets?, an interface, Any and a list); the hyphen in a mangled name keeps Java out; a door for Java that keeps the
  check (@JvmName, Grams(weight.value), @JvmExposeBoxed); one value only (the six parts of the lesson, in order).
- The first fix that fails: each cheese in its own box with the unit on it: the shelf is full too early.
- The turn: Olive reads the unit at the desk, and the cheese lies loose on the shelf.
- The real thing: Grams with its init block, the javap names, the ParcelBytesDemo table, BoxingDemo and its output,
  the MangledNamesDemo names, shipJava and Copies with @JvmExposeBoxed, and the compiler messages.
- The cost or the limit: a box comes back in a list, as T, as Any, as an interface and with a question mark; Java
  cannot call a mangled name, and a Java call through @JvmName skips init; exactly one value.
- The return: the school orders again, Olive asks for the unit, and each child gets a slice. In your code, look for a
  function that takes two numbers of the same type.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

ROOT = Path(__file__).resolve().parents[2]


def B(say, voice=None, **kw):
    b = {"say": say}
    if voice:
        b["voice"] = voice
    b.update(kw)
    return b


DESK = ["olive", "stan", "kids", "shelf"]

STORY = {
    "slug": "kt-02", "lesson": "kt-02", "section": 0,
    "title": "A unit at the desk, a plain number at the scale: value classes",
    "chapter": "Step",
    "plan": [l.strip("- ") for l in __doc__.split("The plan:")[1].strip().splitlines() if l.startswith("- ")],
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric cheese dairy. Olive sits at the order desk, Stan cuts a cheese next to a scale in the middle, "
           "school children wait in front, and a shelf or a door stands at the side.",
    "legend": [["an order", "req"], ["a wrong order", "kill"], ["a cheese in a box", "heavy"]],
    "view": {"wide": [-350, -206, 700, 424], "phone": [-170, -220, 340, 442]},
    "slots": {
        "left": {"wide": [-196, -186]}, "right": {"wide": [196, -186]},
        "low": {"wide": [0, 196]},
    },
    "things": {
        "olive": {"kind": "ServiceDesk", "at": [-13, 0], "name": "Olive",
                  "opts": {"sign": "orders", "shirt": "orange", "skin": "deep", "hair": "#2a211b"}},
        "stan": {"kind": "CheeseTable", "at": [0, 0], "name": "Stan",
                 "opts": {"shirt": "blue", "skin": "light", "hair": "#8d8d93", "value": "0", "cheese": 3}},
        "kids": {"kind": "Crowd", "at": [0, -13], "name": "School class", "opts": {"people": 6, "from": 2}},
        "shelf": {"kind": "CheeseShelf", "at": [0, 13], "name": "Shelf", "tag": "over",
                  "opts": {"items": ["c", "c", "c", "c", "c", "c"], "sign": "cheese"}},
        "front": {"kind": "FrontDoor", "at": [0, 10], "name": "Front door", "tag": "over"},
        "side": {"kind": "FrontDoor", "at": [0, 10], "name": "Side door", "tag": "over", "opts": {"open": True}},
        "jerry": {"kind": "Person", "at": [13, 0], "name": "Jerry",
                  "opts": {"shirt": "green", "skin": "mid", "hair": "#5b4634", "face": "left", "hold": "book"}},
        "jed": {"kind": "Person", "at": [5, 10], "name": "Jerry",
                "opts": {"shirt": "green", "skin": "mid", "hair": "#5b4634", "face": "left", "hold": "book"}},
    },
    "links": {
        "os": ["olive", "stan"], "sk": ["stan", "kids"], "sh": ["stan", "shelf"],
        "jf": ["jed", "front"], "jd": ["jed", "side"], "ds": ["side", "stan"],
    },
    "steps": [
        # ---- part 0: a type for the compiler, a number for the JVM
        {"part": 0, "title": "The slip says 500, and Stan cuts 500 grams",
         "chips": ["Two numbers, one type", "`ship(sheets)` compiles", "A cheese for a mouse"],
         "show": ["stan", "kids", "shelf"],
         "beats": [
             B("This is your cheese dairy. A school class orders five hundred slices of cheese for a hike.",
               mark=["kids"]),
             B("The order slip shows only a number: five hundred.", mark=["kids"], move=[["sk", "req", 400, "back"]]),
             B("Stan reads it, and he cuts five hundred grams. The children get a cheese for a mouse.",
               mark=["stan"], set={"stan": {"value": "500", "cheese": 1}}, move=[["sk", "kill", 600]],
               notes=[["left", "slices or grams?", "danger"]]),
             B("In the code, the parcel desk of a print shop has the same problem. A weight in grams and a count of sheets are both a `Long`.",
               "In the code, the parcel desk of a print shop has the same problem. A weight in grams and a count of sheets are both a Long.",
               mark=["stan"]),
             B("So `ship(sheets)` compiles, and the shop sends a parcel that weighs five hundred sheets.",
               "So ship of sheets compiles, and the shop sends a parcel that weighs five hundred sheets.",
               mark=["stan"], notes=[["left", "slices or grams?", "danger"], ["left", "ship(sheets) compiles", "danger"]]),
         ]},
        {"part": 0, "title": "Olive reads the unit before Stan cuts",
         "chips": ["`value class Grams`", "The compiler checks the unit", "`init` still runs"],
         "show": DESK, "set": {"stan": {"value": "0", "cheese": 3}},
         "code": {"title": "ValueClassDemo.kt", "lines": [
             "@JvmInline",
             "value class Grams(val value: Long) {",
             "  init { require(value >= 0) { ... } }",
             "  operator fun plus(other: Grams) = ...",
             "}",
             "fun ship(weight: Grams) = \"shipped $weight\"",
             "",
             "ship(sheets) // e: Argument type mismatch"]},
         "beats": [
             B("So Olive sits at the order desk now. She reads the unit, and only then the number goes to Stan.",
               mark=["olive"], move=[["os", "req", 500]], notes=[["right", "Olive reads the unit", "mint"]]),
             B("In the code, the unit is a value class: `Grams`. It holds one `Long`, and it is a type of its own.",
               "In the code, the unit is a value class: Grams. It holds one Long, and it is a type of its own.",
               mark=["olive"], line=[0, 1]),
             B("Olive is the compiler. Now `ship(sheets)` stops with argument type mismatch: the actual type is `Long`, but `Grams` was expected.",
               "Olive is the compiler. Now ship of sheets stops with argument type mismatch: the actual type is Long, but Grams was expected.",
               mark=["olive"], line=[5, 7], notes=[["left", "the wrong unit: no build", "mint"]]),
             B("The check in `init` works too. `Grams(-1)` gave negative weight, minus one.",
               "The check in init works too. Grams of minus one gave negative weight, minus one.",
               mark=["olive"], line=[2]),
             B("Stan is the JVM, and he sees a plain number. What does the unit cost him?",
               mark=["stan"], notes=[["right", "Stan is the JVM", "sand"]]),
         ]},
        {"part": 0, "title": "In the class file, Grams is a long",
         "chips": ["`javap -p`", "`constructor-impl(long)`", "A type alias is only a name"],
         "show": DESK,
         "code": {"title": "javap -p, with short names", "lines": [
             "String ship-P0HeBCA(long)",
             "long   constructor-impl(long)",
             "long   plus-vak4SgM(long, long)",
             "Grams  box-impl(long)",
             "",
             "typealias GramsAlias = Long",
             "shipAlias(sheets)",
             "  // shipped 500 g (alias)"]},
         "beats": [
             B("`javap` is a tool of the JDK that lists the methods of a class. It shows what is left of `Grams`.",
               "Java P is a tool of the JDK that lists the methods of a class. It shows what is left of Grams.",
               mark=["stan"], line=[0]),
             B("`ship` takes a plain `long`. `Grams(150)` is a call of `constructor-impl`: it runs your `init` block, and gives the same `long` back.",
               "Ship takes a plain long. Grams of one hundred fifty is a call of constructor impl: it runs your init block, and gives the same long back.",
               mark=["stan"], line=[0, 1], set={"stan": {"value": "150"}}),
             B("`plus` adds two `long` numbers. No object is made.",
               "Plus adds two long numbers. No object is made.", mark=["stan"], line=[2],
               notes=[["right", "no object", "mint"]]),
             B("The class `Grams` is still there, with `box-impl`, for the places where an object is necessary.",
               "The class Grams is still there, with box impl, for the places where an object is necessary.",
               mark=["shelf"], line=[3]),
             B("Is a type alias the same? No, an alias is only a second name, so the alias function took the sheets without a complaint.",
               mark=["olive"], line=[5, 6, 7], notes=[["left", "an alias: no check", "danger"]]),
             B("You use value classes already: `UInt`, `ULong`, `Duration` and `Result` are value classes.",
               "You use value classes already: U Int, U Long, Duration and Result are value classes.", mark=["olive"]),
         ]},
        # ---- part 1: what a wrapper costs in memory
        {"part": 1, "title": "A box around each cheese fills the shelf",
         "chips": ["`Long`, `Grams`, `Grams?`, `GramsBox`", "A wrapper is a second object", "A question mark costs memory"],
         "show": DESK,
         "code": {"title": "Output of ParcelBytesDemo", "lines": [
             "for each parcel, with its weight:",
             "Long                  24 bytes",
             "value class Grams     24 bytes",
             "Grams?                40 bytes",
             "data class GramsBox   40 bytes"]},
         "beats": [
             B("Before Olive, you had a different idea: each cheese in its own box, with the unit on the box.",
               mark=["shelf"], set={"shelf": {"items": ["b", "b", "b", "b", "b", "b"]}}, move=[["sh", "heavy", 400]]),
             B("The shelf was full too early. In the code, the box is an ordinary class: a second object for each number.",
               mark=["shelf"], notes=[["left", "a box: a second object", "danger"]]),
             B("The demo makes one hundred thousand parcels, and keeps them. Each parcel knows its weight in one of four ways.",
               mark=["shelf"], line=[0]),
             B("Make a guess: which ways cost the same?", mark=["shelf"]),
             B("A plain `Long` and the value class both gave twenty-four bytes for each parcel: one object with the number in it.",
               "A plain Long and the value class both gave twenty-four bytes for each parcel: one object with the number in it.",
               mark=["olive"], line=[1, 2], set={"shelf": {"items": ["c", "c", "c", "c", "c", "c"]}},
               notes=[["right", "Grams: 24 bytes, as Long", "mint"]]),
             B("The data class gave forty bytes: a reference, and a second object with the number. For a million parcels, that is sixteen megabytes more.",
               mark=["shelf"], line=[4], notes=[["right", "Grams: 24 bytes, as Long", "mint"], ["right", "GramsBox: 40 bytes", "danger"]]),
             B("The surprise is the question mark. A `Grams?` can be null, and a `long` cannot, so the compiler keeps an object here too.",
               "The surprise is the question mark. A nullable Grams can be null, and a long cannot, so the compiler keeps an object here too.",
               mark=["shelf"], line=[3], set={"shelf": {"items": ["b", "b", "b", "b", "b", ""]}},
               notes=[["left", "Grams?: 40 bytes", "danger"]]),
             B("In Java, a record gave forty bytes, and a `long` gave twenty-four. There is no type between the two.",
               "In Java, a record gave forty bytes, and a long gave twenty-four. There is no type between the two.",
               mark=["shelf"]),
             B("Other JVM options can change the size of an object. The difference between the lines is the point.",
               mark=["shelf"]),
         ]},
        # ---- part 2: where the object comes back
        {"part": 2, "title": "On the shelf for all things, the cheese gets a box",
         "chips": ["`T`, `Sheets?`, `Counted`, `Any`", "The place decides: box or not", "An object for each element"],
         "show": DESK,
         "set": {"stan": {"value": "1999"}, "shelf": {"items": ["", "", "", "", "", ""], "sign": "all", "name": "Shelf for all"}},
         "beats": [
             B("Where else does the box come back? On the shelf in your yard, where cheese, honey and eggs stand together.",
               mark=["shelf"], set={"shelf": {"items": ["", "b", "", "", "", "b"]}}),
             B("A number alone says nothing there. So each cheese goes into a box with its unit.",
               mark=["stan"], move=[["sh", "heavy", 300], ["sh", "heavy", 1500]],
               set={"shelf": {"items": ["b", "b", "", "b", "", "b"]}}),
             B("In the code, this step is boxing: the value gets an object around it. Java does the same with `long` and `Long`.",
               "In the code, this step is boxing: the value gets an object around it. Java does the same with long and Long.",
               mark=["shelf"], notes=[["left", "boxing: an object around", "sand"]]),
         ]},
        {"part": 2, "title": "Four places box, and a property does not",
         "chips": ["`BoxingDemo`", "Four calls of `box-impl`", "`===` does not compile"],
         "flat": {"code": {"title": "BoxingDemo.kt, and its output", "lines": [
             "@JvmInline",
             "value class Sheets(override val count: Long) : Counted",
             "",
             "class PrintRun(val sheets: Sheets)   // stored as a long",
             "fun <T> asGeneric(x: T): Any? = x    // used as T: boxed",
             "fun asNullable(s: Sheets?): Any? = s // as Sheets?: boxed",
             "fun asInterface(c: Counted): Any = c // as Counted: boxed",
             "",
             "field in PrintRun: long",
             "as generic:        Sheets",
             "as nullable:       Sheets",
             "as Counted:        Sheets",
             "in a list:         Sheets",
             "s === Sheets(1_999)  // e: Identity equality ... prohibited"]}},
         "beats": [
             B("The demo has a value class `Sheets`, and it puts one value in five places.",
               "The demo has a value class Sheets, and it puts one value in five places.", line=[0, 1]),
             B("As a property of `PrintRun`, the value is a plain `long`.",
               "As a property of Print Run, the value is a plain long.", line=[3, 8]),
             B("As a type parameter `T`, with a question mark, or as its interface `Counted`, it is an object.",
               "As a type parameter T, with a question mark, or as its interface Counted, it is an object.",
               line=[4, 5, 6, 9, 10, 11]),
             B("And as `Any`, or as each element of a collection. In the class file, `main` has four calls of `box-impl`.",
               "And as Any, or as each element of a collection. In the class file, main has four calls of box impl.",
               line=[12]),
             B("So look at the type of the place. The type of the value class gives a plain value, and a different type gives a box.",
               line=[3, 4]),
             B("A `List<Sheets>` has one object for each element, the same as a `List<Long>`. For millions of numbers in a busy loop, use a `LongArray`.",
               "A list of Sheets has one object for each element, the same as a list of Long. For millions of numbers in a busy loop, use a long array.",
               line=[12]),
             B("Two values compare with double equals: the numbers. The triple equals sign asks for the same object, and the compiler forbids it.",
               line=[13]),
             B("Java permits this question for `Long`. Two `Long` objects with one thousand nine hundred ninety-nine gave false, and two with one hundred gave true.",
               "Java permits this question for Long. Two Long objects with one thousand nine hundred ninety-nine gave false, and two with one hundred gave true.",
               line=[13]),
         ]},
        # ---- part 3: a hyphen in the name
        {"part": 3, "title": "The name on the bell has a sign Jerry cannot type",
         "chips": ["`describe-vsk73mk(String)`", "A hyphen keeps Java out", "`cannot find symbol`"],
         "show": ["olive", "stan", "kids", "front", "jed"],
         "code": {"title": "MangledNamesDemo, the real names", "lines": [
             "fun describe(id: OrderId)",
             "fun describe(text: String)",
             "",
             "String describe-vsk73mk(String)",
             "String describe(String)",
             "long heaviest()",
             "",
             "Java ship(199L): cannot find symbol"]},
         "beats": [
             B("Then Jerry comes to the dairy with a delivery. He must type the name on the bell of the front door.",
               mark=["jed"], move=[["jf", "ping", 400]]),
             B("The name has a strange sign in it. Jerry has no such sign on his keys, so he leaves it out, and no bell rings.",
               mark=["front"], move=[["jf", "kill", 400]], notes=[["left", "no bell rings", "danger"]]),
             B("In the code, Jerry is Java. Here are two Kotlin functions with the name `describe`.",
               "In the code, Jerry is Java. Here are two Kotlin functions with the name describe.",
               mark=["jed"], line=[0, 1]),
             B("At run time, an `OrderId` is a `String`. So the two have the same name and the same parameter type, and a class file cannot have that.",
               "At run time, an order id is a String. So the two have the same name and the same parameter type, and a class file cannot have that.",
               mark=["front"], line=[0, 1]),
             B("So the compiler adds a hyphen and a stable code to the name. This is mangling.",
               mark=["front"], line=[3], notes=[["right", "mangling: a hyphen", "sand"]]),
             B("It keeps the two functions apart. It also keeps Java out, because a Java name cannot have a hyphen.",
               mark=["jed"], line=[3, 4, 7], notes=[["right", "mangling: a hyphen", "sand"], ["right", "Java: cannot find symbol", "danger"]]),
         ]},
        {"part": 3, "title": "A class with a value class is closed to Java",
         "chips": ["`getLast-mYIfdxc`", "A private constructor", "Libraries that read names"],
         "show": ["olive", "stan", "kids", "front", "jed"],
         "code": {"title": "MangledNamesDemo, class Scale", "lines": [
             "class Scale(val last: Grams) {",
             "  fun first(): Grams = last",
             "}",
             "",
             "Grams getLast-mYIfdxc()",
             "Grams first-mYIfdxc()",
             "private Scale(long)",
             "Java: Scale(long) has private access"]},
         "beats": [
             B("The rules for a class are wider. The class `Scale` has a property and a method of the type `Grams`.",
               "The rules for a class are wider. The class Scale has a property and a method of the type Grams.",
               mark=["front"], line=[0, 1]),
             B("The getter and the method both get a hyphen.", mark=["front"], line=[4, 5]),
             B("The constructor that takes a `long` is private. A Java `new Scale` gives: has private access.",
               "The constructor that takes a long is private. A Java new Scale gives: has private access.",
               mark=["jed"], line=[6, 7]),
             B("A function that takes no value class keeps its name. `heaviest()` gives Java a plain `long`, and the unit is gone.",
               "A function that takes no value class keeps its name. Heaviest gives Java a plain long, and the unit is gone.",
               mark=["stan"], set={"stan": {"value": "2500"}}),
             B("Some libraries read your classes by reflection: they look for getters by name. Try your JSON and database libraries with one value class first.",
               mark=["front"], notes=[["right", "test your libraries", "sand"]]),
             B("But Jerry must come in.", mark=["jed"]),
         ]},
        # ---- part 4: a door for Java that keeps the check
        {"part": 4, "title": "Through the side door, minus five grams arrive",
         "chips": ["`@JvmName(\"shipFromJava\")`", "The call goes around `init`", "A value that cannot exist"],
         "show": ["olive", "stan", "kids", "side", "jed"], "set": {"stan": {"value": "0"}},
         "code": {"title": "ValueClassDemo.kt, and the Java twin", "lines": [
             "@JvmName(\"shipFromJava\")",
             "fun shipJava(weight: Grams): String =",
             "  \"shipped $weight\"",
             "",
             "shipFromJava(-5L)  // Java",
             "  shipped -5 g",
             "",
             "\"shipped ${Grams(weight.value)}\" // fix"]},
         "beats": [
             B("You give Jerry a side door with an easy name. It goes directly to Stan, and not past Olive.",
               mark=["side"], move=[["jd", "req", 400]]),
             B("In the code, the door is `@JvmName`. It sets the name in the class file, so there is no hyphen.",
               "In the code, the door is JVM name. It sets the name in the class file, so there is no hyphen.",
               mark=["side"], line=[0, 1]),
             B("One morning, Jerry brings a slip: minus five grams. Stan looks at his scale, and then at Jerry.",
               mark=["stan"], set={"stan": {"value": "-5", "cheese": 0}}, move=[["jd", "kill", 300], ["ds", "kill", 1500]],
               line=[4, 5], notes=[["left", "shipped -5 g", "danger"]]),
             B("A `Grams` can never be negative in Kotlin, and here is one. Java made no `Grams`: it called the function with a plain number.",
               "A Grams value can never be negative in Kotlin, and here is one. Java made no Grams: it called the function with a plain number.",
               mark=["side"], line=[4, 5]),
             B("So you put a second check behind this door. The function builds the value again, and the same call gave negative weight, minus five.",
               mark=["side"], line=[7], set={"stan": {"value": "0"}}, move=[["jd", "kill", 300, "back"]],
               notes=[["right", "build it again: refused", "mint"]]),
             B("A second way is a function with plain parameters for Java. It builds the value classes itself, so each check runs.",
               mark=["side"]),
         ]},
        {"part": 4, "title": "@JvmExposeBoxed gives Java a real constructor",
         "chips": ["`@JvmExposeBoxed`", "`new Copies(-1)` is refused", "Experimental since Kotlin 2.2"],
         "show": ["olive", "stan", "kids", "front", "jed"],
         "code": {"title": "ExposeBoxedDemo.kt, and the Java twin", "lines": [
             "@JvmExposeBoxed",
             "@JvmInline",
             "value class Copies(val count: Long) {",
             "  init { require(count >= 0) { ... } }",
             "}",
             "new Copies(125)  // Java: runs init",
             "new Copies(-1)",
             "  rejected: negative copies: -1"]},
         "beats": [
             B("The third way: Jerry gets his own key to the front door. Now he walks past Olive, like everybody.",
               mark=["front"], set={"front": {"open": True}}, move=[["jf", "req", 400]]),
             B("In the code, the key is `@JvmExposeBoxed`, from Kotlin two point two. It gives Java a real class with a public constructor.",
               "In the code, the key is JVM expose boxed, from Kotlin two point two. It gives Java a real class with a public constructor.",
               mark=["front"], line=[0, 2]),
             B("This constructor runs `init`. So a Java `new Copies(-1)` gave negative copies, minus one.",
               "This constructor runs init. So a Java new Copies of minus one gave negative copies, minus one.",
               mark=["olive"], line=[3, 6, 7], notes=[["right", "init runs for Java", "mint"]]),
             B("The function `describeRun` is now there two times: one with a hyphen for Kotlin, and one that takes a `Copies` object.",
               "The function describe run is now there two times: one with a hyphen for Kotlin, and one that takes a Copies object.",
               mark=["front"]),
             B("The annotation is experimental, so it can change. Without an opt-in, the build stops.",
               mark=["front"], line=[0], notes=[["right", "init runs for Java", "mint"], ["right", "experimental: opt-in", "sand"]]),
         ]},
        # ---- part 5: one value only
        {"part": 5, "title": "A scale shows one number, so a value class has one",
         "chips": ["`value class` with one `val`", "Two values need an object", "`@JvmInline` waits for Valhalla"],
         "show": DESK, "set": {"stan": {"value": "0"}},
         "code": {"title": "The compiler, about value classes", "lines": [
             "Value class must have exactly one",
             "  primary constructor parameter.",
             "Value class cannot have properties",
             "  with backing fields.",
             "Value class cannot extend classes.",
             "Value classes without '@JvmInline'",
             "  annotation are not yet supported."]},
         "beats": [
             B("Olive wants the weight and the age of the cheese on one slip. But the scale of Stan shows one number, and not two.",
               mark=["stan"], set={"stan": {"value": "? ?"}}),
             B("In the code, give `Grams` a second property, and the compiler stops: exactly one primary constructor parameter.",
               "In the code, give Grams a second property, and the compiler stops: exactly one primary constructor parameter.",
               mark=["olive"], line=[0, 1], notes=[["left", "two values: no build", "danger"]]),
             B("Why only one? Kotlin keeps the value in a type that the JVM already has, such as `long`.",
               "Why only one? Kotlin keeps the value in a type that the JVM already has, such as long.",
               mark=["stan"]),
             B("The JVM has no type for two numbers with no object.",
               mark=["stan"], set={"stan": {"value": "0"}}),
             B("For two parts, take a data class, and pay for the object.", mark=["olive"]),
             B("More limits: no property with its own stored value, no superclass, and no `var` in the constructor. An interface is permitted.",
               "More limits: no property with its own stored value, no superclass, and no var in the constructor. An interface is permitted.",
               mark=["olive"], line=[2, 3, 4]),
             B("The JVM gets objects with no identity from Project Valhalla, and its first step is JEP four hundred one. JDK twenty-five does not have it.",
               mark=["stan"]),
             B("That is why you write `@JvmInline`. The Kotlin team keeps the form with no annotation for Valhalla.",
               "That is why you write JVM inline. The Kotlin team keeps the form with no annotation for Valhalla.",
               mark=["olive"], line=[5, 6]),
         ]},
        {"part": 5, "title": "Each child gets a slice",
         "chips": ["Ids and measures with one unit", "Not for busy Java calls", "Two numbers of one type"],
         "show": DESK, "set": {"stan": {"value": "0", "cheese": 3}},
         "beats": [
             B("Where is a value class good? For ids, such as a customer id and a print job id: two strings that nobody can swap.",
               mark=["olive"], notes=[["left", "ids, units, checked text", "mint"]]),
             B("For measures with one unit, such as grams or sheets. And for text with a check, such as a book number.",
               mark=["olive"]),
             B("Where is it bad? In functions that Java calls frequently, and in classes that a library reads by reflection.",
               mark=["stan"], notes=[["right", "Java, reflection: careful", "sand"]]),
             B("Then the school orders again. Olive asks for the unit, before Stan takes his knife.",
               mark=["olive"], move=[["os", "req", 500]]),
             B("Each child gets a slice, and the number on the scale is still a plain number.",
               mark=["kids"], move=[["sk", "req", 300], ["sk", "req", 1100]]),
             B("In your code, look for a function that takes two numbers of the same type. There, the two can change places.",
               mark=["stan"], notes=[["left", "two Longs side by side?", "sand"]]),
         ]},
    ],
}

for st in STORY["steps"]:
    c = st.get("code")
    if c:
        assert len(c["lines"]) <= 8 and all(len(l) <= 44 for l in c["lines"]), (st["title"], [l for l in c["lines"] if len(l) > 44])
    f = (st.get("flat") or {}).get("code")
    if f:
        assert len(f["lines"]) <= 14 and all(len(l) <= 60 for l in f["lines"]), (st["title"], [l for l in f["lines"] if len(l) > 60])

out = ROOT / "content/story/kt-02.json"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
print("wrote", out.relative_to(ROOT))
