#!/usr/bin/env python3
"""The story video of pat-01, "Patterns in a modern language, and Singleton": writes content/story/pat-01.json
(rules: brief/STORY.md).

The plan:
- The place: your pie shop, on its first day. All clerks must read one price list.
- The people: Alfie (a clerk behind the pie counter), Florence (a customer) and the eight clerks.
- The stake: Florence asks two clerks for the price of one pie, and she hears two prices.
- The steps of the idea: a pattern is a name for a problem and its solution, and the JDK has some; a null check builds
  eight price lists; the JVM builds the one instance (the holder, the enum, the Kotlin object); one lazy field in each
  object (double-checked locking, by lazy and its modes); pass the one instance in (the five parts, in order).
- The first fix that fails: "if the wall is empty, write the list" (a null check): eight clerks see an empty wall.
- The turn: a room with one door (a class that the JVM initializes one time), and later one list in each hand
  (a constructor parameter).
- The real thing: the UML class diagram of Singleton, the racy getter and its output, the holder idiom, FirstUse,
  double-checked locking with volatile, by lazy and LazyModes, OrderPricer and PassItIn.
- The cost or the limit: a global instance hides the need and keeps each change, so one test breaks the next one.
- The return: Florence comes back and hears one price. In your code, look for each lazy getter with a plain null check,
  and for each class that takes a value from a global instance.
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


BASE = ["pies", "clerks", "flo"]

# the roles of Singleton: the client, the one class with its one instance, and (later) the holder
SINGLE = uml([
    {"id": "a", "name": "Thread A", "x": 130, "y": 130, "st": "client", "methods": ["run()"]},
    {"id": "b", "name": "Thread B", "x": 130, "y": 340, "st": "client", "methods": ["run()"]},
    {"id": "single", "name": "PriceList", "x": 540, "y": 235, "st": "singleton",
     "fields": ["- racy: PriceList  {static}"],
     "methods": ["- PriceList()", "+ racyGet(): PriceList  {static}"]},
], [
    {"id": "ga", "from": "a", "to": "single", "kind": "uses", "label": "racyGet()"},
    {"id": "gb", "from": "b", "to": "single", "kind": "uses", "label": "racyGet()"},
], label="A UML class diagram of Singleton: two client threads use PriceList, which has a private constructor, a static field and one static getter.")

# dependency injection: the price list goes into the constructor, as an interface
PASS = uml([
    {"id": "main", "name": "main()", "x": 120, "y": 80, "st": "the program"},
    {"id": "pricer", "name": "OrderPricer", "x": 470, "y": 90,
     "fields": ["- prices: Prices"], "methods": ["+ OrderPricer(prices)", "+ totalCents(basket): long"]},
    {"id": "prices", "name": "Prices", "st": "interface", "x": 470, "y": 300, "methods": ["priceOf(code): long"]},
    {"id": "shop", "name": "ShopPrices", "x": 230, "y": 410, "methods": ["priceOf(code): long"]},
    {"id": "fake", "name": "code -> 450", "x": 690, "y": 410, "st": "a test"},
], [
    {"id": "new", "from": "main", "to": "pricer", "kind": "depends", "label": "new"},
    {"id": "has", "from": "pricer", "to": "prices", "kind": "has"},
    {"id": "i1", "from": "shop", "to": "prices", "kind": "implements"},
    {"id": "i2", "from": "fake", "to": "prices", "kind": "implements"},
], label="A UML class diagram: main makes OrderPricer, which has a Prices interface; ShopPrices and a test lambda implement Prices.")

STORY = {
    "slug": "pat-01", "lesson": "pat-01", "section": 0,
    "title": "One price list for eight clerks: Singleton, and when to pass it in",
    "chapter": "Step",
    "plan": [l.strip("- ") for l in __doc__.split("The plan:")[1].strip().splitlines() if l.startswith("- ")],
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric pie shop. Eight clerks stand in the middle, between a counter with pies and a customer. A board for the price list stands behind them.",
    "legend": [["a look at the list", "req"], ["the list", "back"], ["a wrong price", "kill"]],
    "view": {"wide": [-350, -206, 700, 424], "phone": [-170, -220, 340, 442]},
    "slots": {"left": {"wide": [-196, -186]}, "right": {"wide": [196, -186]}, "low": {"wide": [0, 196]}},
    "things": {
        "pies": {"kind": "PieCounter", "at": [-13, 0], "name": "Alfie", "opts": {"shirt": "green", "skin": "mid", "hair": "#2a211b"}},
        "clerks": {"kind": "Crowd", "at": [0, 0], "name": "Eight clerks", "opts": {"people": 8}},
        "flo": {"kind": "Person", "at": [13, 0], "name": "Florence", "opts": {"shirt": "pink", "skin": "light", "hair": "#8d8d93", "bun": True, "glasses": True, "face": "left"}},
        "wall": {"kind": "WallBoard", "at": [0, 13], "name": "Wall", "tag": "over", "opts": {"rows": ["", "", ""]}},
        "room": {"kind": "ListRoom", "at": [0, 13], "name": "Room with one door", "tag": "over"},
        "van": {"kind": "Van", "at": [0, 13], "name": "Pie van", "tag": "over"},
        "key": {"kind": "KeyRack", "at": [0, -13], "name": "Key", "opts": {"keys": ["*"]}},
    },
    "links": {
        "cw": ["clerks", "wall"], "cr": ["clerks", "room"], "cv": ["clerks", "van"],
        "fc": ["clerks", "flo"], "pc": ["pies", "clerks"], "kc": ["key", "clerks", {"variant": "dashed"}],
    },
    "steps": [
        # ---- part 0: a pattern is a name
        {"part": 0, "title": "Florence hears two prices for one pie",
         "chips": ["Your pie shop, first day", "Eight clerks, one price list", "Two prices for one pie"],
         "show": BASE + ["wall"],
         "beats": [
             B("It is the first day of your pie shop. Eight clerks stand between the pies and the customers.",
               mark=["clerks"], notes=[["low", "the first day", "plain"]]),
             B("Alfie is one of the clerks. He stands at the pie counter.", mark=["pies"]),
             B("Florence asks two clerks for the price of one pie. She hears two different prices.",
               mark=["flo"], move=[["fc", "req", 0], ["fc", "kill", 1400, "back"]],
               notes=[["right", "two prices, one pie", "danger"]]),
             B("So you say to Alfie: one price list for all. Alfie knows at once what you mean.",
               mark=["pies", "wall"], notes=[["left", "one list for all", "mint"]]),
             B("But who writes the list, and when? And how do all clerks find the same list?", mark=["wall"]),
         ]},
        {"part": 0, "title": "A pattern is a short name for a design",
         "chips": ["Design Patterns, 1994", "The language, a library, or you", "`PatternsYouAlreadyUse`"],
         "show": BASE + ["wall"],
         "code": {"title": "Output of PatternsYouAlreadyUse", "lines": [
             "1. Runtime is a singleton:  true", "2. 127 == 127 (boxed):      true", "3. 128 == 128 (boxed):      false",
             "4. EUR == EUR (Currency):   true", "5. view after ids.add:     [o-1, o-2]", "6. sorted by total, desc:  [o-3, o-9]"]},
         "beats": [
             B("One price list for all is a short name for a problem that comes back. In software, such a name is a design pattern.",
               mark=["pies"], notes=[["left", "a pattern: a name", "sand"]]),
             B("A design pattern is a name for a design problem, together with the shape of its solution.", mark=["wall"]),
             B("Four authors wrote down twenty-three patterns in nineteen ninety-four. People call them the Gang of Four.",
               mark=["wall"], notes=[["right", "23 patterns, 1994", "plain"]]),
             B("Today, the language has some patterns, a library has some, and you write the rest.", mark=["clerks"]),
             B("The JDK uses patterns too. `Runtime` has one instance in each JVM: that is a singleton.",
               "The J D K uses patterns too. Runtime has one instance in each J V M: that is a singleton.",
               mark=["wall"], line=[0]),
             B("A boxed one hundred twenty-seven is one shared object. A boxed one hundred twenty-eight is two objects.",
               mark=["wall"], line=[1, 2], notes=[["left", "127: one object", "mint"], ["right", "128: two objects", "plain"]]),
             B("`Integer.valueOf` shares the numbers from minus one hundred twenty-eight to one hundred twenty-seven. That pattern is Flyweight.",
               "Integer value of shares the numbers from minus one hundred twenty-eight to one hundred twenty-seven. That pattern is Flyweight.",
               mark=["wall"], line=[1, 2, 3]),
             B("Line five is a proxy, and line six is a strategy. Today, the pattern of the shop is Singleton.",
               mark=["wall"], line=[4, 5]),
         ]},
        # ---- part 1: a null check builds eight price lists
        {"part": 1, "title": "Eight clerks look at an empty wall",
         "chips": ["`if (racy == null)`", "A slow load of the list", "Eight lists on the wall"],
         "show": BASE + ["wall"],
         "beats": [
             B("A singleton is a class with one instance and one way to get it. Here, the price list is the singleton.",
               mark=["wall"], notes=[["left", "one instance, one way in", "sand"]]),
             B("The list is slow to write, because it comes from a file. So nobody writes it before the first customer.",
               mark=["wall"]),
             B("Your rule for the clerks: look at the wall. If the wall is empty, write the list.",
               mark=["wall"], move=[["cw", "req", 0]]),
             B("Then eight customers come together. Eight clerks look at the wall, and for each of them it is empty.",
               mark=["clerks"], move=[["cw", "req", 0], ["cw", "req", 500], ["cw", "req", 1000]]),
             B("Make a guess: how many lists does the shop have now?", mark=["wall"]),
             B("Each clerk writes a list. Now the shop has eight price lists, and the prices can differ.",
               mark=["wall"], set={"wall": {"rows": ["list 1", "!list 2", "!list 3"], "torn": True}},
               move=[["cw", "kill", 0], ["cw", "kill", 600]], notes=[["right", "8 clerks: 8 lists", "danger"]]),
         ]},
        {"part": 1, "title": "Singleton: one class, one instance, one getter",
         "chips": ["The roles of Singleton", "A private constructor", "One static getter"],
         "flat": {"svg": SINGLE},
         "beats": [
             B("Here are the roles of Singleton in a class diagram. A box is a class, and an arrow shows a use."),
             B("The client is the code that needs the object. In the shop, the client is a clerk, and in the code it is a thread.",
               hi=["a", "b"]),
             B("A thread is one path of work. It runs at the same time as other threads.", hi=["a", "b"]),
             B("The singleton class is `PriceList`. Its constructor is private, so no other class can call `new`.",
               "The singleton class is Price List. Its constructor is private, so no other class can call new.",
               hi=["single"]),
             B("A static field keeps the one instance. In the shop, that field is the wall.", hi=["single"]),
             B("Each client calls one static getter, `racyGet`. The getter must give each client the same object.",
               "Each client calls one static getter, racy get. The getter must give each client the same object.",
               hi=["ga", "gb", "single"]),
         ]},
        {"part": 1, "title": "Two threads read null, and each builds a list",
         "chips": ["`LazyRaceDemo`", "Check, then act", "A fast load fails too"],
         "flat": {"code": {"title": "LazyRaceDemo.java and its output", "lines": [
             "static PriceList racy;",
             "static PriceList racyGet() {",
             "    if (racy == null) racy = new PriceList();",
             "    return racy;",
             "}",
             "",
             "racy check-then-act: constructor ran 8 time(s),",
             "                     callers saw 8 instance(s)",
             "",
             "racy, a load of 0 ms:",
             "  130, 141 and 176 of 1,000 rounds",
             "  built more than one price list"]}},
         "beats": [
             B("Here is the rule in Java. If the field is `null`, build a new price list.",
               "Here is the rule in Java. If the field is null, build a new price list.", line=[2]),
             B("Thread A reads `null`, and it starts the load. The load takes twenty milliseconds.",
               "Thread A reads null, and it starts the load. The load takes twenty milliseconds.", line=[2]),
             B("Before A stores its list, thread B reads the field. B also reads `null`.",
               "Before A stores its list, thread B reads the field. B also reads null.", line=[0, 2]),
             B("This is a check-then-act race. The check and the act are two steps, and a different thread comes between them.",
               line=[2]),
             B("Eight threads came at the same moment. The constructor ran eight times, and the threads saw eight instances.",
               line=[6, 7]),
             B("Is a fast load safe? With no load time, one hundred thirty to one hundred seventy-six rounds of one thousand failed.",
               line=[9, 10, 11]),
             B("So a short test usually passes, and the error stays. A null check cannot promise one instance.",
               line=[2]),
         ]},
        # ---- part 2: let the JVM build the one instance
        {"part": 2, "title": "A room with one door: one clerk writes",
         "chips": ["`Holder.INSTANCE`", "The JVM keeps the door", "One list for eight threads"],
         "show": BASE + ["room"],
         "code": {"title": "LazyRaceDemo.java", "lines": [
             "static final class Holder {",
             "  static final PriceList INSTANCE =",
             "      new PriceList();",
             "}",
             "static PriceList holderGet() {",
             "  return Holder.INSTANCE;",
             "}",
             "holder idiom: constructor ran 1 time(s)"]},
         "beats": [
             B("So you build a small room with one door, and the list hangs inside.", mark=["room"]),
             B("One clerk goes in and writes the list. The other clerks wait at the door.",
               mark=["room"], move=[["cr", "req", 0], ["cr", "req", 700]]),
             B("Then the door opens, and all eight clerks read the same list.",
               mark=["room"], set={"room": {"open": True, "list": True}},
               move=[["cr", "back", 0, "back"], ["cr", "back", 700, "back"]], notes=[["left", "8 clerks: 1 list", "mint"]]),
             B("In the code, the room is a class. The Java Virtual Machine initializes a class one time, at its first use.",
               mark=["room"], line=[0]),
             B("One thread does the work under a lock of the class. Each other thread waits, and then it reads the same field.",
               mark=["room"], line=[1, 2]),
             B("This is the holder idiom. The getter only reads `Holder.INSTANCE`.",
               "This is the holder idiom. The getter only reads holder dot instance.", mark=["room"], line=[4, 5]),
             B("With eight threads, the constructor ran one time, and each thread got the same list.",
               mark=["clerks"], line=[7], notes=[["right", "constructor ran 1 time", "mint"]]),
         ]},
        {"part": 2, "title": "The holder waits for the getter",
         "chips": ["`enum`, Kotlin `object`, holder", "Built at the first use", "A second instance"],
         "flat": {"svg": uml([
             {"id": "client", "name": "OrderThread", "x": 120, "y": 90, "methods": ["run()"]},
             {"id": "single", "name": "PriceList", "x": 500, "y": 110,
              "methods": ["- PriceList()", "+ getInstance(): PriceList", "+ currency(): String"]},
             {"id": "holder", "name": "Holder", "x": 500, "y": 330, "st": "private static class",
              "fields": ["INSTANCE = new PriceList()"]},
             {"id": "enum", "name": "OrderNumbers", "x": 150, "y": 340, "st": "enum",
              "fields": ["INSTANCE"], "methods": ["synchronized next(): long"]},
         ], [
             {"id": "get", "from": "client", "to": "single", "kind": "uses", "label": "getInstance()"},
             {"id": "init", "from": "single", "to": "holder", "kind": "depends", "label": "first use"},
         ], label="A UML class diagram: PriceList with a private nested Holder class, and an enum OrderNumbers with one constant.")},
         "code": {"title": "Output of FirstUse", "lines": [
             "static field, currency()  builds the object",
             "holder, currency()        builds nothing",
             "holder, getInstance()     builds the object",
             "enum, prefix()            builds the object"]},
         "beats": [
             B("The holder is a room inside the room. Only `getInstance` touches the class `Holder`.",
               "The holder is a room inside the room. Only get instance touches the class Holder.",
               hi=["holder", "init"]),
             B("When does each form build its object? Make a guess for each line, then look.", hi=["single"]),
             B("A plain static field is built at the first use of its class, for any reason. A call of `currency` built it.",
               "A plain static field is built at the first use of its class, for any reason. A call of currency built it.",
               hi=["single"], line=[0]),
             B("The holder waited. `currency` built nothing, and `getInstance` built the list.",
               "The holder waited. Currency built nothing, and get instance built the list.",
               hi=["holder"], line=[1, 2]),
             B("The short form is an `enum` with one constant. In Kotlin, `object` declares a class and its one instance together.",
               "The short form is an enum with one constant. In Kotlin, object declares a class and its one instance together.",
               hi=["enum"], line=[3]),
             B("Can code make a second instance? With reflection and with serialization, a class with a private constructor gave a second object.",
               hi=["single"]),
             B("The `enum` did not. A Kotlin `object` did, so only the `enum` is safe from the two attacks.",
               "The enum did not. A Kotlin object did, so only the enum is safe from the two attacks.", hi=["enum"]),
         ]},
        # ---- part 3: one lazy field in each object
        {"part": 3, "title": "Each van needs its own lazy list",
         "chips": ["A field in each object", "Look, take the key, look again", "Double-checked locking"],
         "show": BASE + ["van", "key"],
         "beats": [
             B("Your pie vans drive to different districts. Each van has its own delivery prices.", mark=["van"]),
             B("One room for the full shop cannot help here. The holder has one static field for the full program.",
               mark=["van"], notes=[["left", "holder: one for all", "plain"]]),
             B("So each van gets a box with a lock. If the list is in the box, the clerk reads it and takes no key.",
               mark=["van"], move=[["cv", "req", 0], ["cv", "back", 1300, "back"]]),
             B("If the box is empty, the clerk takes the key. Then he looks into the box again.",
               mark=["key"], move=[["kc", "req", 0], ["cv", "req", 1300]]),
             B("Why the second look? A different clerk with the key can be faster, and the list can be there now.",
               mark=["van"], notes=[["right", "the second look", "mint"]]),
             B("In the code, this is double-checked locking. The key is a lock, and the box is a field.",
               mark=["key", "van"]),
         ]},
        {"part": 3, "title": "Double-checked locking needs volatile",
         "chips": ["`private volatile Map table`", "The fast path takes no lock", "`by lazy` in Kotlin"],
         "flat": {"code": {"title": "DeliveryChargeDemo.java, and the Kotlin form", "lines": [
             "private volatile Map<String, Long> table;",
             "",
             "Map<String, Long> t = table;     // no lock",
             "if (t == null) {",
             "    synchronized (lock) {",
             "        t = table;                // look again",
             "        if (t == null) table = t = file.get();",
             "    }",
             "}",
             "",
             "// Kotlin: the field, the lock and the second check",
             "private val table by lazy { file() }"]}},
         "beats": [
             B("The first read takes no lock. When the table is there, this read is the full cost.", line=[2]),
             B("Only when the field is `null`, the thread takes the lock.",
               "Only when the field is null, the thread takes the lock.", line=[3, 4]),
             B("Under the lock, it reads the field again. A thread that waited at the lock finds the table there, and does not load it again.",
               line=[5, 6]),
             B("The field must be `volatile`. Then a reader gets the full table, and not a table in the middle of its build.",
               "The field must be volatile. Then a reader gets the full table, and not a table in the middle of its build.",
               line=[0]),
             B("Without `volatile`, one build had seventy-seven to four hundred ninety-two such tables in a round.",
               "Without volatile, one build had seventy-seven to four hundred ninety-two such tables in a round.", line=[0]),
             B("In Kotlin, write `by lazy`. Its default is the volatile field, the lock and the second check in one line.",
               "In Kotlin, write by lazy. Its default is the volatile field, the lock and the second check in one line.",
               line=[10, 11]),
         ]},
        {"part": 3, "title": "Three modes of by lazy, and one quiet mistake",
         "chips": ["`LazyModes`", "`SYNCHRONIZED`, `PUBLICATION`, `NONE`", "Eight loads, one owner"],
         "show": BASE + ["van", "key"],
         "code": {"title": "Output of LazyModes", "lines": [
             "SYNCHRONIZED  ran 1 time,  saw 1 object",
             "PUBLICATION   ran 8 times, saw 1 object",
             "NONE          ran 8 times, saw 6 to 8",
             "",
             "first read throws: price file not found",
             "second read gives 450, the function ran 2"]},
         "beats": [
             B("`by lazy` has three modes. Eight threads read each one, and the load takes twenty milliseconds.",
               "By lazy has three modes. Eight threads read each one, and the load takes twenty milliseconds.",
               mark=["van"]),
             B("The default mode, synchronized, ran the function one time. All eight threads saw one object.",
               mark=["key"], line=[0], notes=[["left", "default: ran 1 time", "mint"]]),
             B("The mode publication takes no lock. The function ran eight times, and the first stored value won.",
               mark=["clerks"], line=[1], notes=[["right", "PUBLICATION: ran 8 times", "danger"]]),
             B("The program looks correct. But if the function opens a connection, seven connections have no owner.",
               mark=["clerks"], line=[1]),
             B("The mode none ran eight times too, and the threads saw six to eight objects. Use it only with one thread.",
               mark=["van"], line=[2]),
             B("A failed load is not stored. The first read threw, and the second read ran the function again.",
               mark=["van"], line=[4, 5]),
         ]},
        # ---- part 4: pass the one instance in
        {"part": 4, "title": "A sale test breaks the next test",
         "chips": ["`PriceList.INSTANCE`", "A change that stays", "The order of the tests"],
         "show": BASE + ["room"],
         "set": {"room": {"open": True, "list": True}},
         "code": {"title": "Output of PassItIn", "lines": [
             "global list",
             "  basket test, expects 900: 900",
             "  sale test, 1 cent a loaf: 2",
             "global list, the basket test again",
             "  basket test, expects 900: 2"]},
         "beats": [
             B("In the evening, Alfie tests the shop. The basket test buys two loaves, and expects nine hundred cents.",
               mark=["pies"], line=[1], notes=[["left", "expects 900: 900", "mint"]]),
             B("Then the sale test writes a price of one cent on the one list. Nobody puts the old price back.",
               mark=["room"], line=[2], move=[["cr", "kill", 0]]),
             B("Make a guess: what does the basket test get now?", mark=["clerks"]),
             B("It gets two cents. The test did not change, and its result did.",
               mark=["clerks"], line=[4], move=[["cr", "kill", 0, "back"]], notes=[["right", "expects 900: 2", "danger"]]),
             B("The instance lives as long as the JVM, so each change stays. The result depends on the order of the tests.",
               "The instance lives as long as the J V M, so each change stays. The result depends on the order of the tests.",
               mark=["room"]),
             B("There is a second problem. `new GlobalPricer()` does not tell you that it reads a price list.",
               "There is a second problem. New global pricer does not tell you that it reads a price list.",
               mark=["clerks"]),
         ]},
        {"part": 4, "title": "Give the one list to each constructor",
         "chips": ["`interface Prices`", "Dependency injection", "A test with its own prices"],
         "flat": {"svg": PASS},
         "beats": [
             B("So in the morning, you give one list to each clerk. Nobody goes to look for it.", hi=["main"]),
             B("In the code, `main` makes one object, and it gives the object to each constructor.",
               "In the code, main makes one object, and it gives the object to each constructor.",
               hi=["main", "new", "pricer"]),
             B("`OrderPricer` has a field of the interface `Prices`. Its constructor says what it needs.",
               "Order pricer has a field of the interface Prices. Its constructor says what it needs.",
               hi=["pricer", "has", "prices"]),
             B("This is dependency injection. An object gets what it needs, and does not look for it.", hi=["has"]),
             B("The program gives the real price list. A test gives a lambda that returns four hundred fifty.",
               hi=["shop", "fake", "i1", "i2"]),
             B("A framework such as Spring does this work for you. It makes one object of each class, and gives it to the constructors.",
               hi=["main"]),
         ]},
        {"part": 4, "title": "The constructor says what it needs",
         "chips": ["`new OrderPricer(prices)`", "Each test, its own prices", "When a global is good"],
         "show": BASE + ["room"],
         "set": {"room": {"open": True, "list": True}},
         "code": {"title": "PassItIn.java", "lines": [
             "interface Prices { long priceOf(String c); }",
             "",
             "OrderPricer(Prices prices) {",
             "  this.prices = prices;",
             "}",
             "",
             "new OrderPricer(code -> 1)    // sale: 2",
             "new OrderPricer(code -> 450)  // basket: 900"]},
         "beats": [
             B("Each clerk now holds a list, and the sale test cannot change the list of a different test.",
               mark=["clerks"], move=[["cr", "back", 0, "back"], ["cr", "back", 700, "back"]]),
             B("The sale test gives its own prices: one cent for each loaf. It gets two.", mark=["pies"], line=[6]),
             B("The basket test gives its own prices too. It got nine hundred, also after the sale test.",
               mark=["clerks"], line=[7], notes=[["right", "passed in: 900", "mint"]]),
             B("In Kotlin, the test is one lambda: `OrderPricer { 450 }`.",
               "In Kotlin, the test is one lambda: order pricer, with the lambda four hundred fifty.", mark=["clerks"], line=[7]),
             B("When is a global singleton good? Use it for an object with no state, such as a comparator, and for `Runtime`.",
               "When is a global singleton good? Use it for an object with no state, such as a comparator, and for Runtime.",
               mark=["room"]),
             B("Pass in each object that reads a file, uses the network or holds settings.", mark=["room"], line=[2, 3]),
         ]},
        {"part": 4, "title": "One list, and Florence hears one price",
         "chips": ["Let the JVM or a lock promise it", "Pass the one instance in", "Look for a null check"],
         "show": BASE + ["room"],
         "set": {"room": {"open": True, "list": True}},
         "beats": [
             B("Florence comes back to your pie shop. She asks two clerks, and she hears one price.",
               mark=["flo"], move=[["fc", "back", 0]], notes=[["right", "one price", "mint"]]),
             B("A null check gave eight lists. The room of the JVM gave one list, because only one thread builds it.",
               "A null check gave eight lists. The room of the J V M gave one list, because only one thread builds it.",
               mark=["room"]),
             B("For a lazy field in each object, use `by lazy` in Kotlin, or double-checked locking with `volatile` in Java.",
               "For a lazy field in each object, use by lazy in Kotlin, or double-checked locking with volatile in Java.",
               mark=["clerks"]),
             B("Then make one instance in `main`, and pass it in. A test gives its own, and no change stays.",
               "Then make one instance in main, and pass it in. A test gives its own, and no change stays.",
               mark=["clerks"], move=[["cr", "back", 0, "back"]]),
             B("In your code, look for a lazy getter with a plain null check. Look also for each class that reads a global instance.",
               mark=["room"], notes=[["left", "a plain null check?", "sand"], ["right", "a hidden global?", "sand"]]),
         ]},
    ],
}

out = ROOT / "content/story/pat-01.json"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
print("wrote", out.relative_to(ROOT))
