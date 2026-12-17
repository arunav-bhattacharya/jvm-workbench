#!/usr/bin/env python3
"""The story video of gen-06, "Use-site variance and type projections": writes content/story/gen-06.json
(rules: brief/STORY.md).

The plan:
- The place: the cold room of a fruit shop, with one busy crate of apples. Helpers take apples out and put apples in.
- The people: Delia (she packs a box of fruit for the hospital before the visiting hour) and Jerome (the clerk at the
  door, who writes a card for one job: take only, or put only). Jerome is the compiler; the crate is an invariant
  type such as MutableList or Array; the card is a projection.
- The stake: the hospital box must be full before the visiting hour starts, and Jerome stops Delia at the door,
  because a job with a crate of fruit can put a lemon into the crate of apples.
- The steps of the idea: a projection gives one use of an invariant type its own variance; an out-projection only
  lets values out; an in-projection only lets values in; out is ? extends and in is ? super; declare the variance one
  time, or project at each use (the five parts of the lesson, in order).
- The first fix that fails: the plain type Array<Fruit> for a function that only reads: an Array<Apple> does not pass.
  Java lets it pass, and the JVM throws ArrayStoreException at run time.
- The turn: a card for one job. Array<out Fruit> or MutableList<out Fruit> to take only; MutableList<in Apple> to put
  only.
- The real thing: ArrayCopyDemo, ReadViewDemo, WriteViewDemo, MappingDemo and ChooseDemo, with their output, javap and
  the messages of the compilers; a UML class diagram of the two views of one invariant crate.
- The cost or the limit: take only still lets a helper empty the crate (clear and removeAt take no T); put only gives
  only Any? on a read; a word painted on the crate for good means that nobody can fill it again.
- The return: the hospital box is full, and Delia is in time. In your code, look for each parameter of a mutable type
  that your function only reads from or only writes to, and give it out or in.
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


ALL = ["delia", "crate", "jerome", "basket", "card"]
TAKE = {"word": "take", "tone": "green"}
PUT = {"word": "put", "tone": "blue"}

VIEWS = uml(
    [{"id": "out", "name": "Crate<out Fruit>", "x": 400, "y": 60, "methods": ["top(): Fruit", "put: closed"]},
     {"id": "ca", "name": "Crate<Apple>", "x": 140, "y": 235, "methods": ["put(item: Apple)", "top(): Apple"]},
     {"id": "cf", "name": "Crate<Fruit>", "x": 660, "y": 235, "methods": ["put(item: Fruit)", "top(): Fruit"]},
     {"id": "in", "name": "Crate<in Apple>", "x": 400, "y": 405, "methods": ["put(item: Apple)", "top(): Any?"]}],
    [{"id": "a1", "from": "ca", "to": "out", "kind": "extends"},
     {"id": "f1", "from": "cf", "to": "out", "kind": "extends"},
     {"id": "a2", "from": "ca", "to": "in", "kind": "extends"},
     {"id": "f2", "from": "cf", "to": "in", "kind": "extends"}],
    label="A UML class diagram: Crate<Apple> and Crate<Fruit> have no arrow between them. Both are subtypes of "
          "Crate<out Fruit>, which only gives a Fruit, and of Crate<in Apple>, which only takes an Apple.")

STORY = {
    "slug": "gen-06", "lesson": "gen-06", "section": 0,
    "title": "A card for one job: out or in on one use of a crate that gives and takes",
    "chapter": "Step",
    "plan": [l.strip("- ") for l in __doc__.split("The plan:")[1].strip().splitlines() if l.startswith("- ")],
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric cold room. One crate of apples stands in the middle. Delia comes to take fruit, Jerome at the "
           "back writes a card, and a box for the hospital waits at the right.",
    "legend": [["fruit", "req"], ["refused", "kill"], ["a question", "ping"], ["a card", "write"]],
    "view": {"wide": [-350, -206, 700, 424], "phone": [-170, -220, 340, 442]},
    "slots": {
        "left": {"wide": [-196, -186], "phone": [0, -202]},
        "right": {"wide": [196, -186], "phone": [0, -171]},
        "low": {"wide": [0, 196], "phone": [0, 206]},
    },
    "things": {
        "delia": {"kind": "Person", "at": [-13, 0], "name": "Delia",
                  "opts": {"shirt": "pink", "skin": "light", "hair": "#a5632f", "bun": True, "face": "right"}},
        "crate": {"kind": "FruitCrate", "at": [0, 0], "name": "Crate",
                  "opts": {"label": "apples", "tone": "red", "goods": ["apple"] * 4}},
        "jerome": {"kind": "Visitor", "at": [0, 13], "name": "Jerome", "tag": "over",
                   "opts": {"shirt": "blue", "skin": "deep", "hair": "#2a211b", "glasses": True, "face": "left"}},
        "basket": {"kind": "FruitCrate", "at": [13, 0], "name": "Hospital box",
                   "opts": {"label": "fruit", "tone": "green", "goods": []}},
        "card": {"kind": "RuleCard", "at": [0, -13], "name": "Card", "opts": {"word": "?", "tone": "grey", "lines": 1}},
        # added for the deeper steps
        "case": {"kind": "GlassCase", "at": [0, -13], "name": "Glass case", "opts": {"label": "fruit", "goods": ["apple", "lemon", "pear"]}},
    },
    "links": {
        "dc": ["delia", "crate"], "cb": ["crate", "basket"], "jc": ["jerome", "crate", {"variant": "dashed"}],
        "kc": ["card", "crate", {"variant": "dashed"}],
    },
    "steps": [
        # ---- part 0: a projection
        {"part": 0, "title": "One job, one card: take only",
         "chips": ["A box for the hospital", "A crate of apples", "A job for a crate of fruit"],
         "show": ALL,
         "beats": [
             B("This is the cold room of a fruit shop. Helpers take apples out of the crate, and put apples in.",
               mark=["crate"], move=[["dc", "req", 0]]),
             B("Delia packs a box of fruit for the hospital, and the hour for visitors starts soon. The box is empty.",
               mark=["delia", "basket"]),
             B("The crate says apples, and her job says: a crate of fruit.", mark=["crate", "delia"]),
             B("Jerome stops her at the door. With a crate of fruit, a helper can put a lemon into the apples.",
               mark=["jerome"], move=[["jc", "ping", 0]], notes=[["right", "a lemon in the apples?", "danger"]]),
             B("But I only take, she says. So Jerome writes it on a card, for this one job: take only.",
               mark=["card", "jerome"], set={"card": TAKE}, move=[["kc", "write", 0]]),
             B("Delia takes apples, and the hospital box gets its first two.",
               mark=["basket"], set={"basket": {"goods": ["apple", "apple"]}}, move=[["cb", "req", 0]]),
             B("The crate itself does not change. Only this one job gets the card.", mark=["crate"]),
         ]},
        {"part": 0, "title": "Array<out Fruit>: a view that only gives",
         "chips": ["`copyPlain(from: Array<Fruit>)`", "`copyRow(from: Array<out Fruit>)`", "A type projection"],
         "show": ALL,
         "set": {"card": TAKE, "basket": {"goods": ["apple", "apple"]}},
         "code": {"title": "ArrayCopyDemo.kt", "lines": [
             "fun copyPlain(from: Array<Fruit>,",
             "              to: Array<Fruit>)",
             "copyPlain(apples, window)   // 1: error",
             "",
             "fun copyRow(from: Array<out Fruit>,",
             "            to: Array<Fruit>) {",
             "    for (i in from.indices) to[i] = from[i]",
             "}   // window: Gala, Fuji"]},
         "beats": [
             B("In the code, the crate is an invariant type, such as `MutableList` or `Array`. It gives values of `T`, and it takes them.",
               "In the code, the crate is an invariant type, such as MutableList or Array. It gives values of T, and it takes them.",
               mark=["crate"]),
             B("The first draft takes two plain arrays of `Fruit`. Make a guess: does an array of apples pass?",
               "The first draft takes two plain arrays of Fruit. Make a guess: does an array of apples pass?",
               mark=["delia"], line=[0, 1]),
             B("No. The build stopped: an array of `Fruit` was expected.",
               "No. The build stopped: an array of Fruit was expected.", mark=["jerome"], line=[2],
               notes=[["right", "'Array<Fruit>' was expected", "danger"]]),
             B("The compiler has a reason: a function with an array of `Fruit` can write a lemon into it.",
               "The compiler has a reason: a function with an array of Fruit can write a lemon into it.",
               mark=["jerome"], line=[2]),
             B("But `copyRow` only reads `from`, and the word `out` tells the compiler so. It compiled, and printed: window, Gala, Fuji.",
               "But copy row only reads from, and the word out tells the compiler so. It compiled, and printed: window, Gala, Fuji.",
               mark=["card"], line=[4, 6, 7], move=[["cb", "req", 0]]),
             B("An `out` or an `in` on one use of a type is a type projection. This is use-site variance.",
               "An out or an in on one use of a type is a type projection. This is use-site variance.",
               mark=["card"], line=[4], notes=[["left", "the card: a projection", "sand"]]),
         ]},
        {"part": 0, "title": "Through out, set is closed",
         "chips": ["`from[0] = Lemon(...)`: error", "Java: `ArrayStoreException`", "Kotlin stops it first"],
         "show": ALL,
         "set": {"card": TAKE, "basket": {"goods": ["apple", "apple"]}},
         "code": {"title": "ArrayCopyDemo.kt", "lines": [
             "fun copyRow(from: Array<out Fruit>, ...) {",
             "    // from[0] = Lemon(\"Eureka\", 95)  // 2",
             "}",
             "// out projection prohibits the use of",
             "// 'fun set(index: Int, value: T)'",
             "",
             "copyRow(apples, lemons)        // 3",
             "// 'Array<Fruit>' was expected"]},
         "beats": [
             B("Through this view, a read gives a `Fruit`, and `set` is closed.",
               "Through this view, a read gives a Fruit, and set is closed.", mark=["card"], line=[0]),
             B("Wrong line two puts a lemon into `from`. The build stopped: the out projection prohibits the use of `set`.",
               "Wrong line two puts a lemon into from. The build stopped: the out projection prohibits the use of set.",
               mark=["jerome"], line=[1, 3, 4], notes=[["right", "prohibits the use of set", "danger"]]),
             B("Java has no such word for an array. A Java array is covariant: an array of `Apple` passes as an array of `Fruit`.",
               "Java has no such word for an array. A Java array is covariant: an array of Apple passes as an array of Fruit.",
               mark=["crate"]),
             B("So a copy of apples into an array of lemons compiled in the Java twin.", mark=["crate"]),
             B("The JVM checked each store when the program ran, and the twin printed an `ArrayStoreException`.",
               "The JVM checked each store when the program ran, and the twin printed an array store exception.",
               mark=["crate"], notes=[["right", "Java: ArrayStoreException", "danger"]]),
             B("Kotlin stops the same copy before the program runs. Wrong line three stopped the build.",
               mark=["jerome"], line=[6, 7]),
         ]},
        # ---- part 1: the out-projection
        {"part": 1, "title": "With take only, she cannot add, not even a good apple",
         "chips": ["One kind of fruit", "A read gives a fruit", "An add is closed"],
         "show": ALL,
         "set": {"card": TAKE, "basket": {"goods": ["apple", "apple"]}, "crate": {"label": "", "tone": "white"}},
         "beats": [
             B("It is dark in the cold room, and Delia cannot read the label. She knows only this: one kind of fruit.",
               mark=["crate", "delia"]),
             B("To take is easy: each thing in it is a fruit.", mark=["delia"], move=[["dc", "req", 0, "back"]]),
             B("But she cannot put one apple back, not even a good one.", mark=["card"],
               move=[["dc", "kill", 0]]),
             B("Perhaps she stands in front of the lemons. Jerome cannot see that, so he closes the way in for each crate.",
               mark=["jerome"]),
             B("In the code, that is a mutable list of `out Fruit`: a list of one subtype of `Fruit`, and nobody knows which.",
               "In the code, that is a mutable list of out Fruit: a list of one subtype of Fruit, and nobody knows which.",
               mark=["crate"], notes=[["left", "MutableList<out Fruit>", "sand"]]),
         ]},
        {"part": 1, "title": "An out-projection gives a Fruit, and refuses each add",
         "chips": ["`totalGrams(crate: MutableList<out Fruit>)`", "`CapturedType(out Fruit)`", "Java: `CAP#1`"],
         "show": ALL,
         "set": {"card": TAKE, "basket": {"goods": ["apple", "apple"]}, "crate": {"label": "", "tone": "white"}},
         "code": {"title": "ReadViewDemo.kt", "lines": [
             "fun totalGrams(",
             "    crate: MutableList<out Fruit>): Int {",
             "  for (f in crate) sum += f.grams",
             "  // crate.add(Apple(\"Gala\", 180))   // 1",
             "  // val first: Apple = crate[0]    // 2",
             "}",
             "apples: 330 g, lemons: 120 g"]},
         "beats": [
             B("One helper weighs a crate of apples, and a crate of lemons. A read gives a `Fruit`, and each `Fruit` has grams.",
               "One helper weighs a crate of apples, and a crate of lemons. A read gives a Fruit, and each Fruit has grams.",
               mark=["delia"], line=[1, 2]),
             B("The demo printed: apples, three hundred thirty grams, and lemons, one hundred twenty.",
               mark=["crate"], line=[6], notes=[["right", "apples: 330 g, lemons: 120 g", "mint"]]),
             B("Wrong line one adds a Gala. The build stopped: the out projection prohibits the use of `add`.",
               "Wrong line one adds a Gala. The build stopped: the out projection prohibits the use of add.",
               mark=["jerome"], line=[3], notes=[["left", "prohibits the use of add", "danger"]]),
             B("Wrong line two reads an `Apple`. It gave: expected `Apple`, actual captured type of `out Fruit`.",
               "Wrong line two reads an Apple. It gave: expected Apple, actual captured type of out Fruit.",
               mark=["jerome"], line=[4]),
             B("A captured type is the name that the compiler gives to the one unknown element type of this list.",
               mark=["crate"], line=[4]),
             B("Java says it with a different name: `Apple` cannot be converted to cap one.",
               "Java says it with a different name: Apple cannot be converted to cap one.", mark=["jerome"],
               notes=[["left", "prohibits the use of add", "danger"], ["left", "Java: CAP#1", "plain"]]),
         ]},
        {"part": 1, "title": "Take only does not stop the floor",
         "chips": ["`removeAt(0)` and `clear()` compile", "A view can change the list", "Read only: `List<Fruit>`"],
         "show": ALL,
         "set": {"card": TAKE, "basket": {"goods": ["apple", "apple"]}},
         "code": {"title": "ReadViewDemo.kt", "lines": [
             "view.removeAt(0)     // an Int goes in",
             "view.clear()         // nothing goes in",
             "",
             "after removeAt through the view: [Fuji]",
             "after clear through the view: []",
             "",
             "fruit: List<out Fruit>   // line 4",
             "// warning: Projection is redundant"]},
         "beats": [
             B("A helper who hears take only does not empty the crate on the floor. But the view allows it.",
               mark=["crate"]),
             B("`removeAt` takes an `Int`, and `clear` takes nothing. No `T` goes in, so the two calls are open.",
               "Remove at takes an Int, and clear takes nothing. No T goes in, so the two calls are open.",
               mark=["crate"], line=[0, 1]),
             B("The demo printed Fuji after the remove, and an empty list after the clear.",
               mark=["crate"], set={"crate": {"goods": []}}, line=[3, 4],
               notes=[["right", "after clear: []", "danger"]]),
             B("A projection limits the types that go in. It does not stop a change of the list.", mark=["card"]),
             B("Do you only read, and never remove? Then take the read-only `List` of `Fruit`.",
               "Do you only read, and never remove? Then take the read-only List of Fruit.", mark=["basket"]),
             B("Its declaration already has `out`. With `out` on the use too, the compiler warned: projection is redundant.",
               "Its declaration already has out. With out on the use too, the compiler warned: projection is redundant.",
               mark=["jerome"], line=[6, 7]),
         ]},
        # ---- part 2: the in-projection
        {"part": 2, "title": "With put only, three crates are correct",
         "chips": ["Put only, and only apples", "Apples, fruit or anything", "Not the lemons"],
         "show": ALL,
         "set": {"card": PUT, "basket": {"goods": ["apple", "apple"]}, "crate": {"label": "", "tone": "white", "goods": ["lemon"]}},
         "beats": [
             B("Then who fills the crate again? Delia does, with a new card: put only, and only apples.",
               mark=["card", "delia"], move=[["kc", "write", 0]]),
             B("Which crate is correct now? The crate for apples, the crate for fruit, and also the crate for anything.",
               mark=["crate"], set={"crate": {"goods": ["lemon", "apple", "apple"]}}, move=[["dc", "req", 0]]),
             B("Only the crate of lemons is wrong, because it takes no apple.", mark=["crate"],
               notes=[["right", "lemons: no apple goes in", "danger"]]),
             B("She looks at the first thing in the crate. It can be a paper bag, so she learns almost nothing.",
               mark=["delia"], move=[["dc", "ping", 0]]),
             B("In the code, this is an in-projection: a mutable list of `in Apple`.",
               "In the code, this is an in-projection: a mutable list of in Apple.", mark=["card"],
               notes=[["left", "MutableList<in Apple>", "sand"]]),
         ]},
        {"part": 2, "title": "An in-projection takes apples, and a read gives Any?",
         "chips": ["`restock(crate: MutableList<in Apple>)`", "`first is a paper bag`", "`restock(lemons, 1)` fails"],
         "show": ALL,
         "set": {"card": PUT, "basket": {"goods": ["apple", "apple"]}, "crate": {"label": "", "tone": "white", "goods": ["lemon", "apple", "apple"]}},
         "code": {"title": "WriteViewDemo.kt", "lines": [
             "fun restock(crate: MutableList<in Apple>,",
             "            count: Int) {",
             "  val first: Any? = crate.firstOrNull()",
             "  repeat(count) { crate.add(Apple(...)) }",
             "}",
             "first is Fuji",
             "first is Eureka",
             "first is a paper bag"]},
         "beats": [
             B("A mutable list of `in Apple` means: a mutable list of `Apple`, or of a supertype of `Apple`.",
               "A mutable list of in Apple means: a mutable list of Apple, or of a supertype of Apple.",
               mark=["card"], line=[0]),
             B("Each such list takes an apple, so `add` is open.",
               "Each such list takes an apple, so add is open.", mark=["crate"], line=[3], move=[["dc", "req", 0]]),
             B("The demo gave it a list of `Apple`, a list of `Fruit` and a list of `Any`. The first elements were an apple, a lemon and a paper bag.",
               "The demo gave it a list of Apple, a list of Fruit and a list of Any. The first elements were an apple, a lemon and a paper bag.",
               mark=["crate"], line=[5, 6, 7]),
             B("A read is the weak side now. The only type that fits all of them is `Any?`, or `Object` in Java.",
               "A read is the weak side now. The only type that fits all of them is Any, with a question mark, or Object in Java.",
               mark=["delia"], line=[2]),
             B("A read as an `Apple` stopped: actual captured type of `in Apple`. And the crate of lemons did not pass.",
               "A read as an Apple stopped: actual captured type of in Apple. And the crate of lemons did not pass.",
               mark=["jerome"], notes=[["right", "CapturedType(in Apple)", "danger"]]),
             B("With the plain mutable list of `Apple`, only one of the three calls compiled.",
               "With the plain mutable list of Apple, only one of the three calls compiled.", mark=["jerome"]),
         ]},
        # ---- part 3: the Java words
        {"part": 3, "title": "The same card in two languages",
         "chips": ["Take only: `? extends`", "Put only: `? super`", "The compilers translate"],
         "show": ALL,
         "set": {"card": {"word": "extends", "tone": "green"}, "basket": {"goods": ["apple", "apple"]}},
         "beats": [
             B("The next helper comes from the Java shop, and she has her own words for the cards.",
               mark=["card"]),
             B("Jerome has a small list on the wall. Take only is extends, and put only is super.",
               mark=["jerome"], notes=[["left", "out: ? extends", "sand"]]),
             B("So he reads her card, she reads his, and nobody stops at the door.",
               mark=["card"], set={"card": {"word": "super", "tone": "blue"}}, move=[["kc", "write", 0]],
               notes=[["left", "out: ? extends", "sand"], ["left", "in: ? super", "sand"]]),
             B("In the code, the two compilers do this translation for you, in each direction.", mark=["jerome"]),
         ]},
        {"part": 3, "title": "Kotlin writes the wildcards, and reads them",
         "chips": ["`javap`: `? extends`, `? super`", "`Collections.copy` and `fill`", "A platform type: `!`"],
         "show": ALL,
         "flat": {"code": {"title": "javap, MappingDemo and its build", "lines": [
             "int totalGrams(java.util.List<? extends Fruit>)",
             "void restock(java.util.List<? super Apple>, int)",
             "",
             "Collections.copy(fruit, apples)",
             "after copy: [Gala, Fuji, Eureka]",
             "Collections.fill(fruit, Apple(\"Fuji\", 150))",
             "after fill: [Fuji, Fuji, Fuji]",
             "",
             "Collections.copy(apples, listOf(\"Gala\"))   // 1",
             "  but '(Mutable)List<out Apple!>!' was expected",
             "",
             "// javap: Array<out Fruit> is a plain Fruit[]"]}},
         "beats": [
             B("From Kotlin to Java, look at the class files. `javap` printed a question mark extends for `totalGrams`.",
               "From Kotlin to Java, look at the class files. Java P printed a question mark extends for total grams.",
               line=[0]),
             B("And for `restock`, it printed a question mark super.",
               "And for restock, it printed a question mark super.", line=[1]),
             B("From Java to Kotlin, call the JDK. `Collections.copy` and `Collections.fill` have wildcards.",
               "From Java to Kotlin, call the JDK. Collections dot copy and collections dot fill have wildcards.",
               line=[3, 5]),
             B("The demo copied two apples over three lemons, and then filled the list with Fuji.",
               line=[4, 6]),
             B("How does Kotlin read a wildcard of Java? Make a mistake, and read the message.", line=[8]),
             B("The message says: a list of `out Apple`. So question mark extends is an `out` here.",
               "The message says: a list of out Apple. So question mark extends is an out here.", line=[9]),
             B("The exclamation mark marks a platform type: a type from Java, where Kotlin does not know if null is possible.",
               line=[9]),
             B("An array is the exception. Java has no wildcard for an array, so the `out` is only for the Kotlin compiler.",
               "An array is the exception. Java has no wildcard for an array, so the out is only for the Kotlin compiler.",
               line=[11]),
         ]},
        # ---- part 4: declaration or use
        {"part": 4, "title": "A word on the crate for good, or a card for one job",
         "chips": ["Paint take only for good?", "Nobody can fill it", "A glass case has the word"],
         "show": ["delia", "crate", "jerome", "basket", "case"],
         "set": {"card": TAKE, "basket": {"goods": ["apple", "apple", "apple"]}},
         "beats": [
             B("Jerome's hand hurts from the cards. Why not paint take only on the crate, for all helpers?",
               mark=["jerome", "crate"]),
             B("Because in the morning, somebody must fill it. A crate with that paint is never filled again.",
               mark=["crate"], notes=[["right", "nobody can fill it", "danger"]]),
             B("A glass case is different. Nobody puts anything in, so it has the word for good.", mark=["case"]),
             B("In the code, a word on the class or the interface is declaration-site variance. You write it one time, and each caller gets it.",
               mark=["case"], notes=[["left", "List<out E>: for good", "sand"]]),
             B("That is why a list of `Apple` is a list of `Fruit` in Kotlin, with no extra word.",
               "That is why a list of Apple is a list of Fruit in Kotlin, with no extra word.", mark=["case"],
               notes=[["left", "List<out E>: for good", "sand"]]),
         ]},
        {"part": 4, "title": "A crate that gives and takes gets a card at each use",
         "chips": ["`class Crate<T>`", "`topName(Crate<out Fruit>)`", "`putApple(Crate<in Apple>)`"],
         "show": ALL,
         "set": {"card": TAKE, "basket": {"goods": ["apple", "apple", "apple"]}},
         "code": {"title": "ChooseDemo.kt", "lines": [
             "class Crate<T> {",
             "    fun put(item: T) { items += item }",
             "    fun top(): T = items.last()",
             "}",
             "fun topName(crate: Crate<out Fruit>) =",
             "    crate.top().name",
             "fun putApple(crate: Crate<in Apple>, ...)",
             "Gala Fuji"]},
         "beats": [
             B("`Crate` has a `put` and a `top`. It does the two, so it stays invariant.",
               "Crate has a put and a top. It does the two, so it stays invariant.", mark=["crate"], line=[0, 1, 2]),
             B("`topName` only takes out, so it asks for a crate of `out Fruit`.",
               "Top name only takes out, so it asks for a crate of out Fruit.", mark=["card"], line=[4, 5]),
             B("`putApple` only puts apples in, so it asks for a crate of `in Apple`.",
               "Put apple only puts apples in, so it asks for a crate of in Apple.", mark=["card"], line=[6],
               set={"card": PUT}),
             B("`topName` took a crate of `Apple`, and `putApple` took a crate of `Fruit`. The demo printed: Gala, Fuji.",
               "Top name took a crate of Apple, and put apple took a crate of Fruit. The demo printed: Gala, Fuji.",
               mark=["basket"], line=[7], move=[["cb", "req", 0]]),
         ]},
        {"part": 4, "title": "One invariant crate, two views",
         "chips": ["No arrow between the crates", "`out`: a `Fruit` comes out", "`in`: an `Apple` goes in"],
         "show": ALL,
         "flat": {"svg": VIEWS},
         "beats": [
             B("Here are the types. A crate of `Apple` and a crate of `Fruit` have no arrow between them.",
               "Here are the types. A crate of Apple and a crate of Fruit have no arrow between them.", hi=["ca", "cf"]),
             B("The two are subtypes of a crate of `out Fruit`. Through it, `top` gives a `Fruit`, and `put` is closed.",
               "The two are subtypes of a crate of out Fruit. Through it, top gives a Fruit, and put is closed.",
               hi=["out", "a1", "f1"]),
             B("The two are also subtypes of a crate of `in Apple`. Through it, `put` takes an `Apple`, and `top` gives only `Any?`.",
               "The two are also subtypes of a crate of in Apple. Through it, put takes an Apple, and top gives only Any, with a question mark.",
               hi=["in", "a2", "f2"]),
             B("Each function picks the view that it needs. The class stays as it is.", hi=["ca", "cf"]),
         ]},
        {"part": 4, "title": "The compiler stops a word in the wrong place",
         "chips": ["`out` on a class with `put`", "Redundant, or a conflict", "No variance on a function"],
         "show": ALL,
         "flat": {"code": {"title": "ChooseDemo.kt, the wrong lines", "lines": [
             "class OutCrate<out T> { fun put(item: T) }    // 1",
             "// 'T' is declared as 'out' but occurs in 'in' position",
             "",
             "val strict: Crate<Fruit> = apples              // 2",
             "",
             "fruit: List<out Fruit>       // 3: warning",
             "//   Projection is redundant",
             "fruit: List<in Fruit>        // 4: error",
             "//   Projection conflicts with variance",
             "fun <out T> onFunction(t: T) // 5: error",
             "//   Variance annotations are only allowed",
             "//   for type parameters of classes and interfaces"]}},
         "beats": [
             B("The compiler keeps you from a wrong choice. Line one writes `out` on a class with a `put`.",
               "The compiler keeps you from a wrong choice. Line one writes out on a class with a put.", line=[0]),
             B("It stopped: declared as out, but occurs in in position.", line=[0, 1]),
             B("Line two also stopped. The projections are on the two functions, not on the class.", line=[3]),
             B("An `out` on a read-only `List` is only a warning: redundant.",
               "An out on a read-only List is only a warning: redundant.", line=[5, 6]),
             B("An `in` on a read-only `List` is an error: it conflicts with the variance of the declaration.",
               "An in on a read-only List is an error: it conflicts with the variance of the declaration.", line=[7, 8]),
             B("And a function cannot have `out` on its own `T`. Variance says when one type passes as a different type, and a function is not such a type.",
               "And a function cannot have out on its own T. Variance says when one type passes as a different type, and a function is not such a type.",
               line=[9, 10, 11]),
             B("Java has no declaration-site variance. Each Java class is as invariant as `Crate`, and each method writes its own wildcard.",
               "Java has no declaration-site variance. Each Java class is as invariant as Crate, and each method writes its own wildcard."),
         ]},
        # ---- the return
        {"part": 4, "title": "The hospital box is full, and Delia is in time",
         "chips": ["Only reads: `out`", "Only writes: `in`", "Must not change: `List`"],
         "show": ALL,
         "set": {"card": TAKE, "basket": {"goods": ["apple"] * 4}},
         "beats": [
             B("Back in the cold room. The crate of apples stays as it is, and helpers take and put each day.",
               mark=["crate"], move=[["dc", "req", 0]]),
             B("Delia has her card for one job, take only. The hospital box is full, and she is in time for the visitors.",
               mark=["delia", "basket"], move=[["cb", "req", 0]]),
             B("In your code, look for each parameter of a mutable type that your function only reads from. Give it `out`.",
               "In your code, look for each parameter of a mutable type that your function only reads from. Give it out.",
               mark=["card"], notes=[["left", "only reads? out", "sand"]]),
             B("A parameter that you only write to gets `in`. In Java, write question mark extends and question mark super.",
               "A parameter that you only write to gets in. In Java, write question mark extends and question mark super.",
               mark=["card"], notes=[["left", "only reads? out", "sand"], ["left", "only writes? in", "sand"]]),
             B("And when the function must not change the list, take the read-only `List`.",
               "And when the function must not change the list, take the read-only List.", mark=["basket"],
               notes=[["left", "only reads? out", "sand"], ["left", "only writes? in", "sand"],
                      ["right", "no change? List", "sand"]]),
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

out = ROOT / "content/story/gen-06.json"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
print("wrote", out.relative_to(ROOT))
