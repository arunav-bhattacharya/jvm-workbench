#!/usr/bin/env python3
"""The story video of gen-03, "Subtyping, and why List<String> is not List<Object>": writes content/story/gen-03.json
(rules: brief/STORY.md).

The plan:
- The place: the storeroom of a fruit shop. All crates are the same wood; only the labels differ. A guard at the door
  reads each label.
- The people: Lloyd (he eats only from the crate of apples, because a lemon makes him ill) and Minnie (she borrows
  the crate as a crate of fruit). The guard is the compiler.
- The stake: a crate of apples, lent as a crate of fruit, gets a lemon. In the evening, Lloyd bites the lemon.
- The steps of the idea: one class gives many types, and the substitution test decides each subtype; a list that
  you can write to takes one exact type argument (invariance); an unchecked cast moves the failure to a later read; a
  Java array says yes, and the JVM checks the store; a read-only List<Apple> is a List<Fruit> (the five parts of the
  lesson, in order).
- The first fix that fails: glue a second label on the crate (an unchecked cast). The lemon goes in with no noise, and
  the failure comes at Lloyd's read.
- The turn: a glass case. Nobody can add, so a case of apples is a case of fruit (a read-only List, covariant).
- The real thing: ClassVsTypeDemo, InvarianceDemo, ArrayStoreDemo and the read-only view, with the output and the
  messages of the compilers; a UML class diagram of the subtype arrows.
- The cost or the limit: the glass case has no add; the steel box (an array) fails at run time, in front of the
  customers; the cast only hides the error.
- The return: Lloyd eats his apple. In your code, look for each function that takes a crate and only looks: give it
  a read-only List<Fruit>, not a cast.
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


DOOR = ["minnie", "crate", "guard", "lloyd", "lemons"]
APPLES = {"label": "apples", "tone": "red", "goods": ["apple", "apple", "apple"]}

ARROWS = uml(
    [{"id": "fruit", "name": "Fruit", "st": "interface", "x": 175, "y": 70},
     {"id": "apple", "name": "Apple", "x": 100, "y": 300},
     {"id": "lemon", "name": "Lemon", "x": 255, "y": 300},
     {"id": "mf", "name": "MutableList<Fruit>", "x": 460, "y": 70},
     {"id": "ma", "name": "MutableList<Apple>", "x": 460, "y": 300},
     {"id": "lf", "name": "List<Fruit>", "st": "read-only", "x": 695, "y": 70, "n": 2},
     {"id": "la", "name": "List<Apple>", "st": "read-only", "x": 695, "y": 300, "n": 2}],
    [{"id": "af", "from": "apple", "to": "fruit", "kind": "implements"},
     {"id": "lef", "from": "lemon", "to": "fruit", "kind": "implements"},
     {"id": "lal", "from": "la", "to": "lf", "kind": "extends", "label": "out E", "n": 2}],
    label="A UML class diagram: Apple and Lemon implement Fruit. MutableList<Apple> has no arrow to MutableList<Fruit>. "
          "List<Apple> has an arrow to List<Fruit>.")

STORY = {
    "slug": "gen-03", "lesson": "gen-03", "section": 0,
    "title": "A crate of apples is not a crate of fruit, until nobody can add",
    "chapter": "Step",
    "plan": [l.strip("- ") for l in __doc__.split("The plan:")[1].strip().splitlines() if l.startswith("- ")],
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric scene in a fruit shop. A crate with the label apples stands in the middle. Minnie stands at "
           "the left, Lloyd waits at the right, and a crate with lemons is in front. A guard stands at the door.",
    "legend": [["an apple", "req"], ["a lemon", "kill"], ["a question", "ping"]],
    "view": {"wide": [-350, -206, 700, 424], "phone": [-170, -220, 340, 442]},
    "slots": {
        "left": {"wide": [-196, -186], "phone": [0, -202]},
        "right": {"wide": [196, -186], "phone": [0, -171]},
        "low": {"wide": [0, 196], "phone": [0, 206]},
    },
    "things": {
        "minnie": {"kind": "Person", "at": [-13, 0], "name": "Minnie",
                   "opts": {"shirt": "violet", "skin": "mid", "hair": "#2a211b", "bun": True, "face": "right"}},
        "crate": {"kind": "FruitCrate", "at": [0, 0], "name": "Your crate", "opts": dict(APPLES)},
        "guard": {"kind": "SignDoor", "at": [0, 13], "name": "Door guard", "tag": "over", "opts": {"signs": ["label?"]}},
        "case": {"kind": "GlassCase", "at": [0, 13], "name": "Glass case", "tag": "over",
                 "opts": {"label": "fruit", "goods": ["apple", "apple", "apple"]}},
        "lloyd": {"kind": "Person", "at": [13, 0], "name": "Lloyd",
                  "opts": {"shirt": "teal", "skin": "light", "hair": "#a5632f", "glasses": True, "face": "left"}},
        "lemons": {"kind": "FruitCrate", "at": [0, -13], "name": "Lemons",
                   "opts": {"label": "lemons", "goods": ["lemon", "lemon", "lemon", "lemon"]}},
        "maybe": {"kind": "FruitCrate", "at": [0, -13], "name": "Box or nothing",
                  "opts": {"label": "apples?", "goods": ["empty"]}},
    },
    "links": {
        "mc": ["minnie", "crate"], "cl": ["crate", "lloyd"], "gc": ["guard", "crate", {"variant": "dashed"}],
        "cg": ["crate", "case"], "ec": ["lemons", "crate"], "yc": ["maybe", "crate", {"variant": "dashed"}],
    },
    "steps": [
        # ---- part 0: one class gives many types
        {"part": 0, "title": "The same wood, and many labels",
         "chips": ["Lloyd eats only apples", "One wood, many labels", "The label says what goes in"],
         "show": ["minnie", "crate", "guard", "lloyd", "maybe"],
         "beats": [
             B("This is the storeroom of a fruit shop. A guard stands at the door, and he reads each label.",
               mark=["guard"], move=[["gc", "ping", 0]]),
             B("Lloyd loves apples, but a lemon makes him ill. So he takes only from the crate of apples.",
               mark=["lloyd"], move=[["cl", "req", 0]]),
             B("All the crates are the same wood. Only the labels are different.", mark=["crate", "maybe"]),
             B("One crate says apples. One crate says: an apple, or nothing.", mark=["maybe"]),
             B("In the code, the wood is the class, and the label is the type.", mark=["crate"],
               notes=[["left", "the wood: a class", "plain"], ["left", "the label: a type", "plain"]]),
             B("A class is a declaration, and it exists at run time. A type is what the compiler checks.",
               mark=["guard"], notes=[["left", "the wood: a class", "plain"], ["left", "the label: a type", "plain"]]),
         ]},
        {"part": 0, "title": "The JVM sees one class for two lists",
         "chips": ["`MutableList<String>`, `MutableList<Int>`", "One class: `ArrayList`", "One interface: `java.util.List`"],
         "show": ["minnie", "crate", "guard", "lloyd", "maybe"],
         "code": {"title": "ClassVsTypeDemo.kt", "lines": [
             "val varieties: MutableList<String> =",
             "    mutableListOf(\"Gala\")",
             "val weights: MutableList<Int> =",
             "    mutableListOf(180)",
             "",
             "same runtime class:  true",
             "  (java.util.ArrayList)",
             "MutableList::class == List::class:  true"]},
         "beats": [
             B("Here are two lists: one of names, and one of weights.", mark=["crate"], line=[0, 1, 2, 3]),
             B("Make a guess: does the JVM see two classes? The demo asked, and it printed true: the same class, `ArrayList`.",
               "Make a guess: does the JVM see two classes? The demo asked, and it printed true: the same class, ArrayList.",
               mark=["crate"], line=[5, 6]),
             B("One class gives many types. A list of `String` and a list of `Int` are two types of one class.",
               "One class gives many types. A list of String and a list of Int are two types of one class.",
               mark=["crate", "maybe"], line=[0, 2]),
             B("And the Kotlin types `List` and `MutableList` are one JVM interface, `java.util.List`.",
               "And the Kotlin types List and MutableList are one JVM interface, java dot util dot List.",
               mark=["guard"], line=[7]),
         ]},
        {"part": 0, "title": "The substitution test decides each subtype",
         "chips": ["`String` is a subtype of `String?`", "Not the reverse", "Java has no such pair"],
         "show": ["minnie", "crate", "guard", "lloyd", "maybe"],
         "code": {"title": "ClassVsTypeDemo.kt", "lines": [
             "val maybe: String? = varieties.firstOrNull()",
             "val sure: String = \"Fuji\"",
             "val widened: String? = sure   // compiles",
             "",
             "val narrowed: String = maybe  // error",
             "// Initializer type mismatch:",
             "// expected 'String', actual 'String?'"]},
         "beats": [
             B("Can you give a full crate to a person who expects an apple or nothing? Yes, nothing can go wrong.",
               mark=["crate", "maybe"], move=[["yc", "ping", 0]]),
             B("The other way, the crate can be empty. A person who expects an apple gets nothing.",
               mark=["maybe"]),
             B("The compiler asks this for each assignment. It is the substitution test.",
               mark=["guard"], notes=[["low", "can an allowed use go wrong?", "sand"]]),
             B("A type `A` is a subtype of `B` when an `A` is safe in each place that expects a `B`.",
               "A type A is a subtype of B when an A is safe in each place that expects a B.",
               mark=["guard"]),
             B("So `String` is a subtype of `String?`, and `widened` compiles.",
               "So String is a subtype of the nullable String, and widened compiles.",
               mark=["crate"], line=[1, 2]),
             B("The reverse stopped: expected `String`, actual `String?`. One class has two types here.",
               "The reverse stopped: expected String, actual nullable String. One class has two types here.",
               mark=["guard"], set={"guard": {"state": "stop"}}, line=[4, 5, 6]),
             B("Subclassing is a relation of classes. Subtyping is a relation of types, and Java has no nullable pair.",
               mark=["guard"]),
         ]},
        # ---- part 1: invariance
        {"part": 1, "title": "Minnie wants a crate of fruit for one hour",
         "chips": ["Read an item as a fruit", "Add an item of fruit", "One use goes wrong"],
         "show": DOOR,
         "beats": [
             B("Minnie needs a crate of fruit for one hour. You want to lend her yours: each apple is a fruit.",
               mark=["minnie", "crate"]),
             B("Run the substitution test. A crate of fruit allows two uses.", mark=["guard"]),
             B("First, take out an item as a fruit. Each apple is a fruit, so this is safe.",
               mark=["minnie"], move=[["mc", "req", 0, "back"]], notes=[["left", "1. read as a fruit: safe", "mint"]]),
             B("Second, put in an item of fruit, such as a lemon. A lemon is a fruit too.",
               mark=["lemons", "minnie"], move=[["ec", "kill", 0]],
               notes=[["left", "1. read as a fruit: safe", "mint"], ["left", "2. add a fruit: a lemon", "danger"]]),
             B("But the crate is a crate of apples, and Lloyd eats from it.", mark=["lloyd"]),
             B("So the guard stops the loan at the door.", mark=["guard"], set={"guard": {"state": "stop"}}),
         ]},
        {"part": 1, "title": "A mutable list takes one exact type argument",
         "chips": ["`MutableList<Fruit> = apples`", "Invariance", "`List<String>` is not `List<Object>`"],
         "show": DOOR,
         "set": {"guard": {"state": "stop"}},
         "code": {"title": "InvarianceDemo.kt", "lines": [
             "interface Fruit { val name: String }",
             "data class Apple(...) : Fruit",
             "data class Lemon(...) : Fruit",
             "val apples: MutableList<Apple> =",
             "    mutableListOf(Apple(\"Gala\"))",
             "val view: MutableList<Fruit> = apples",
             "// expected 'MutableList<Fruit>',",
             "// actual 'MutableList<Apple>'"]},
         "beats": [
             B("In the code, Apple and Lemon implement the interface `Fruit`.",
               "In the code, Apple and Lemon implement the interface Fruit.", mark=["crate", "lemons"], line=[0, 1, 2]),
             B("Suppose that `view` compiles. Then `view` and `apples` are two names for one list: one crate with two labels.",
               "Suppose that view compiles. Then view and apples are two names for one list: one crate with two labels.",
               mark=["crate"], line=[3, 5]),
             B("So the two compilers refuse the line. Kotlin printed: expected a mutable list of `Fruit`, actual a mutable list of `Apple`.",
               "So the two compilers refuse the line. Kotlin printed: expected a mutable list of Fruit, actual a mutable list of Apple.",
               mark=["guard"], line=[5, 6, 7]),
             B("This rule is invariance. A mutable list of `A` is a subtype of a mutable list of `B` only when `A` and `B` are the same.",
               "This rule is invariance. A mutable list of A is a subtype of a mutable list of B only when A and B are the same.",
               mark=["guard"], notes=[["low", "invariance", "sand"]]),
             B("The title of the lesson is the same story with the widest types: `String` for `Apple`, and `Object` for `Fruit`.",
               "The title of the lesson is the same story with the widest types: String for Apple, and Object for Fruit.",
               mark=["crate"], notes=[["low", "invariance", "sand"], ["right", "List<Object> anything = varieties", "danger"]]),
             B("Then the lemon is the number forty-two in a list of strings. Javac said: cannot be converted.",
               "Then the lemon is the number forty-two in a list of strings. Java C said: cannot be converted.",
               mark=["guard"], notes=[["low", "invariance", "sand"], ["right", "List<Object> anything = varieties", "danger"]]),
         ]},
        {"part": 1, "title": "The arrow between items does not reach the lists",
         "chips": ["`Apple` is a `Fruit`", "No arrow between the lists", "Invariance"],
         "show": DOOR,
         "flat": {"svg": ARROWS},
         "beats": [
             B("Here are the types as boxes. `Apple` and `Lemon` implement `Fruit`, so each one has an arrow to it.",
               "Here are the types as boxes. Apple and Lemon implement Fruit, so each one has an arrow to it.",
               hi=["fruit", "apple", "lemon", "af", "lef"], n=1),
             B("Now the two mutable lists. Look for an arrow between them: there is none.",
               hi=["mf", "ma"], n=1),
             B("The arrow from `Apple` to `Fruit` does not carry over to the lists. A Java `List` follows the same rule.",
               "The arrow from Apple to Fruit does not carry over to the lists. A Java List follows the same rule.",
               hi=["af", "mf", "ma"], n=1),
             B("When a call does not compile for this reason, ask what the function does with the list.",
               hi=["mf"], n=1),
         ]},
        # ---- part 2: the unchecked cast
        {"part": 2, "title": "A second label with glue, and a lemon that nobody sees",
         "chips": ["`apples as MutableList<Fruit>`", "Only a warning", "The add is silent"],
         "show": DOOR,
         "set": {"guard": {"state": "stop"}},
         "beats": [
             B("Minnie looks at the guard, and then at a pot of glue.", mark=["minnie"]),
             B("She glues fruit over your label. The guard frowns, but he lets it through with a warning.",
               mark=["crate", "guard"], set={"crate": {"label": "fruit", "tone": "green"}, "guard": {"state": "open"}}),
             B("The lemon goes in. No bell, no noise, nothing.",
               mark=["crate"], set={"crate": {"goods": ["apple", "apple", "lemon"]}}, move=[["ec", "kill", 0]]),
             B("In the evening, the light is off. Lloyd puts his hand into his crate, as each day, and he bites.",
               mark=["lloyd"], set={"crate": {"label": "apples", "tone": "red"}}, move=[["cl", "kill", 0]],
               notes=[["right", "a lemon, in the apples", "danger"]]),
             B("In the code, the glue is an unchecked cast: a cast that the JVM cannot check completely.",
               mark=["crate"], notes=[["left", "the glue: an unchecked cast", "plain"]]),
             B("The JVM cannot check it, because a list does not keep its type argument at run time.",
               mark=["crate"], notes=[["left", "the glue: an unchecked cast", "plain"]]),
         ]},
        {"part": 2, "title": "The add passes, and the read fails",
         "chips": ["`one crate, two labels: true`", "`2 items, nothing failed yet`", "`ClassCastException` at the read"],
         "show": DOOR,
         "set": {"crate": {"goods": ["apple", "apple", "lemon"]}},
         "code": {"title": "InvarianceDemo.kt", "lines": [
             "val anyFruit = apples as MutableList<Fruit>",
             "anyFruit.add(Lemon(\"Eureka\"))",
             "val second: Apple = apples[1]",
             "",
             "one crate, two labels: true",
             "the apple crate holds 2 items,",
             "  and nothing failed yet",
             "ClassCastException: ... Lemon cannot be"]},
         "beats": [
             B("Kotlin writes the cast with `as`. The compiler only warned: unchecked cast.",
               "Kotlin writes the cast with as. The compiler only warned: unchecked cast.",
               mark=["guard"], line=[0]),
             B("Then the demo added a lemon, Eureka, and read the second item as an apple.",
               mark=["minnie", "crate"], line=[1, 2], move=[["ec", "kill", 0]]),
             B("First, the demo printed: one crate, two labels, true. Two names, and one list.",
               mark=["crate"], line=[4]),
             B("Second: the crate holds two items, and nothing failed yet. At run time, the list does not know that it is for apples.",
               mark=["crate"], line=[5, 6]),
             B("Third: a `ClassCastException` at the read. A lemon cannot be cast to an apple.",
               "Third: a class cast exception at the read. A lemon cannot be cast to an apple.",
               mark=["lloyd"], line=[7], move=[["cl", "kill", 0]]),
             B("The read line has no cast in the source. The compiler put a cast to `Apple` there.",
               "The read line has no cast in the source. The compiler put a cast to Apple there.",
               mark=["lloyd"], line=[2]),
             B("So the cast did not fix the error. It moved the failure to a later read, far from the add.",
               mark=["crate"], notes=[["low", "the failure moved to the read", "danger"]]),
         ]},
        # ---- part 3: the Java array
        {"part": 3, "title": "A steel box rings when a lemon comes",
         "chips": ["An array keeps its type", "Java: `Apple[]` is a `Fruit[]`", "Covariant"],
         "show": DOOR,
         "set": {"crate": {"steel": True, "goods": ["apple", "apple"]}},
         "beats": [
             B("Can a crate notice the lemon itself? Some old boxes can.", mark=["crate"]),
             B("They are steel, and each one knows what it was made for.", mark=["crate"]),
             B("The guard lets you lend it as a box of fruit.", mark=["guard"], move=[["gc", "ping", 0]]),
             B("Minnie drops the lemon in, and the box rings and throws it back.",
               mark=["crate", "minnie"], set={"crate": {"bell": True}}, move=[["ec", "kill", 0]]),
             B("That is better, because Lloyd is safe. But it rings in front of the customers.",
               mark=["lloyd", "crate"]),
             B("In the code, the steel box is a Java array. In Java, an array of `Apple` is an array of `Fruit`.",
               "In the code, the steel box is a Java array. In Java, an array of Apple is an array of Fruit.",
               mark=["crate"], notes=[["left", "Apple[] is a Fruit[]", "plain"]]),
             B("A container whose subtype arrow follows its element type is covariant.", mark=["guard"],
               notes=[["left", "Apple[] is a Fruit[]", "plain"], ["low", "covariant", "sand"]]),
         ]},
        {"part": 3, "title": "The JVM checks each store into an array",
         "chips": ["`ArrayStoreException`", "The crate keeps its apple", "Kotlin arrays are invariant"],
         "show": DOOR,
         "set": {"crate": {"steel": True, "bell": True, "goods": ["apple", "apple"]}},
         "code": {"title": "ArrayStoreDemo.java", "lines": [
             "Apple[] crate = { new Apple(\"Gala\"),",
             "                  new Apple(\"Fuji\") };",
             "Fruit[] anyFruit = crate;      // compiles",
             "anyFruit[0] = new Lemon(\"Eureka\");",
             "",
             "ArrayStoreException: ...$Lemon",
             "crate[0] is still Gala"]},
         "beats": [
             B("In Java, the assignment compiles, and the store of the lemon compiles too.",
               mark=["guard"], line=[2, 3]),
             B("The substitution test says that this is not safe, so Java pays at run time.", mark=["guard"], line=[3]),
             B("An array keeps its element type. The JVM checks each store into an array of objects against that type.",
               mark=["crate"], line=[3]),
             B("The demo printed an `ArrayStoreException`, and then: crate zero is still Gala.",
               "The demo printed an array store exception, and then: crate zero is still Gala.",
               mark=["crate"], line=[5, 6]),
             B("Why do lists not work this way? A list does not keep its type argument, so no late check is possible.",
               mark=["crate"]),
             B("So for a list, the compiler must say no.", mark=["guard"], set={"guard": {"state": "stop"}}),
             B("Kotlin makes arrays invariant too. An array of `Fruit` from an array of `Apple` stopped the build.",
               "Kotlin makes arrays invariant too. An array of Fruit from an array of Apple stopped the build.",
               mark=["guard"], notes=[["left", "expected 'Array<Fruit>'", "danger"]]),
         ]},
        # ---- part 4: the read-only List
        {"part": 4, "title": "Behind glass, a case of apples is a case of fruit",
         "chips": ["Look, and do not add", "A read-only `List`", "Each item is a fruit"],
         "show": ["minnie", "crate", "case", "lloyd", "lemons"],
         "beats": [
             B("Look at the lemon again. The look into the crate did no harm, but the hand that put something in did harm.",
               mark=["crate"]),
             B("So you put the apples in a glass case. Everybody can look, and nobody can add.",
               mark=["case"], move=[["cg", "req", 0]]),
             B("Now write fruit on the case. Each item in it is a fruit, so the label is true for as long as you like.",
               mark=["case"]),
             B("Minnie looks at the fruit, and her lemon stays outside.", mark=["minnie", "lemons"],
               move=[["ec", "kill", 0]]),
             B("In the code, the glass case is the read-only `List` of Kotlin. It has no `add` and no `set`.",
               "In the code, the glass case is the read-only List of Kotlin. It has no add and no set.",
               mark=["case"], notes=[["right", "List: no add, no set", "mint"]]),
         ]},
        {"part": 4, "title": "A mutable list of apples passes as a List<Fruit>",
         "chips": ["`val display: List<Fruit> = crate`", "No cast", "Four lines stop the build"],
         "show": ["minnie", "crate", "case", "lloyd", "lemons"],
         "code": {"title": "ReadOnlyListDemo.kt", "lines": [
             "val crate: MutableList<Apple> = ...",
             "val display: List<Fruit> = crate // ok",
             "",
             "// val anyCrate: MutableList<Fruit> = crate",
             "// val anys: Array<Any> = weights",
             "// display.add(Lemon(\"Eureka\"))",
             "// val back: List<Apple> = display",
             "as List<Fruit>: [Apple(name=Gala)]"]},
         "beats": [
             B("Run the substitution test on a list of `Fruit`. A caller can read an item as a fruit, ask the size, and loop.",
               "Run the substitution test on a list of Fruit. A caller can read an item as a fruit, ask the size, and loop.",
               mark=["case"], line=[1]),
             B("No allowed use goes wrong. So the mutable list of apples passed as a list of `Fruit`, with no cast.",
               "No allowed use goes wrong. So the mutable list of apples passed as a list of Fruit, with no cast.",
               mark=["case"], line=[1, 7]),
             B("Make a guess: which of the four lines below compile? None of them.", mark=["guard"], line=[3, 4, 5, 6]),
             B("The mutable list is invariant, and a Kotlin array is invariant.", mark=["guard"], line=[3, 4]),
             B("The read-only list has no `add`: unresolved reference add.",
               "The read-only list has no add: unresolved reference add.", mark=["case"], line=[5]),
             B("And the arrow points one way: a list of `Fruit` is not a list of `Apple`.",
               "And the arrow points one way: a list of Fruit is not a list of Apple.", mark=["case"], line=[6]),
         ]},
        {"part": 4, "title": "A type that only gives values out is covariant",
         "chips": ["`List<out E>`", "The arrow follows the item", "`MutableList` stays invariant"],
         "show": ["minnie", "crate", "case", "lloyd", "lemons"],
         "flat": {"svg": ARROWS},
         "beats": [
             B("Back to the boxes of the types. The two mutable lists still have no arrow.", hi=["mf", "ma"], n=1),
             B("Now add the two read-only lists.", hi=["lf", "la"], n=2),
             B("A list of `Apple` has an arrow to a list of `Fruit`, in the same direction as `Apple` to `Fruit`.",
               "A list of Apple has an arrow to a list of Fruit, in the same direction as Apple to Fruit.",
               hi=["la", "lf", "lal", "apple", "fruit", "af"], n=2),
             B("This is covariance: a type that only gives values out can follow the arrow of its element type.",
               hi=["lal"], n=2),
             B("Kotlin declares the interface as a `List` of `out E`. The word `out` is that promise.",
               "Kotlin declares the interface as a List of out E. The word out is that promise.",
               hi=["lal", "lf"], n=2),
         ]},
        {"part": 4, "title": "Java writes the glass case at each use",
         "chips": ["`List<? extends Fruit>`", "`CAP#1` refuses the lemon", "`Object[] anys` compiles"],
         "show": ["minnie", "crate", "case", "lloyd", "lemons"],
         "code": {"title": "ReadOnlyListDemo.java", "lines": [
             "List<Apple> crate = new ArrayList<>(...);",
             "List<? extends Fruit> display = crate;",
             "",
             "display.add(new Lemon(\"Eureka\"));",
             "// Lemon cannot be converted to CAP#1",
             "",
             "Integer[] weights = { 180, 150 };",
             "Object[] anys = weights;   // compiles"]},
         "beats": [
             B("Java has no read-only list type. So it uses a wildcard: a question mark in the angle brackets.",
               mark=["case"], line=[1]),
             B("A list of question mark extends `Fruit` is a list of some subtype of `Fruit`.",
               "A list of question mark extends Fruit is a list of some subtype of Fruit.", mark=["case"], line=[1]),
             B("Minnie tries the lemon again. Javac said: `Lemon` cannot be converted to cap one.",
               "Minnie tries the lemon again. Java C said: Lemon cannot be converted to cap one.",
               mark=["minnie", "guard"], set={"guard": {"state": "stop"}}, move=[["ec", "kill", 0]], line=[3, 4]),
             B("Cap one is the name of javac for the type behind the question mark.",
               "Cap one is the name of Java C for the type behind the question mark.", mark=["case"], line=[4]),
             B("One Java line differs from Kotlin. An array of `Integer` passes as an array of `Object`, because a Java array is covariant.",
               "One Java line differs from Kotlin. An array of Integer passes as an array of Object, because a Java array is covariant.",
               mark=["crate"], line=[6, 7]),
         ]},
        # ---- the return
        {"part": 4, "title": "Lloyd eats his apple with closed eyes",
         "chips": ["Read only: `List<Fruit>`", "Add: `MutableList<Fruit>`", "No cast"],
         "show": ["minnie", "crate", "case", "lloyd", "lemons"],
         "beats": [
             B("Back in the storeroom. Minnie looks at the fruit in the glass case, and adds nothing.",
               mark=["minnie", "case"], move=[["cg", "req", 0]]),
             B("Lloyd takes from his crate of apples, and he eats his apple with closed eyes.",
               mark=["lloyd"], move=[["cl", "req", 0]]),
             B("In your code, look for each function that takes a crate, and only looks.",
               mark=["case"], notes=[["left", "only looks? List<Fruit>", "sand"]]),
             B("Give it a read-only list of `Fruit`. A function that adds needs a list of `Fruit` from the start.",
               "Give it a read-only list of Fruit. A function that adds needs a list of Fruit from the start.",
               mark=["crate"], notes=[["left", "only looks? List<Fruit>", "sand"], ["left", "adds? MutableList<Fruit>", "sand"]]),
             B("And look for each cast that glues a second label on a list. It only moves the failure to a later read.",
               mark=["crate"], notes=[["left", "only looks? List<Fruit>", "sand"], ["left", "adds? MutableList<Fruit>", "sand"],
                                      ["right", "a cast on a list?", "danger"]]),
         ]},
    ],
}

for st in STORY["steps"]:
    c = st.get("code")
    if c:
        assert len(c["lines"]) <= 8 and all(len(l) <= 44 for l in c["lines"]), (st["title"], [l for l in c["lines"] if len(l) > 44])

out = ROOT / "content/story/gen-03.json"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
print("wrote", out.relative_to(ROOT))
