#!/usr/bin/env python3
"""The story video of pat-07, "Strategy and Template Method": writes content/story/pat-07.json (rules: brief/STORY.md).

The plan:
- The place: your parcel shop, with a counter, a van, a bike, a board with the rule of the day and a card with steps.
- The people: Kevin (the clerk at the counter: the context) and Irene (a customer with medicine for her sister).
- The stake: Irene's medicine must be at her sister's door today, but Kevin always takes the cheapest way, and it is slow.
- The steps of the idea: one rule changes (Strategy, a comparator); pin the old price code before a change (a
  characterization test, the lost cent); a switch for a closed set and a map for an open set (the drone); a card with
  one blank (Template Method, hooks, final); a hook in a constructor reads null; one function with a lambda (execute
  around), and the order of two such functions (the six parts of the lesson, in order).
- The first fix that fails: a second Kevin for each customer; then a short price rule that costs one cent more; then a
  map of prices that fails at the first drone parcel; then a title printed in the constructor.
- The turn: pass the one decision as a lambda; keep the fixed steps in one place (a final template method, or a
  function that takes the step as a lambda).
- The real thing: Comparator.comparingLong and sorted(), PinDemo, the javac message of a switch, TemplateDemo with
  finally and final, AbstractList, the null in the constructor, logged() and retrying(), in UML and code steps.
- The cost or the limit: a strategy must not remember; a map with an enum needs a check at the start; a base class is
  fragile; Java's Supplier cannot throw an IOException.
- The return: the medicine is at the door in twenty minutes. In your code, look for a default that guesses, and for a
  hook that a constructor calls.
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


SHOP = ["irene", "kev", "van", "bike", "rule"]
CARD = ["irene", "kev", "van", "bike", "card"]

STRATEGY_UML = uml(
    [{"id": "ctx", "name": "Stream<Quote>", "st": "context", "x": 170, "y": 110, "methods": ["sorted(order)"]},
     {"id": "str", "name": "Comparator<Quote>", "st": "interface", "x": 560, "y": 110, "methods": ["compare(a, b): int"]},
     {"id": "c1", "name": "cheapest", "st": "concrete strategy", "x": 400, "y": 360,
      "methods": ["comparingLong(priceCents)"]},
     {"id": "c2", "name": "fastest", "st": "concrete strategy", "x": 680, "y": 360, "methods": ["comparingLong(minutes)"]}],
    [{"id": "ask", "from": "ctx", "to": "str", "kind": "uses", "label": "asks one question"},
     {"id": "i1", "from": "c1", "to": "str", "kind": "implements"},
     {"id": "i2", "from": "c2", "to": "str", "kind": "implements"}],
    label="UML: Strategy. The context sorted() uses the interface Comparator; two lambdas implement it.")

TEMPLATE_UML = uml(
    [{"id": "base", "name": "CourierCall<T>", "st": "abstract", "x": 270, "y": 115,
      "methods": ["+ execute(): T   {final}", "# name(): String", "# doCall(): T"]},
     {"id": "book", "name": "Book", "x": 140, "y": 370, "methods": ["name() = \"book\"", "doCall() = \"PP-1250\""]},
     {"id": "cancel", "name": "Cancel", "x": 380, "y": 370, "methods": ["name() = \"cancel\"", "doCall(): throws"]},
     {"id": "al", "name": "AbstractList<E>", "st": "abstract", "x": 650, "y": 115,
      "methods": ["indexOf(o)", "reversed()", "# get(i), size()"]},
     {"id": "list", "name": "Couriers", "x": 650, "y": 370, "methods": ["get(i)", "size()"]}],
    [{"id": "e1", "from": "book", "to": "base", "kind": "extends"},
     {"id": "e2", "from": "cancel", "to": "base", "kind": "extends"},
     {"id": "e3", "from": "list", "to": "al", "kind": "extends"}],
    label="UML: Template Method. The abstract class CourierCall has the final execute() and two hooks; Book and Cancel fill them.")

STORY = {
    "slug": "pat-07", "lesson": "pat-07", "section": 0,
    "title": "Pass the one decision that changes, and keep the steps in one place",
    "chapter": "Step",
    "plan": [l.strip("- ") for l in __doc__.split("The plan:")[1].strip().splitlines() if l.startswith("- ")],
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric parcel shop. Kevin stands behind a yellow counter with a parcel. Irene is on one side, a van is "
           "on the other side, and a board with the rule of the day stands behind him.",
    "legend": [["a parcel or a wish", "req"], ["an answer", "back"], ["an error", "kill"]],
    "view": {"wide": [-350, -206, 700, 424], "phone": [-170, -220, 340, 442]},
    "slots": {"left": {"wide": [-196, -186], "phone": [0, -202]}, "right": {"wide": [196, -186], "phone": [0, -171]},
              "low": {"wide": [0, 196], "phone": [0, 206]}},
    "things": {
        "irene": {"kind": "Visitor", "at": [-13, 0], "phone": [-9, 1], "name": "Irene", "tag": "over",
                  "opts": {"shirt": "pink", "skin": "light", "hair": "#8d8d93", "bun": True, "glasses": True, "face": "right"}},
        "kev": {"kind": "PostCounter", "at": [0, 0], "phone": [0, 0], "name": "Kevin",
                "opts": {"shirt": "blue", "skin": "deep", "hair": "#2a211b"}},
        "van": {"kind": "Van", "at": [13, 0], "phone": [9, -1], "name": "Van"},
        "bike": {"kind": "Bicycle", "at": [0, -13], "phone": [1, -9], "name": "Bike"},
        "drone": {"kind": "Drone", "at": [0, -13], "phone": [1, -9], "name": "Drone"},
        "rule": {"kind": "WallBoard", "at": [0, 13], "phone": [-1, 9], "name": "Rule of the day", "tag": "over",
                 "opts": {"rows": ["cheap", "first", ""]}},
        "card": {"kind": "StepCard", "at": [0, 13], "phone": [-1, 9], "name": "Step card", "tag": "over"},
    },
    "links": {"ik": ["irene", "kev"], "kv": ["kev", "van"], "kb": ["kev", "bike"], "kd": ["kev", "drone"],
              "kr": ["kev", "rule"], "kc": ["kev", "card"]},
    "steps": [
        # ---- part 0: Strategy
        {"part": 0, "title": "Irene needs the medicine there today",
         "chips": ["One counter, many customers", "Kevin takes the cheapest way", "The slow way for an urgent parcel"],
         "show": SHOP,
         "beats": [
             B("This is your parcel shop. Kevin works at the counter, and each parcel goes out by van or by bike.",
               mark=["kev"]),
             B("Irene brings medicine for her sister. It must be at her door today.",
               mark=["irene"], move=[["ik", "req", 300]], notes=[["left", "it must arrive today", "plain"]]),
             B("Kevin always takes the cheapest way. Today, the cheapest way is the van, and it needs ninety minutes.",
               mark=["van"], move=[["kv", "req", 300]], notes=[["right", "cheapest: 90 minutes", "danger"]]),
             B("Do you need a second Kevin for urgent parcels? His work is the same for each parcel.",
               mark=["kev"]),
             B("He compares the offers, and he takes the first one. Only one question changes: which offer goes first?",
               mark=["kev"], notes=[["low", "one question changes", "sand"]]),
         ]},
        {"part": 0, "title": "One rule on the board changes the winner",
         "chips": ["`sorted(order)`", "A comparator decides the order", "A rule that remembers"],
         "show": SHOP,
         "code": {"title": "Output of StrategyDemo", "lines": [
             "cheapest: [Big Blue Vans, Pedal Post,", "           Kestrel]",
             "fastest: [Kestrel, Pedal Post,", "          Big Blue Vans]",
             "cheapest, then fastest: [Big Blue Vans,", "           Kestrel, Pedal Post]"]},
         "beats": [
             B("So you write the rule of the day on a board. Kevin reads the board, and he does the same work as before.",
               mark=["rule"], move=[["kr", "back", 600, "back"]]),
             B("For Irene, you change one word on the board: fast first.",
               mark=["rule"], set={"rule": {"rows": ["fast", "first", ""]}}, notes=[["left", "the fastest: 20 minutes", "mint"]]),
             B("This plan is Strategy. You pass in the one decision that changes, and the other code stays the same.",
               mark=["rule"], notes=[["low", "the rule is a strategy", "sand"]]),
             B("In the code, the rule is a comparator, and the work of Kevin is the sort.",
               mark=["kev"]),
             B("Three offers came in. The cheapest rule puts Big Blue Vans first.",
               mark=["rule"], line=[0, 1]),
             B("The fastest rule puts Kestrel first. Kestrel needs only twenty minutes.",
               mark=["rule"], line=[2, 3]),
             B("Pedal Post and Kestrel have the same price. A second rule decides between them, and Kestrel wins.",
               mark=["rule"], line=[4, 5]),
         ]},
        {"part": 0, "title": "Strategy: the context asks one question",
         "chips": ["`Comparator.comparingLong`", "A lambda is the full strategy", "No class for each rule"],
         "flat": {"svg": STRATEGY_UML},
         "code": {"title": "StrategyDemo.java", "lines": [
             "Comparator<Quote> cheapest =", "  Comparator.comparingLong(", "    Quote::priceCents);",
             "Comparator<Quote> fastest =", "  Comparator.comparingLong(", "    Quote::minutes);",
             "quotes.stream().sorted(cheapest)"]},
         "beats": [
             B("Here are the roles as a class diagram. The context is the code that uses the decision, here `sorted`.",
               "Here are the roles as a class diagram. The context is the code that uses the decision, here sorted.",
               hi=["ctx", "ctx.sorted"], line=[6]),
             B("The context asks the strategy one question: which of these two offers goes first?",
               hi=["ask", "str"]),
             B("The strategy is the interface `Comparator`, with one method, `compare`.",
               hi=["str", "str.compare"]),
             B("Each rule is a concrete strategy. `comparingLong` makes one from a method reference, the price or the minutes.",
               "Each rule is a concrete strategy. Comparing long makes one from a method reference, the price or the minutes.",
               hi=["c1", "c2", "i1", "i2"], line=[0, 1, 2, 3, 4, 5]),
             B("You need no class for each rule. A lambda or a method reference is the complete strategy.",
               hi=["c1.comparingLong", "c2.comparingLong"]),
             B("The JDK has more strategies. A thread pool asks a rejection handler what to do with a task when the pool is full.",
               hi=["str"]),
         ]},
        {"part": 0, "title": "A rule that remembers gives a wrong order",
         "chips": ["A comparator with a counter", "The answer changes with each call", "No error message"],
         "show": SHOP,
         "set": {"rule": {"rows": ["fast", "first", ""]}},
         "beats": [
             B("A strategy must not remember anything. With the same two offers, it must give the same answer.",
               mark=["rule"], notes=[["low", "same inputs, same answer", "sand"]]),
             B("In a test, a comparator counted its calls, and it changed its answer with the count.",
               mark=["rule"], set={"rule": {"rows": ["fast", "first", "?", "?"], "torn": True}}),
             B("The sort of the numbers zero to ninety-nine then started with fifty-two, seventy-eight, eighty-two and three.",
               mark=["kev"], notes=[["right", "0 to 99: 52, 78, 82, 3", "danger"], ["right", "no error message", "danger"]]),
             B("When is an interface with a name better than a lambda? When the strategy has two methods, such as book and track.",
               mark=["rule"], set={"rule": {"rows": ["fast", "first", ""], "torn": False}}),
             B("A name also helps a reader. `PriceStrategy` is easier to read than a plain function type.",
               "A name also helps a reader. Price strategy is easier to read than a plain function type.",
               mark=["rule"], notes=[["left", "two methods: a named interface", "plain"]]),
             B("The rule is good. But where does Kevin get his prices?", mark=["kev"]),
         ]},
        # ---- part 1: pin the old code
        {"part": 1, "title": "The short price rule costs one cent more",
         "chips": ["An old `if` chain", "One division in place of two", "A price that moves by one cent"],
         "show": SHOP,
         "set": {"rule": {"rows": ["bike", "van", "pickup"], "name": "Price board"}},
         "code": {"title": "PinDemo.java", "lines": [
             "// old: two divisions", "200 + g * 30 / 1_000 + g * 10 / 1_000", "// new: one division",
             "200 + g * 40 / 1_000", "", "  bike, 999 g, Hilltop: old 238, new 239",
             "one division: 30 parcels, 1 different"]},
         "beats": [
             B("The prices come from an old book with many special cases. In the code, the book is one long if and else chain.",
               mark=["rule"]),
             B("A bike costs two euros, and thirty cents for each kilogram. Outside the Old Town, there are hills, and each kilogram costs ten cents more.",
               mark=["bike"], line=[0, 1]),
             B("You see thirty and ten, and you write forty. One line looks sufficient.",
               mark=["rule"], line=[2, 3]),
             B("Before you use it, Kevin takes thirty parcels, and he asks the old book and the new book for each price.",
               mark=["kev"], move=[["kr", "req", 300], ["kr", "req", 1300], ["kr", "req", 2300]]),
             B("One parcel is different. A bike parcel of nine hundred ninety-nine grams costs one cent more.",
               mark=["kev"], line=[5, 6], move=[["kr", "kill", 600, "back"]],
               notes=[["left", "999 g: old 238, new 239", "danger"]]),
             B("A division of integers cuts off the part after the point. The old code cuts two times, and the new code cuts one time.",
               mark=["rule"], line=[1, 3]),
         ]},
        {"part": 1, "title": "Pin the old answers before you change the code",
         "chips": ["A characterization test", "Old and new, same inputs", "A test with the wrong inputs"],
         "show": SHOP,
         "set": {"rule": {"rows": ["bike", "van", "pickup"], "name": "Price board"}},
         "code": {"title": "PinDemo.java", "lines": [
             "for (String way : ways)", "  for (int grams :", "      new int[] {0, 1, 999, 2_500, 5_000})",
             "    for (String district : districts)", "      if (candidate.applyAsLong(j)", "          != old(j)) different++;"]},
         "beats": [
             B("A test that only records what the old code does is a characterization test.",
               mark=["kev"], notes=[["low", "a characterization test", "sand"]]),
             B("It does not say that two hundred thirty-eight is a good price. It says that it is the price now.",
               mark=["rule"]),
             B("So the change of the code and the change of a price are two different decisions.",
               mark=["kev"]),
             B("The test runs the old and the new code with the same parcels, and it counts each different answer.",
               mark=["kev"], line=[4, 5], move=[["kr", "req", 300], ["kr", "back", 1500, "back"]]),
             B("Select the inputs for their edges: zero and one, a weight just below a full kilogram, and each district and each way.",
               mark=["bike"], line=[0, 1, 2, 3]),
             B("With one thousand grams in place of nine hundred ninety-nine, the same test found no difference.",
               mark=["kev"], line=[2], notes=[["right", "1,000 g: no difference", "danger"]]),
             B("Each weight from zero to five thousand grams found two thousand five hundred fifty differences. A full range is good when it is quick.",
               mark=["kev"], notes=[["right", "1,000 g: no difference", "danger"], ["right", "0 to 5,000 g: 2,550", "mint"]]),
         ]},
        # ---- part 2: switch or map
        {"part": 2, "title": "The drone flies, and the price board has no line",
         "chips": ["A map from the way to a price", "No line for the drone", "The error comes to the customer"],
         "show": ["irene", "kev", "van", "drone", "rule"],
         "set": {"rule": {"rows": ["bike", "van", "pickup"], "name": "Price board"}},
         "beats": [
             B("Now the old chain has a test, so you give it a new form. Each way to deliver gets its own price rule.",
               mark=["rule"]),
             B("Then the shop buys a drone. Irene wants to use it at once.",
               mark=["drone"], set={"drone": {"mark": True}}, move=[["ik", "req", 300]]),
             B("Kevin looks at the board, and the drone is not on it. He stands there with her parcel.",
               mark=["kev"], move=[["kr", "req", 300], ["ik", "kill", 1600, "back"]],
               notes=[["left", "a map: an exception at run time", "danger"]]),
             B("The error came to the customer, and not to you.", mark=["irene"]),
             B("With a different plan, the painter of the board asks you first: what does a drone cost? He does not finish before you answer.",
               mark=["rule"], set={"rule": {"rows": ["van", "pickup", "!drone"]}, "drone": {"mark": False}},
               notes=[["right", "a switch: the build stops", "mint"]]),
         ]},
        {"part": 2, "title": "A switch stops the build, and a map fails later",
         "chips": ["`switch` with no `default`", "The compiler checks each constant", "A map that misses a key"],
         "flat": {"code": {"title": "RouterDemo.java", "lines": [
             "enum Way { BIKE, VAN, PICKUP }   // then add DRONE",
             "",
             "static final Map<Way, PriceStrategy> STRATEGIES =",
             "    new EnumMap<>(Map.of(",
             "        Way.BIKE, j -> 200 + j.grams() * 30 / 1_000,",
             "        Way.VAN, j -> 450,",
             "        Way.PICKUP, j -> 0));",
             "",
             "static long priceSwitch(Job j) {",
             "    return switch (j.way()) {",
             "        case BIKE -> 200 + j.grams() * 30 / 1_000;",
             "        case VAN -> 450;",
             "        case PICKUP -> 0;",
             "    };   // no default"]}},
         "beats": [
             B("Here are the two forms of the price board. The first form is a map from each way to its strategy, a lambda.",
               line=[2, 3, 4, 5, 6]),
             B("The second form is a `switch` with no `default`.",
               "The second form is a switch with no default.", line=[8, 9, 10, 11, 12, 13]),
             B("With three ways, the two give the same prices. Then somebody adds the drone to the enum.",
               line=[0]),
             B("The `switch` stops the build. `javac` says: the switch expression does not cover all possible input values.",
               "The switch stops the build. Java C says: the switch expression does not cover all possible input values.",
               line=[9, 13]),
             B("The map compiles, and the program starts. Then `Map.get` gives null for the drone, and Java throws a `NullPointerException`.",
               "The map compiles, and the program starts. Then map dot get gives null for the drone, and Java throws a null pointer exception.",
               line=[2, 3]),
             B("Kotlin says: key drone is missing in the map. The error is the same, and it also comes at run time.",
               line=[2]),
             B("So, if you own the full list of cases, it is a closed set. Use the `switch`, with no `default`.",
               "So, if you own the full list of cases, it is a closed set. Use the switch, with no default.",
               line=[8, 9, 10, 11, 12, 13]),
             B("If the names come from a settings file or from a plug-in, it is an open set. Use the map, and check it when the program starts.",
               line=[2, 3, 4, 5, 6]),
         ]},
        # ---- part 3: Template Method
        {"part": 3, "title": "The card has all steps, and one line is empty",
         "chips": ["A start line and an end line", "A failed call forgets the end", "Each kind of call, one blank"],
         "show": CARD,
         "beats": [
             B("The prices are complete. But Kevin forgets steps.", mark=["kev"]),
             B("Before each call to a courier, he writes a start line in the log. After each call, he writes an end line.",
               mark=["kev"], move=[["kv", "req", 300], ["kv", "back", 1500, "back"]]),
             B("When a call fails, he forgets the end line.",
               mark=["kev"], move=[["kv", "kill", 300]], notes=[["left", "a failed call: no end line", "danger"]]),
             B("So you print a card. The first and the last line are fixed, and the middle line is empty.",
               mark=["card"]),
             B("For each kind of call, a helper fills in that one line.",
               mark=["card"], set={"card": {"blank": "book", "done": 3}}, move=[["kc", "req", 300]],
               notes=[["right", "a good call: start, end", "mint"], ["right", "an exception: start, end", "mint"]]),
             B("This plan is Template Method. The base class has the fixed steps, and a subclass writes the step that changes.",
               mark=["card"], notes=[["low", "the card: a template method", "sand"]]),
         ]},
        {"part": 3, "title": "Template Method: the base class has the steps",
         "chips": ["`abstract class CourierCall`", "`execute` is `final`", "Hooks that the base class calls"],
         "flat": {"svg": TEMPLATE_UML},
         "code": {"title": "TemplateDemo.java", "lines": [
             "public final T execute() {", "  System.out.println(\"  start \" + name());",
             "  try {", "    return doCall();       // the blank", "  } finally {",
             "    System.out.println(\"  end   \" + name());", "  }", "}"]},
         "beats": [
             B("The card is the abstract class `CourierCall`. Its method `execute` is the template method, with all the steps.",
               "The card is the abstract class Courier Call. Its method execute is the template method, with all the steps.",
               hi=["base", "base.execute"], line=[0]),
             B("`name` and `doCall` are hooks. A hook is a method that the base class calls and the subclass writes.",
               "Name and do call are hooks. A hook is a method that the base class calls and the subclass writes.",
               hi=["base.name", "base.doCall"], line=[1, 3]),
             B("`Book` fills the blank with a booking. `Cancel` fills it with a call that throws an exception.",
               "Book fills the blank with a booking. Cancel fills it with a call that throws an exception.",
               hi=["book.doCall", "cancel.doCall", "e1", "e2"]),
             B("The end line is in `finally`, so it comes also after the exception. No subclass can forget it.",
               "The end line is in finally, so it comes also after the exception. No subclass can forget it.",
               hi=["base.execute"], line=[4, 5]),
             B("`execute` is `final`. If a subclass writes its own `execute`, `javac` says: overridden method is final.",
               "Execute is final. If a subclass writes its own execute, Java C says: overridden method is final.",
               hi=["base.execute"], line=[0]),
             B("In Kotlin, a method is final when you do not write `open`.",
               "In Kotlin, a method is final when you do not write open.", hi=["base"]),
             B("The JDK uses this plan too. `Couriers` extends `AbstractList` and writes only `get` and `size`.",
               "The JDK uses this plan too. Couriers extends abstract list and writes only get and size.",
               hi=["list.get", "list.size", "e3", "al"]),
         ]},
        {"part": 3, "title": "The end line comes, also after an error",
         "chips": ["Output of `TemplateDemo`", "A fixed order of steps", "The fragile base class"],
         "show": CARD,
         "set": {"card": {"blank": "book", "done": 3}},
         "code": {"title": "Output of TemplateDemo", "lines": [
             "  start book", "  end   book", "result: PP-1250", "  start cancel", "  end   cancel",
             "error:  line busy"]},
         "beats": [
             B("The booking gives a number, and the card has a start line and an end line.",
               mark=["card"], line=[0, 1, 2], move=[["kc", "req", 300], ["kv", "req", 1300]]),
             B("The cancel call fails with line busy. The end line still comes, before the error.",
               mark=["card"], line=[3, 4, 5], set={"card": {"blank": "cancel", "done": 3}}, move=[["kv", "kill", 300]],
               notes=[["right", "end cancel, then the error", "mint"]]),
             B("The plan has a price. A subclass depends on the steps of its parent.",
               mark=["card"]),
             B("If a new version of the parent calls a hook two times, or in a different order, the subclass can break. Nobody changed it.",
               mark=["card"], set={"card": {"blank": "cancel", "bad": True}},
               notes=[["left", "the fragile base class", "danger"]]),
             B("So write down when each hook is called, and keep the number of hooks small.",
               mark=["card"], set={"card": {"blank": "cancel", "bad": False, "done": 3}}),
         ]},
        # ---- part 4: a hook in a constructor
        {"part": 4, "title": "The printer reads the line before anybody writes it",
         "chips": ["A label made in the constructor", "The hook runs too early", "The word null on the card"],
         "show": CARD,
         "beats": [
             B("After a week, a card comes out with a strange word on it: null. Irene asks: who is that?",
               mark=["irene"], set={"card": {"blank": "null", "bad": True}},
               notes=[["left", "start outbound booking via null", "danger"]]),
             B("The printer prints a title on each card, and for that it reads the empty line. But the helper writes it later.",
               mark=["card"]),
             B("In the code, the base class makes its label one time, in its constructor. The constructor calls the hook `name`.",
               "In the code, the base class makes its label one time, in its constructor. The constructor calls the hook name.",
               mark=["card"]),
             B("Can a constructor call a method of the subclass? It can, and that is the problem.",
               mark=["kev"]),
         ]},
        {"part": 4, "title": "Java builds the base part first",
         "chips": ["`OutboundCall()` calls `name()`", "`courier` is still empty", "A non-null String reads null"],
         "show": CARD,
         "set": {"card": {"blank": "null", "bad": True}},
         "code": {"title": "TemplateHookDemo.java", "lines": [
             "OutboundCall() {", "  label = \"outbound \" + name();", "}",
             "BookingCall(String courier) {", "  this.courier = courier;  // later", "}",
             "String name() {", "  return \"booking via \" + courier; }"]},
         "beats": [
             B("Java and Kotlin build an object from the top: first the part of the base class, then the part of the subclass.",
               mark=["card"], line=[0, 3]),
             B("So the base constructor calls `name`, and the method of the subclass runs.",
               "So the base constructor calls name, and the method of the subclass runs.", mark=["card"], line=[1, 6, 7]),
             B("But `courier` is still empty, because the constructor of the subclass did not start its own work yet.",
               "But courier is still empty, because the constructor of the subclass did not start its own work yet.",
               mark=["card"], line=[4]),
             B("In Kotlin, `courier` has the type `String`, and that type has no null. The program read null from it, with no warning.",
               "In Kotlin, courier has the type String, and that type has no null. The program read null from it, with no warning.",
               mark=["card"], line=[4], notes=[["right", "Kotlin: null in a String", "danger"]]),
             B("The repair: make the label later, in `execute`, when the object is complete. Or give the label to the base constructor.",
               "The repair: make the label later, in execute, when the object is complete. Or give the label to the base constructor.",
               mark=["card"], set={"card": {"blank": "name", "bad": False, "done": 3}},
               notes=[["right", "label in execute(): correct", "mint"]]),
             B("The rule is short: never call a hook from a constructor.", mark=["card"],
               notes=[["low", "no hook in a constructor", "sand"]]),
         ]},
        # ---- part 5: execute around
        {"part": 5, "title": "Irene says the middle line at the counter",
         "chips": ["One function, one lambda", "No subclass for each call", "`logged(name, body)`"],
         "show": CARD,
         "code": {"title": "AroundDemo.java", "lines": [
             "static <T> T logged(String name,", "    IoCall<T> body) throws IOException {",
             "  System.out.println(\"  start \" + name);", "  try {",
             "    return body.call();  // the step", "  } finally {",
             "    System.out.println(\"  end   \" + name);", "  }"]},
         "beats": [
             B("For one empty line, do you need so many cards and so many helpers?", mark=["kev"]),
             B("No. Kevin keeps one card, and the person at the counter says the middle line.",
               mark=["irene"], move=[["ik", "req", 300]]),
             B("In the code, the card is now one function. It takes the step that changes as a lambda, so you need no subclass.",
               mark=["card"], set={"card": {"blank": "lambda", "done": 3}}, line=[0, 1, 4], move=[["kc", "req", 300]]),
             B("This plan is execute around. The function does the start and the end, and it runs your step in the middle.",
               mark=["card"], line=[2, 4, 6], notes=[["low", "execute around", "sand"]]),
             B("You use this plan each day. A try with resources opens a resource, runs your block and closes the resource.",
               mark=["card"]),
             B("A function also has no constructor, so the null on the card cannot come back.",
               mark=["card"]),
         ]},
        {"part": 5, "title": "The order of two functions decides the log",
         "chips": ["`logged` around `retrying(3, ...)`", "One start line, or one for each attempt", "Checked exceptions in Java"],
         "show": CARD,
         "set": {"card": {"blank": "lambda", "done": 3}},
         "code": {"title": "AroundDemo.java", "lines": [
             "logged(\"book\", () ->", "    retrying(3, () -> lib.book(address)))", "",
             "  start book", "  attempt 1: line busy", "  end   book", "12 Mill Lane: PP-1250"]},
         "beats": [
             B("A second function can go inside the first one. Here, the log is outside, and three attempts are inside.",
               mark=["card"], line=[0, 1]),
             B("The first attempt failed with line busy. The log shows one start line and one end line.",
               mark=["card"], line=[3, 4, 5], move=[["kv", "kill", 300], ["kv", "req", 1500]]),
             B("Put the attempts outside, and the log has a start line and an end line for each attempt. The order decides.",
               mark=["card"], notes=[["left", "log outside: 1 start line", "plain"], ["right", "log inside: 1 for each attempt", "plain"]]),
             B("Java has one limit. `Supplier.get` cannot throw an `IOException`, so the demo has its own small interface, `IoCall`.",
               "Java has one limit. Supplier dot get cannot throw an IO exception, so the demo has its own small interface, IO call.",
               mark=["card"]),
             B("In Kotlin, `inline` copies the function and your lambda to the place of the call. No object is made for the lambda.",
               "In Kotlin, inline copies the function and your lambda to the place of the call. No object is made for the lambda.",
               mark=["card"]),
             B("Keep a Template Method when many hooks belong together, as in `AbstractList`. For one step, pass a function.",
               "Keep a Template Method when many hooks belong together, as in abstract list. For one step, pass a function.",
               mark=["card"]),
         ]},
        {"part": 5, "title": "The medicine is at the door in twenty minutes",
         "chips": ["A strategy, a test, a function", "Same steps, one decision", "A default that guesses"],
         "show": SHOP,
         "set": {"rule": {"rows": ["fast", "first", ""]}},
         "beats": [
             B("Back at your counter. Irene says: the fastest, please.",
               mark=["irene"], move=[["ik", "req", 300]]),
             B("Kevin does the same work as each day. Only the rule on the board is different.",
               mark=["rule"], move=[["kr", "back", 300, "back"]]),
             B("The medicine is at her sister's door in twenty minutes.",
               mark=["irene"], move=[["kv", "req", 300]], notes=[["right", "Kestrel: 20 minutes", "mint"]]),
             B("Pass the decision that changes as a lambda. Keep the fixed steps in one function, and pin old answers before a change.",
               mark=["kev"], notes=[["low", "one decision, passed in", "sand"]]),
             B("In your code, look for a `default` that guesses an answer, and for a hook that a constructor calls.",
               "In your code, look for a default that guesses an answer, and for a hook that a constructor calls.",
               mark=["kev"], notes=[["left", "a default that guesses?", "sand"], ["right", "a hook in a constructor?", "sand"]]),
         ]},
    ],
}

out = ROOT / "content/story/pat-07.json"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
print("wrote", out.relative_to(ROOT))
