#!/usr/bin/env python3
"""The story video of gen-05, "Contravariance with in: consumers": writes content/story/gen-05.json (rules: brief/STORY.md).

The plan:
- The place: the yard behind a fruit shop, with a green box for old fruit (open top, no door), a crate of old apples,
  a pair of scales and a blue pot for apple sauce.
- The people: Dudley (he cooks apple sauce for a school, and it must be sweet at noon) and Hope (she throws the old
  apples away, weighs fruit and writes price cards). The box is a consumer; the word in is a sticker: top only, no
  door.
- The stake: a lemon in the sauce pot makes the sauce sour, and the children get it at noon.
- The steps of the idea: a type that only takes T in can be contravariant; one Comparator<Fruit> sorts apples and
  lemons; a function type takes its parameter in and gives its result out; with in, T appears only where values go
  in; PECS (the five parts of the lesson, in order).
- The first fix that fails: let each box take the place of each box. A boy drops a lemon into the apple pot. Then
  Dudley cuts a door in the box for all fruit (a member that gives T out), and he pulls out half a lemon.
- The turn: ask what the type does with T. If values only go in, the type for the wider T does the work of the type
  for the narrower T: a Bin<Fruit> passes as a Bin<Apple>.
- The real thing: BinDemo, ComparatorDemo, HandlerDemo, SignDemo and PecsDemo, with their output and the messages of
  the compilers; a UML class diagram of the arrow that turns around.
- The cost or the limit: a Java interface such as Comparator has no in on its declaration, so you write in or
  ? super at each use; a type that gives and takes stays plain.
- The return: at noon, the sauce is sweet. In your code, look for each parameter that only takes values of T, and
  give it in, or ? super in Java.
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


POT = ["apples", "bin", "hope", "dudley", "pot"]
SCALE = ["apples", "bin", "hope", "dudley", "scales"]

TURN = uml(
    [{"id": "fruit", "name": "Fruit", "st": "interface", "x": 170, "y": 70},
     {"id": "apple", "name": "Apple", "x": 170, "y": 320},
     {"id": "ba", "name": "Bin<Apple>", "x": 500, "y": 70, "methods": ["drop(item: Apple)"]},
     {"id": "bf", "name": "Bin<Fruit>", "x": 500, "y": 320, "methods": ["drop(item: Fruit)"]}],
    [{"id": "af", "from": "apple", "to": "fruit", "kind": "implements"},
     {"id": "fb", "from": "bf", "to": "ba", "kind": "extends", "label": "in T"}],
    label="A UML class diagram: Apple implements Fruit, and the arrow goes up. Bin<Fruit> is a subtype of Bin<Apple>: "
          "the arrow of the bins goes the other way.")

STORY = {
    "slug": "gen-05", "lesson": "gen-05", "section": 0,
    "title": "Top only, no door: in makes a box for all fruit a box for apples",
    "chapter": "Step",
    "plan": [l.strip("- ") for l in __doc__.split("The plan:")[1].strip().splitlines() if l.startswith("- ")],
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric yard. A green box for old fruit stands in the middle with an open lid. A crate of old apples "
           "is at the left. Hope sorts the fruit, and Dudley waits at the right. A blue pot is in front.",
    "legend": [["fruit goes in", "req"], ["a lemon in the wrong place", "kill"], ["a question", "ping"],
               ["an answer", "back"]],
    "view": {"wide": [-350, -206, 700, 424], "phone": [-170, -220, 340, 442]},
    "slots": {
        "left": {"wide": [-196, -186], "phone": [0, -202]},
        "right": {"wide": [196, -186], "phone": [0, -171]},
        "low": {"wide": [0, 196], "phone": [0, 206]},
    },
    "things": {
        "apples": {"kind": "FruitCrate", "at": [-13, 0], "name": "Old apples",
                   "opts": {"label": "apples", "tone": "red", "goods": ["brown", "apple", "brown"]}},
        "bin": {"kind": "CompostBox", "at": [0, 0], "name": "Old fruit box", "opts": {"sign": "fruit", "goods": ["brown", "lemon"]}},
        "hope": {"kind": "Visitor", "at": [0, 13], "name": "Hope", "tag": "over",
                 "opts": {"shirt": "blue", "skin": "deep", "hair": "#2a211b", "bun": True, "face": "left"}},
        "dudley": {"kind": "Person", "at": [13, 0], "name": "Dudley",
                   "opts": {"shirt": "orange", "skin": "light", "hair": "#8a8f99", "glasses": True, "face": "left"}},
        "pot": {"kind": "CompostBox", "at": [0, -13], "name": "Sauce pot",
                "opts": {"sign": "apples", "tone": "blue", "goods": ["apple", "apple"]}},
        "scales": {"kind": "PairScale", "at": [0, -13], "name": "Scales", "opts": {"card": "fruit"}},
    },
    "links": {
        "ab": ["apples", "bin"], "hb": ["hope", "bin", {"variant": "dashed"}], "db": ["dudley", "bin", {"variant": "dashed"}],
        "pb": ["bin", "pot", {"variant": "dashed"}], "sb": ["scales", "bin", {"variant": "dashed"}],
    },
    "steps": [
        # ---- part 0: a consumer can be contravariant
        {"part": 0, "title": "She asks for an apple box, and the fruit box works",
         "chips": ["Sweet sauce at noon", "A box for apples?", "The box takes each fruit"],
         "show": POT,
         "beats": [
             B("This is the yard behind a fruit shop. Dudley cooks apple sauce for a school, and it must be sweet at noon.",
               mark=["dudley", "pot"]),
             B("Hope throws the old apples away. She asks for a box for bruised apples.", mark=["hope", "apples"]),
             B("The yard has only a box for all old fruit. Apples, lemons, each kind goes in, and nothing comes back.",
               mark=["bin"]),
             B("Is that box correct for her? Think of all that she does with it: she drops an apple in.",
               mark=["bin"], move=[["ab", "req", 0]]),
             B("The box takes each fruit, so it takes each apple. It does the work of an apple box.",
               mark=["bin", "hope"], move=[["ab", "req", 0], ["ab", "req", 800]],
               notes=[["right", "top only, no door", "mint"]]),
         ]},
        {"part": 0, "title": "In the code, the box is a consumer",
         "chips": ["`interface Bin<in T>`", "`drop(item: T)`", "A `Bin<Fruit>` for apples"],
         "show": POT,
         "code": {"title": "BinDemo.kt", "lines": [
             "interface Bin<in T> {",
             "    fun drop(item: T)",
             "}",
             "class CompostBin : Bin<Fruit> { ... }",
             "fun throwOut(apples: List<Apple>,",
             "             into: Bin<Apple>)",
             "compost: Gala, 180 g",
             "compost: Eureka, 120 g"]},
         "beats": [
             B("In the code, the box is a `Bin`. Its one function, `drop`, takes a `T` in, and it gives nothing back.",
               "In the code, the box is a Bin. Its one function, drop, takes a T in, and it gives nothing back.",
               mark=["bin"], line=[0, 1]),
             B("A type that only takes values of `T` in is a consumer.",
               "A type that only takes values of T in is a consumer.", mark=["bin"], line=[1]),
             B("The word `in` before `T` is a sticker on the box: top only, no door.",
               "The word in before T is a sticker on the box: top only, no door.", mark=["bin"], line=[0],
               notes=[["left", "in: top only, no door", "sand"]]),
             B("`throwOut` is the job of Hope. It needs a bin for apples.",
               "Throw out is the job of Hope. It needs a bin for apples.", mark=["hope"], line=[4, 5]),
             B("The demo gave it the compost bin, a bin of `Fruit`. It printed Gala, one hundred eighty grams, and Fuji.",
               "The demo gave it the compost bin, a bin of Fruit. It printed Gala, one hundred eighty grams, and Fuji.",
               mark=["bin"], line=[3, 6], move=[["ab", "req", 0]]),
             B("Then a lemon, Eureka, went into the same bin, through the type bin of `Apple`.",
               "Then a lemon, Eureka, went into the same bin, through the type bin of Apple.", mark=["bin"], line=[7]),
         ]},
        {"part": 0, "title": "With in, the arrow turns around",
         "chips": ["`Apple` is a `Fruit`", "`Bin<Fruit>` is a `Bin<Apple>`", "Contravariance"],
         "show": POT,
         "flat": {"svg": TURN},
         "beats": [
             B("Here are the types. `Apple` implements `Fruit`, so the arrow goes up from `Apple` to `Fruit`.",
               "Here are the types. Apple implements Fruit, so the arrow goes up from Apple to Fruit.",
               hi=["apple", "fruit", "af"]),
             B("Now the bins. A bin of `Fruit` is a subtype of a bin of `Apple`.",
               "Now the bins. A bin of Fruit is a subtype of a bin of Apple.", hi=["bf", "ba", "fb"]),
             B("Look at the direction. The arrow of the bins runs against the arrow of the fruit.",
               hi=["af", "fb"]),
             B("This property is contravariance. The wider type argument gives the subtype.", hi=["fb", "bf"]),
         ]},
        {"part": 0, "title": "The other way, a lemon goes into the sauce",
         "chips": ["`val back: Bin<Fruit> = appleBin`", "`PlainBin<T>` is invariant", "Java: `Bin<? super Apple>`"],
         "show": POT,
         "code": {"title": "BinDemo.kt", "lines": [
             "val back: Bin<Fruit> = appleBin  // 2",
             "// expected 'Bin<Fruit>',",
             "// actual 'Bin<Apple>'",
             "",
             "interface PlainBin<T> { fun drop(item: T) }",
             "throwOutPlain(bruised, plainCompost) // 1",
             "",
             "// Java: Bin<? super Apple> into"]},
         "beats": [
             B("So may each box take the place of each box? A boy tries it.", mark=["pot"]),
             B("The sauce pot is a box for apples, and the cook treats each item as an apple.",
               mark=["pot", "dudley"]),
             B("The boy uses it as a box for fruit, and he drops a lemon in.",
               mark=["pot"], set={"pot": {"goods": ["apple", "lemon"]}}, move=[["pb", "kill", 0]],
               notes=[["right", "a lemon in the sauce", "danger"]]),
             B("In the code, that line did not compile: expected a bin of `Fruit`, actual a bin of `Apple`.",
               "In the code, that line did not compile: expected a bin of Fruit, actual a bin of Apple.",
               mark=["pot"], line=[0, 1, 2]),
             B("`PlainBin` is the same interface with no `in`. The compost bin did not pass as a plain bin of `Apple`.",
               "Plain bin is the same interface with no in. The compost bin did not pass as a plain bin of Apple.",
               mark=["bin"], line=[4, 5]),
             B("Java has no `in` on a declaration. Its method writes a wildcard: a bin of question mark super `Apple`.",
               "Java has no in on a declaration. Its method writes a wildcard: a bin of question mark super Apple.",
               mark=["bin"], line=[7]),
             B("Read it as: a bin of `Apple`, or of a supertype of `Apple`.",
               "Read it as: a bin of Apple, or of a supertype of Apple.", mark=["bin"], line=[7]),
         ]},
        # ---- part 1: Comparator
        {"part": 1, "title": "One pair of scales orders apples and lemons",
         "chips": ["The light apples first", "Scales for fruit", "They only take"],
         "show": SCALE,
         "set": {"pot": {"goods": ["apple", "apple"]}},
         "beats": [
             B("Dudley empties the pot, and he starts again. Now he wants the light apples first.",
               mark=["dudley"]),
             B("Must he buy scales for apples? The old scales say fruit, and they take two apples in.",
               mark=["scales"], set={"scales": {"left": "apple", "right": "apple", "low": "left"}},
               move=[["sb", "req", 0]]),
             B("After lunch, they weigh lemons with the same scales.",
               mark=["scales"], set={"scales": {"left": "lemon", "right": "lemon", "low": "right"}}),
             B("The scales do not change, because they only take two fruits in. They give back only an answer.",
               mark=["scales"], move=[["sb", "back", 0, "back"]]),
             B("In the code, the scales are a comparator. Its `compare` takes two values in, and returns an `Int`.",
               "In the code, the scales are a comparator. Its compare takes two values in, and returns an Int.",
               mark=["scales"], notes=[["left", "compare(a, b): Int", "plain"]]),
         ]},
        {"part": 1, "title": "A comparator of fruit sorts a list of apples",
         "chips": ["`val byWeight: Comparator<Fruit>`", "`sortedWith`", "`Comparator<Apple>` refuses"],
         "show": SCALE,
         "set": {"scales": {"left": "apple", "right": "apple", "low": "left"}},
         "code": {"title": "ComparatorDemo.kt", "lines": [
             "val byWeight: Comparator<Fruit> =",
             "    compareBy { it.grams }",
             "apples.sortedWith(byWeight)",
             "lemons.sortedWith(byWeight)",
             "[Fuji 150 g, Gala 180 g]",
             "[Eureka 95 g, Eureka 120 g]",
             "val strict: Comparator<Apple> = byWeight",
             "// expected 'Comparator<Apple>'"]},
         "beats": [
             B("`byWeight` is one comparator for all fruit. It compares by grams.",
               "By weight is one comparator for all fruit. It compares by grams.", mark=["scales"], line=[0, 1]),
             B("The demo sorted the apples with it: Fuji, one hundred fifty, then Gala, one hundred eighty.",
               mark=["scales"], line=[2, 4]),
             B("It sorted the lemons too: ninety-five grams, then one hundred twenty.",
               mark=["scales"], set={"scales": {"left": "lemon", "right": "lemon", "low": "right"}}, line=[3, 5]),
             B("The bin of fruit was a bin of apples, with no extra word. Make a guess: is this comparator a comparator of apples?",
               mark=["scales"], line=[6]),
             B("No. The build stopped: expected a comparator of `Apple`, actual a comparator of `Fruit`.",
               "No. The build stopped: expected a comparator of Apple, actual a comparator of Fruit.",
               mark=["scales"], line=[6, 7], notes=[["right", "expected 'Comparator<Apple>'", "danger"]]),
         ]},
        {"part": 1, "title": "A Java interface needs the in at the use",
         "chips": ["`java.util.Comparator<Fruit>`", "`Comparator<in Apple>`", "`lightestStrict` gives a `Fruit`"],
         "show": SCALE,
         "set": {"scales": {"left": "apple", "right": "apple", "low": "left"}},
         "code": {"title": "ComparatorDemo.kt", "lines": [
             "val forApples: Comparator<in Apple> =",
             "    byWeight                   // correct",
             "fun <T> lightest(items: List<T>,",
             "    order: Comparator<in T>): T",
             "",
             "val lost: Apple =",
             "    lightestStrict(apples, byWeight)",
             "// expected 'Apple', actual 'Fruit'"]},
         "beats": [
             B("Why? On the JVM, the Kotlin `Comparator` is the Java interface `java.util.Comparator`.",
               "Why? On the JVM, the Kotlin Comparator is the Java interface java dot util dot Comparator.",
               mark=["scales"], notes=[["left", "javap: java.util.Comparator<Fruit>", "plain"]]),
             B("A Java interface has no `in` on its declaration, so Kotlin treats it as invariant.",
               "A Java interface has no in on its declaration, so Kotlin treats it as invariant.", mark=["scales"]),
             B("So the `in` goes on the use. A comparator of `in Apple` means: of `Apple`, or of a supertype of `Apple`.",
               "So the in goes on the use. A comparator of in Apple means: of Apple, or of a supertype of Apple.",
               mark=["scales"], line=[0, 1]),
             B("The standard library does the same in `sortedWith`, and your own `lightest` does it too.",
               "The standard library does the same in sorted with, and your own lightest does it too.",
               mark=["scales"], line=[2, 3]),
             B("A helper with no `in` still compiles. But the compiler takes `Fruit` for `T`, and the result is only a `Fruit`.",
               "A helper with no in still compiles. But the compiler takes Fruit for T, and the result is only a Fruit.",
               mark=["dudley"], line=[5, 6, 7], notes=[["right", "expected 'Apple', actual 'Fruit'", "danger"]]),
             B("Java writes question mark super at each use. `List.sort` takes a comparator of question mark super `E`.",
               "Java writes question mark super at each use. List dot sort takes a comparator of question mark super E.",
               mark=["scales"], notes=[["left", "Comparator<? super E>", "plain"]]),
         ]},
        # ---- part 2: function types
        {"part": 2, "title": "Take more than you must, give what you promise",
         "chips": ["An apple in, a price card out", "Wider in", "Narrower out"],
         "show": SCALE,
         "set": {"scales": {"left": "apple", "right": None, "low": "left"}},
         "beats": [
             B("Hope also writes price cards. You give her an apple, and she gives you a card with the price.",
               mark=["hope"], move=[["hb", "req", 0], ["hb", "back", 900, "back"]]),
             B("You looked for a person who does apples. She does each fruit, so she is correct.",
               mark=["hope"]),
             B("You wanted any paper back. She gives a price card, and that is correct too.",
               mark=["hope"], move=[["hb", "back", 0, "back"]]),
             B("A person who does only apples is wrong for fruit. You bring him a lemon.",
               mark=["dudley"], notes=[["right", "only apples: wrong for fruit", "danger"]]),
             B("In the code, Hope is a function value: a lambda that you keep in a variable and call later.",
               mark=["hope"], notes=[["left", "(Fruit) -> String", "plain"]]),
         ]},
        {"part": 2, "title": "A function type takes in, and gives out",
         "chips": ["`(Apple) -> Any = label`", "`Function1<in P1, out R>`", "Java: `Consumer<? super Apple>`"],
         "show": SCALE,
         "set": {"scales": {"left": "apple", "right": None, "low": "left"}},
         "code": {"title": "HandlerDemo.kt", "lines": [
             "val weighAny: (Fruit) -> Unit = { ... }",
             "val label: (Fruit) -> String = { ... }",
             "val weighApple: (Apple) -> Unit = weighAny",
             "val appleLabel: (Apple) -> Any = label",
             "scale: Gala, 180 g",
             "price card for Fuji",
             "// val tooWide: (Fruit) -> Unit =",
             "//     weighApple                  // 1"]},
         "beats": [
             B("A scale for each fruit passes as a scale for apples. The demo printed: scale, Gala, one hundred eighty grams.",
               mark=["scales"], line=[0, 2, 4]),
             B("`appleLabel` takes an `Apple` and gives `Any`. The parameter is narrower than `Fruit`, and the result is wider than `String`.",
               "Apple label takes an Apple and gives Any. The parameter is narrower than Fruit, and the result is wider than String.",
               mark=["hope"], line=[1, 3, 5]),
             B("The reverse stopped the build. A scale for apples as a scale for each fruit gets a lemon.",
               mark=["dudley"], line=[6, 7], notes=[["right", "expected '(Fruit) -> Unit'", "danger"]]),
             B("Where does the rule come from? The type of a function of one parameter is the interface `Function1`.",
               "Where does the rule come from? The type of a function of one parameter is the interface Function one.",
               mark=["hope"], notes=[["left", "Function1<in P1, out R>", "sand"]]),
             B("It has `in` on its parameter, and `out` on its result.",
               "It has in on its parameter, and out on its result.", mark=["hope"],
               notes=[["left", "Function1<in P1, out R>", "sand"]]),
             B("Java has no function types. `Consumer` and `Function` are invariant, so each use writes question mark super.",
               "Java has no function types. Consumer and Function are invariant, so each use writes question mark super.",
               mark=["hope"], notes=[["left", "Function1<in P1, out R>", "sand"], ["left", "Java: Consumer<? super Apple>", "plain"]]),
         ]},
        # ---- part 3: in-positions
        {"part": 3, "title": "A door in the box, and half a lemon",
         "chips": ["`fun peek(): T`", "In for the hand that puts in", "Not for the hand that takes"],
         "show": POT,
         "beats": [
             B("The pot needs one more apple. Dudley looks at the box for old fruit.", mark=["dudley", "bin"]),
             B("He cuts a small door at the bottom of the box.", mark=["bin"], set={"bin": {"hole": True}}),
             B("Hope told him that this is her apple box. So he puts his hand in, and pulls out half a lemon.",
               mark=["dudley"], move=[["db", "kill", 0]], notes=[["right", "half a lemon", "danger"]]),
             B("Nobody lied. It is an apple box for the hand that puts in, and not for the hand that takes out.",
               mark=["bin"]),
             B("In the code, the door is a function `peek`, which gives a `T` out.",
               "In the code, the door is a function peek, which gives a T out.", mark=["bin"],
               notes=[["left", "fun peek(): T", "danger"]]),
             B("Through the type bin of `Apple`, `peek` promises an apple. But the compost bin can hold a lemon.",
               "Through the type bin of Apple, peek promises an apple. But the compost bin can hold a lemon.",
               mark=["bin"], notes=[["left", "fun peek(): T", "danger"]]),
             B("So `in` is a promise: open top, no door. Dudley closes the door.",
               "So in is a promise: open top, no door. Dudley closes the door.", mark=["dudley"],
               set={"bin": {"hole": False}}),
         ]},
        {"part": 3, "title": "With in, T appears only where values go in",
         "chips": ["Parameter: in-position", "Return type: out-position", "The mirror of `out`"],
         "show": POT,
         "code": {"title": "SignDemo.kt", "lines": [
             "interface SortingBin<in T> {",
             "  fun drop(item: T)        // in-position",
             "  fun dropAll(items: List<T>)",
             "  // fun peek(): T = TODO()       // 1",
             "  // val last: T get() = TODO()   // 2",
             "}",
             "// 'T' is declared as 'in' but occurs",
             "// in 'out' position"]},
         "beats": [
             B("The rule is the mirror of the rule for `out`.", "The rule is the mirror of the rule for out.",
               mark=["bin"]),
             B("A parameter type is an in-position: the value comes from the caller. So `drop` compiles.",
               "A parameter type is an in-position: the value comes from the caller. So drop compiles.",
               mark=["bin"], line=[1], move=[["ab", "req", 0]]),
             B("A return type and a `val` are out-positions: the value goes to the caller.",
               "A return type and a val are out-positions: the value goes to the caller.", mark=["bin"], line=[3, 4]),
             B("Line one stopped the build. The message names the position: declared as in, but occurs in out position.",
               mark=["bin"], line=[3, 6, 7], notes=[["right", "occurs in 'out' position", "danger"]]),
             B("Line two, the `val`, gave the same message.", "Line two, the val, gave the same message.",
               mark=["bin"], line=[4]),
         ]},
        {"part": 3, "title": "A function type turns a position around",
         "chips": ["Out is plus, in is minus", "Multiply the signs", "Java: `CAP#1`"],
         "show": POT,
         "flat": {"code": {"title": "SignDemo.kt", "lines": [
             "interface SortingBin<in T> {",
             "  fun dropper(): (T) -> Unit          // compiles",
             "  // fun forEachInside(f: (T) -> Unit) {}       // 3",
             "  fun dropAll(items: List<T>)          // compiles",
             "  // fun dropInto(crate: MutableList<T>) {}     // 5",
             "}",
             "",
             "// Java",
             "SortingBin<? super Apple> view = fruitBin;",
             "view.drop(new Apple(\"Gala\", 180));   // a value goes in",
             "Object top = view.peek();             // an Object",
             "// Apple apple = view.peek();",
             "//   CAP#1 cannot be converted to Apple"]}},
         "beats": [
             B("A function type turns a position around, because a function takes its parameter in. Follow the value.",
               line=[1, 2]),
             B("`dropper` gives the caller a function, and the caller gives it a `T`. The value goes in, so it compiles.",
               "Dropper gives the caller a function, and the caller gives it a T. The value goes in, so it compiles.",
               line=[1]),
             B("In line three, the bin calls `f` with a `T`. The value comes out, and the build stopped.",
               "In line three, the bin calls f with a T. The value comes out, and the build stopped.", line=[2]),
             B("A sign for each position gives the same answer. An out-position is plus, and an in-position is minus.",
               line=[1, 2, 3]),
             B("For a type inside a type, multiply the signs. A parameter with a read-only `List` is minus times plus, so it is minus, and it compiles.",
               "For a type inside a type, multiply the signs. A parameter with a read-only List is minus times plus, so it is minus, and it compiles.",
               line=[3]),
             B("A mutable list in line five is invariant, so the message says: invariant position.", line=[4]),
             B("Java checks at the use. Through a view of question mark super `Apple`, a drop compiles, and a peek gives only an `Object`.",
               "Java checks at the use. Through a view of question mark super Apple, a drop compiles, and a peek gives only an Object.",
               line=[8, 9, 10]),
             B("The demo printed: top of the bin, Gala. A read as an `Apple` stopped: cap one cannot be converted to `Apple`.",
               "The demo printed: top of the bin, Gala. A read as an Apple stopped: cap one cannot be converted to Apple.",
               line=[11, 12]),
         ]},
        # ---- part 4: PECS
        {"part": 4, "title": "One gives and one takes: ask for the direction",
         "chips": ["The crate gives", "The box takes", "Producer Extends, Consumer Super"],
         "show": POT,
         "set": {"apples": {"goods": ["apple", "apple", "apple"]}},
         "beats": [
             B("So where can Dudley take apples from? From the crate.", mark=["apples", "dudley"]),
             B("The crate gives, and the box takes. Look at the hand, and you know the rule.",
               mark=["apples", "bin"], move=[["ab", "req", 0]]),
             B("A thing that gives can be more exact: apples, where you wanted fruit. A thing that takes can be wider.",
               mark=["apples", "bin"]),
             B("Java programmers know this rule as PECS: Producer Extends, Consumer Super.",
               "Java programmers know this rule as pecs: producer extends, consumer super.", mark=["bin"],
               notes=[["left", "PECS", "sand"]]),
             B("The name is from the book Effective Java by Joshua Bloch, item thirty-one.", mark=["bin"],
               notes=[["left", "PECS", "sand"], ["left", "Effective Java, item 31", "plain"]]),
             B("In Kotlin, the same two words are `out` and `in`.", "In Kotlin, the same two words are out and in.",
               mark=["apples", "bin"], notes=[["left", "PECS", "sand"], ["left", "Effective Java, item 31", "plain"],
                                              ["right", "extends: out, super: in", "sand"]]),
         ]},
        {"part": 4, "title": "Copy from a producer into a consumer",
         "chips": ["`from: List<T>`", "`to: MutableList<in T>`", "A lemon cannot go into apples"],
         "show": POT,
         "set": {"apples": {"goods": ["apple", "apple", "apple"]}},
         "code": {"title": "PecsDemo.kt", "lines": [
             "fun <T> copyInto(from: List<T>,",
             "                 to: MutableList<in T>) {",
             "    for (x in from) to.add(x)",
             "}",
             "copyInto(apples, shelf)",
             "shelf = [Eureka, Gala, Fuji]",
             "copyInto(shelf, mutableListOf<Apple>())",
             "// 'MutableList<in Fruit>' was expected"]},
         "beats": [
             B("Ask one question for each parameter: does it give you values of `T`, or does it take them from you?",
               "Ask one question for each parameter: does it give you values of T, or does it take them from you?",
               mark=["dudley"], line=[0, 1]),
             B("In `copyInto`, `from` only gives. It is a read-only `List`, and that type has `out` on its declaration.",
               "In copy into, from only gives. It is a read-only List, and that type has out on its declaration.",
               mark=["apples"], line=[0]),
             B("`to` only takes, so it gets one `in`.", "To only takes, so it gets one in.", mark=["bin"], line=[1, 2]),
             B("The demo copied two apples onto a shelf with a lemon. It printed: Eureka, Gala, Fuji.",
               mark=["bin"], line=[4, 5], move=[["ab", "req", 0], ["ab", "req", 700]]),
             B("Make a guess: can you copy the shelf, with its lemon, into a list of apples?",
               mark=["pot"], line=[6]),
             B("No. The build stopped: a mutable list of `in Fruit` was expected.",
               "No. The build stopped: a mutable list of in Fruit was expected.", mark=["pot"], line=[6, 7],
               notes=[["right", "MutableList<in Fruit> expected", "danger"]]),
         ]},
        {"part": 4, "title": "Java needs the two wildcards, as the JDK does",
         "chips": ["`List<? extends T> from`", "`List<? super T> to`", "Give and take: plain `T`"],
         "show": POT,
         "set": {"apples": {"goods": ["apple", "apple", "apple"]}},
         "code": {"title": "PecsDemo.java", "lines": [
             "static <T> void copyInto(",
             "    List<? extends T> from,",
             "    List<? super T> to)",
             "",
             "// Collections.copy(",
             "//   List<? super T> dest,",
             "//   List<? extends T> src)",
             "slots = [Gala, Fuji]"]},
         "beats": [
             B("Java needs the two wildcards, because no Java type has variance on its declaration.",
               mark=["apples", "bin"], line=[1, 2]),
             B("The producer gets question mark extends, and the consumer gets question mark super.",
               mark=["apples", "bin"], line=[1, 2]),
             B("The JDK has the same form: `Collections.copy`. The Java twin called it, and printed: slots, Gala, Fuji.",
               "The JDK has the same form: collections dot copy. The Java twin called it, and printed: slots, Gala, Fuji.",
               mark=["bin"], line=[4, 5, 6, 7]),
             B("And a parameter that gives and takes gets the plain `T`. That is why `MutableList` has no `out` and no `in`.",
               "And a parameter that gives and takes gets the plain T. That is why MutableList has no out and no in.",
               mark=["pot"], notes=[["right", "gives and takes: plain T", "plain"]]),
         ]},
        # ---- the return
        {"part": 4, "title": "At noon, the apple sauce is sweet",
         "chips": ["Only takes: `in`", "Java: `? super`", "Gives and takes: plain"],
         "show": POT,
         "set": {"apples": {"goods": ["apple", "apple", "apple"]}, "pot": {"goods": ["apple", "apple", "apple"]}},
         "beats": [
             B("Back in the yard. Hope drops the old fruit into the box, and nothing comes back out.",
               mark=["hope", "bin"], move=[["ab", "req", 0]]),
             B("Dudley takes apples only from the crate. The pot has only apples.", mark=["dudley", "pot"]),
             B("At noon, the sauce is sweet, and a small boy asks for more.", mark=["pot"]),
             B("In your code, look for each parameter that only takes values of `T`. Give it `in`.",
               "In your code, look for each parameter that only takes values of T. Give it in.",
               mark=["bin"], notes=[["left", "only takes? in", "sand"]]),
             B("In Java, give it question mark super. And when a parameter gives and takes, keep the plain `T`.",
               "In Java, give it question mark super. And when a parameter gives and takes, keep the plain T.",
               mark=["bin"], notes=[["left", "only takes? in", "sand"], ["left", "Java: ? super", "sand"],
                                    ["right", "gives and takes? T", "sand"]]),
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

out = ROOT / "content/story/gen-05.json"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
print("wrote", out.relative_to(ROOT))
