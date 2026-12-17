#!/usr/bin/env python3
"""The story video of gen-07, "Star projection: when you don't know the type": writes content/story/gen-07.json
(rules: brief/STORY.md).

The plan:
- The place: the cellar of a fruit shop. At night, a pipe broke, and in the morning the labels of the crates lie on
  the floor. A guard stands at the door, a drawer for odds and ends is at the back, and an old box with no label
  stands behind the stairs.
- The people: Oswald (he tidies the cellar) and Celia (she waits upstairs for apples for a birthday pie). The guard is
  the compiler; the lost label is the star.
- The stake: Celia needs only apples for the pie. A wrong thing in the crate goes into the pie.
- The steps of the idea: List<*> is a list of one type that you do not know; the declaration decides what a star
  allows; MutableList<Any?> takes each value and MutableList<*> takes none; a raw type turns the check off; check the
  list with a star, and then check each element (the five parts of the lesson, in order).
- The first fix that fails: write any on the crate (MutableList<Any?>). That type refuses the list of names, and it
  promises a crate for each thing, which the crate is not.
- The turn: a star. Take out, count and empty; put nothing in. At the border, give a raw list from Java a star.
- The real thing: StarListDemo, StarRulesDemo, StarVsAnyDemo, RawListDemo and IsCheckDemo, with their output and the
  messages of the compilers; a UML class diagram of the subtype arrows of MutableList<*>.
- The cost or the limit: a star does not stop a change of the list (clear, removeAt); a read gives only Any?; a raw
  type from Java walks past the guard; one element says nothing about the type of the list.
- The return: the pie is warm, and there is no metal in it. In your code, look for each list that lost its label:
  write *, not Any?, and not a raw type; check each element.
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


DRAWER = ["oswald", "crate", "guard", "celia", "drawer"]
OLD = ["oswald", "crate", "guard", "celia", "old"]
NOLABEL = {"label": "", "tone": "white", "goods": ["apple", "apple", "apple"]}

STAR = uml(
    [{"id": "star", "name": "MutableList<*>", "x": 400, "y": 55, "methods": ["size: Int", "clear()", "add: closed"]},
     {"id": "str", "name": "MutableList<String>", "x": 160, "y": 300, "methods": ["add(element: String)"]},
     {"id": "any", "name": "MutableList<Any?>", "x": 640, "y": 300, "methods": ["add(element: Any?)"]}],
    [{"id": "s1", "from": "str", "to": "star", "kind": "extends"},
     {"id": "s2", "from": "any", "to": "star", "kind": "extends"}],
    label="A UML class diagram: MutableList<String> and MutableList<Any?> are subtypes of MutableList<*>, and they "
          "have no arrow between them.")

STORY = {
    "slug": "gen-07", "lesson": "gen-07", "section": 0,
    "title": "A crate that lost its label: the star says one type, and I do not know which",
    "chapter": "Step",
    "plan": [l.strip("- ") for l in __doc__.split("The plan:")[1].strip().splitlines() if l.startswith("- ")],
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric cellar. A crate with no label stands in the middle. Oswald tidies at the left, Celia waits for "
           "apples at the right, a guard stands at the door, and a drawer for odds and ends is at the back.",
    "legend": [["a thing comes out", "req"], ["a wrong thing goes in", "kill"], ["a question", "ping"]],
    "view": {"wide": [-350, -206, 700, 424], "phone": [-170, -220, 340, 442]},
    "slots": {
        "left": {"wide": [-196, -186], "phone": [0, -202]},
        "right": {"wide": [196, -186], "phone": [0, -171]},
        "low": {"wide": [0, 196], "phone": [0, 206]},
    },
    "things": {
        "oswald": {"kind": "Person", "at": [-13, 0], "name": "Oswald",
                   "opts": {"shirt": "yellow", "skin": "light", "hair": "#8a8f99", "glasses": True, "face": "right"}},
        "crate": {"kind": "FruitCrate", "at": [0, 0], "name": "Crate", "opts": dict(NOLABEL)},
        "guard": {"kind": "SignDoor", "at": [0, 13], "name": "Door guard", "tag": "over", "opts": {"signs": ["label?"]}},
        "celia": {"kind": "Person", "at": [13, 0], "name": "Celia",
                  "opts": {"shirt": "violet", "skin": "mid", "hair": "#2a211b", "bun": True, "face": "left"}},
        "drawer": {"kind": "FruitCrate", "at": [0, -13], "name": "Odds and ends",
                   "opts": {"label": "any", "tone": "blue", "goods": ["hammer", "note", "stone"]}},
        "old": {"kind": "FruitCrate", "at": [0, -13], "name": "Old box", "opts": {"old": True, "goods": ["hammer"]}},
    },
    "links": {
        "oc": ["oswald", "crate"], "cc": ["crate", "celia"], "gc": ["guard", "crate", {"variant": "dashed"}],
        "dc": ["drawer", "crate", {"variant": "dashed"}], "bc": ["old", "crate", {"variant": "dashed"}],
    },
    "steps": [
        # ---- part 0: List<*>
        {"part": 0, "title": "The label is gone: take out, put nothing in",
         "chips": ["Apples for a pie", "One kind, nobody knows which", "Count, empty, take out"],
         "show": DRAWER,
         "beats": [
             B("This is the cellar of a fruit shop. At night, a pipe broke, and in the morning the labels lie on the floor.",
               mark=["crate"]),
             B("Upstairs, Celia waits for apples for a birthday pie.", mark=["celia"], move=[["cc", "ping", 0]]),
             B("Oswald tidies the cellar. All the things in this crate are of one kind, but nobody can read which kind.",
               mark=["oswald", "crate"]),
             B("What can he still do? He can take one thing out and look at it, count the things, or empty the crate.",
               mark=["oswald"], move=[["oc", "req", 0, "back"]]),
             B("But he must not put anything in, because it can be the wrong kind.", mark=["crate"],
               notes=[["right", "nothing goes in", "danger"]]),
             B("In the code, the lost label is a star. It says: one type, and I do not know which.", mark=["crate"],
               notes=[["left", "the lost label: *", "sand"]]),
         ]},
        {"part": 0, "title": "A star projection reads, counts and empties",
         "chips": ["`fun printAll(items: List<*>)`", "`fun empty(crate: MutableList<*>)`", "Java: `List<?>`"],
         "show": DRAWER,
         "code": {"title": "StarListDemo.kt", "lines": [
             "fun printAll(items: List<*>) {",
             "    for (item in items) println(item)",
             "}                     // item is an Any?",
             "fun empty(crate: MutableList<*>): Int {",
             "    val n = crate.size",
             "    crate.clear()",
             "    return n",
             "}"]},
         "beats": [
             B("The star in a type is a star projection. Java writes an unbounded wildcard: a list of question mark.",
               mark=["crate"], line=[0], notes=[["left", "Java: List<?>", "plain"]]),
             B("`printAll` does not use the element type. A read gives an `Any?`, and that is all the compiler knows.",
               "Print all does not use the element type. A read gives an Any, with a question mark, and that is all the compiler knows.",
               mark=["oswald"], line=[0, 1, 2], move=[["oc", "req", 0, "back"]]),
             B("`empty` counts the items and clears the crate. `clear` takes no element, so the star allows it.",
               "Empty counts the items and clears the crate. Clear takes no element, so the star allows it.",
               mark=["crate"], line=[3, 4, 5, 6]),
             B("The demo printed: first is Gala, emptied two names and three weights.",
               mark=["crate"], set={"crate": {"goods": []}}, line=[5],
               notes=[["right", "emptied 2 names and 3 weights", "mint"]]),
             B("So one function took a list of names and a list of weights.", mark=["crate"], line=[3]),
         ]},
        {"part": 0, "title": "Nothing goes in, not even null",
         "chips": ["`unlabeled.add(\"Eureka\")` fails", "`CapturedType(*)`", "Java takes `null`"],
         "show": DRAWER,
         "code": {"title": "StarListDemo.kt", "lines": [
             "val unlabeled: MutableList<*> = weights",
             "unlabeled.add(\"Eureka\")         // 1",
             "// star projection which prohibits",
             "// the use of 'fun add(element: E)'",
             "unlabeled.add(null)             // 2",
             "// Null cannot be a value of a",
             "// non-null type 'CapturedType(*)'"]},
         "beats": [
             B("`unlabeled` is a mutable list with a star. The list behind it can be a list of weights.",
               "Unlabeled is a mutable list with a star. The list behind it can be a list of weights.",
               mark=["crate"], line=[0]),
             B("Wrong line one adds Eureka. The build stopped: the star projection prohibits the use of `add`.",
               "Wrong line one adds Eureka. The build stopped: the star projection prohibits the use of add.",
               mark=["guard"], set={"guard": {"state": "stop"}}, line=[1, 2, 3], move=[["oc", "kill", 0]]),
             B("Kotlin also refuses null, because the unknown type can be a type without null.",
               mark=["guard"], line=[4]),
             B("The message says captured type of star: the name of the compiler for the one real element type of this list.",
               mark=["crate"], line=[5, 6]),
             B("Java is different here. With a list of question mark, an add of null compiled, and the twin printed it.",
               mark=["crate"], notes=[["right", "Java: after add(null): [null]", "plain"]]),
             B("A call with no element in its parameters stays open: `size`, `removeAt` and `clear`. The star does not stop a change of the list.",
               "A call with no element in its parameters stays open: size, remove at and clear. The star does not stop a change of the list.",
               mark=["oswald"]),
         ]},
        # ---- part 1: the declaration decides
        {"part": 1, "title": "No label, but the shape still tells you something",
         "chips": ["A machine gives fruit", "A bin takes nothing", "A box: the two"],
         "show": DRAWER,
         "beats": [
             B("Does Oswald know nothing at all? He can look at what kind of thing lost its label.", mark=["oswald"]),
             B("A fruit machine with no label still gives fruit. It cannot give a shoe.", mark=["crate"],
               notes=[["left", "a machine: fruit comes out", "mint"]]),
             B("A bin with no label is worse. It can be for apples or for glass, so you can drop nothing into it.",
               mark=["crate"], notes=[["left", "a machine: fruit comes out", "mint"], ["left", "a bin: nothing goes in", "danger"]]),
             B("And a crate does the two: you take out a thing, and nothing goes in.", mark=["crate"]),
             B("In the code, the declaration of the type decides what its star allows.", mark=["guard"]),
         ]},
        {"part": 1, "title": "A star keeps the bound for a read",
         "chips": ["`Dispenser<out T : Fruit>`", "`Bin<in T>`", "`Box<T>`"],
         "show": DRAWER,
         "code": {"title": "StarRulesDemo.kt", "lines": [
             "interface Dispenser<out T : Fruit> {",
             "    fun next(): T }",
             "interface Bin<in T> { fun drop(item: T) }",
             "class Box<T>(var item: T)",
             "fun peek(dispenser: Dispenser<*>): Fruit",
             "fun peek(box: Box<*>): Any? = box.item",
             "",
             "peek(dispenser) = Gala, peek(box) = 180"]},
         "beats": [
             B("Three types of the shop have three declarations. A dispenser gives fruit, a bin takes things, and a box does the two.",
               mark=["crate"], line=[0, 1, 2, 3]),
             B("A dispenser with a star can be a dispenser of apples or of lemons. Each one gives a `Fruit`, because the bound says so.",
               "A dispenser with a star can be a dispenser of apples or of lemons. Each one gives a Fruit, because the bound says so.",
               mark=["oswald"], line=[0, 4]),
             B("So a read through the star gives the bound: `peek` of a dispenser returns a `Fruit`.",
               "So a read through the star gives the bound: peek of a dispenser returns a Fruit.",
               mark=["oswald"], line=[4], move=[["oc", "req", 0, "back"]]),
             B("A box has no bound, so a read through its star gives an `Any?`.",
               "A box has no bound, so a read through its star gives an Any, with a question mark.",
               mark=["crate"], line=[5]),
             B("The demo printed: peek of the dispenser is Gala, and peek of the box is one hundred eighty.",
               mark=["crate"], line=[7]),
         ]},
        {"part": 1, "title": "A star takes Nothing for a write",
         "chips": ["`Bin<*>` is `Bin<in Nothing>`", "`Nothing` has no values", "Java keeps the bound too"],
         "show": DRAWER,
         "flat": {"code": {"title": "StarRulesDemo.kt: what each star means", "lines": [
             "Dispenser<*>  is  Dispenser<out Fruit>   // the bound",
             "Bin<*>        is  Bin<in Nothing>",
             "Box<*>        reads Any?, and writes Nothing",
             "",
             "someBin.drop(Apple(\"Fuji\", 150))     // 1",
             "//  star projection which prohibits the use of drop",
             "someBox.item = 150                    // 2",
             "//  actual type is 'Int', but 'Nothing' was expected",
             "val a: Apple = peek(apples)           // 3",
             "//  expected 'Apple', actual 'Fruit'",
             "",
             "// Java: Fruit peek(Dispenser<?> dispenser) compiles",
             "//       someBin.drop(null) printed: compost: null"]}},
         "beats": [
             B("A bin with a star can be a bin of `Fruit`, of `Apple` or of `String`. No value fits all of them.",
               "A bin with a star can be a bin of Fruit, of Apple or of String. No value fits all of them.", line=[1]),
             B("So a bin with a star is a bin of `in Nothing`. `Nothing` is the Kotlin type that has no values.",
               "So a bin with a star is a bin of in Nothing. Nothing is the Kotlin type that has no values.", line=[1]),
             B("Wrong line one drops a Fuji into the bin. The star projection prohibits the use of `drop`.",
               "Wrong line one drops a Fuji into the bin. The star projection prohibits the use of drop.", line=[4, 5]),
             B("A box with a star is the two at one time. A read gives `Any?`, and a write takes `Nothing`.",
               "A box with a star is the two at one time. A read gives a nullable Any, and a write takes Nothing.",
               line=[2]),
             B("The word `Nothing` appears in a message. Wrong line two stopped: but `Nothing` was expected.",
               "The word Nothing appears in a message. Wrong line two stopped: but Nothing was expected.", line=[6, 7]),
             B("The bound has a limit too. Line three wants an `Apple`, and the star gives only a `Fruit`.",
               "The bound has a limit too. Line three wants an Apple, and the star gives only a Fruit.", line=[8, 9]),
             B("In Java, the question mark also keeps the bound. A drop of null compiled, and printed: compost, null.",
               line=[11, 12]),
         ]},
        # ---- part 2: Any? or *
        {"part": 2, "title": "Anything can go in is not the same as nobody knows",
         "chips": ["A drawer for each thing", "A crate for one thing", "Write any on the crate?"],
         "show": DRAWER,
         "beats": [
             B("Oswald says: no label, so it is for anything. He wants to write any on the crate, as on the drawer for odds and ends.",
               mark=["oswald", "drawer"]),
             B("Stop! The drawer is made for each thing: a hammer, a paper, a stone.", mark=["drawer"],
               move=[["dc", "ping", 0]]),
             B("The crate was made for one thing, and Celia still counts on it. You only do not know which thing.",
               mark=["crate", "celia"]),
             B("In the code, the drawer is a mutable list of `Any?`. The crate with no label is a mutable list of star.",
               "In the code, the drawer is a mutable list of Any, with a question mark. The crate with no label is a mutable list of star.",
               mark=["drawer", "crate"], notes=[["left", "the drawer: MutableList<Any?>", "plain"],
                                                ["left", "the crate: MutableList<*>", "plain"]]),
             B("The two types look the same, and they are opposites.", mark=["guard"]),
         ]},
        {"part": 2, "title": "MutableList<Any?> takes each value, and refuses names",
         "chips": ["`addPriceTag(list: MutableList<Any?>)`", "`countItems(list: MutableList<*>)`", "The most open is the most strict"],
         "show": DRAWER,
         "code": {"title": "StarVsAnyDemo.kt", "lines": [
             "fun addPriceTag(list: MutableList<Any?>) {",
             "    list.add(\"price tag\")",
             "}",
             "fun countItems(list: MutableList<*>): Int",
             "    = list.size",
             "drawer = [pencil, 3, null, price tag]",
             "countItems(varieties) = 1, ... = 4",
             "addPriceTag(varieties)    // error"]},
         "beats": [
             B("`addPriceTag` puts a `String` in. So it needs a list that takes each value.",
               "Add price tag puts a String in. So it needs a list that takes each value.",
               mark=["drawer"], line=[0, 1], move=[["dc", "req", 0]]),
             B("The demo gave it the drawer, and printed: pencil, three, null, price tag.", mark=["drawer"], line=[5]),
             B("`countItems` only counts, so it takes a mutable list of star. It counted the names and the drawer.",
               "Count items only counts, so it takes a mutable list of star. It counted the names and the drawer.",
               mark=["crate"], line=[3, 4, 6]),
             B("Make a guess: does the list of names go into `addPriceTag`?",
               "Make a guess: does the list of names go into add price tag?", mark=["guard"], line=[7]),
             B("No. The build stopped: a mutable list of `Any?` was expected.",
               "No. The build stopped: a mutable list of Any, with a question mark, was expected.",
               mark=["guard"], set={"guard": {"state": "stop"}}, line=[7],
               notes=[["right", "'MutableList<Any?>' expected", "danger"]]),
             B("`MutableList` is invariant, and `Any?` is one exact type argument. So the type that sounds the most open is the most strict.",
               "MutableList is invariant, and Any, with a question mark, is one exact type argument. So the type that sounds the most open is the most strict.",
               mark=["guard"]),
         ]},
        {"part": 2, "title": "Each mutable list is a MutableList<*>",
         "chips": ["`String` and `Any?` lists: no arrow", "Both under the star", "`List`: no difference"],
         "show": DRAWER,
         "flat": {"svg": STAR},
         "beats": [
             B("Here are the types. A mutable list of `String` and a mutable list of `Any?` have no arrow between them.",
               "Here are the types. A mutable list of String and a mutable list of Any, with a question mark, have no arrow between them.",
               hi=["str", "any"]),
             B("The two are subtypes of the mutable list of star. That is why `countItems` takes each of them.",
               "The two are subtypes of the mutable list of star. That is why count items takes each of them.",
               hi=["star", "s1", "s2"]),
             B("Can a star fix the call of `addPriceTag`? No: the call compiles, and then the `add` in the function stops the build.",
               "Can a star fix the call of add price tag? No: the call compiles, and then the add in the function stops the build.",
               hi=["star"]),
             B("For the read-only `List`, the difference is gone. Its declaration has `out`, so the two accept the same lists.",
               "For the read-only List, the difference is gone. Its declaration has out, so the two accept the same lists.",
               hi=["s1", "s2"]),
         ]},
        # ---- part 3: raw types
        {"part": 3, "title": "The old box has no guard, and a hammer goes to the pie",
         "chips": ["An old box from Java", "Do not check", "The error at the read"],
         "show": OLD,
         "set": {"crate": {"label": "names", "tone": "green", "goods": ["apple"]}},
         "beats": [
             B("Behind the stairs is an old box. It never had a label, and the guard does not look at it.",
               mark=["old", "guard"]),
             B("Somebody empties it into a good crate, with a hammer in it. Nobody hears it.",
               mark=["old", "crate"], set={"crate": {"goods": ["apple", "hammer"]}}, move=[["bc", "kill", 0]]),
             B("Celia reaches into the crate for her second apple. It is very hard.",
               mark=["celia"], move=[["cc", "kill", 0]], notes=[["right", "a hammer, not an apple", "danger"]]),
             B("In the code, the old box is a raw type: a generic type with no type argument.", mark=["old"],
               notes=[["left", "a raw type: List", "plain"]]),
             B("A list of question mark says: one type that I do not know. A raw `List` says: do not check.",
               "A list of question mark says: one type that I do not know. A raw List says: do not check.",
               mark=["guard"], notes=[["left", "a raw type: List", "plain"], ["left", "List<?>: I do not know", "sand"]]),
         ]},
        {"part": 3, "title": "A raw list puts 42 into a list of names",
         "chips": ["`static void addRaw(List list)`", "`varieties = [Gala, 42]`", "Java `List<?>` stops it"],
         "show": OLD,
         "set": {"crate": {"label": "names", "tone": "green", "goods": ["apple", "hammer"]}},
         "code": {"title": "RawListDemo", "lines": [
             "// Java",
             "static void addRaw(List list) {",
             "    list.add(42); }",
             "// Kotlin",
             "RawListDemoJava.addRaw(varieties)",
             "varieties = [Gala, 42]",
             "ClassCastException: class java.lang.",
             "  Integer cannot be cast to ... String"]},
         "beats": [
             B("The Java method `addRaw` takes a raw `List`, and it puts forty-two in.",
               "The Java method add raw takes a raw List, and it puts forty-two in.", mark=["old"], line=[1, 2]),
             B("The call with the list of names compiled in the two languages. The demo printed: Gala, forty-two.",
               mark=["crate"], line=[4, 5], move=[["bc", "kill", 0]]),
             B("The error came at the read of the second item as a `String`, and not in `addRaw`, where the mistake is.",
               "The error came at the read of the second item as a String, and not in add raw, where the mistake is.",
               mark=["celia"], line=[6, 7], move=[["cc", "kill", 0]]),
             B("With a list of question mark in Java, the same add stopped the build: int cannot be converted to cap one.",
               mark=["guard"], set={"guard": {"state": "stop"}}, notes=[["right", "int cannot be converted to CAP#1", "mint"]]),
         ]},
        {"part": 3, "title": "Kotlin has no raw type, but one can come from Java",
         "chips": ["`val raw: List` fails", "A range of types", "A star at the border"],
         "show": OLD,
         "set": {"crate": {"label": "names", "tone": "green", "goods": ["apple"]}},
         "code": {"title": "RawListDemo.kt", "lines": [
             "val raw: List = varieties         // 1",
             "// One type argument expected",
             "val box = RawListDemoJava.rawBox()",
             "box.add(42)            // compiles!",
             "// (MutableList<Any?>..List<*>?)",
             "",
             "val box: MutableList<*> =",
             "    RawListDemoJava.rawBox()  // add: error"]},
         "beats": [
             B("Kotlin has no raw type. A `List` with no type argument stopped: one type argument expected.",
               "Kotlin has no raw type. A List with no type argument stopped: one type argument expected.",
               mark=["guard"], line=[0, 1]),
             B("But a raw type can come from Java. `rawBox` returns a raw `List`, and an add of forty-two compiled in Kotlin.",
               "But a raw type can come from Java. Raw box returns a raw List, and an add of forty-two compiled in Kotlin.",
               mark=["old"], line=[2, 3], move=[["bc", "kill", 0]]),
             B("Why? A wrong call shows the type in its message: from a mutable list of `Any?` to a list of star.",
               "Why? A wrong call shows the type in its message: from a mutable list of nullable Any, to a list of star.",
               mark=["old"], line=[4]),
             B("Kotlin reads a raw `List` as a range of types. The first end takes each value.",
               "Kotlin reads a raw List as a range of types. The first end takes each value.", mark=["old"], line=[4]),
             B("So give such a value a type of your own at the border: a mutable list of star.",
               mark=["guard"], line=[6, 7], set={"old": {"label": ""}}),
             B("With that type, the add of forty-two stopped the build. The guard is awake again.",
               mark=["guard"], line=[7], set={"guard": {"state": "stop"}}),
         ]},
        # ---- part 4: check each element
        {"part": 4, "title": "First check the crate, then each thing in it",
         "chips": ["One look at the top?", "Take out each thing", "Keep the apples"],
         "show": OLD,
         "set": {"crate": {"label": "", "tone": "white", "goods": ["apple", "hammer", "apple"]}, "old": {"label": ""}},
         "beats": [
             B("Celia still needs apples. Can she trust the crate after one look at the top?", mark=["celia", "crate"]),
             B("Not in this cellar. One apple on top says nothing about the rest, and an empty crate shows nothing.",
               mark=["crate"]),
             B("So Oswald takes out each thing, one by one. Apple, good, hammer, away, apple, good.",
               mark=["oswald", "crate"], set={"crate": {"goods": ["apple", "apple"]}}, move=[["oc", "req", 0, "back"]]),
             B("In the code, a delivery note comes from a text file. The reader gives lists and maps with the type `Any?`.",
               "In the code, a delivery note comes from a text file. The reader gives lists and maps with the type Any, with a question mark.",
               mark=["crate"], notes=[["left", "note: Any?", "plain"]]),
             B("A person wrote a word in the place of a weight: one hundred eighty, bruised, one hundred fifty.",
               mark=["crate"], notes=[["left", "note: Any?", "plain"], ["left", "[180, \"bruised\", 150]", "danger"]]),
         ]},
        {"part": 4, "title": "Check the list with a star, then each element",
         "chips": ["`is List<Int>`: erased", "`note !is List<*>`", "`it as? Int`"],
         "show": OLD,
         "set": {"crate": {"label": "", "tone": "white", "goods": ["apple", "apple"]}, "old": {"label": ""}},
         "code": {"title": "IsCheckDemo.kt", "lines": [
             "if (weights is List<Int>)    // error",
             "// erased type 'List<Int>'",
             "fun weightsIn(note: Any?): List<Int> {",
             "  if (note !is List<*>) return emptyList()",
             "  return note.mapNotNull { it as? Int }",
             "}",
             "weights = [180, 150]",
             "sum: ClassCastException"]},
         "beats": [
             B("The direct check stopped the build: cannot check for an instance of the erased type, list of `Int`.",
               "The direct check stopped the build: cannot check for an instance of the erased type, list of Int.",
               mark=["guard"], line=[0, 1]),
             B("When the program runs, the object is an `ArrayList`, with no `Int` in its type. The JVM can check the class, and nothing more.",
               "When the program runs, the object is an ArrayList, with no Int in its type. The JVM can check the class, and nothing more.",
               mark=["crate"], line=[0]),
             B("So `weightsIn` checks in two steps. First, is the note a list of star?",
               "So weights in checks in two steps. First, is the note a list of star?", mark=["crate"], line=[3]),
             B("After that line, the compiler treats `note` as a list of star. That is a smart cast.",
               "After that line, the compiler treats note as a list of star. That is a smart cast.", mark=["guard"], line=[3]),
             B("Second, `as?` checks each element, and gives null for a value that is not an `Int`. The demo printed one hundred eighty and one hundred fifty.",
               "Second, as with a question mark checks each element, and gives null for a value that is not an Int. The demo printed one hundred eighty and one hundred fifty.",
               mark=["oswald"], line=[4, 6]),
             B("A cast of the full list, `as List<Int>`, passed with only a warning. The error came later, when `sum` read bruised as a number.",
               "A cast of the full list, as list of Int, passed with only a warning. The error came later, when sum read bruised as a number.",
               mark=["celia"], line=[7], notes=[["right", "sum: ClassCastException", "danger"]]),
             B("In Java, `instanceof` with a list of question mark gives you the variable, and each element gets its own check.",
               "In Java, instance of with a list of question mark gives you the variable, and each element gets its own check.",
               mark=["oswald"]),
         ]},
        # ---- the return
        {"part": 4, "title": "The pie is warm, with no metal in it",
         "chips": ["Do not know: `*`", "Takes each value: `Any?`", "No raw types"],
         "show": DRAWER,
         "set": {"crate": {"label": "apples", "tone": "red", "goods": ["apple", "apple", "apple"]}},
         "beats": [
             B("Back in the cellar. Oswald checked each thing, and the crate holds only apples again.",
               mark=["oswald", "crate"]),
             B("Celia takes the apples upstairs. The pie is warm, and there is no metal in it.",
               mark=["celia"], move=[["cc", "req", 0]]),
             B("In your code, look for each list that lost its label. When you do not know the type, write a star.",
               mark=["crate"], notes=[["left", "do not know? *", "sand"]]),
             B("Write `Any?` only when the function puts values of each type in.",
               "Write Any, with a question mark, only when the function puts values of each type in.",
               mark=["drawer"], notes=[["left", "do not know? *", "sand"], ["left", "each value goes in? Any?", "sand"]]),
             B("Give each raw list from Java a star at the border, and check each element before you trust it.",
               mark=["guard"], notes=[["left", "do not know? *", "sand"], ["left", "each value goes in? Any?", "sand"],
                                      ["right", "a raw List? give it *", "sand"]]),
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

out = ROOT / "content/story/gen-07.json"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
print("wrote", out.relative_to(ROOT))
