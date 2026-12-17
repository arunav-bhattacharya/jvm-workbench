#!/usr/bin/env python3
"""The story video of gen-04, "Covariance with out: producers": writes content/story/gen-04.json (rules: brief/STORY.md).

The plan:
- The place: a fruit machine on the sidewalk in front of the shop. Pull the lever, and an apple drops out. The sign
  on it says apples.
- The people: Zelda (a girl with one coin, who wants a fruit on her way to school) and Homer (the owner, who fills the
  machine and has the key to its side door). The sign on the machine is the type argument; the word out is a sticker:
  lever only, no slot.
- The stake: Homer wants to write fruit on the apple machine, so that Zelda and the other fruit customers use it. If
  the machine also takes fruit in, a lemon goes in, and the next child gets a lemon.
- The steps of the idea: a type that only gives T out can be covariant; with out, T appears only where values come
  out; List<out E> is a producer that you use each day; out does not mean read-only (the four parts of the lesson,
  in order).
- The first fix that fails: a slot for fruit (a parameter of type T). The sign says fruit, so a man puts a lemon in.
- The turn: the sticker out. The compiler refuses each public parameter of type T, and a dispenser of apples passes as
  a dispenser of fruit.
- The real thing: ProducerDemo, PositionsDemo, ListOutDemo, the javap output and ImmutableMythDemo, with their output
  and the messages of the compilers; a UML class diagram of the arrows.
- The cost or the limit: out says nothing about a change of state. Homer can still open the side door and empty the
  machine (clear on a Shelf<out T>); a class with out needs a trick for each method that takes a T.
- The return: Zelda gets an apple. In your code, look for each type with a lever and no slot, and declare it out;
  when a caller must not change the data, give it a read-only type.
"""
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from flat import uml  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]


def B(say, voice=None, **kw):
    b = {"say": say}
    if voice:
        b["voice"] = voice
    b.update(kw)
    return b


BASE = ["apples", "machine", "homer", "zelda", "lemons"]
LIST = ["apples", "machine", "homer", "zelda", "list"]
FULL = ["apple"] * 6

ARROWS = uml(
    [{"id": "fruit", "name": "Fruit", "st": "interface", "x": 120, "y": 70},
     {"id": "apple", "name": "Apple", "x": 120, "y": 300},
     {"id": "df", "name": "Dispenser<Fruit>", "x": 390, "y": 70, "methods": ["next(): Fruit?"]},
     {"id": "da", "name": "Dispenser<Apple>", "x": 390, "y": 300, "methods": ["next(): Apple?"]},
     {"id": "pf", "name": "PlainDispenser<Fruit>", "x": 660, "y": 70},
     {"id": "pa", "name": "PlainDispenser<Apple>", "x": 660, "y": 300}],
    [{"id": "af", "from": "apple", "to": "fruit", "kind": "implements"},
     {"id": "dd", "from": "da", "to": "df", "kind": "extends", "label": "out T"}],
    label="A UML class diagram: Apple implements Fruit. Dispenser<Apple> is a subtype of Dispenser<Fruit>, because of "
          "out T. PlainDispenser<Apple> has no arrow to PlainDispenser<Fruit>.")

STORY = {
    "slug": "gen-04", "lesson": "gen-04", "section": 0,
    "title": "Lever only, no slot: out makes a producer of apples a producer of fruit",
    "chapter": "Step",
    "plan": [l.strip("- ") for l in __doc__.split("The plan:")[1].strip().splitlines() if l.startswith("- ")],
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric sidewalk. A red machine with a lever stands in the middle and shows apples behind a window. "
           "Homer fills it, Zelda waits with a coin, and crates with fruit are around it.",
    "legend": [["fruit", "req"], ["a lemon in the wrong place", "kill"], ["a coin or a question", "ping"]],
    "view": {"wide": [-350, -206, 700, 424], "phone": [-170, -220, 340, 442]},
    "slots": {
        "left": {"wide": [-196, -186], "phone": [0, -202]},
        "right": {"wide": [196, -186], "phone": [0, -171]},
        "low": {"wide": [0, 196], "phone": [0, 206]},
    },
    "things": {
        "apples": {"kind": "FruitCrate", "at": [-13, 0], "name": "Stock",
                   "opts": {"label": "apples", "tone": "red", "goods": ["apple"] * 5}},
        "machine": {"kind": "FruitMachine", "at": [0, 0], "name": "Machine", "opts": {"sign": "apples"}},
        "homer": {"kind": "Visitor", "at": [0, 13], "name": "Homer", "tag": "over",
                  "opts": {"shirt": "orange", "skin": "deep", "hair": "#8a8f99", "face": "left"}},
        "zelda": {"kind": "Person", "at": [13, 0], "name": "Zelda",
                  "opts": {"shirt": "yellow", "skin": "light", "hair": "#a5632f", "bun": True, "face": "left"}},
        "lemons": {"kind": "FruitCrate", "at": [0, -13], "name": "Lemons",
                   "opts": {"label": "lemons", "goods": ["lemon", "lemon", "lemon"]}},
        "list": {"kind": "RuleCard", "at": [0, -13], "name": "Price list", "opts": {"word": "fruit", "lines": 3}},
    },
    "links": {
        "am": ["apples", "machine"], "mz": ["machine", "zelda"], "hm": ["homer", "machine", {"variant": "dashed"}],
        "lm": ["lemons", "machine"], "tm": ["list", "machine", {"variant": "dashed"}],
    },
    "steps": [
        # ---- part 0: a producer can be covariant
        {"part": 0, "title": "An apple machine can have the sign fruit",
         "chips": ["Zelda wants a fruit", "The machine says apples", "Pull the lever: an apple"],
         "show": BASE,
         "beats": [
             B("This is the sidewalk in front of a fruit shop. Homer owns the fruit machine, and he fills it each morning.",
               mark=["homer", "machine"], move=[["am", "req", 0]]),
             B("Zelda has one coin, and she wants a fruit on her way to school. Homer's machine says apples.",
               mark=["zelda"], move=[["mz", "ping", 0]]),
             B("Can Homer write fruit on it? Think of all that she can do with it.", mark=["machine"]),
             B("She pulls the lever, and an apple drops out.", mark=["zelda", "machine"],
               set={"machine": {"out": "apple"}}, move=[["mz", "req", 0]]),
             B("It is always an apple, and each apple is a fruit. So the new sign is true, and nothing can go wrong.",
               mark=["machine"], set={"machine": {"sign": "fruit"}}),
             B("The machine has no slot, so a lemon has no way in.", mark=["lemons"],
               notes=[["right", "a lever, and no slot", "mint"]]),
         ]},
        {"part": 0, "title": "In the code, the machine is a producer",
         "chips": ["`interface Dispenser<out T>`", "`next(): T?`", "`apple total: 330 g`"],
         "show": BASE,
         "set": {"machine": {"sign": "fruit"}},
         "code": {"title": "ProducerDemo.kt", "lines": [
             "interface Dispenser<out T> {",
             "    fun next(): T?   // null when empty",
             "}",
             "class ListDispenser<out T>(items: List<T>)",
             "    : Dispenser<T> { ... }",
             "",
             "apple total: 330 g",
             "first from the plain dispenser: Gala"]},
         "beats": [
             B("In the code, the machine is a `Dispenser`. Its one function, `next`, gives a `T` out, or null when it is empty.",
               "In the code, the machine is a Dispenser. Its one function, next, gives a T out, or null when it is empty.",
               mark=["machine"], line=[0, 1]),
             B("A type that only gives values of `T` out is a producer.",
               "A type that only gives values of T out is a producer.", mark=["machine"], line=[1]),
             B("The word `out` before `T` is a sticker on the machine: lever only, no slot.",
               "The word out before T is a sticker on the machine: lever only, no slot.",
               mark=["machine"], line=[0], notes=[["left", "out: lever only, no slot", "sand"]]),
             B("The demo filled a dispenser of apples with a Gala of one hundred eighty grams and a Fuji of one hundred fifty.",
               mark=["apples"], line=[3, 4], move=[["am", "req", 0]]),
             B("A function that wants a dispenser of fruit took it. The demo printed: apple total, three hundred thirty grams.",
               mark=["zelda"], line=[6], move=[["mz", "req", 0]], notes=[["right", "apple total: 330 g", "mint"]]),
         ]},
        {"part": 0, "title": "Without out, the type stays invariant",
         "chips": ["`interface PlainDispenser<T>`", "`firstGrams(plainApples)` fails", "No `out`, no arrow"],
         "show": BASE,
         "set": {"machine": {"sign": "fruit"}},
         "code": {"title": "ProducerDemo.kt", "lines": [
             "interface PlainDispenser<T> {",
             "    fun next(): T?",
             "}",
             "fun firstGrams(",
             "    dispenser: PlainDispenser<Fruit>): Int",
             "",
             "firstGrams(plainApples)   // error",
             "// 'PlainDispenser<Fruit>' was expected"]},
         "beats": [
             B("The compiler does not see that the machine has no slot. A generic type is invariant until you say more.",
               mark=["machine"], line=[0]),
             B("`PlainDispenser` is the same interface with no `out`.",
               "Plain dispenser is the same interface with no out.", mark=["machine"], line=[0, 1]),
             B("Make a guess: does a plain dispenser of apples fit `firstGrams`?",
               "Make a guess: does a plain dispenser of apples fit first grams?", mark=["zelda"], line=[3, 4]),
             B("No. The build stopped: a plain dispenser of `Fruit` was expected.",
               "No. The build stopped: a plain dispenser of Fruit was expected.", mark=["machine"], line=[6, 7],
               set={"machine": {"sign": "apples"}}, notes=[["right", "PlainDispenser<Fruit> expected", "danger"]]),
         ]},
        {"part": 0, "title": "With out, the arrow carries over to the dispenser",
         "chips": ["`Apple` is a `Fruit`", "`Dispenser<Apple>` is a `Dispenser<Fruit>`", "Same direction"],
         "show": BASE,
         "flat": {"svg": ARROWS},
         "beats": [
             B("Here are the types. `Apple` implements `Fruit`.", "Here are the types. Apple implements Fruit.",
               hi=["apple", "fruit", "af"]),
             B("With `out T`, a dispenser of `Apple` is a subtype of a dispenser of `Fruit`.",
               "With out T, a dispenser of Apple is a subtype of a dispenser of Fruit.", hi=["da", "df", "dd"]),
             B("Its `next` gives an `Apple`, and the place that expects a fruit is happy with an apple.",
               "Its next gives an Apple, and the place that expects a fruit is happy with an apple.", hi=["da", "df"]),
             B("This is covariance: the subtype arrow of the element types carries over, in the same direction.",
               hi=["af", "dd"]),
             B("The plain dispenser has no `out`, so its two types have no arrow.",
               "The plain dispenser has no out, so its two types have no arrow.", hi=["pf", "pa"]),
         ]},
        {"part": 0, "title": "Java writes the sticker at each use",
         "chips": ["`Dispenser<? extends Fruit>`", "Declaration-site variance", "Use-site variance"],
         "show": BASE,
         "set": {"machine": {"sign": "fruit"}},
         "code": {"title": "ProducerDemo.java", "lines": [
             "interface Dispenser<T> {",
             "    T next();   // null when it is empty",
             "}",
             "static int totalGrams(",
             "    Dispenser<? extends Fruit> dispenser)",
             "",
             "Dispenser<Fruit> plain = apples; // error",
             "// cannot be converted"]},
         "beats": [
             B("Java has no `out` on a declaration. Its `Dispenser` stays invariant.",
               "Java has no out on a declaration. Its Dispenser stays invariant.", mark=["machine"], line=[0]),
             B("So each method that wants the wider use writes a wildcard: question mark extends `Fruit`.",
               "So each method that wants the wider use writes a wildcard: question mark extends Fruit.",
               mark=["zelda"], line=[3, 4]),
             B("It means: a dispenser of `Fruit`, or of some subtype of `Fruit`.",
               "It means: a dispenser of Fruit, or of some subtype of Fruit.", mark=["machine"], line=[4]),
             B("Without the wildcard, the assignment stopped: a dispenser of apples cannot be converted.",
               mark=["machine"], line=[6, 7], notes=[["right", "cannot be converted", "danger"]]),
             B("The two forms have names. The word on the declaration is declaration-site variance.",
               mark=["machine"], notes=[["left", "out T: declaration site", "sand"]]),
             B("The wildcard at each use is use-site variance.", mark=["zelda"],
               notes=[["left", "out T: declaration site", "sand"], ["left", "? extends: use site", "sand"]]),
         ]},
        # ---- part 1: positions
        {"part": 1, "title": "A slot for fruit, and the next child gets a lemon",
         "chips": ["`fun refill(item: T)`", "The sign says fruit", "A lemon in the apple machine"],
         "show": BASE,
         "set": {"machine": {"sign": "fruit"}},
         "beats": [
             B("Then a man asks: can I also give fruit back? Homer is a kind man, so he cuts a slot into the front.",
               mark=["homer", "machine"], set={"machine": {"slot": True}}),
             B("The sign says fruit, so the man puts a lemon in. He did nothing wrong.",
               mark=["lemons", "machine"], move=[["lm", "kill", 0]],
               set={"machine": {"goods": ["apple", "apple", "lemon", "apple", "apple", "apple"]}}),
             B("But inside, this is still the apple machine.", mark=["machine"]),
             B("The next child pulls the lever for an apple, and makes a very sour face.",
               mark=["zelda"], set={"machine": {"out": "lemon"}}, move=[["mz", "kill", 0]],
               notes=[["right", "a lemon from the apples", "danger"]]),
             B("In the code, the slot is a function `refill`, with a parameter of type `T`.",
               "In the code, the slot is a function refill, with a parameter of type T.", mark=["machine"],
               notes=[["left", "fun refill(item: T)", "danger"]]),
             B("With `out`, the compiler keeps the wider use, and it refuses the parameter.",
               "With out, the compiler keeps the wider use, and it refuses the parameter.", mark=["machine"],
               notes=[["left", "fun refill(item: T)", "danger"], ["left", "refused with out", "plain"]]),
             B("Homer closes the slot.", mark=["homer"],
               set={"machine": {"slot": False, "out": None, "goods": FULL}}),
         ]},
        {"part": 1, "title": "Each place of T has a position",
         "chips": ["Return type: out", "Parameter: in", "`var`: invariant"],
         "show": BASE,
         "set": {"machine": {"sign": "fruit"}},
         "code": {"title": "PositionsDemo.kt", "lines": [
             "interface Producer<out T> {",
             "    fun produce(): T     // out-position",
             "    val latest: T        // out-position",
             "    // fun consume(item: T)    // 1",
             "    // var current: T          // 2",
             "}",
             "// line 1: 'T' is declared as 'out'",
             "// but occurs in 'in' position"]},
         "beats": [
             B("Each place where `T` appears has a position.", "Each place where T appears has a position.",
               mark=["machine"]),
             B("A return type is an out-position: the value goes to the caller. That is the lever.",
               mark=["zelda"], line=[1], set={"machine": {"out": "apple"}}),
             B("A `val` is an out-position too.", "A val is an out-position too.", mark=["zelda"], line=[2]),
             B("A parameter type is an in-position: the value comes from the caller. That is the slot.",
               mark=["machine"], line=[3]),
             B("Line one stopped the build, and the message names the position: declared as out, but occurs in in position.",
               mark=["machine"], line=[3, 6, 7], set={"machine": {"slot": True}},
               notes=[["right", "occurs in 'in' position", "danger"]]),
             B("A `var` has a getter and a setter, so it is the two at the same time. Line two gave: invariant position.",
               "A var has a getter and a setter, so it is the two at the same time. Line two gave: invariant position.",
               mark=["machine"], line=[4], notes=[["right", "occurs in 'in' position", "danger"],
                                                  ["right", "'invariant' position", "danger"]]),
         ]},
        {"part": 1, "title": "The check covers only what outside code can call",
         "chips": ["A constructor parameter", "A private member", "A parameter of a function type"],
         "show": BASE,
         "set": {"machine": {"sign": "fruit"}},
         "code": {"title": "PositionsDemo.kt", "lines": [
             "class Holder<out T>(val item: T,",
             "    plain: T, private var hidden: T) {",
             "  private fun replace(t: T) { hidden = t }",
             "  fun <R> map(f: (T) -> R): R = f(item)",
             "  // protected fun keep(t: T) {}   // 3",
             "}",
             "// class Mutable<out T>(var item: T) // 4"]},
         "beats": [
             B("The compiler checks each member that outside code can call. Three cases in `Holder` compile.",
               "The compiler checks each member that outside code can call. Three cases in Holder compile.",
               mark=["machine"], line=[0]),
             B("First, a constructor parameter, plain or `val`. A `var` in the constructor is a `var`, and line four failed.",
               "First, a constructor parameter, plain or val. A var in the constructor is a var, and line four failed.",
               mark=["machine"], line=[0, 1, 6]),
             B("Second, a private member. Only Homer can open the inside, so no outside code can call `replace` with a wrong type.",
               "Second, a private member. Only Homer can open the inside, so no outside code can call replace with a wrong type.",
               mark=["homer"], line=[2]),
             B("A `protected` member has the check, and line three gave: in position.",
               "A protected member has the check, and line three gave: in position.", mark=["machine"], line=[4]),
             B("Third, a parameter of a function type, as in `map`. The class calls `f`, and gives it a `T`, so the value goes out.",
               "Third, a parameter of a function type, as in map. The class calls f, and gives it a T, so the value goes out.",
               mark=["zelda"], line=[3], move=[["mz", "req", 0]]),
         ]},
        {"part": 1, "title": "Java checks the slot at each use",
         "chips": ["`consume(T item)` compiles", "`Producer<? extends Object>`", "`CAP#1` refuses the call"],
         "show": BASE,
         "set": {"machine": {"sign": "fruit", "slot": True}},
         "code": {"title": "PositionsDemo.java", "lines": [
             "interface Producer<T> {",
             "    T produce();",
             "    void consume(T item);  // allowed",
             "}",
             "Producer<? extends Object> view = strings;",
             "Object out = view.produce();   // fine",
             "view.consume(\"Fuji\");          // error",
             "// String cannot be converted to CAP#1"]},
         "beats": [
             B("Java lets the declaration have a slot. Its `Producer` has a `consume` with a `T`, and it compiles.",
               "Java lets the declaration have a slot. Its Producer has a consume with a T, and it compiles.",
               mark=["machine"], line=[2]),
             B("Java checks at the use. Through a producer of question mark extends `Object`, the call of `produce` compiles.",
               "Java checks at the use. Through a producer of question mark extends Object, the call of produce compiles.",
               mark=["zelda"], line=[4, 5], set={"machine": {"out": "apple"}}),
             B("The call of `consume` with Fuji stopped: `String` cannot be converted to cap one.",
               "The call of consume with Fuji stopped: String cannot be converted to cap one.",
               mark=["machine"], line=[6, 7], notes=[["right", "cannot be converted to CAP#1", "danger"]]),
             B("Cap one is the name of javac for the type behind the question mark.",
               "Cap one is the name of Java C for the type behind the question mark.", mark=["machine"], line=[7]),
         ]},
        # ---- part 2: List<out E>
        {"part": 2, "title": "You use such a machine each day: a list",
         "chips": ["A price list on the wall", "Read only", "`List<out E>`"],
         "show": LIST,
         "set": {"machine": {"sign": "fruit"}},
         "beats": [
             B("Where else is there a lever and no slot? Look at the price list on the wall of the shop.",
               mark=["list"]),
             B("People read it, and nobody writes on it. So a list of apples can hang at the place for fruit.",
               mark=["list"], move=[["tm", "ping", 0]]),
             B("In the code, the read-only `List` of Kotlin is a producer. The documentation gives it as `List` of `out E`.",
               "In the code, the read-only List of Kotlin is a producer. The documentation gives it as List of out E.",
               mark=["list"], notes=[["left", "List<out E>", "sand"]]),
             B("The `MutableList` has a slot, `add`, so it wants the exact type argument.",
               "The mutable list has a slot, add, so it wants the exact type argument.", mark=["machine"],
               notes=[["left", "List<out E>", "sand"], ["left", "MutableList<E>: invariant", "plain"]]),
         ]},
        {"part": 2, "title": "A function that only reads takes your apples too",
         "chips": ["`totalWeight(fruit: List<Fruit>)`", "`= 330`", "`MutableList<Fruit>` refuses"],
         "show": LIST,
         "set": {"machine": {"sign": "fruit"}},
         "code": {"title": "ListOutDemo.kt", "lines": [
             "fun totalWeight(fruit: List<Fruit>): Int",
             "    = fruit.sumOf { it.grams }",
             "fun totalWeightMutable(",
             "    fruit: MutableList<Fruit>): Int",
             "",
             "val apples: MutableList<Apple> = ...",
             "totalWeight(apples) = 330",
             "totalWeightMutable(apples)   // error"]},
         "beats": [
             B("`totalWeight` only reads, so its parameter is a list of `Fruit`.",
               "Total weight only reads, so its parameter is a list of Fruit.", mark=["list"], line=[0, 1]),
             B("The demo gave it a mutable list of apples, Gala and Fuji. It printed: three hundred thirty.",
               mark=["list"], line=[5, 6], notes=[["right", "totalWeight(apples) = 330", "mint"]]),
             B("Make a guess: does the same list go into `totalWeightMutable`?",
               "Make a guess: does the same list go into total weight mutable?", mark=["machine"], line=[2, 3]),
             B("No. The build stopped: a mutable list of `Fruit` was expected.",
               "No. The build stopped: a mutable list of Fruit was expected.", mark=["machine"], line=[7],
               notes=[["right", "totalWeight(apples) = 330", "mint"], ["right", "MutableList<Fruit> expected", "danger"]]),
             B("Java has the same two contracts. A Kotlin list of `Fruit` is a Java list of question mark extends `Fruit`.",
               "Java has the same two contracts. A Kotlin list of Fruit is a Java list of question mark extends Fruit.",
               mark=["list"], notes=[["left", "List<? extends Fruit>", "plain"]]),
         ]},
        {"part": 2, "title": "Kotlin writes the wildcard for Java callers",
         "chips": ["`javap` reads the class file", "`? extends` on the parameter", "No wildcard for `String`"],
         "show": LIST,
         "flat": {"code": {"title": "Output of javap, cut down", "lines": [
             "int totalWeight(java.util.List<? extends Fruit>);",
             "int totalWeightMutable(java.util.List<Fruit>);",
             "java.util.List<Fruit> firstTwo(",
             "    java.util.List<? extends Fruit>);",
             "int countNames(java.util.List<java.lang.String>);",
             "",
             "Kotlin's totalWeight(apples) from Java = 330"]}},
         "beats": [
             B("A Java caller reads the sign too. `javap` is the JDK tool that prints the content of a class file.",
               "A Java caller reads the sign too. Java P is the JDK tool that prints the content of a class file."),
             B("For `totalWeight`, the parameter has a question mark extends. Kotlin wrote the wildcard for Java.",
               "For total weight, the parameter has a question mark extends. Kotlin wrote the wildcard for Java.",
               line=[0]),
             B("So the Java twin gave a list of apples to the Kotlin function, and it printed three hundred thirty.",
               line=[0, 6]),
             B("The mutable list has no wildcard, because it is invariant.", line=[1]),
             B("A return type gets no wildcard, as in `firstTwo`.", "A return type gets no wildcard, as in first two.",
               line=[2]),
             B("And a list of `String` gets none. `String` is a final class, so no class extends it.",
               "And a list of String gets none. String is a final class, so no class extends it.", line=[4]),
             B("The tests of the lab read the Java signature of your function, and they look for question mark extends.",
               line=[0, 3]),
         ]},
        # ---- part 3: out is not read-only
        {"part": 3, "title": "No slot does not mean always full",
         "chips": ["Homer has the key", "`clear()` uses no `T`", "`out` is not read-only"],
         "show": LIST,
         "set": {"machine": {"sign": "fruit"}, "apples": {"goods": ["apple"]}},
         "beats": [
             B("On Friday, Zelda comes with her coin. She pulls the lever, and nothing drops.",
               mark=["zelda", "machine"], set={"machine": {"goods": [], "key": True}}, move=[["mz", "ping", 0]]),
             B("How can that be, with no slot? Homer has a key to the side door.", mark=["homer", "machine"]),
             B("This morning, he took all the apples out to clean the machine.", mark=["homer"],
               move=[["hm", "ping", 0]], notes=[["right", "the machine is empty", "danger"]]),
             B("The sticker says lever only, no slot. It says nothing about the side door.", mark=["machine"]),
             B("So `out` does not mean read-only. It limits the types that go in. It does not stop a change of state.",
               "So out does not mean read-only. It limits the types that go in, and it does not stop a change of state.",
               mark=["machine"], notes=[["low", "out keeps the wrong fruit away", "sand"]]),
         ]},
        {"part": 3, "title": "A class with out can still change",
         "chips": ["`take()` and `clear()` compile", "`MutableList<out Fruit>`", "`add` is refused"],
         "show": LIST,
         "set": {"machine": {"sign": "fruit", "goods": [], "key": True}, "apples": {"goods": ["apple"]}},
         "code": {"title": "ImmutableMythDemo.kt", "lines": [
             "class Shelf<out T>(",
             "    private val items: MutableList<T>) {",
             "  fun take(): T = items.removeAt(0)",
             "  fun clear() = items.clear()",
             "}",
             "took Gala, 1 left",
             "after clear: 0 left",
             "view after removeAt: 0 left"]},
         "beats": [
             B("`Shelf` has `out T`, and a private mutable list inside.",
               "Shelf has out T, and a private mutable list inside.", mark=["machine"], line=[0, 1]),
             B("`take` removes an item, and still only gives a `T` out. `clear` uses no `T`.",
               "Take removes an item, and still only gives a T out. Clear uses no T.", mark=["homer"], line=[2, 3]),
             B("The two compiled. The demo printed: took Gala, one left, and then: after clear, zero left.",
               mark=["machine"], line=[5, 6]),
             B("A mutable list of `out Fruit` is the same promise, written at the use. `removeAt` worked, and zero were left.",
               "A mutable list of out Fruit is the same promise, written at the use. Remove at worked, and zero were left.",
               mark=["machine"], line=[7]),
             B("Only the `add` was refused: the out projection prohibits the use of `add`.",
               "Only the add was refused: the out projection prohibits the use of add.",
               mark=["machine"], notes=[["right", "prohibits the use of add", "danger"]]),
             B("In the Java twin, a view of question mark extends `Fruit` emptied the list of the caller: apples has zero.",
               "In the Java twin, a view of question mark extends Fruit emptied the list of the caller: apples has zero.",
               mark=["apples"], notes=[["right", "prohibits the use of add", "danger"], ["right", "apples has 0", "danger"]]),
         ]},
        {"part": 3, "title": "A method that takes a T needs a trick",
         "chips": ["An extension with its own `T`", "A function type", "Split the type in two"],
         "show": LIST,
         "set": {"machine": {"sign": "fruit"}},
         "code": {"title": "MachineDemo.kt", "lines": [
             "class Machine<out T>(items: List<T>) {",
             "  private var last: T? = null",
             "  val lastServed: T? get() = last",
             "}",
             "fun <T> Machine<T>.nextOr(fallback: T): T",
             "  = if (isEmpty()) fallback else next()",
             "",
             "nextOr on the empty machine: Eureka"]},
         "beats": [
             B("What if a class with `out` needs a method that takes a `T`? You have three ways.",
               "What if a class with out needs a method that takes a T? You have three ways.", mark=["machine"]),
             B("First, keep the state private. A private `var` has no check, and a public `val` only gives `T` out.",
               "First, keep the state private. A private var has no check, and a public val only gives T out.",
               mark=["homer"], line=[1, 2]),
             B("Second, move the method out of the class, as an extension with a `T` of its own.",
               "Second, move the method out of the class, as an extension with a T of its own.",
               mark=["machine"], line=[4, 5]),
             B("The lemon is then a result of the call, and it does not go into the machine. The demo printed Eureka.",
               mark=["machine"], line=[7], move=[["mz", "kill", 0]]),
             B("Third, give the parameter a function type, as `map` does. Or split the type in two: one to read, and one to read and write.",
               "Third, give the parameter a function type, as map does. Or split the type in two: one to read, and one to read and write.",
               mark=["list"], notes=[["left", "List and MutableList", "plain"]]),
         ]},
        # ---- the return
        {"part": 3, "title": "Zelda runs to school with an apple",
         "chips": ["Lever only: `out`", "Read only: `List`", "`out` is not read-only"],
         "show": BASE,
         "set": {"machine": {"sign": "fruit", "goods": FULL}},
         "beats": [
             B("Back on the sidewalk. Homer fills the machine and locks the side door.",
               mark=["homer", "machine"], move=[["am", "req", 0]]),
             B("Zelda pulls the lever. An apple drops out of the fruit machine, and she runs to school.",
               mark=["zelda"], set={"machine": {"out": "apple"}}, move=[["mz", "req", 0]]),
             B("In your code, look for each type with a lever and no slot. Declare it `out`.",
               "In your code, look for each type with a lever and no slot. Declare it out.",
               mark=["machine"], notes=[["left", "a lever, no slot? out", "sand"]]),
             B("In Java, write question mark extends at each parameter that only reads.",
               mark=["zelda"], notes=[["left", "a lever, no slot? out", "sand"], ["left", "Java: ? extends", "sand"]]),
             B("And when a caller must not change the data, give it a read-only type, such as `List`.",
               "And when a caller must not change the data, give it a read-only type, such as List.",
               mark=["machine"], notes=[["left", "a lever, no slot? out", "sand"], ["left", "Java: ? extends", "sand"],
                                        ["right", "no change? List", "sand"]]),
         ]},
    ],
}

for st in STORY["steps"]:
    c = st.get("code")
    if c:
        assert len(c["lines"]) <= 8 and all(len(l) <= 44 for l in c["lines"]), (st["title"], [l for l in c["lines"] if len(l) > 44])

out = ROOT / "content/story/gen-04.json"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
print("wrote", out.relative_to(ROOT))
