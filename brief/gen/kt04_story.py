#!/usr/bin/env python3
"""The story video of kt-04, "Type-safe DSLs with lambdas with receivers": writes content/story/kt-04.json
(rules: brief/STORY.md).

The plan:
- The place: your wedding office, in the week before a wedding on Saturday.
- The people: Barry (your new helper: the code in a block, he writes on the sheet in his hand), Daphne (the bride)
  and a lady from the hotel (Java, who names each sheet).
- The stake: a line on the wrong sheet: Barry writes five roses where the number of guests stands, and the kitchen
  lays five plates.
- The steps of the idea: a lambda with a receiver runs in an object (StringBuilder.() -> Unit, a Function1 for the
  JVM); a DSL is a builder class plus an entry function, with each check in its place (in the block, or in build());
  a name falls through to the outer builder; @DslMarker on each builder, and where the marker works; buildList,
  buildMap and buildString; Java calls the DSL with return Unit.INSTANCE, or through a Consumer (the six parts of the
  lesson, in order).
- The first fix that fails: a cover on only one sheet: a new sheet with no mark lets the mistake back.
- The turn: paper with the mark already on it: a marker on a superclass, or on each builder.
- The real thing: ticket and the JVM type Function1, ParcelBuilder with item() and build() and its output,
  FallThroughDemo and its output, the FormDsl marker and its error, the table of marker places, BuildersDemo and its
  output, JavaCallsDemo and parcelForJava.
- The cost or the limit: the marker checks only the place of a word, not a value; a marker on a function does
  nothing; Java needs return Unit.INSTANCE, or a second entry function with a Consumer.
- The return: Saturday comes, and each guest has a plate. In your own DSL, look for a block in a block, write an
  outer name there, and see if it compiles.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def B(say, voice=None, **kw):
    b = {"say": say}
    if voice:
        b["voice"] = voice
    b.update(kw)
    return b


OFFICE = ["barry", "form", "bride", "table"]

STORY = {
    "slug": "kt-04", "lesson": "kt-04", "section": 0,
    "title": "The sheet in his hand: a DSL with lambdas with receivers",
    "chapter": "Step",
    "plan": [l.strip("- ") for l in __doc__.split("The plan:")[1].strip().splitlines() if l.startswith("- ")],
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric wedding office. A large form on a clipboard stands in the middle, with a smaller sheet on top "
           "of it. Barry sits at a desk, Daphne the bride waits, and a long table with a cake is at the right side.",
    "legend": [["a line that he writes", "mine"], ["a finished sheet", "req"], ["a line on the wrong sheet", "kill"]],
    "view": {"wide": [-350, -206, 700, 440], "phone": [-170, -220, 340, 464]},
    "slots": {
        "left": {"wide": [-196, -186]}, "right": {"wide": [196, -186]},
        "low": {"wide": [0, 210]},
    },
    "things": {
        "barry": {"kind": "ServiceDesk", "at": [-13, 0], "name": "Barry",
                  "opts": {"sign": "office", "shirt": "green", "skin": "deep", "hair": "#2a211b"}},
        "form": {"kind": "ClipForm", "at": [0, 0], "name": "The form", "opts": {"main": ["Daphne", "May", ""]}},
        "bride": {"kind": "Person", "at": [0, -13], "name": "Daphne",
                  "opts": {"shirt": "#f5f1ea", "skin": "mid", "hair": "#5b3a24", "bun": True, "face": "right"}},
        "parcel": {"kind": "Parcel", "at": [0, 13], "name": "Parcel", "tag": "over", "opts": {"label": "P-19"}},
        "lady": {"kind": "Visitor", "at": [0, 13], "name": "Hotel lady", "tag": "over",
                 "opts": {"shirt": "blue", "skin": "light", "hair": "#a5632f", "cap": "#7a5fc0", "face": "left"}},
        "table": {"kind": "WeddingTable", "at": [13, 0], "name": "The table", "opts": {"plates": 8}},
    },
    "links": {
        "bf": ["barry", "form"], "fd": ["form", "bride"], "fp": ["form", "parcel"], "lf": ["lady", "form"], "ft": ["form", "table"],
    },
    "steps": [
        # ---- part 0: a lambda that runs in an object
        {"part": 0, "title": "Barry writes a word, and nobody asks on which sheet",
         "chips": ["One large form for a wedding", "A sheet in his hand", "A word with no sheet named"],
         "show": OFFICE,
         "beats": [
             B("Daphne marries on Saturday, and your office plans her party. All of it is on one large form, on a clipboard.",
               mark=["bride", "form"]),
             B("You give Barry, your new helper, the sheet for the flowers. He writes: roses, white.",
               mark=["barry"], set={"form": {"head": "flowers", "top": ["roses", "white"]}}, move=[["bf", "mine", 500]]),
             B("He does not write on which sheet. He has the sheet in his hand.", mark=["form"]),
             B("That is comfortable. But who gives him the sheet, and who checks it?", mark=["barry"]),
         ]},
        {"part": 0, "title": "The sheet in his hand is the receiver",
         "chips": ["`block: StringBuilder.() -> Unit`", "The lambda runs in an object", "`Function1` for the JVM"],
         "show": OFFICE, "set": {"form": {"head": "flowers", "top": ["roses", "white"]}},
         "code": {"title": "ReceiverDemo.kt, and the Java twin", "lines": [
             "fun ticket(block: StringBuilder.() -> Unit)",
             "  = StringBuilder().apply(block).toString()",
             "",
             "ticket { append(\"flyer.pdf x \")",
             "         append(250) }",
             "ticketJava(sb -> sb.append(\"menu.pdf x \")",
             "                   .append(40));  // Java",
             "JVM type of withReceiver: ...Function1"]},
         "beats": [
             B("Now the code. A print shop makes a ticket for each job, for example flyer dot P D F, times two hundred fifty.",
               mark=["form"], line=[3]),
             B("In a call such as `sb.append`, the object `sb` is the receiver: the object that gets the call.",
               "In a call such as S B dot append, the object S B is the receiver: the object that gets the call.",
               mark=["form"], line=[5], notes=[["left", "the sheet: the receiver", "sand"]]),
             B("In the Java lambda, you must name it. In the Kotlin lambda, it is `this`, and you can leave `this` out.",
               "In the Java lambda, you must name it. In the Kotlin lambda, it is this, and you can leave this out.",
               mark=["barry"], line=[3, 5]),
             B("So you write a type in front of the parentheses: `StringBuilder.() -> Unit`. This is a function type with a receiver.",
               "So you write a type in front of the parentheses: StringBuilder, dot, parentheses, arrow, Unit. This is a function type with a receiver.",
               mark=["form"], line=[0]),
             B("What does the JVM know about the receiver? Nothing, and the demo printed `Function1`: an interface for a function with one parameter.",
               "What does the JVM know about the receiver? Nothing, and the demo printed function one: an interface for a function with one parameter.",
               mark=["form"], line=[7], notes=[["right", "the JVM: one parameter", "plain"]]),
             B("The receiver is that parameter. So you can call the lambda as `sb.withReceiver()`, or as `withReceiver(sb)`, and Java sees one parameter.",
               "The receiver is that parameter. So you can call the lambda on S B, or pass S B to it, and Java sees one parameter.",
               mark=["form"], line=[7]),
             B("The receiver exists only in your source code. That is enough to build a small language for one job: a DSL, a domain-specific language.",
               "The receiver exists only in your source code. That is enough to build a small language for one job: a D S L, a domain-specific language.",
               mark=["form"], notes=[["right", "the JVM: one parameter", "plain"], ["right", "a DSL: a small language", "sand"]]),
         ]},
        # ---- part 1: a builder class and an entry function
        {"part": 1, "title": "Each thing is light, and the parcel is too heavy",
         "chips": ["`parcel(\"P-17\") { ... }`", "Make, fill, then `build()`", "An error in the sum"],
         "show": ["barry", "form", "bride", "parcel"], "set": {"form": {"main": ["parcel", "", ""], "head": "things", "top": []}},
         "beats": [
             B("Who gives Barry the sheet? You take an empty sheet, Barry fills it, and you make the order from it.",
               mark=["form"], move=[["bf", "mine", 400], ["fp", "req", 1600]]),
             B("Today it is a parcel with the menus. If one thing has a wrong weight, you stop him at that line.",
               mark=["barry"], set={"form": {"top": ["menus", "900 g"]}}, notes=[["left", "one value: at its line", "plain"]]),
             B("But each thing can be right, and the parcel is too heavy all the same. You see that only at the end.",
               mark=["parcel"], set={"form": {"top": ["menus 900", "1,400 g"]}}, notes=[["right", "the sum: at the end", "danger"]]),
             B("In the code, the sheet is a builder class. You are the entry function.",
               mark=["form"], notes=[["left", "the sheet: a builder", "sand"]]),
         ]},
        {"part": 1, "title": "Check one value in item(), the sum in build()",
         "chips": ["`class ParcelBuilder`", "`require` in two places", "`items.toList()`: a copy"],
         "flat": {"code": {"title": "ParcelDemo.kt, and its output", "lines": [
             "class ParcelBuilder(private val id: String) {",
             "    var note = \"\"",
             "    fun item(name: String, grams: Int) {",
             "        require(grams > 0) { \"$name has $grams g\" }",
             "        items += Item(name, grams) }",
             "    fun build(): Parcel { val total = items.sumOf { ... }",
             "        require(total <= LIMIT_GRAMS) { ... }",
             "        return Parcel(id, note, items.toList()) } }",
             "fun parcel(id: String, block: ParcelBuilder.() -> Unit) =",
             "    ParcelBuilder(id).apply(block).build()",
             "val menus = parcel(\"P-17\") { note = \"ring the bell\"",
             "    item(\"menus\", 900); item(\"flyers\", 600) }",
             "in the block: menus has -900 g",
             "in build():  parcel P-19 has 2300 g, and the limit is 2000 g"]}},
         "beats": [
             B("The words of this DSL are `note` and `item`: a property and a function of an ordinary class.",
               "The words of this DSL are note and item: a property and a function of an ordinary class.", line=[1, 2]),
             B("The entry function makes the builder, runs your block on it, and gives the result of `build` back.",
               "The entry function makes the builder, runs your block on it, and gives the result of build back.", line=[8, 9]),
             B("So the call reads like a small form. Kotlin calls this a type-safe builder, and you need no library for it.",
               line=[10, 11]),
             B("Check one value in the function that gets it. Then the error comes from the wrong line: menus has minus nine hundred grams.",
               line=[3, 12]),
             B("Check a rule between values in `build`, because only `build` sees them all.",
               "Check a rule between values in build, because only build sees them all.", line=[5, 6]),
             B("A parcel of the shop can have two thousand grams. Parcel nineteen had two thousand three hundred, and it stopped in `build`.",
               "A parcel of the shop can have two thousand grams. Parcel nineteen had two thousand three hundred, and it stopped in build.",
               line=[6, 13]),
             B("`build` also makes a copy of the list. Without the copy, a later call of the builder changes a finished parcel.",
               "Build also makes a copy of the list. Without the copy, a later call of the builder changes a finished parcel.",
               line=[7]),
             B("Do you need a DSL for each class? No, for five flat fields, a constructor with named arguments is shorter.",
               line=[10]),
             B("A DSL is good for data with parts in parts.",
               line=[10]),
         ]},
        # ---- part 2: a name that your block does not have
        {"part": 2, "title": "Five roses, and now the table has five plates",
         "chips": ["`copies = 5` in `customer { }`", "The name goes to the outer form", "A wrong line that compiles"],
         "show": OFFICE,
         "set": {"form": {"main": ["Daphne", "guests 250", ""], "head": "flowers", "top": ["roses", ""]}, "table": {"plates": 8}},
         "beats": [
             B("Then you go to lunch. Barry wants five roses, but the sheet for the flowers has no line for a number.",
               mark=["barry"]),
             B("So he looks at the sheet below it. That sheet has such a line, and he writes his five there.",
               mark=["form"], move=[["bf", "kill", 400]], set={"form": {"main": ["Daphne", "guests 5", ""], "bad": 1}},
               notes=[["left", "250 is now 5", "danger"]]),
             B("It was the number of the guests. The kitchen lays five plates.",
               mark=["table"], move=[["ft", "kill", 300]], set={"table": {"plates": 5}}),
             B("Nobody saw an error. Why did the line go to the sheet below?", mark=["form"]),
         ]},
        {"part": 2, "title": "A name with no object goes to the outer builder",
         "chips": ["`FallThroughDemo`", "Two receivers in one block", "`@DslMarker`"],
         "flat": {"code": {"title": "FallThroughDemo.kt and DslMarkerDemo.kt", "lines": [
             "openForm(\"ord-18\") {",
             "    copies = 250",
             "    customer {",
             "        name = \"Corner Bakery\"",
             "        copies = 5          // the form, not the customer",
             "        deliverTo { name = \"oops\" }",
             "    } }",
             "ord-18: 5 copies for Corner Bakery, deliver to oops",
             "@DslMarker",
             "@Target(AnnotationTarget.CLASS, AnnotationTarget.TYPE)",
             "annotation class FormDsl",
             "@FormDsl class ContactBuilder { ... }",
             "@FormDsl class OrderFormBuilder(...) { ... }",
             "e: 'var copies: Int' cannot be called in this context ..."]}},
         "beats": [
             B("In the code, an order form has a section for the customer. Around it is the form, with the number of copies.",
               line=[0, 1, 2]),
             B("The section `customer` has no `copies` and no `deliverTo`. Make a guess: does this compile?",
               "The section customer has no copies and no deliver to. Make a guess: does this compile?", line=[4, 5]),
             B("It compiles, and it prints five copies for Corner Bakery, deliver to oops. There is no error and no warning.",
               line=[7]),
             B("In the block of `customer`, two objects can be `this`: the builder of the section, and the builder of the form.",
               "In the block of customer, two objects can be this: the builder of the section, and the builder of the form.",
               line=[2, 3]),
             B("A name with no object in front goes to the nearest one first. If that one does not have it, Kotlin asks the next one.",
               line=[4]),
             B("The fix is a marker. Make an annotation with `@DslMarker` on it, and put your annotation on the two builders.",
               "The fix is a marker. Make an annotation with DSL marker on it, and put your annotation on the two builders.",
               line=[8, 9, 10, 11, 12]),
             B("Now only the nearest builder is `this` in a block. The wrong line gives: cannot be called in this context with an implicit receiver.",
               "Now only the nearest builder is this in a block. The wrong line gives: cannot be called in this context with an implicit receiver.",
               line=[13]),
             B("Implicit means: with no object in front. If you want the form on purpose, name it: `this@orderForm.copies`.",
               "Implicit means: with no object in front. If you want the form on purpose, name it: this at order form, dot copies.",
               line=[4]),
         ]},
        # ---- part 3: where the marker works
        {"part": 3, "title": "A cover on only one sheet stops nothing",
         "chips": ["`@FormDsl` on each builder", "The near one hides the outer one", "A marker on a function: no effect"],
         "show": OFFICE,
         "set": {"form": {"main": ["Daphne", "guests 250", ""], "head": "music", "top": ["band", ""], "cover": True}, "table": {"plates": 8}},
         "code": {"title": "Compiled with Kotlin 2.4.21", "lines": [
             "The marker is on        Stops the line?",
             "each builder class      yes",
             "one superclass of all   yes",
             "the type of the block   yes",
             "a type alias            yes, TYPEALIAS",
             "a function              no",
             "",
             "phone required for 'oops'"]},
         "beats": [
             B("You put a cover on the sheet below, so Barry must say its name first.",
               mark=["form"], notes=[["right", "the cover: a marker", "mint"]]),
             B("Then the form gets a new sheet for the music. You forget the mark on it, and Barry makes his mistake again.",
               mark=["form"], move=[["bf", "kill", 400]], set={"form": {"cover": False}},
               notes=[["left", "one marker: it compiles", "danger"]]),
             B("The rule needs two builders with the same marker: the near one hides the outer one. Take the marker away from one, and the wrong line compiles again.",
               mark=["form"], line=[1]),
             B("In the demo with one marker, the program then stopped: phone required for oops. Here you had luck, because the builder checks the phone.",
               mark=["barry"], line=[7]),
             B("So you buy paper with the mark already on it. In the code, the paper is a superclass with the marker, and all builders extend it.",
               mark=["form"], set={"form": {"cover": True}}, line=[2], notes=[["right", "a superclass: all marked", "mint"]]),
             B("For a builder from a library, put the marker on the type of the block, because you cannot change the class.",
               mark=["form"], line=[3]),
             B("On a function, the marker does nothing, and the compiler only warns. With `@Target` on your annotation, the compiler refuses it.",
               "On a function, the marker does nothing, and the compiler only warns. With a target annotation on your annotation, the compiler refuses it.",
               mark=["form"], line=[5]),
             B("The marker checks the place of a word, and nothing more. The limit of two thousand grams is still a check at run time.",
               mark=["form"]),
         ]},
        # ---- part 4: the builders of the standard library
        {"part": 4, "title": "Daphne fills one list, and then it gets a seal",
         "chips": ["`buildList { add(...) }`", "Open in the block, closed after it", "A late line in a closed list"],
         "show": OFFICE, "set": {"form": {"main": ["guests", "", ""], "top": []}},
         "code": {"title": "BuildersDemo.kt, and its output", "lines": [
             "val lines = buildList {",
             "  inside = this",
             "  add(Line(\"flyer.pdf\", 250, 1))",
             "  add(Line(\"menu.pdf\", 40, 8))",
             "  if (size == 2) add(Line(\"cover...\", 1, 1))",
             "}",
             "the built list is read-only: Unsupported...",
             "the list of the block is the result: true"]},
         "beats": [
             B("For a plain list of guests, do you need a form? No, the shop sells ready lists.",
               mark=["bride"]),
             B("Daphne writes the names of her guests on one list, and nobody disturbs her.",
               mark=["bride"], move=[["fd", "mine", 400, "back"], ["fd", "mine", 1400, "back"]],
               set={"form": {"main": ["guests", "Aunt", "Uncle"]}}),
             B("When she puts her pen down, you put a seal on the list. It is the same sheet, and you copy nothing.",
               mark=["form"], set={"form": {"shut": True}}, notes=[["right", "the same object", "mint"]]),
             B("In the code, `buildList` gives you an open list in the block. `this` is a mutable list, so `add` and `size` work.",
               "In the code, build list gives you an open list in the block. This is a mutable list, so add and size work.",
               mark=["form"], line=[0, 2, 3, 4]),
             B("Is the result a copy? The demo keeps the list of the block, and compares it later: it is the same object.",
               mark=["form"], line=[1, 7]),
             B("One hour later, Daphne remembers a cousin. The seal says no.",
               mark=["bride"], move=[["fd", "kill", 400, "back"]], notes=[["left", "a late add: refused", "danger"]]),
             B("After the block, `add` throws an exception, also when you cast the result to a mutable list.",
               "After the block, add throws an exception, also when you cast the result to a mutable list.",
               mark=["form"], line=[6]),
             B("In Java, `List.copyOf` makes a second list, and the first one stays open. `buildMap` and `buildString` work like `buildList`.",
               "In Java, list dot copy of makes a second list, and the first one stays open. Build map and build string work like build list.",
               mark=["form"]),
         ]},
        # ---- part 5: Java calls your DSL
        {"part": 5, "title": "The lady from the hotel names each sheet",
         "chips": ["`return Unit.INSTANCE`", "Java names the builder", "`parcelForJava` with a `Consumer`"],
         "show": ["barry", "form", "bride", "lady", "table"],
         "set": {"form": {"main": ["Daphne", "guests 250", ""], "head": "hotel", "top": []}},
         "code": {"title": "JavaCallsDemo.kt and the Java twin", "lines": [
             "f.customer(p -> {",
             "  p.setName(\"Corner Bakery\");",
             "  return Unit.INSTANCE; });   // Java",
             "",
             "fun parcelForJava(id: String,",
             "    block: Consumer<ParcelBuilder>) =",
             "  parcel(id) { block.accept(this) }",
             "e: bad return type in lambda expression"]},
         "beats": [
             B("Then the hotel sends a lady for the rooms. On each line, she writes the name of the sheet.",
               mark=["lady"], move=[["lf", "mine", 400], ["lf", "mine", 1600]], set={"form": {"top": ["f: rooms", "f: keys"]}}),
             B("At the end of each sheet, she gives a receipt back, also an empty one.", mark=["lady"]),
             B("In the code, she is Java. Her lambda names its parameter, so each line shows which object changes.",
               mark=["lady"], line=[0, 1]),
             B("For Java, the block is a function one, and it must give an object back. A Kotlin function with no result gives `Unit`.",
               "For Java, the block is a function one, and it must give an object back. A Kotlin function with no result gives Unit.",
               mark=["lady"], line=[2]),
             B("So each Java block must end with return unit instance. Without the line, the Java compiler says: bad return type in lambda expression.",
               mark=["lady"], line=[2, 7], notes=[["left", "no return: an error", "danger"]]),
             B("If she comes often, give her a second function with a `Consumer`. This interface of the JDK takes one value, and gives nothing back.",
               "If she comes often, give her a second function with a consumer. This interface of the JDK takes one value, and gives nothing back.",
               mark=["form"], line=[4, 5, 6], notes=[["right", "a Consumer: no return", "mint"]]),
             B("Give it a different name. With the same name, a Kotlin call with `it` stopped, because the compiler took the function with the receiver.",
               "Give it a different name. With the same name, a Kotlin call with it stopped, because the compiler took the function with the receiver.",
               mark=["form"], line=[4]),
             B("Java needs no marker either. The price is a name on each line.", mark=["lady"]),
         ]},
        {"part": 5, "title": "Saturday comes, and each guest has a plate",
         "chips": ["A builder and an entry function", "One marker on each builder", "A second door for Java"],
         "show": OFFICE,
         "set": {"form": {"main": ["Daphne", "guests 250", ""], "head": "flowers", "top": ["roses 5", ""], "cover": True}, "table": {"plates": 8}},
         "beats": [
             B("Barry writes five roses on the sheet for the flowers. The cover keeps the number of the guests safe.",
               mark=["barry"], move=[["bf", "mine", 400]]),
             B("Saturday comes. Daphne walks into the hall, and each guest has a plate.",
               mark=["bride", "table"], move=[["ft", "req", 400]], notes=[["right", "250 plates", "mint"]]),
             B("In your own DSL, look for a block in a different block. Write a name of the outer builder there, and look if it compiles.",
               mark=["form"], notes=[["left", "an outer name compiles?", "sand"]]),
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

out = ROOT / "content/story/kt-04.json"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
print("wrote", out.relative_to(ROOT))
