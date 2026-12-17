#!/usr/bin/env python3
"""The story video of pat-04, "Adapter and Facade": writes content/story/pat-04.json (rules: brief/STORY.md).

The plan:
- The place: your campsite in a foreign country, in the holidays. It rains.
- The people: Ingrid, who speaks two languages, and Harvey, a guest with a wet tent.
- The stake: it rains into the tent of Harvey, and he must get to the town. The taxi office does not speak his
  language, and its bad news reaches him in words that he does not know.
- The steps of the idea: an adapter translates the request, the answer and the error; for data, a function is the
  adapter; a facade gives one call for a job with three steps and repairs a failure; a new outside program is one new
  adapter behind a port (the four parts, in order).
- The first fix that fails: Ingrid translates only the good answers; then the office is closed, and Harvey hears a
  foreign word (an IOException that goes through the port).
- The turn: all goes through her: the question, the answer and the bad news. Then the reception does the full job with
  one call, and gives the lunch box back when no taxi comes.
- The real thing: the UML class diagrams of Adapter, Facade and ports and adapters; OldCourierAdapter and its output;
  SupplierItem.toProduct; FrontDesk.order; PortsDemo.
- The cost or the limit: Kotlin does not warn you when the error leaks; an extension function cannot be a fake; a
  facade must stay small.
- The return: a new taxi company comes, and only one person is new. In your code, look for the words, codes and
  exceptions of an outside program outside its adapter.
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


CAMP = ["tent", "ing", "taxi"]
DESK = ["tent", "hut", "ing2", "food"]

# the roles of Adapter: the client, the port (target), the adapter and the adaptee (the outside program)
ADAPTER = uml([
    {"id": "client", "name": "Shop code", "st": "client", "x": 120, "y": 95, "methods": ["courier.book(...)"]},
    {"id": "port", "name": "Courier", "st": "interface: the port", "x": 440, "y": 95,
     "methods": ["book(address, grams): String"]},
    {"id": "adapter", "name": "OldCourierAdapter", "st": "adapter", "x": 450, "y": 380,
     "fields": ["- old: OldCourierClient"], "methods": ["+ book(address, grams): String"]},
    {"id": "adaptee", "name": "OldCourierClient", "st": "outside program", "x": 705, "y": 380,
     "methods": ["submit(xml): String", "throws IOException"]},
    {"id": "exc", "name": "CourierUnavailable", "st": "our exception", "x": 135, "y": 215,
     "methods": ["extends RuntimeException"]},
], [
    {"id": "use", "from": "client", "to": "port", "kind": "uses"},
    {"id": "impl", "from": "adapter", "to": "port", "kind": "implements"},
    {"id": "has", "from": "adapter", "to": "adaptee", "kind": "has"},
    {"id": "throws", "from": "adapter", "to": "exc", "kind": "depends", "label": "throws"},
], label="A UML class diagram of Adapter: the shop code uses the Courier port; OldCourierAdapter implements it, has the "
         "OldCourierClient, and throws CourierUnavailable.")

# the roles of Facade: the callers, the facade, and the parts behind it
FACADE = uml([
    {"id": "web", "name": "Website", "st": "caller", "x": 95, "y": 120},
    {"id": "counter", "name": "Shop counter", "st": "caller", "x": 95, "y": 300},
    {"id": "desk", "name": "FrontDesk", "st": "facade", "x": 365, "y": 210,
     "fields": ["stock, vans, notifier"], "methods": ["+ order(product, address, email)"]},
    {"id": "stock", "name": "Stock", "st": "interface", "x": 680, "y": 70, "methods": ["reserve(product)", "release(product)"]},
    {"id": "vans", "name": "Vans", "st": "interface", "x": 680, "y": 235, "methods": ["book(product, address)"]},
    {"id": "notifier", "name": "Notifier", "st": "interface", "x": 680, "y": 390, "methods": ["send(to, message)"]},
], [
    {"id": "u1", "from": "web", "to": "desk", "kind": "uses", "label": "order()"},
    {"id": "u2", "from": "counter", "to": "desk", "kind": "uses", "label": "order()"},
    {"id": "s1", "from": "desk", "to": "stock", "kind": "uses", "label": "1, 3"},
    {"id": "s2", "from": "desk", "to": "vans", "kind": "uses", "label": "2"},
    {"id": "s3", "from": "desk", "to": "notifier", "kind": "uses", "label": "4"},
], label="A UML class diagram of Facade: the website and the shop counter call FrontDesk.order, which uses Stock, Vans "
         "and Notifier in a fixed order.")

# ports and adapters: the desk knows one port, and each outside program has its own adapter
PORTS = uml([
    {"id": "desk", "name": "Desk", "st": "the shop", "x": 120, "y": 90, "methods": ["order(product, kilos)"]},
    {"id": "store", "name": "Store", "st": "interface: the port", "x": 440, "y": 90, "methods": ["reserve(p, kilos): Answer"]},
    {"id": "olds", "name": "OldStore", "st": "adapter", "x": 290, "y": 255, "methods": ["reserve(...): Answer"]},
    {"id": "news", "name": "NewStore", "st": "adapter", "x": 580, "y": 255, "methods": ["reserve(...): Answer"]},
    {"id": "oldp", "name": "OldProgram", "st": "outside program", "x": 290, "y": 410, "methods": ["hold(item, weight): String"]},
    {"id": "newp", "name": "NewProgram", "st": "outside program", "x": 580, "y": 410, "methods": ["book(item, grams): long"]},
], [
    {"id": "use", "from": "desk", "to": "store", "kind": "uses"},
    {"id": "i1", "from": "olds", "to": "store", "kind": "implements"},
    {"id": "i2", "from": "news", "to": "store", "kind": "implements"},
    {"id": "h1", "from": "olds", "to": "oldp", "kind": "has", "label": "00|H, 51|"},
    {"id": "h2", "from": "news", "to": "newp", "kind": "has", "label": "-1, timeout"},
], label="A UML class diagram of ports and adapters: the Desk uses the Store port; OldStore and NewStore implement it, "
         "and each one has its own outside program.")

STORY = {
    "slug": "pat-04", "lesson": "pat-04", "section": 0,
    "title": "An interpreter and a reception desk: Adapter and Facade",
    "chapter": "Step",
    "plan": [l.strip("- ") for l in __doc__.split("The plan:")[1].strip().splitlines() if l.startswith("- ")],
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric campsite. A woman with two speech bubbles stands between a tent with a hole and a taxi. Later, a reception hut stands in the middle, next to a table with lunch boxes.",
    "legend": [["a question", "req"], ["an answer", "back"], ["bad news", "kill"]],
    "view": {"wide": [-350, -206, 700, 424], "phone": [-170, -220, 340, 442]},
    "slots": {"left": {"wide": [-196, -186]}, "right": {"wide": [196, -186]}, "low": {"wide": [0, 196]}},
    "things": {
        "tent": {"kind": "Tent", "at": [-13, 0], "name": "Harvey's tent", "tag": "over", "opts": {"rip": True}},
        "ing": {"kind": "Interpreter", "at": [0, 0], "name": "Ingrid", "opts": {"shirt": "yellow", "skin": "light", "hair": "#c98a2e", "bun": True, "face": "right"}},
        "taxi": {"kind": "Taxi", "at": [13, 0], "name": "Old taxi office"},
        "card": {"kind": "WallBoard", "at": [0, 13], "name": "Ingrid's card", "tag": "over", "opts": {"rows": ["pounds", "= grams", ""]}},
        "hut": {"kind": "CampHut", "at": [0, 0], "name": "Your reception", "opts": {"sign": "camp", "shirt": "blue", "skin": "mid"}},
        "ing2": {"kind": "Interpreter", "at": [0, 13], "name": "Ingrid, for the taxi", "tag": "over", "opts": {"shirt": "yellow", "skin": "light", "hair": "#c98a2e", "bun": True, "face": "right"}},
        "food": {"kind": "LunchTable", "at": [0, -13], "name": "Kitchen", "opts": {"boxes": 3}},
        "new": {"kind": "Interpreter", "at": [13, 0], "name": "New helper", "opts": {"shirt": "green", "skin": "deep", "hair": "#2a211b", "face": "left", "m": "#e7ddf5"}},
    },
    "links": {
        "ti": ["tent", "ing"], "ix": ["ing", "taxi"], "ic": ["ing", "card"], "th": ["tent", "hut"],
        "hi": ["hut", "ing2"], "hf": ["hut", "food"], "hn": ["hut", "new"],
    },
    "steps": [
        # ---- part 0: an adapter translates
        {"part": 0, "title": "Rain in the tent, and a foreign taxi office",
         "chips": ["A campsite in a foreign country", "Harvey needs a taxi", "Words that he does not know"],
         "show": CAMP,
         "beats": [
             B("You run a campsite in a foreign country. It rains, and the rain comes into the tent of Harvey, a guest.",
               mark=["tent"], notes=[["left", "a hole in the tent", "danger"]]),
             B("Harvey wants a taxi to the town. But the taxi office does not speak his language.",
               mark=["taxi"], move=[["ti", "req", 0]]),
             B("Ingrid works for you, and she speaks both languages. Harvey asks her, she asks the office, and she brings the answer back.",
               mark=["ing"], move=[["ti", "req", 0], ["ix", "req", 1000], ["ix", "back", 2000, "back"], ["ti", "back", 3000, "back"]]),
             B("Then one day the office is closed. Ingrid only holds out the telephone, and Harvey hears words that he does not know.",
               mark=["tent"], set={"ing": {"says": "no"}}, move=[["ix", "kill", 0, "back"], ["ti", "kill", 1300, "back"]],
               notes=[["right", "foreign bad news", "danger"]]),
             B("What must Ingrid translate, and who must never hear the foreign words?", mark=["ing"], set={"ing": {"says": None}}),
         ]},
        {"part": 0, "title": "An adapter translates the request, answer and error",
         "chips": ["A port in your own words", "XML in, XML out", "The error goes through"],
         "show": CAMP,
         "code": {"title": "XmlAdapterDemo.kt", "lines": [
             "fun interface Courier {",
             "  fun book(address: String,",
             "           grams: Int): String",
             "}"]},
         "beats": [
             B("In the code, the shop books deliveries with the old library of a courier company. The taxi office is that library.",
               mark=["taxi"]),
             B("The library wants XML, which is text with tags. It answers in XML, and it throws an I O exception when its office is closed.",
               mark=["taxi"], notes=[["right", "XML and IOException", "plain"]]),
             B("Harvey is the code of the shop. He must not know the words of the library.", mark=["tent"]),
             B("So you write an interface in your own words first. Such an interface is a port.",
               mark=["tent"], line=[0, 1, 2], notes=[["left", "a port: your words", "sand"]]),
             B("Ingrid is an adapter. An adapter makes a program that you cannot change fit your port.",
               mark=["ing"], notes=[["left", "a port: your words", "sand"], ["low", "Ingrid is an adapter", "sand"]]),
             B("She translates three things: the request, the answer and the error. Most people forget the error.",
               mark=["ing"], move=[["ti", "req", 0], ["ix", "req", 900], ["ix", "kill", 1800, "back"], ["ti", "back", 2700, "back"]]),
         ]},
        {"part": 0, "title": "Adapter: the adapter has the outside program",
         "chips": ["The roles of Adapter", "`implements Courier`", "`throws CourierUnavailable`"],
         "flat": {"svg": ADAPTER},
         "beats": [
             B("Here are the roles of Adapter in a class diagram."),
             B("The client is the code of the shop. It knows only the port, `Courier`, with one method: `book`.",
               "The client is the code of the shop. It knows only the port, Courier, with one method: book.",
               hi=["client", "use", "port"]),
             B("The adaptee is the outside program, `OldCourierClient`. Its method `submit` takes XML and throws an I O exception.",
               "The adaptee is the outside program, old courier client. Its method submit takes XML and throws an I O exception.",
               hi=["adaptee"]),
             B("The adapter implements the port, and it has the old client in a field.", hi=["adapter", "impl", "has"]),
             B("When the office is closed, the adapter throws an exception of the shop: `CourierUnavailable`.",
               "When the office is closed, the adapter throws an exception of the shop: courier unavailable.",
               hi=["exc", "throws"]),
         ]},
        {"part": 0, "title": "Without the catch, the error leaks through",
         "chips": ["`catch (IOException e)`", "Java stops the build", "Kotlin compiles the leak"],
         "flat": {"code": {"title": "XmlAdapterDemo.java, and its output", "lines": [
             "// record OldCourierAdapter(OldCourierClient old)",
             "//     implements Courier",
             "public String book(String address, int grams) {",
             "  String xml = \"<parcel grams='\" + grams + \"' ...\";",
             "  try {",
             "    String answer = old.submit(xml);",
             "    return answer.substring(...);  // ref='R-2500'",
             "  } catch (IOException e) {",
             "    throw new CourierUnavailable(\"courier unreachable\", e);",
             "  }",
             "}",
             "",
             "booked, ref R-2500",
             "caller sees CourierUnavailable: courier unreachable"]}},
         "beats": [
             B("The adapter builds the XML from the address and the weight. That is the request.", line=[3]),
             B("It reads the reference out of the XML answer. The format of the courier ends there.",
               line=[5, 6]),
             B("It catches the I O exception, and it throws an exception of the shop. That is the error.", line=[7, 8]),
             B("The demo booked a parcel with the reference R two thousand five hundred. When the office was closed, the caller saw courier unavailable.",
               line=[12, 13]),
             B("What occurs with no `catch`? Java stops the build, because the port does not declare the I O exception.",
               "What occurs with no catch? Java stops the build, because the port does not declare the I O exception.",
               line=[7]),
             B("Kotlin has no checked exceptions, so it compiles the same mistake. The caller saw: I O exception, courier office closed, five hundred three.",
               line=[7]),
             B("For a port with one method, a lambda is also an adapter, and a good fake for a test.", line=[0, 1]),
         ]},
        # ---- part 1: for data, a function is the adapter
        {"part": 1, "title": "For the price list, one card is sufficient",
         "chips": ["`SupplierItem.toProduct()`", "Pounds stop at the card", "A unit that nobody knows"],
         "show": CAMP + ["card"],
         "code": {"title": "Output of ExtensionAdapters", "lines": [
             "Product(code=T-1001, grams=2500,",
             "        inStock=true)",
             "Product(code=T-1002, grams=680,",
             "        inStock=true)",
             "Product(code=T-1003, grams=10000,",
             "        inStock=false)"]},
         "beats": [
             B("Does each small word need a person? The shop in the town sends a list of food, and the weights are in pounds.",
               mark=["card"]),
             B("So Ingrid writes a card: this many pounds are this many grams. Harvey reads the card alone.",
               mark=["card"], move=[["ic", "req", 0]], notes=[["left", "1.5 pounds: 680 grams", "mint"]]),
             B("In the code, a supplier sends rows with its own names, and one of its units is the pound.",
               mark=["card"]),
             B("The shop wants its own product, with grams. One function changes each row.", mark=["card"], line=[0, 2, 4]),
             B("The second row had one and a half pounds. It became six hundred eighty grams.",
               mark=["card"], line=[2, 3]),
             B("No other part of the shop must know that pounds exist. For data, you need no port and no class.",
               mark=["tent"]),
         ]},
        {"part": 1, "title": "An extension function is a static method",
         "chips": ["`fun SupplierItem.toProduct()`", "`javap`: a static method", "`unknown unit OZ`"],
         "show": CAMP + ["card"],
         "code": {"title": "ExtensionAdapters.kt", "lines": [
             "fun SupplierItem.toProduct(): Product {",
             "  val perUnit = when (unit) {",
             "    \"KG\" -> 1_000.0",
             "    \"LB\" -> 453.59237",
             "    else -> error(\"unknown unit $unit\")",
             "  }",
             "  return Product(code, ..., avail == \"Y\")",
             "}"]},
         "beats": [
             B("In Kotlin, the card is an extension function on the type of the supplier. In Java, it is a static method.",
               mark=["card"], line=[0]),
             B("You call it as if it were a method of the supplier class, but that class does not change.",
               mark=["card"], line=[0]),
             B("`javap` shows what it is: a static method that takes the supplier item. So the two languages have the same adapter.",
               "Java P shows what it is: a static method that takes the supplier item. So the two languages have the same adapter.",
               mark=["card"], line=[0]),
             B("Keep it near the code that talks to the supplier. Use it for data only, because a test cannot replace it with a fake.",
               mark=["ing"]),
             B("One day, the list has a unit that is not on the card. Ingrid does not guess: she stops.",
               mark=["ing"], move=[["ic", "kill", 0, "back"]], line=[4], notes=[["right", "unknown unit OZ", "sand"]]),
             B("The `else` throws unknown unit O Z. A wrong weight is worse than an error.",
               "The else throws unknown unit O Z. A wrong weight is worse than an error.", mark=["card"], line=[4]),
         ]},
        # ---- part 2: one call for a job with three steps
        {"part": 2, "title": "Harvey asks once; the reception does three things",
         "chips": ["A lunch box, a taxi, a call", "One call, a fixed order", "A box that nobody gets"],
         "show": DESK,
         "beats": [
             B("The next day, it still rains. Harvey wants to leave early, with a lunch box and a taxi.", mark=["tent"]),
             B("He must ask the kitchen, the interpreter and the night guard. Each guest forgets a different one.",
               mark=["tent"], notes=[["left", "three asks, three ways", "danger"]]),
             B("So you build a reception, and he asks one time. The reception holds a lunch box, books the taxi, and calls his tent.",
               mark=["hut"], set={"food": {"held": True}},
               move=[["th", "req", 0], ["hf", "req", 900], ["hi", "req", 1800], ["th", "back", 2700, "back"]]),
             B("One morning, no taxi can come. Without a repair, the lunch box stays there with his name, and no other guest gets it.",
               mark=["food"], move=[["hi", "kill", 0, "back"]], notes=[["right", "a box that nobody gets", "danger"]]),
             B("So the reception gives the box back to the kitchen.",
               mark=["food"], set={"food": {"held": False}}, move=[["hf", "back", 0]]),
             B("In the code, the reception is a facade: one method for a job with more than one step.",
               mark=["hut"], notes=[["low", "the reception is a facade", "sand"]]),
         ]},
        {"part": 2, "title": "Facade: one call in front of three parts",
         "chips": ["The roles of Facade", "`FrontDesk.order(...)`", "Three versions of one job"],
         "flat": {"svg": FACADE},
         "beats": [
             B("Here is Facade in a class diagram. An order in the shop has three steps: reserve the product, book a van, tell the customer."),
             B("The website, the phone line and the shop counter all take orders. Here are two of them.", hi=["web", "counter"]),
             B("If each caller does the three steps itself, you get three versions, and each has its own errors.",
               hi=["web", "counter"]),
             B("So each caller makes one call: `order`, on the facade `FrontDesk`.",
               "So each caller makes one call: order, on the facade front desk.", hi=["u1", "u2", "desk"]),
             B("The facade owns the order of the steps. It reserves the stock, books a van, and sends a message.",
               hi=["desk", "s1", "s2", "s3", "stock", "vans", "notifier"]),
             B("When the van fails, step three gives the stock back.", hi=["s1", "stock"]),
         ]},
        {"part": 2, "title": "The repair after a failure is in the catch",
         "chips": ["`stock.release(product)`", "Reserve first, then book", "A facade with forty methods"],
         "flat": {"code": {"title": "FrontDeskDemo.java, and its output", "lines": [
             "String order(String product, String address, String email) {",
             "  if (!stock.reserve(product))                 // 1. reserve",
             "    throw new IllegalStateException(\"out of stock\");",
             "  String booking;",
             "  try {",
             "    booking = vans.book(product, address);     // 2. book",
             "  } catch (RuntimeException e) {",
             "    stock.release(product);                    // 3. undo",
             "    throw e;",
             "  }",
             "  notifier.send(email, \"on its way, \" + booking); // 4. tell",
             "  return booking;",
             "}",
             "failed: no van goes to Gull Island; reserved: [flour]"]}},
         "beats": [
             B("The important lines are in the `catch`.", "The important lines are in the catch.", line=[6, 7, 8]),
             B("The demo sends flour to Mill Lane, and sugar to Gull Island, where no van goes.",
               line=[5]),
             B("For the sugar, the van failed, and the `catch` gave the sugar back. Only the flour stays reserved.",
               "For the sugar, the van failed, and the catch gave the sugar back. Only the flour stays reserved.",
               line=[7, 13]),
             B("Without the `catch`, the line ended with flour and sugar. The shop had sugar that nobody can buy.",
               "Without the catch, the line ended with flour and sugar. The shop had sugar that nobody can buy.", line=[13]),
             B("Why does the desk reserve first? If it books the van first, a van can come for flour that the shop does not have.",
               line=[1, 5]),
             B("A facade must stay small. It calls the parts in the correct order, and it does no other work.", line=[0]),
             B("If it has forty methods, divide it by job, such as one desk for orders and one for returns.", line=[0]),
         ]},
        # ---- part 3: a new outside program is one new adapter
        {"part": 3, "title": "A new taxi company, and only one new person",
         "chips": ["A third language", "A second interpreter", "The same three answers"],
         "show": DESK + ["new"],
         "code": {"title": "PortsDemo.java", "lines": [
             "interface Store {",
             "  Answer reserve(String product, int kilos);",
             "}",
             "record Desk(Store store) { ... }",
             "record OldStore(OldProgram old)",
             "    implements Store { ... }",
             "record NewStore(NewProgram program)",
             "    implements Store { ... }"]},
         "beats": [
             B("The old taxi company closed. A new company comes, and it speaks a third language.",
               mark=["new"]),
             B("You do not teach the new language to Harvey, and you do not learn it.", mark=["tent"]),
             B("You hire a second interpreter. She gives the reception the same three answers: yes, no, or try again later.",
               mark=["new"], move=[["hn", "req", 0], ["hn", "back", 1300, "back"]],
               notes=[["right", "yes, no, try later", "mint"]]),
             B("In the code, your reception knows only a port. Each outside program has its own adapter behind it.",
               mark=["hut"], line=[0, 1, 2, 3], notes=[["left", "one adapter for each", "sand"]]),
             B("The desk gets the port, `Store`. The old program and the new program each get an adapter that implements it.",
               "The desk gets the port, Store. The old program and the new program each get an adapter that implements it.",
               mark=["new"], line=[4, 5, 6, 7]),
         ]},
        {"part": 3, "title": "Ports and adapters: the shop knows only ports",
         "chips": ["`interface Store`", "Hexagonal architecture", "An anti-corruption layer"],
         "flat": {"svg": PORTS},
         "beats": [
             B("Here is the plan in a class diagram. The desk of the shop knows one port: `Store`.",
               "Here is the plan in a class diagram. The desk of the shop knows one port: Store.", hi=["desk", "use", "store"]),
             B("The old program answers with text: zero zero and a hold, or fifty-one for no stock. Only its adapter knows these codes.",
               hi=["olds", "h1", "oldp"]),
             B("The new program answers with a number, and minus one for no stock. It throws a timeout when it is slow.",
               hi=["news", "h2", "newp"]),
             B("Each adapter implements the same port, and it gives the desk an answer in the words of the shop.",
               hi=["i1", "i2", "store"]),
             B("This plan is ports and adapters, or hexagonal architecture. Alistair Cockburn described it.", hi=["store"]),
             B("A layer of adapters that keeps an outside model out of your code is an anti-corruption layer. The name comes from Eric Evans.",
               hi=["olds", "news"]),
         ]},
        {"part": 3, "title": "Two programs, one answer, and no foreign word",
         "chips": ["`sealed interface Answer`", "`51|` and -1 are one answer", "Search for foreign words"],
         "show": DESK + ["new"],
         "code": {"title": "PortsDemo, the Kotlin form", "lines": [
             "sealed interface Answer {",
             "  data class Held(val id: String) : Answer",
             "  data object NoStock : Answer",
             "  data object Closed : Answer",
             "}",
             "old program, 60 kg flour: refused, no stock",
             "new program, 60 kg flour: refused, no stock",
             "new program, 1 kg tea: try again later"]},
         "beats": [
             B("The port answers with a sealed type of three kinds: held, no stock, and closed.",
               mark=["hut"], line=[0, 1, 2, 3]),
             B("Sixty kilograms of flour gave the same answer from both programs: refused, no stock.",
               mark=["new"], line=[5, 6], notes=[["left", "51| and -1: NoStock", "mint"]]),
             B("The timeout became: try again later. No code and no exception of the two programs came to the desk.",
               mark=["hut"], line=[3, 7], notes=[["right", "timeout: Closed", "mint"]]),
             B("The same desk also worked with a lambda for a test.", mark=["hut"], line=[1]),
             B("How do you find a hole? Search your code for the words of the outside program, such as fifty-one or the timeout.",
               mark=["hut"], line=[5, 6]),
         ]},
        {"part": 3, "title": "Harvey asks once, and hears no foreign word",
         "chips": ["Translate the error too", "One call for the job", "One adapter for each program"],
         "show": DESK + ["new"],
         "beats": [
             B("The next wet morning, Harvey asks the reception one time. He gets his lunch box, and the taxi comes.",
               mark=["tent"], set={"food": {"boxes": 2}}, move=[["th", "req", 0], ["hn", "req", 1000], ["th", "back", 2200, "back"]]),
             B("He never hears a foreign word. The interpreters keep the foreign words at the edge.",
               mark=["new"], notes=[["right", "no foreign words", "mint"]]),
             B("An adapter translates the request, the answer and the error. For data, one function is sufficient.",
               mark=["new"]),
             B("A facade gives one call for a job with steps, and it owns the repair after a failure.", mark=["hut"]),
             B("In your code, look for the words, codes and exceptions of an outside program outside its adapter.",
               mark=["hut"], notes=[["left", "a foreign word here?", "sand"]]),
         ]},
    ],
}

out = ROOT / "content/story/pat-04.json"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
print("wrote", out.relative_to(ROOT))
