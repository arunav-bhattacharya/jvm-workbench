#!/usr/bin/env python3
"""The story video of kt-03, "Delegation: class delegation and delegated properties": writes content/story/kt-03.json
(rules: brief/STORY.md).

The plan:
- The place: your castle, on an evening with guests for dinner.
- The people: Cecil (the butler: the class with `by`, he passes each order on), Doris (the old cook: the first
  object) and Trudy (the new cook: the object of the swap). Keepers without names sit at small desks: the delegates of
  properties.
- The stake: a guest orders soup, Cecil takes it to the cook who left, and the soup never comes.
- The steps of the idea: class delegation keeps the first object in a hidden final field; a wrapper is not the object
  in it (equals, and the calls of the inner object to itself); a delegated property is a hidden field and two calls
  (getValue, setValue, KProperty); what by lazy costs (64 bytes against 24 and 16); the delegates of the standard
  library (observable, vetoable, a Map, notNull); provideDelegate checks at the start (the six parts of the lesson, in
  order).
- The first fix that fails: write Trudy on the kitchen door. Cecil never reads the door: her name is in ink in his
  book.
- The turn: write `private val`, so nobody tries a swap; override each method that leads to the work; a keeper who
  checks his board in the morning.
- The real thing: a UML class diagram of `FrontDesk : Printer by printer` with `$$delegate_0`, a UML class diagram of
  the own calls of LaserDesk, Audited and the fields of Order, the LazyCostDemo table, Delegates.vetoable and the map,
  and required() with provideDelegate.
- The cost or the limit: the hidden field is final; the inner object never calls your override; by lazy costs two
  objects for each owner; vetoable drops a value with no word; a map finds a missing key only at the read; a delegate
  hides code behind a plain name.
- The return: the guests come again, Cecil has a new book with the name Trudy, and the soup is hot. In your code, look
  for a swap of an object behind the word by.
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


DELEGATION = uml([
    {"id": "printer", "name": "Printer", "st": "interface", "x": 400, "y": 70, "methods": ["print(document): String"]},
    {"id": "laser", "name": "Laser", "x": 150, "y": 300, "fields": ["- name: String"], "methods": ["print(document): String"]},
    {"id": "desk", "name": "FrontDesk", "x": 600, "y": 320,
     "fields": ["- final $$delegate_0: Printer", "- printer: Printer  (var)"],
     "methods": ["print(document): String", "  = $$delegate_0.print(document)"]},
], [
    {"id": "li", "from": "laser", "to": "printer", "kind": "implements"},
    {"id": "di", "from": "desk", "to": "printer", "kind": "implements", "label": "by printer"},
    {"id": "dh", "from": "desk", "to": "laser", "kind": "has", "label": "$$delegate_0"},
], label="A UML class diagram: Laser and FrontDesk implement Printer. FrontDesk has a final field $$delegate_0 that "
         "keeps the first Laser, and a separate property printer.")

OWNCALLS = uml([
    {"id": "pd", "name": "PrintDesk", "st": "interface", "x": 400, "y": 64, "methods": ["printOne(document)", "printAll(documents)"]},
    {"id": "laser", "name": "LaserDesk", "x": 170, "y": 250, "methods": ["printOne(document)", "printAll(documents)", "  = forEach { printOne(it) }"]},
    {"id": "count", "name": "CountingDesk", "x": 610, "y": 250, "fields": ["- inner: PrintDesk", "count = 0"],
     "methods": ["printOne: count++, inner.printOne"]},
    {"id": "sub", "name": "CountingSubclass", "x": 170, "y": 410, "fields": ["count = 0"], "methods": ["printOne: count++, super"]},
], [
    {"id": "li", "from": "laser", "to": "pd", "kind": "implements"},
    {"id": "ci", "from": "count", "to": "pd", "kind": "implements", "label": "by inner"},
    {"id": "ch", "from": "count", "to": "laser", "kind": "has", "label": "inner"},
    {"id": "se", "from": "sub", "to": "laser", "kind": "extends"},
], label="A UML class diagram: LaserDesk and CountingDesk implement PrintDesk. CountingDesk has an inner LaserDesk. "
         "CountingSubclass extends LaserDesk.")

BASE = ["castle", "cecil", "guests", "doris"]

STORY = {
    "slug": "kt-03", "lesson": "kt-03", "section": 0,
    "title": "A name in ink: what the word by does in Kotlin",
    "chapter": "Step",
    "plan": [l.strip("- ") for l in __doc__.split("The plan:")[1].strip().splitlines() if l.startswith("- ")],
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric castle with guests in front of it. Cecil, the butler, stands in the middle, an old cook stands "
           "at the upper right, and a new cook at the lower right. Later, a keeper with a lantern sits in the middle.",
    "legend": [["an order", "req"], ["an order that goes wrong", "kill"], ["a word", "ping"]],
    "view": {"wide": [-350, -206, 700, 424], "phone": [-170, -220, 340, 442]},
    "slots": {
        "left": {"wide": [-196, -186]}, "right": {"wide": [196, -186]},
        "low": {"wide": [0, 196]},
    },
    "things": {
        "castle": {"kind": "OldCastle", "at": [-12, 1], "name": "Your castle"},
        "book": {"kind": "NameBook", "at": [-13, 0], "name": "Cecil's book", "opts": {"name": "Doris", "lock": True}},
        "cecil": {"kind": "Waiter", "at": [0, 0], "name": "Cecil", "opts": {"manager": True, "skin": "light", "hair": "#8d8d93"}},
        "keeper": {"kind": "RoomKeeper", "at": [0, 0], "name": "Keeper",
                   "opts": {"value": "NEW", "shirt": "green", "skin": "deep", "hair": "#2a211b"}},
        "guests": {"kind": "Crowd", "at": [0, -13], "name": "Guests", "opts": {"people": 5}},
        "doris": {"kind": "HeadCook", "at": [0, 13], "name": "Doris", "tag": "over",
                  "opts": {"shirt": "orange", "skin": "light", "hair": "#b9b9bf", "face": "left"}},
        "trudy": {"kind": "Chef", "at": [13, 0], "name": "Trudy", "opts": {"shirt": "blue", "skin": "deep", "hair": "#2a211b", "face": "left"}},
        "cellar": {"kind": "FrontDoor", "at": [0, 13], "name": "Cellar", "tag": "over"},
        "lamp": {"kind": "FloorLamp", "at": [0, 13], "name": "Hall lamp", "tag": "over"},
        "keys": {"kind": "KeyRack", "at": [0, 13], "name": "Key board", "tag": "over", "opts": {"keys": ["", "*"]}},
        "table": {"kind": "WeddingTable", "at": [13, 0], "name": "Dinner table", "opts": {"cake": False, "plates": 1}},
    },
    "links": {
        "gc": ["guests", "cecil"], "cd": ["cecil", "doris"], "ct": ["cecil", "trudy"], "cb": ["cecil", "book"],
        "gk": ["guests", "keeper"], "kl": ["keeper", "lamp"], "kc": ["keeper", "cellar"], "kk": ["keeper", "keys"],
        "kt": ["keeper", "table"],
    },
    "steps": [
        # ---- part 0: class delegation keeps the first object
        {"part": 0, "title": "Cecil takes each order to the cook",
         "chips": ["A butler who prints nothing", "He passes each order on", "Class delegation"],
         "show": BASE,
         "beats": [
             B("Guests come to dinner in your castle. Cecil, your butler, takes each order.",
               mark=["cecil"], move=[["gc", "req", 500]]),
             B("Cecil cooks nothing himself. He gives each order to Doris, the cook.",
               mark=["doris"], move=[["cd", "req", 500]]),
             B("In the code, a print shop has an interface `Printer`, and a class `Laser` that prints.",
               "In the code, a print shop has an interface Printer, and a class Laser that prints.",
               mark=["doris"], notes=[["right", "Doris is a Laser", "sand"]]),
             B("The front desk is also a `Printer`, but it prints nothing. It gives each document to a laser, as Cecil does.",
               "The front desk is also a Printer, but it prints nothing. It gives each document to a laser, as Cecil does.",
               mark=["cecil"], notes=[["right", "Doris is a Laser", "sand"], ["left", "Cecil is the front desk", "sand"]]),
             B("This is class delegation. In Java, you write each such method by hand, and in Kotlin, you write the word `by`.",
               "This is class delegation. In Java, you write each such method by hand, and in Kotlin, you write the word by.",
               mark=["cecil"]),
         ]},
        {"part": 0, "title": "A new cook, and Cecil still goes to Doris",
         "chips": ["`FrontDesk : Printer by printer`", "`desk.printer = Laser(\"laser-2\")`", "A swap with no effect"],
         "show": BASE,
         "code": {"title": "ClassDelegationDemo.kt, and its output", "lines": [
             "class FrontDesk(var printer: Printer)",
             "    : Printer by printer",
             "",
             "desk.printer = Laser(\"laser-2\")",
             "",
             "flyer.pdf printed on laser-1",
             "after swap, printer = Laser(laser-2):",
             "  flyer.pdf printed on laser-1"]},
         "beats": [
             B("For a wide interface, the word `by` saves many lines. You override only the methods that you change.",
               "For a wide interface, the word by saves many lines. You override only the methods that you change.",
               mark=["cecil"], line=[0, 1]),
             B("Today Doris stops, and Trudy starts. You write Trudy on the kitchen door.",
               mark=["trudy"], add=["trudy"]),
             B("In the code, you change the printer of the desk while the program runs.",
               mark=["trudy"], line=[3]),
             B("The first guest orders soup. Make a guess: which cook gets the order?", mark=["guests"], move=[["gc", "req", 400]]),
             B("Cecil goes to Doris, and she sits on her suitcase.",
               mark=["doris"], move=[["cd", "kill", 300]], notes=[["left", "after the swap: laser-1", "danger"]]),
             B("The property has the new printer, and the document still went to the old one. The compiler gave no warning.",
               mark=["cecil"], line=[6, 7], notes=[["left", "after the swap: laser-1", "danger"]]),
             B("On his first day, Cecil wrote her name in his book, in ink. He never reads the door.",
               mark=["book"], remove=["castle"], add=["book"]),
         ]},
        {"part": 0, "title": "The word by writes a final field",
         "chips": ["`$$delegate_0` and `printer`", "The swap changes the wrong field", "`private val printer`"],
         "flat": {"svg": DELEGATION},
         "beats": [
             B("Here are the classes. `Laser` and `FrontDesk` both implement `Printer`.",
               "Here are the classes. Laser and Front Desk both implement Printer.", hi=["laser", "desk", "printer", "li", "di"]),
             B("`javap` lists the private parts of a class file. It shows two fields in `FrontDesk`.",
               "Java P lists the private parts of a class file. It shows two fields in Front Desk.", hi=["desk"]),
             B("The constructor puts the same `Laser` into the two fields: the hidden field delegate zero, and `printer`.",
               "The constructor puts the same Laser into the two fields: the hidden field delegate zero, and printer.",
               hi=["desk", "dh"]),
             B("The new `print` uses only the hidden field, and this field is final. In the story, it is the name in the book of Cecil.",
               "The new print uses only the hidden field, and this field is final. In the story, it is the name in the book of Cecil.",
               hi=["desk", "dh", "laser"]),
             B("The swap changes only the field `printer`. Nobody reads that field.",
               "The swap changes only the field printer. Nobody reads that field.", hi=["desk"]),
             B("The Java class by hand reads its field at each call, so there the swap worked. The demo printed laser two for it.",
               hi=["di"]),
             B("What do you do? If the target never changes, write `private val printer`, so nobody can try a swap.",
               "What do you do? If the target never changes, write private val printer, so nobody can try a swap.",
               hi=["desk"]),
             B("If it must change, write the methods by hand.", hi=["printer"]),
         ]},
        # ---- part 1: a wrapper is not the object in it
        {"part": 1, "title": "Three plates leave the kitchen, and Cecil counted none",
         "chips": ["`override fun printOne`", "The inner object calls itself", "A count that is too small"],
         "show": BASE,
         "code": {"title": "Output of ClassDelegationDemo", "lines": [
             "class Tags(...) : MutableSet<String>",
             "    by inner",
             "",
             "a = workbench.kotlin.l03.demo.Tags@6cd8737",
             "a == b: false, a.size = 2,",
             "  \"rush\" in a: true"]},
         "beats": [
             B("For tonight, Doris stays. You ask Cecil to count the plates, and he counts each plate that he carries.",
               mark=["cecil"], set={"cecil": {"hold": "pad"}}),
             B("One guest orders a full menu of three plates. Cecil gives the menu to Doris, and she hands out all three at her own window.",
               mark=["doris"], move=[["gc", "req", 300], ["cd", "req", 1300]], add=["table"], set={"table": {"plates": 3}}),
             B("The count of Cecil is zero.", mark=["cecil"], notes=[["left", "count = 0", "danger"]]),
             B("A wrapper is not the object in it. First, its equality: the compiler writes only the methods of the interface.",
               mark=["cecil"], line=[0, 1]),
             B("So `equals`, `hashCode` and `toString` come from `Any`. Two `Tags` sets with the same two words were not equal.",
               "So equals, hash code and to string come from Any. Two Tags sets with the same two words were not equal.",
               mark=["cecil"], line=[3, 4, 5]),
             B("Two sets with the same elements must be equal. So override the three methods, and let them call the inner set.",
               mark=["cecil"], line=[4]),
         ]},
        {"part": 1, "title": "The inner desk calls its own printOne",
         "chips": ["`CountingDesk` and `LaserDesk`", "by: count = 0", "inheritance: count = 3"],
         "flat": {"svg": OWNCALLS},
         "beats": [
             B("Second, the own calls. A desk can print one document, or a list of documents.", hi=["pd"]),
             B("In `LaserDesk`, `printAll` calls `printOne` for each document.",
               "In laser desk, print all calls print one for each document.", hi=["laser"]),
             B("`CountingDesk` wraps a `LaserDesk` with `by`, and it overrides `printOne` to count.",
               "Counting desk wraps a laser desk with by, and it overrides print one to count.", hi=["count", "ch", "ci"]),
             B("The demo printed three documents with `printAll`. The wrapper counted zero.",
               "The demo printed three documents with print all. The wrapper counted zero.", hi=["count", "ch"]),
             B("Why? `printAll` goes to the inner desk, and the inner desk calls its own `printOne`, because it does not know your class.",
               "Why? Print all goes to the inner desk, and the inner desk calls its own print one, because it does not know your class.",
               hi=["laser"]),
             B("A subclass is the same object, so there the override runs. The subclass counted three.",
               hi=["sub", "se"]),
             B("This is not an error of Kotlin: the Java wrapper by hand also gave zero. Your class needs only the interface, and not the inside of `LaserDesk`.",
               "This is not an error of Kotlin: the Java wrapper by hand also gave zero. Your class needs only the interface, and not the inside of laser desk.",
               hi=["pd", "ci"]),
             B("But you must know it. To count here, override `printAll` too, as Cecil must count the menus too.",
               "But you must know it. To count here, override print all too, as Cecil must count the menus too.", hi=["count"]),
         ]},
        # ---- part 2: a delegated property is a hidden field and two calls
        {"part": 2, "title": "Nobody touches the lamp: you ask its keeper",
         "chips": ["`var status by Audited(\"NEW\")`", "`getValue` and `setValue`", "A plain name hides a call"],
         "show": ["castle", "keeper", "guests", "lamp"], "set": {"keeper": {"value": "NEW"}, "lamp": {"on": False}},
         "beats": [
             B("In your castle, each small thing has a keeper. This keeper has the lamp of the hall, and a book.",
               mark=["keeper"]),
             B("A guest wants the lamp on. The keeper writes the old state and the new state in his book, and then he does it.",
               mark=["keeper"], move=[["gk", "req", 300], ["kl", "req", 1500]],
               set={"keeper": {"value": "READY"}, "lamp": {"on": True}}, notes=[["left", "NEW -> READY", "mint"]]),
             B("A guest asks how the lamp is. The answer comes from the keeper.",
               mark=["guests"], move=[["gk", "ping", 300], ["gk", "ping", 1300, "back"]]),
             B("In the code, this is the word `by` after a property. The keeper is the delegate, and each read and each write calls it.",
               "In the code, this is the word by after a property. The keeper is the delegate, and each read and each write calls it.",
               mark=["keeper"], notes=[["right", "the keeper: a delegate", "sand"]]),
         ]},
        {"part": 2, "title": "A delegate needs getValue and setValue",
         "chips": ["`ReadWriteProperty`", "`KProperty` gives the name", "`status$delegate`, no `status`"],
         "flat": {"code": {"title": "PropertyDelegateDemo.kt, and the fields of Order", "lines": [
             "class Audited<T>(private var value: T)",
             "    : ReadWriteProperty<Any?, T> {",
             "  override fun getValue(thisRef: Any?,",
             "      property: KProperty<*>): T = value",
             "  override fun setValue(thisRef: Any?,",
             "      property: KProperty<*>, value: T) {",
             "    println(\"  ${property.name}: ${this.value} -> $value\")",
             "    this.value = value",
             "  } }",
             "class Order { var status: String by Audited(\"NEW\")",
             "              var copies: Long by Audited(0L) }",
             "KProperty[] $$delegatedProperties",
             "Audited status$delegate",
             "Audited copies$delegate"]}},
         "beats": [
             B("The shop must log each change of an order. You put the log code in one small class, `Audited`.",
               "The shop must log each change of an order. You put the log code in one small class, Audited.", line=[0, 1]),
             B("The delegate needs only two functions with fixed names: `getValue` for a read, and `setValue` for a write. A `val` needs only `getValue`.",
               "The delegate needs only two functions with fixed names: get value for a read, and set value for a write. A val needs only get value.",
               line=[2, 3, 4, 5]),
             B("`setValue` gets the owner, a description of the property, and the new value. The description is a `KProperty`.",
               "Set value gets the owner, a description of the property, and the new value. The description is a K property.",
               line=[4, 5]),
             B("`property.name` is the name in your code. So the log has the correct name, also after you rename the property.",
               "Property dot name is the name in your code. So the log has the correct name, also after you rename the property.",
               line=[6]),
             B("Then `by Audited` connects each property of `Order` to its own keeper.",
               "Then by Audited connects each property of Order to its own keeper.", line=[9, 10]),
             B("What is in the class file? There is no field `status` of the type `String`.",
               "What is in the class file? There is no field status of the type String.", line=[11, 12, 13]),
             B("There is one field for each delegate, and one static array with the descriptions.",
               line=[11, 12, 13]),
             B("`getStatus()` reads the delegate field, and calls `getValue`. Nobody looks for a name while the program runs.",
               "Get status reads the delegate field, and calls get value. Nobody looks for a name while the program runs.",
               line=[12]),
             B("Java sees only `getStatus()` and `setStatus()`. A setter that logs looks the same as a plain setter.",
               "Java sees only get status and set status. A setter that logs looks the same as a plain setter.", line=[9]),
             B("And with no `setValue`, a `var` does not compile. For `by lazy`, the compiler says that `Lazy` has no method `setValue`.",
               "And with no set value, a var does not compile. For by lazy, the compiler says that Lazy has no method set value.",
               line=[4]),
         ]},
        # ---- part 3: what by lazy costs
        {"part": 3, "title": "The keeper who waits also costs money",
         "chips": ["`val size by lazy { ... }`", "The value at the first read", "64 bytes for each page"],
         "show": ["castle", "keeper", "guests", "cellar"], "set": {"keeper": {"value": "", "lamp": False, "name": "Wine keeper"}},
         "code": {"title": "Output of LazyCostDemo", "lines": [
             "for each page, and nobody reads the size:",
             "getter               16 bytes",
             "field                24 bytes",
             "by lazy, no lock     64 bytes",
             "by lazy              64 bytes",
             "",
             "Java, a lazy field by hand: 24 bytes"]},
         "beats": [
             B("The wine keeper only sits there. When a guest asks for wine, he goes down to the cellar.",
               mark=["keeper"], move=[["gk", "req", 300], ["kc", "req", 1500]], set={"cellar": {"open": True}}),
             B("He goes one time. After that, the bottle is on his desk.",
               mark=["keeper"], set={"keeper": {"value": "wine", "lamp": True}}, move=[["kc", "req", 300, "back"]]),
             B("In the code, this is `by lazy`. It computes the value at the first read, and keeps it.",
               "In the code, this is by lazy. It computes the value at the first read, and keeps it.",
               mark=["keeper"], notes=[["right", "by lazy: at the first read", "sand"]]),
             B("The demo makes one hundred thousand pages with a size, and nobody reads a size. Make a guess: what does each page cost?",
               mark=["castle"], line=[0]),
             B("A getter gave sixteen bytes for each page, and a field gave twenty-four.",
               mark=["castle"], line=[1, 2]),
             B("`by lazy` gave sixty-four bytes, because the constructor makes two more objects: the `Lazy` object, and the lambda.",
               "By lazy gave sixty-four bytes, because the constructor makes two more objects: the Lazy object, and the lambda.",
               mark=["keeper"], line=[4], notes=[["left", "by lazy: 64 bytes", "danger"]]),
             B("The mode with no lock removes the lock, but not the objects. A Java lazy field by hand gave twenty-four bytes.",
               mark=["keeper"], line=[3, 6]),
             B("So for the settings of the app, one object, `by lazy` is right. For a hundred thousand pages, use a field or a getter.",
               "So for the settings of the app, one object, by lazy is right. For a hundred thousand pages, use a field or a getter.",
               mark=["castle"], line=[1, 2]),
             B("One thing helps: `lazy` keeps no exception. In the demo, the first read failed, and the second read ran the code again.",
               "One thing helps: lazy keeps no exception. In the demo, the first read failed, and the second read ran the code again.",
               mark=["keeper"]),
         ]},
        # ---- part 4: the delegates of the standard library
        {"part": 4, "title": "The plate keeper says no, and tells nobody",
         "chips": ["`Delegates.vetoable(1) { ... }`", "A write can be refused", "A value lost with no word"],
         "show": ["castle", "keeper", "guests", "table"], "set": {"keeper": {"value": "1", "name": "Plate keeper"}, "table": {"plates": 1}},
         "code": {"title": "StdDelegatesDemo.kt, and its output", "lines": [
             "var owner: String by Delegates",
             "  .observable(\"<none>\") { p, old, new -> }",
             "var copies: Int by Delegates",
             "  .vetoable(1) { _, _, new -> new <= 100 }",
             "",
             "copies = 500: copies after veto: 1",
             "copies = 50:  copies after ok: 50"]},
         "beats": [
             B("Do you train each keeper yourself? No, a good house sends trained ones.",
               mark=["keeper"]),
             B("One of them rings a bell after each change. In the code, that is `Delegates.observable`.",
               "One of them rings a bell after each change. In the code, that is delegates dot observable.",
               mark=["keeper"], line=[0, 1], notes=[["left", "observable: after a write", "plain"]]),
             B("The plate keeper asks first: is this number permitted? That is `vetoable`, and false keeps the old value.",
               "The plate keeper asks first: is this number permitted? That is vetoable, and false keeps the old value.",
               mark=["keeper"], line=[2, 3]),
             B("You want five hundred plates, and he shakes his head. He says nothing to you.",
               mark=["keeper"], move=[["gk", "req", 300], ["gk", "kill", 1500, "back"]], line=[5],
               notes=[["right", "500: refused, still 1", "danger"]]),
             B("One plate is on the table, and the hall is full. The demo printed copies after veto: one.",
               mark=["table"], line=[5]),
             B("The five hundred are gone, with no exception and no message. If the caller must know, write a setter that throws.",
               mark=["keeper"], set={"keeper": {"value": "50"}, "table": {"plates": 8}}, line=[6]),
         ]},
        {"part": 4, "title": "A map as a delegate fails late",
         "chips": ["`val port: Int by settings`", "A missing key at the read", "`Delegates.notNull()`"],
         "show": ["castle", "keeper", "guests", "keys"], "set": {"keeper": {"value": "keys", "name": "Key keeper"}, "keys": {"keys": ["", "*"]}},
         "code": {"title": "StdDelegatesDemo.kt", "lines": [
             "class PrinterConfig(",
             "    settings: Map<String, Any?>) {",
             "  val host: String by settings",
             "  val port: Int by settings",
             "}",
             "",
             "Key port is missing in the map.",
             "\"80\" for port: ClassCastException"]},
         "beats": [
             B("A third trained keeper reads a board. In the code, a `Map` can be a delegate: the property name is the key.",
               "A third trained keeper reads a board. In the code, a Map can be a delegate: the property name is the key.",
               mark=["keys"], line=[2, 3]),
             B("The program builds the config with no key `port`, and nothing occurs. The exception comes at the read.",
               "The program builds the config with no key port, and nothing occurs. The exception comes at the read.",
               mark=["keys"], line=[6], move=[["kk", "kill", 400]], notes=[["left", "missing key: at the read", "danger"]]),
             B("A wrong type also comes late. With the text eighty for the port, the read gave a class cast exception.",
               mark=["keys"], line=[7]),
             B("How can a `Map` be a delegate? Kotlin has `getValue` for `Map` as an extension function, and you can write one for your own types.",
               "How can a Map be a delegate? Kotlin has get value for Map as an extension function, and you can write one for your own types.",
               mark=["keeper"]),
             B("The fourth is `Delegates.notNull()`, for a number that gets its value later. It throws if you read it before the first write.",
               "The fourth is delegates dot not null, for a number that gets its value later. It throws if you read it before the first write.",
               mark=["keeper"], notes=[["right", "notNull: lateinit for Int", "sand"]]),
         ]},
        # ---- part 5: check at the start with provideDelegate
        {"part": 5, "title": "Ask for the key in the morning, not at dinner",
         "chips": ["`provideDelegate`", "One check, in the constructor", "An error late at night"],
         "show": ["castle", "keeper", "guests", "keys"], "set": {"keeper": {"value": "keys", "name": "Key keeper"}, "keys": {"keys": ["", "*"]}},
         "beats": [
             B("The key of the kitchen is missing. The keeper finds out at dinner, when Cecil wants to go in.",
               mark=["keys"], move=[["kk", "kill", 400]], notes=[["left", "at dinner: too late", "danger"]]),
             B("For a setting of the shop, that is late at night, with the first long job.", mark=["keys"]),
             B("So the keeper gets one rule. He looks at his board in the morning, before he sits down.",
               mark=["keeper"], move=[["kk", "req", 400]], set={"keys": {"keys": ["*", "*"]}},
               notes=[["right", "in the morning: checked", "mint"]]),
             B("In the code, an object after `by` can have a function `provideDelegate`. The compiler calls it one time for each property, in the constructor.",
               "In the code, an object after by can have a function provide delegate. The compiler calls it one time for each property, in the constructor.",
               mark=["keeper"]),
         ]},
        {"part": 5, "title": "required() checks the key and the type at the build",
         "chips": ["`PropertyDelegateProvider`", "`value is T` with `reified`", "Code behind a plain name"],
         "flat": {"code": {"title": "ShopConfigDemo.kt, and its output", "lines": [
             "inline fun <reified T> Map<String, Any?>.required() =",
             "  PropertyDelegateProvider { _, property ->",
             "    require(property.name in this) { \"missing key ...\" }",
             "    val value = this[property.name]",
             "    require(value is T) { \"... and not a ${T::class...}\" }",
             "    ReadOnlyProperty { _, _ -> value }",
             "  }",
             "class EarlyConfig(settings: Map<String, Any?>) {",
             "  val timeoutMs: Long by settings.required() }",
             "",
             "LateConfig is built",
             "at the read:  Key timeoutMs is missing in the map.",
             "at the build: missing key 'timeoutMs'",
             "at the build: key 'timeoutMs' has the value 2000, ..."]}},
         "beats": [
             B("Here is such a check. `required` gives a `PropertyDelegateProvider`: a small interface with only this function.",
               "Here is such a check. Required gives a property delegate provider: a small interface with only this function.",
               line=[0, 1]),
             B("It checks the key first. `property.name` gives the key, so you write the name one time.",
               "It checks the key first. Property dot name gives the key, so you write the name one time.", line=[2]),
             B("Then it checks the type, and gives back a delegate that only returns the value.", line=[4, 5]),
             B("The map in the demo has no key for the time-out. The plain map delegate found it only at the read.",
               line=[10, 11]),
             B("`EarlyConfig` stopped in its constructor: missing key. The program stops at its start, and not at night.",
               "Early config stopped in its constructor: missing key. The program stops at its start, and not at night.",
               line=[8, 12]),
             B("A second test gave a text in place of a number. `value is T` found it, because the function is inline, with a reified type.",
               "A second test gave a text in place of a number. Value is T found it, because the function is inline, with a reified type.",
               line=[4, 13]),
             B("In Java, you write the same check in the constructor, with one line for each key.", line=[7]),
             B("A warning about all delegates: they put code behind a plain name. A reader of the time-out does not see a check, a log or a lock.",
               line=[8]),
             B("Use a delegate when the same rule is on many properties. For one property, a setter is easier to read.", line=[8]),
         ]},
        {"part": 5, "title": "Cecil has a new book, and the soup is hot",
         "chips": ["`private val` behind `by`", "Override each path to the work", "Check settings at the start"],
         "show": ["castle", "cecil", "guests", "trudy"],
         "beats": [
             B("Then the guests come again. Cecil has a new book with the name Trudy, and he takes the soup order to her.",
               mark=["cecil", "trudy"], move=[["gc", "req", 300], ["ct", "req", 1300]]),
             B("The soup is hot.", mark=["guests"], move=[["ct", "back", 300, "back"], ["gc", "back", 1300, "back"]],
               notes=[["right", "the soup: hot", "mint"]]),
             B("In your code, look for an object behind the word `by` that somebody changes later. That name is in ink.",
               "In your code, look for an object behind the word by that somebody changes later. That name is in ink.",
               mark=["cecil"], notes=[["left", "a swap behind by?", "sand"]]),
             B("And look for a setting that fails only at its first read. Check it in the constructor.",
               mark=["cecil"], notes=[["left", "a swap behind by?", "sand"], ["right", "a late setting?", "sand"]]),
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

out = ROOT / "content/story/kt-03.json"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
print("wrote", out.relative_to(ROOT))
