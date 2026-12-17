#!/usr/bin/env python3
"""The story video of pat-03, "Builder and Prototype": writes content/story/pat-03.json (rules: brief/STORY.md).

The plan:
- The place: your party hire company, which lends tables, chairs and glasses.
- The people: Bridget, who writes the forms, and Greg, who drives the van.
- The stake: a box of glasses must be at a party today, and the form does not say it.
- The steps of the idea: named arguments and defaults; a builder that only collects, and a record that checks; a
  Kotlin DSL and @DslMarker; a copy shares the list (shallow copy, Prototype); a template that is safe to copy; copy()
  goes around a private constructor (the six parts, in order).
- The first fix that fails: a copy of a good form; two parties share one list on the board, and one change is in both.
- The turn: each form has its own printed list, and the check is in the form (the compact constructor, init), and not
  at the desk (the builder, the factory).
- The real thing: LabelDemo, the UML class diagram of Builder, DeliveryRequest and its builder, the DSL of DslScope,
  the UML class diagram of Prototype, CopyTrap, SafeCopy, Email and Price.
- The cost or the limit: @JvmOverloads leaves out parameters only from the end; a DSL is only for data in levels; a
  copy is as safe as the parts that it shares.
- The return: the glasses come in time. In your code, look for a row of booleans, a rule only in a builder or a
  factory, and a copy that shares a list that can change.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from flat import uml  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]


def B(say, voice=None, **kw):
    b = {"say": say}
    if voice:
        b["voice"] = voice
    b.update(kw)
    return b


DESK = ["bri", "form", "greg"]
ALL = DESK + ["board", "copy"]
GOOD = {"names": True, "stamp": True, "ticks": [1, 0, 1, 0, 0, 0, 0]}

# the roles of Builder: the client, the builder that collects, and the product that checks
BUILDER = uml([
    {"id": "client", "name": "main()", "st": "client", "x": 110, "y": 90, "methods": ["builder(address)"]},
    {"id": "builder", "name": "DeliveryRequest.Builder", "st": "builder", "x": 470, "y": 120,
     "fields": ["- speed = \"STANDARD\"", "- notes: Map", "- retries = 0"],
     "methods": ["+ speed(s): Builder", "+ note(k, v): Builder", "+ retries(n): Builder", "+ build(): DeliveryRequest"]},
    {"id": "product", "name": "DeliveryRequest", "st": "record", "x": 470, "y": 390,
     "methods": ["DeliveryRequest { checks }", "withWindow(w): DeliveryRequest"]},
], [
    {"id": "use", "from": "client", "to": "builder", "kind": "uses", "label": "collect"},
    {"id": "build", "from": "builder", "to": "product", "kind": "depends", "label": "build()"},
], label="A UML class diagram of Builder: main uses DeliveryRequest.Builder, which collects the values, and build() makes "
         "the record DeliveryRequest, which has the checks.")

# the roles of Prototype: a client copies an existing object; the copy shares what its fields point to
PROTO = uml([
    {"id": "client", "name": "main()", "st": "client", "x": 400, "y": 70, "methods": ["copy(id = \"c2\")"]},
    {"id": "cart", "name": "Cart", "st": "data class", "x": 170, "y": 230,
     "fields": ["id: String", "items: MutableList"], "methods": ["copy(...): Cart"]},
    {"id": "box", "name": "SafeBox", "st": "prototype", "x": 620, "y": 230,
     "fields": ["customer: String", "tags: List<String>"], "methods": ["forCustomer(name)", "withTag(tag)"]},
    {"id": "mlist", "name": "MutableList", "x": 170, "y": 410, "st": "can change", "methods": ["[bread, milk]"]},
    {"id": "ilist", "name": "List.copyOf", "x": 620, "y": 410, "st": "cannot change", "methods": ["[weekly]"]},
], [
    {"id": "c1", "from": "client", "to": "cart", "kind": "uses", "label": "copy()"},
    {"id": "c2", "from": "client", "to": "box", "kind": "uses", "label": "forCustomer()"},
    {"id": "hm", "from": "cart", "to": "mlist", "kind": "holds", "label": "shared"},
    {"id": "hi", "from": "box", "to": "ilist", "kind": "holds", "label": "shared, safe"},
], label="A UML class diagram of Prototype: main copies a Cart, which holds a MutableList that the copies share, and a "
         "SafeBox, which holds an unmodifiable list.")

STORY = {
    "slug": "pat-03", "lesson": "pat-03", "section": 0,
    "title": "A form, a pad and a copy machine: Builder and Prototype",
    "chapter": "Step",
    "plan": [l.strip("- ") for l in __doc__.split("The plan:")[1].strip().splitlines() if l.startswith("- ")],
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric office of a party hire company. A paper form with boxes to tick stands between a clerk with a stamp and a driver with a van.",
    "legend": [["a form", "req"], ["a copy", "mine"], ["a wrong order", "kill"]],
    "view": {"wide": [-350, -206, 700, 424], "phone": [-170, -220, 340, 442]},
    "slots": {"left": {"wide": [-196, -186]}, "right": {"wide": [196, -186]}, "low": {"wide": [0, 196]}},
    "things": {
        "bri": {"kind": "StampDesk", "at": [-13, 0], "name": "Bridget", "opts": {"shirt": "purple", "skin": "mid", "hair": "#3b2a20", "bun": True, "paper": False}},
        "form": {"kind": "TickForm", "at": [0, 0], "name": "Form"},
        "greg": {"kind": "Van", "at": [13, 0], "name": "Greg's van"},
        "board": {"kind": "WallBoard", "at": [0, 13], "name": "List on the board", "tag": "over", "opts": {"rows": ["tables", "", ""]}},
        "copy": {"kind": "CopyMachine", "at": [0, -13], "name": "Copy machine"},
    },
    "links": {
        "bf": ["bri", "form"], "fg": ["form", "greg"], "fb": ["form", "board"], "cf": ["copy", "form", {"variant": "dashed"}],
    },
    "steps": [
        # ---- part 0: named arguments and defaults
        {"part": 0, "title": "One wrong tick sends the glasses late",
         "chips": ["A party hire company", "Seven boxes, no words", "A wrong label, no error"],
         "show": DESK,
         "beats": [
             B("Your company lends tables, chairs and glasses for parties. Today, a box of glasses must be at a party.",
               mark=["greg"], notes=[["right", "glasses, today", "plain"]]),
             B("Bridget writes the forms, and Greg drives the van.", mark=["bri", "greg"]),
             B("Bridget wants two ticks on the form: fragile, and fast. The form has a row of seven empty boxes, and no words.",
               mark=["form"], move=[["bf", "req", 0]]),
             B("She puts the second tick one box too early. Greg reads fragile and this way up, so he drives there last.",
               mark=["form"], set={"form": {"ticks": [0, 0, 1, 1, 0, 0, 0], "bad": True}}, move=[["fg", "kill", 0]],
               notes=[["left", "one tick too early", "danger"]]),
             B("The glasses come late, and nobody saw an error. How can a form stop such a mistake?", mark=["greg"]),
         ]},
        {"part": 0, "title": "Give each argument a name and a default",
         "chips": ["`OldLabel` with seven arguments", "Named arguments in Kotlin", "`init` has the rules"],
         "show": DESK,
         "set": {"form": {"ticks": [0, 0, 1, 1, 0, 0, 0], "bad": True}},
         "code": {"title": "LabelDemo.kt", "lines": [
             "OldLabel(\"12 Mill Lane\", \"Anna\",",
             "  true, true, false, 2, null)",
             "// seven arguments: FRAGILE THIS-WAY-UP x2",
             "",
             "Label(\"12 Mill Lane\", \"Anna\",",
             "  fragile = true, copies = 2)",
             "",
             "init { require(copies >= 1) { ... } }"]},
         "beats": [
             B("In the code, the form is a constructor call, and a tick is a `true` in a row of arguments.",
               "In the code, the form is a constructor call, and a tick is a true in a row of arguments.",
               mark=["form"], line=[0, 1]),
             B("The old label has seven parameters, and three of them are booleans. Only the position says what each one means.",
               mark=["form"], line=[1]),
             B("The second `true` was one place too early. The label said fragile, this way up, two copies.",
               "The second true was one place too early. The label said fragile, this way up, two copies.",
               mark=["form"], line=[1, 2]),
             B("The compiler said nothing, because each argument has the correct type.", mark=["form"], line=[2]),
             B("Kotlin has the repair in the language. Give each optional parameter a default, and name the arguments at the call.",
               mark=["form"], set={"form": {"ticks": [0, 0, 1, 0, 1, 0, 0], "bad": False, "names": True}},
               line=[4, 5], notes=[["right", "each box has a word", "mint"]]),
             B("Now each box has a word. A named argument cannot go to the wrong place, and the other ones keep their defaults.",
               mark=["form"], line=[5]),
             B("The block `init` has the rules. It runs each time that an object is made.",
               "The block init has the rules. It runs each time that an object is made.", mark=["form"], line=[7]),
             B("`copy` also makes an object, so a copy with zero copies was refused.",
               "Copy also makes an object, so a copy with zero copies was refused.", mark=["form"], line=[7]),
         ]},
        {"part": 0, "title": "Java has no names, so the position comes back",
         "chips": ["`@JvmOverloads`", "Six constructors", "No named arguments in Java"],
         "show": DESK,
         "set": {"form": {"ticks": [0, 0, 1, 0, 1, 0, 0], "names": True}},
         "code": {"title": "LabelDemo.java", "lines": [
             "// Java sees the Kotlin Label as one",
             "// constructor with seven parameters.",
             "// With @JvmOverloads: six constructors,",
             "// with [2, 3, 4, 5, 6, 7] parameters",
             "",
             "NewLabel.builder(\"12 Mill Lane\", \"Anna\")",
             "  .fragile().copies(2).build();"]},
         "beats": [
             B("Java has no named arguments and no defaults. It sees the Kotlin label as one constructor with seven parameters.",
               mark=["bri"], line=[0, 1]),
             B("Add `@JvmOverloads`, and Java sees six constructors, with two to seven parameters.",
               "Add J V M overloads, and Java sees six constructors, with two to seven parameters.",
               mark=["bri"], line=[2, 3], notes=[["left", "6 constructors: 2 to 7", "plain"]]),
             B("They leave out parameters only from the end. So the problem of the position comes back.",
               mark=["form"], line=[3], notes=[["right", "only from the end", "danger"]]),
             B("A Java team writes a builder. Each method has a name: fragile, copies, and then build.",
               mark=["bri"], line=[5, 6]),
         ]},
        # ---- part 1: when a builder is still useful
        {"part": 1, "title": "Bridget collects wishes, and a stamp checks",
         "chips": ["A pad of wishes", "One stamp for each form", "Three ways to a form"],
         "show": DESK,
         "set": {"form": {"names": True}},
         "beats": [
             B("Bridget takes a pad. On the telephone, a customer tells her one wish after the other, and she writes each one down.",
               mark=["bri"]),
             B("At the end, she makes one form from the pad. In the code, the pad is a builder.",
               mark=["form"], set={"form": {"ticks": [0, 0, 1, 0, 1, 0, 0], "names": True}}, move=[["bf", "req", 0]],
               notes=[["left", "the pad is a builder", "sand"]]),
             B("A builder is a helper object. It collects the values, and its method `build` makes the finished object.",
               "A builder is a helper object. It collects the values, and its method build makes the finished object.",
               mark=["bri"]),
             B("Where does the check go? Not on the pad, because some forms come by a different way.", mark=["bri"]),
             B("So each form gets a stamp when it is made. In the code, the stamp is the compact constructor of a record.",
               mark=["form"], set={"form": {"stamp": True}}, move=[["bf", "req", 0]],
               notes=[["right", "the stamp: the record checks", "mint"]]),
         ]},
        {"part": 1, "title": "Builder: the builder collects, the record checks",
         "chips": ["The roles of Builder", "`build()`", "Rules in the type"],
         "flat": {"svg": BUILDER},
         "beats": [
             B("Here are the roles of Builder in a class diagram."),
             B("The client asks for a builder, and gives one value after the other.", hi=["client", "use"]),
             B("The builder has the fields and the defaults, such as the speed standard and zero retries. It has no rules.",
               hi=["builder"]),
             B("Its method `build` makes the product. Here, the product is the record `DeliveryRequest`.",
               "Its method build makes the product. Here, the product is the record delivery request.",
               hi=["build", "product"]),
             B("The record has the rules, in its compact constructor. Each path to a request goes through it.",
               hi=["product"]),
             B("Use a builder when the callers are in Java, or when a loop or an `if` adds the parts. Else, a Kotlin class with defaults is sufficient.",
               "Use a builder when the callers are in Java, or when a loop or an if adds the parts. Else, a Kotlin class with defaults is sufficient.",
               hi=["builder"]),
         ]},
        {"part": 1, "title": "Three paths make a request, and one check runs",
         "chips": ["A compact constructor", "A wither", "`retries must be >= 0`"],
         "flat": {"code": {"title": "RecordBuilderDemo.java", "lines": [
             "record DeliveryRequest(String address, String speed,",
             "    Map<String, String> notes, Duration window,",
             "    int retries) {",
             "  DeliveryRequest {                  // each path runs this",
             "    Objects.requireNonNull(address, \"address\");",
             "    notes = Map.copyOf(notes);       // unmodifiable",
             "    if (retries < 0) throw new IllegalArgument...;",
             "  }",
             "  DeliveryRequest withRetries(int n) {",
             "    return new DeliveryRequest(address, ..., n);",
             "  }",
             "}",
             "",
             "wither:       retries must be >= 0, was -1"]}},
         "beats": [
             B("A compact constructor is the constructor of a record with no list of parameters.", line=[3]),
             B("Its body runs before Java stores the fields. So the line with `Map.copyOf` changes the value that the record stores.",
               "Its body runs before Java stores the fields. So the line with map copy of changes the value that the record stores.",
               line=[5]),
             B("A wither, such as `withRetries`, returns a copy with one field changed. Java twenty-five has no syntax for it.",
               "A wither, such as with retries, returns a copy with one field changed. Java twenty-five has no syntax for it.",
               line=[8, 9]),
             B("Three paths make a request: `build`, each wither, and `new`. All three go through the compact constructor.",
               "Three paths make a request: build, each wither, and new. All three go through the compact constructor.",
               line=[3]),
             B("The demo called the wither with minus one. The check of the record refused it.", line=[6, 13]),
             B("With the rule only in `build`, the wither and `new` go around it.",
               "With the rule only in build, the wither and new go around it.", line=[13]),
         ]},
        # ---- part 2: the Kotlin DSL
        {"part": 2, "title": "One line in the wrong block changes the driver",
         "chips": ["A round with stops", "A form inside a form", "The wrong builder listens"],
         "show": DESK,
         "set": {"form": GOOD},
         "beats": [
             B("A round of Greg has one driver and many stops. Each stop has its own small form, inside the large one.",
               mark=["greg"]),
             B("Bridget writes a note in the block of a stop. But the pen goes to the large form, and the driver changes.",
               mark=["form"], set={"form": {"bad": True, "note": "oops"}}, move=[["bf", "kill", 0]],
               notes=[["left", "driver=oops", "danger"]]),
             B("In the code, the round is a DSL. A DSL is a small language for one job, and in Kotlin you write it with lambdas.",
               mark=["form"]),
             B("In the inner block, two builders listen: the one for the stops, and the outer one for the round.",
               mark=["form"]),
             B("A marker on each builder lets only the nearest one listen. Then the same line stops the build.",
               mark=["bri"], set={"form": {"bad": False, "note": ""}}, notes=[["right", "a marker: a compiler error", "mint"]]),
         ]},
        {"part": 2, "title": "A lambda with receiver, and a marker",
         "chips": ["`RoundBuilder.() -> Unit`", "`@DslMarker`", "Only data in levels"],
         "flat": {"code": {"title": "DslScope.kt", "lines": [
             "@DslMarker annotation class RoundDsl",
             "",
             "fun round(block: RoundBuilder.() -> Unit): Round =",
             "    RoundBuilder().apply(block).build()",
             "",
             "val r = round {",
             "    driver = \"Sam\"",
             "    stops {",
             "        stop(\"o-101\", 2)",
             "        driver = \"oops\"     // the outer builder",
             "    }",
             "}",
             "",
             "Round(driver=oops, stops=[Stop(o-101, 2), ...])"]}},
         "beats": [
             B("This is the round in Kotlin. Sam is the driver, and each stop has an order and a number of parcels.",
               line=[5, 6, 7, 8]),
             B("The function `round` takes a lambda with receiver. In this lambda, `this` is the builder, so `driver` needs no prefix.",
               "The function round takes a lambda with receiver. In this lambda, this is the builder, so driver needs no prefix.",
               line=[2, 3]),
             B("Java has no such lambda. It gives the builder to the block as a parameter, and you write its name each time.",
               line=[2]),
             B("Now the trap. The line `driver = \"oops\"` is in the block of the stops, but it finds the outer builder.",
               "Now the trap. The line driver equals oops is in the block of the stops, but it finds the outer builder.",
               line=[9]),
             B("Without a marker, it compiled. The round printed the driver oops, and nothing warned you.", line=[13]),
             B("Declare an annotation with `@DslMarker`, and put it on each builder. Then only the nearest builder works with no prefix.",
               "Declare an annotation with D S L marker, and put it on each builder. Then only the nearest builder works with no prefix.",
               line=[0]),
             B("The same line gave a compiler error. Use a DSL only for data in levels, and named arguments for a flat label.",
               line=[9]),
         ]},
        # ---- part 3: a copy shares the list
        {"part": 3, "title": "Two forms, one board: glasses for both parties",
         "chips": ["The copy machine", "The list is on the board", "A change in both parties"],
         "show": ALL,
         "set": {"form": GOOD, "board": {"rows": ["tables", "", ""]}},
         "beats": [
             B("The next customer wants the same party. So Bridget puts the form into the copy machine, and writes a new name on the copy.",
               mark=["copy"], move=[["cf", "mine", 0]]),
             B("In the code, this is the pattern Prototype: copy an object that exists, and change some fields.",
               mark=["copy"], notes=[["left", "Prototype: copy, then change", "sand"]]),
             B("On the form is one line: the list is on the board. The second customer also wants glasses, so Bridget writes them there.",
               mark=["board"], set={"board": {"rows": ["tables", "!glasses", ""]}}, move=[["fb", "req", 0]]),
             B("Make a guess: what does the first party get?", mark=["form"]),
             B("The first party gets glasses too. Nobody asked for them.",
               mark=["form"], move=[["fb", "kill", 0, "back"]], notes=[["right", "glasses in both parties", "danger"]]),
         ]},
        {"part": 3, "title": "Prototype: the copy shares what its fields point to",
         "chips": ["The roles of Prototype", "`copy()` copies addresses", "A list that can change"],
         "flat": {"svg": PROTO},
         "beats": [
             B("Here is Prototype in a class diagram. The client makes a new object from an object that exists."),
             B("A Kotlin data class has `copy`. The client copies the cart, and gives the copy a new id.",
               "A Kotlin data class has copy. The client copies the cart, and gives the copy a new id.",
               hi=["client", "c1", "cart"]),
             B("But the field `items` has no list in it. It has a reference: the address of a list.",
               "But the field items has no list in it. It has a reference: the address of a list.", hi=["cart", "hm"]),
             B("`copy` copies the value of each field, so it copies the address. Two carts point to one list.",
               "Copy copies the value of each field, so it copies the address. Two carts point to one list.",
               hi=["hm", "mlist"]),
             B("This is a shallow copy. The board is the list, and each form has only its address.", hi=["mlist"]),
             B("The safe prototype is the box on the right. It shares a list that cannot change.",
               hi=["box", "hi", "ilist", "c2"]),
         ]},
        {"part": 3, "title": "Nobody put milk into the first cart",
         "chips": ["`CopyTrap`", "A reference, not a list", "`val` does not help"],
         "show": ALL,
         "set": {"form": GOOD, "board": {"rows": ["tables", "glasses", ""]}},
         "code": {"title": "CopyTrap.kt", "lines": [
             "val c1 = Cart(\"c1\", mutableListOf(\"bread\"))",
             "val c2 = c1.copy(id = \"c2\")",
             "c2.items += \"milk\"",
             "",
             "c1.items after changing c2: [bread, milk]"]},
         "beats": [
             B("The demo makes a cart with bread, copies it, and adds milk to the copy.",
               mark=["copy"], line=[0, 1, 2], move=[["cf", "mine", 0]]),
             B("Nobody put milk into the first cart. But Java and Kotlin printed the same line: bread, milk.",
               mark=["board"], line=[4], notes=[["left", "c1: [bread, milk]", "danger"]]),
             B("For a number or a `String`, this is not a problem, because nobody can change them.",
               "For a number or a string, this is not a problem, because nobody can change them.", mark=["form"]),
             B("It is a problem for a field that can change: a mutable list, a hash map, an array.", mark=["board"]),
             B("And `val` does not help. It stops a new address in the field, and not a change of the list.",
               "And val does not help. It stops a new address in the field, and not a change of the list.",
               mark=["board"], line=[0]),
         ]},
        # ---- part 4: a template that is safe to copy
        {"part": 4, "title": "A printed list that nobody can change",
         "chips": ["`List.copyOf(tags)`", "Share it, or make a new list", "`clone()` is shallow"],
         "show": ALL,
         "set": {"form": GOOD, "board": {"rows": ["tables", "", ""], "name": "Printed list"}},
         "code": {"title": "Output of SafeCopy", "lines": [
             "clone():     template [weekly, no nuts],",
             "             Anna [weekly, no nuts]",
             "caller adds: template [weekly, sneaky]",
             "own copy:    template [weekly],",
             "             Anna [weekly, no nuts]",
             "add to it:   refused,",
             "             UnsupportedOperationException"]},
         "beats": [
             B("Bridget makes one model form, with a printed list on it. Nobody can write on a print.",
               mark=["board"], notes=[["right", "a printed list", "mint"]]),
             B("Each copy can share the print, and that costs nothing. A customer with an extra wish gets a new print.",
               mark=["copy"], move=[["cf", "mine", 0], ["cf", "mine", 900]]),
             B("The first of three boxes uses `clone`, the old tool of Java. The template got the tag no nuts of Anna.",
               "The first of three boxes uses clone, the old tool of Java. The template got the tag no nuts of Anna.",
               mark=["copy"], line=[0, 1]),
             B("`Object.clone` is shallow too. Do not use it.", "Object clone is shallow too. Do not use it.",
               mark=["copy"], line=[0]),
             B("The second box stores the list of the caller. The caller adds to it later, so the template changes.",
               mark=["board"], line=[2]),
             B("The third box owns its own unmodifiable copy. The template stays the same, and an add is refused.",
               mark=["board"], line=[3, 4, 5, 6], notes=[["left", "the template stays", "mint"]]),
         ]},
        {"part": 4, "title": "The box owns its list; tags make new lists",
         "chips": ["`record SafeBox`", "`tags + tag` in Kotlin", "A read-only `List` can still change"],
         "flat": {"code": {"title": "SafeCopyJava.java, and Kotlin", "lines": [
             "record SafeBox(String customer, List<String> tags) {",
             "  SafeBox {",
             "    tags = List.copyOf(tags);",
             "  }",
             "  SafeBox forCustomer(String name) {",
             "    return new SafeBox(name, tags);      // share it",
             "  }",
             "  SafeBox withTag(String tag) {",
             "    List<String> more = new ArrayList<>(tags);",
             "    more.add(tag);                       // a new list",
             "    return new SafeBox(customer, more);",
             "  }",
             "}",
             "fun withTag(tag: String) = SafeBox(customer, tags + tag)"]}},
         "beats": [
             B("In the code, the print is an unmodifiable copy of the list. The compact constructor makes it.", line=[2]),
             B("A new customer shares the list with the template. That is safe, because nobody can change the list.",
               line=[4, 5]),
             B("A new tag makes a new list, and the old list stays as it was. In Kotlin, plus gives a new list.",
               line=[7, 8, 9, 10, 13]),
             B("A Kotlin `List` is read-only: the type has no `add`. But a person with a mutable list can still change the list behind it.",
               "A Kotlin List is read-only: the type has no add. But a person with a mutable list can still change the list behind it.",
               line=[2]),
             B("A copy is as safe as the parts that it shares. So share only parts that cannot change.", line=[5]),
         ]},
        # ---- part 5: copy() goes around a private constructor
        {"part": 5, "title": "A copy skips the desk, so the form checks",
         "chips": ["`Email private constructor`", "`copy()` is public", "`init`, or `@ConsistentCopyVisibility`"],
         "show": ALL,
         "set": {"form": GOOD, "board": {"rows": ["tables", "", ""], "name": "Printed list"}},
         "code": {"title": "CopyTrap.kt", "lines": [
             "data class Email private constructor(",
             "    val value: String) { ... of(raw) ... }",
             "email.copy(value = \"not-an-email\")",
             "// copy() skipped the factory:",
             "//   Email(value=not-an-email)",
             "",
             "Price(5).copy(cents = -1)",
             "// negative price: -1"]},
         "beats": [
             B("Bridget checks each form at her desk. But the copy machine is behind the desk, and it asks nobody.",
               mark=["copy"], set={"form": {"stamp": False, "bad": True}}, move=[["cf", "kill", 0]]),
             B("In the code, the desk is a factory with a check, and the constructor of `Email` is private.",
               "In the code, the desk is a factory with a check, and the constructor of Email is private.",
               mark=["bri"], line=[0, 1]),
             B("The `copy` of a data class is public, although the constructor is private. So a copy made an email with no at sign.",
               "The copy of a data class is public, although the constructor is private. So a copy made an email with no at sign.",
               mark=["copy"], line=[2, 3, 4], notes=[["left", "copy(): no check", "danger"]]),
             B("Kotlin two point four warns at the call. In version two point five, it becomes an error.",
               mark=["copy"], line=[2]),
             B("The first repair: put the rule into `init`. `copy` calls the constructor, so the rule runs.",
               "The first repair: put the rule into init. Copy calls the constructor, so the rule runs.",
               mark=["form"], set={"form": {"stamp": True, "bad": False}}, line=[6, 7], notes=[["right", "init: -1 refused", "mint"]]),
             B("The second repair: `@ConsistentCopyVisibility`. Then `copy` is as private as the constructor.",
               "The second repair: consistent copy visibility. Then copy is as private as the constructor.", mark=["bri"]),
             B("A Java record never had this hole. Its constructor cannot be more private than the record.", mark=["form"]),
         ]},
        {"part": 5, "title": "The glasses go out, with words on each box",
         "chips": ["Names, not positions", "Rules in the type", "Share only what cannot change"],
         "show": ALL,
         "set": {"form": {"names": True, "stamp": True, "ticks": [0, 0, 1, 0, 1, 0, 0]}, "board": {"rows": ["tables", "", ""], "name": "Printed list"}},
         "beats": [
             B("The next glasses go out. Each box has its word, the list is in print, and each form has its stamp.",
               mark=["form"], move=[["fg", "req", 0]]),
             B("Greg drives there first, and the glasses come in time.", mark=["greg"], notes=[["right", "in time", "mint"]]),
             B("Name the arguments, and give them defaults. Write a builder for Java callers, and put each rule into the type.",
               mark=["bri"]),
             B("A copy is shallow, so a template owns a list that nobody can change.", mark=["board"]),
             B("In your code, look for a row of booleans, and for a rule only in a builder or a factory.",
               mark=["form"], notes=[["left", "a row of booleans?", "sand"]]),
             B("Look also for a copy that shares a list that can change.", mark=["copy"],
               notes=[["left", "a row of booleans?", "sand"], ["low", "a shared mutable list?", "sand"]]),
         ]},
    ],
}

out = ROOT / "content/story/pat-03.json"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
print("wrote", out.relative_to(ROOT))
