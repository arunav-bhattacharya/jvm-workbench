#!/usr/bin/env python3
"""The story video of pat-02, "Factory Method and Abstract Factory": writes content/story/pat-02.json
(rules: brief/STORY.md).

The plan:
- The place: your locksmith's shop, next to a river with boats. A thief walks along the river at night.
- The people: Cedric, the locksmith, and Toni, who lives on a boat.
- The stake: Toni needs a lock that holds. A wrong lock, or a lock and a key that do not match, leaves her boat open.
- The steps of the idea: a static factory has a name and can choose the class; Factory Method lets the code that uses
  an object not pick its class, and a function does the same job; no default in the switch of a factory; a factory that
  returns a sealed result; Abstract Factory makes a set that matches (the five parts, in order).
- The first fix that fails: a rule for each order that nobody knows ("take the paper lock"): a default branch. It is
  quiet, and the boat is open.
- The turn: no rule for the unknown orders, so each new kind stops the build; one choice of the maker for the lock and
  its key.
- The real thing: FactoriesInTheJdk, the UML class diagram of Factory Method, OrderNotices with a Supplier, the switch
  with PIGEON, SlotResult, the UML class diagram of Abstract Factory, CourierServices and its output.
- The cost or the limit: a new company is one branch, but a new service changes each set; a private constructor stops
  a subclass outside the file.
- The return: the thief comes back, and the boat is closed. In your code, look for a default in the switch of a
  factory, and for parts that pick their own pieces of one set.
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


ALL = ["form", "ced", "toni", "lock", "boat"]
PAPER = {"ced": {"lock": "paper"}, "lock": {"paper": True, "m": "#fff3d6", "name": "Paper lock"}}

# the roles of Factory Method: the creator, the concrete creator, the product and the concrete products
FM = uml([
    {"id": "creator", "name": "NoticesWithHook", "st": "abstract", "x": 200, "y": 95,
     "methods": ["# createMessenger(): Messenger", "+ orderLeft(customer): String"]},
    {"id": "fakeN", "name": "FakeNotices", "x": 200, "y": 360, "methods": ["# createMessenger(): Messenger"]},
    {"id": "product", "name": "Messenger", "st": "interface", "x": 600, "y": 95, "methods": ["send(to, text): String"]},
    {"id": "fakeM", "name": "FakeMessenger", "x": 480, "y": 370, "methods": ["send(to, text)"]},
    {"id": "smsM", "name": "SmsMessenger", "x": 690, "y": 370, "methods": ["send(to, text)"]},
], [
    {"id": "ext", "from": "fakeN", "to": "creator", "kind": "extends"},
    {"id": "use", "from": "creator", "to": "product", "kind": "uses", "label": "send()"},
    {"id": "i1", "from": "fakeM", "to": "product", "kind": "implements"},
    {"id": "i2", "from": "smsM", "to": "product", "kind": "implements"},
    {"id": "new", "from": "fakeN", "to": "fakeM", "kind": "depends", "label": "new"},
], label="A UML class diagram of Factory Method: FakeNotices extends the abstract NoticesWithHook and makes a FakeMessenger; "
         "FakeMessenger and SmsMessenger implement the Messenger interface.")

# the roles of Abstract Factory: the client, the abstract factory, two concrete factories and two products
AF = uml([
    {"id": "client", "name": "ship()", "st": "client", "x": 110, "y": 95, "methods": ["services.booker()"]},
    {"id": "af", "name": "CourierServices", "st": "interface", "x": 400, "y": 95,
     "methods": ["+ booker(): Booker", "+ tracker(): Tracker"]},
    {"id": "company", "name": "CompanyServices", "x": 230, "y": 380, "fields": ["- company: String", "- prefix: String"]},
    {"id": "fake", "name": "FakeServices", "x": 490, "y": 380, "methods": ["booker(), tracker()"]},
    {"id": "booker", "name": "Booker", "st": "interface", "x": 680, "y": 95, "methods": ["book(id, grams): String"]},
    {"id": "tracker", "name": "Tracker", "st": "interface", "x": 690, "y": 260, "methods": ["track(ref): String"]},
], [
    {"id": "use", "from": "client", "to": "af", "kind": "uses"},
    {"id": "i1", "from": "company", "to": "af", "kind": "implements"},
    {"id": "i2", "from": "fake", "to": "af", "kind": "implements"},
    {"id": "mb", "from": "af", "to": "booker", "kind": "uses", "label": "makes"},
    {"id": "mt", "from": "af", "to": "tracker", "kind": "uses", "label": "makes"},
], label="A UML class diagram of Abstract Factory: ship uses the CourierServices interface, which makes a Booker and a Tracker; "
         "CompanyServices and FakeServices implement it.")

STORY = {
    "slug": "pat-02", "lesson": "pat-02", "section": 0,
    "title": "A locksmith picks the lock: Factory Method and Abstract Factory",
    "chapter": "Step",
    "plan": [l.strip("- ") for l in __doc__.split("The plan:")[1].strip().splitlines() if l.startswith("- ")],
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric locksmith's shop. A locksmith stands behind his bench in the middle. An order form is on one side, and a customer with a boat is on the other side.",
    "legend": [["an order", "req"], ["a lock", "back"], ["a wrong lock", "kill"]],
    "view": {"wide": [-350, -206, 700, 424], "phone": [-170, -220, 340, 442]},
    "slots": {"left": {"wide": [-196, -186]}, "right": {"wide": [196, -186]}, "low": {"wide": [0, 196]}},
    "things": {
        "form": {"kind": "OrderPaper", "at": [-13, 0], "name": "Order form", "tag": "over", "opts": {"lines": 2}},
        "ced": {"kind": "LockBench", "at": [0, 0], "name": "Cedric", "opts": {"lock": "steel", "shirt": "orange", "skin": "light", "hair": "#8d8d93", "glasses": True}},
        "toni": {"kind": "Person", "at": [13, 0], "name": "Toni", "opts": {"shirt": "blue", "skin": "deep", "hair": "#2a211b", "bun": True, "face": "left"}},
        "lock": {"kind": "BigLock", "at": [0, 13], "name": "Lock", "tag": "over", "opts": {"m": "#8fa6c0"}},
        "boat": {"kind": "SailBoat", "at": [0, -13], "name": "Toni's boat", "opts": {"mat": {"top": "#f0796d", "side": "#b84a40"}}},
    },
    "links": {
        "fc": ["form", "ced"], "ct": ["ced", "toni"], "cl": ["ced", "lock"], "bc": ["boat", "ced", {"variant": "dashed"}],
    },
    "steps": [
        # ---- part 0: a static factory has a name, and it can choose the class
        {"part": 0, "title": "Toni asks for a lock, and Cedric picks it",
         "chips": ["A locksmith by the river", "Toni names no lock", "A thief at night"],
         "show": ALL,
         "beats": [
             B("A thief walks along the river at night. Toni lives on a boat there, so she comes to your locksmith's shop.",
               mark=["toni"], notes=[["low", "a thief at night", "danger"]]),
             B("She knows no names of locks. She says: a lock for my boat door, please.",
               mark=["toni"], move=[["ct", "req", 0, "back"]]),
             B("Cedric, your locksmith, turns to the wall. He picks a lock that is good against water.",
               mark=["ced"], move=[["cl", "back", 0, "back"]]),
             B("Toni gets a good lock, and she never chose its kind. Cedric made the choice for her.",
               mark=["lock"], move=[["ct", "back", 0]], notes=[["right", "Cedric picks the kind", "mint"]]),
             B("Who picks the lock: the customer or the locksmith? And what does Cedric do with an order that he does not know?",
               mark=["ced"]),
         ]},
        {"part": 0, "title": "A static factory can choose the class",
         "chips": ["`List.of`, `EnumSet.noneOf`", "One method, two classes", "Class names that are not public"],
         "show": ALL,
         "code": {"title": "Output of FactoriesInTheJdk", "lines": [
             "List.of(1)          -> List12",
             "List.of(1, 2, 3)    -> ListN",
             "EnumSet of TimeUnit -> RegularEnumSet",
             "                       (7 constants)",
             "EnumSet of scripts  -> JumboEnumSet",
             "                       (171 constants)"]},
         "beats": [
             B("In the code, Cedric is a factory. A factory is a method that makes an object, and that can choose its class.",
               mark=["ced"], notes=[["low", "Cedric is a factory", "sand"]]),
             B("A static factory method is a static method that returns an object of its type. `List.of` is one.",
               "A static factory method is a static method that returns an object of its type. List of is one.",
               mark=["ced"], line=[0, 1]),
             B("Make a guess: does `List.of` with one element give the same class as `List.of` with three?",
               "Make a guess: does list of with one element give the same class as list of with three?",
               mark=["lock"], line=[0, 1]),
             B("No. One element gave the class `List12`, and three elements gave `ListN`.",
               "No. One element gave the class list one two, and three elements gave list N.",
               mark=["lock"], line=[0, 1], notes=[["left", "List.of(1): List12", "plain"], ["right", "List.of(1, 2, 3): ListN", "plain"]]),
             B("`EnumSet.noneOf` picks `RegularEnumSet` for sixty-four constants or fewer, and `JumboEnumSet` for more.",
               "Enum set none of picks regular enum set for sixty-four constants or fewer, and jumbo enum set for more.",
               mark=["lock"], line=[2, 3, 4, 5]),
             B("These classes are not public. You cannot write their names in your code, and you do not need them.",
               mark=["toni"], line=[2, 4]),
         ]},
        {"part": 0, "title": "A factory has a name; a constructor has none",
         "chips": ["`Duration.ofMinutes(2)`", "A cached object", "A private constructor"],
         "show": ALL,
         "code": {"title": "The JDK", "lines": [
             "Duration.ofMinutes(2)",
             "Duration.ofSeconds(2)  // the same type",
             "",
             "// two constructors with one long:",
             "// constructor ... is already defined",
             "",
             "Integer.valueOf(100) == Integer.valueOf(100)",
             "DriverManager.getConnection(url)"]},
         "beats": [
             B("A constructor makes one new object of exactly its own class. A static factory can do four more things.",
               mark=["ced"]),
             B("First, it has a name. `Duration.ofMinutes` and `Duration.ofSeconds` take the same type, and the name tells you the unit.",
               "First, it has a name. Duration of minutes and duration of seconds take the same type, and the name tells you the unit.",
               mark=["form"], line=[0, 1]),
             B("Two constructors with one `long` do not compile. The compiler says that the constructor is already defined.",
               "Two constructors with one long do not compile. The compiler says that the constructor is already defined.",
               mark=["form"], line=[3, 4], notes=[["left", "is already defined", "danger"]]),
             B("Second, it can give an object that exists already. `Integer.valueOf(100)` gave the same object two times.",
               "Second, it can give an object that exists already. Integer value of one hundred gave the same object two times.",
               mark=["lock"], line=[6]),
             B("Third, it can choose the class from the input. Fourth, it can return a class that did not exist when the factory was written.",
               mark=["lock"], line=[7]),
             B("`DriverManager.getConnection` asks each database driver that it finds at run time.",
               "Driver manager get connection asks each database driver that it finds at run time.", mark=["lock"], line=[7]),
             B("Use the usual names: of, from, value of, parse, create. Make the constructor private, so each object comes through your checks.",
               mark=["ced"], notes=[["right", "of, from, valueOf, parse", "mint"]]),
             B("The cost is small. A class with only private constructors cannot have a subclass outside its own file.",
               mark=["ced"]),
         ]},
        # ---- part 1: Factory Method, and a function
        {"part": 1, "title": "For a test, Cedric gives a paper lock",
         "chips": ["A notice by text or by email", "A fake for a test", "Toni asks as before"],
         "show": ALL,
         "beats": [
             B("Who tells Cedric what to pick? You tell him each morning which lock to give.", mark=["ced"]),
             B("For a test of the shop, you say: give the lock of paper. Toni asks as before, and she gets the paper lock.",
               mark=["ced", "lock"], set=PAPER, move=[["cl", "req", 0, "back"], ["ct", "back", 1300]],
               notes=[["right", "the paper lock: a fake", "plain"]]),
             B("In the code, the shop sends a notice when an order leaves. A messenger sends it by text message or by email.",
               mark=["toni"]),
             B("A test must use a fake messenger that sends nothing. So the code that writes the notice must not pick the messenger.",
               mark=["lock"], notes=[["left", "a fake sends nothing", "sand"]]),
             B("Toni is the code that writes the notice. The lock is the messenger, and the paper lock is the fake.",
               mark=["toni", "lock"]),
         ]},
        {"part": 1, "title": "Factory Method: a subclass picks the class",
         "chips": ["The roles of Factory Method", "`createMessenger()`", "One subclass for each messenger"],
         "flat": {"svg": FM},
         "beats": [
             B("The book of nineteen ninety-four has an answer: the pattern Factory Method. Here are its roles in a class diagram."),
             B("The creator is an abstract class. It declares the method that makes the object, `createMessenger`.",
               "The creator is an abstract class. It declares the method that makes the object, create messenger.",
               hi=["creator"]),
             B("Its method `orderLeft` calls `createMessenger`, and then it sends the notice. It never names a messenger class.",
               "Its method order left calls create messenger, and then it sends the notice. It never names a messenger class.",
               hi=["creator", "use"]),
             B("The product is the interface `Messenger`. The concrete products are the fake messenger and the text message messenger.",
               "The product is the interface Messenger. The concrete products are the fake messenger and the text message messenger.",
               hi=["product", "fakeM", "smsM", "i1", "i2"]),
             B("A subclass picks the class. `FakeNotices` makes a new `FakeMessenger`.",
               "A subclass picks the class. Fake notices makes a new fake messenger.",
               hi=["fakeN", "ext", "new", "fakeM"]),
             B("This works. But it needs one subclass for each messenger, only to pick a constructor.", hi=["fakeN"]),
         ]},
        {"part": 1, "title": "A function does the job of the subclass",
         "chips": ["`Supplier<Messenger>`", "`FakeMessenger::new`", "Subclass or function?"],
         "flat": {"code": {"title": "MessengerFactory.java, and Kotlin", "lines": [
             "record OrderNotices(",
             "    Supplier<? extends Messenger> messengers) {",
             "  String orderLeft(String customer) {",
             "    return messengers.get().send(customer, \"on its way\");",
             "  }",
             "}",
             "new OrderNotices(SmsMessenger::new);    // the program",
             "new OrderNotices(FakeMessenger::new);   // a test",
             "",
             "class OrderNotices(private val messengers: () -> Messenger)",
             "OrderNotices(::FakeMessenger)          // a test",
             "",
             "with a subclass -> fake: nothing sent",
             "test notices    -> fake: nothing sent"]}},
         "beats": [
             B("A function can do the same job. In Java, it is a `Supplier` of a messenger.",
               "A function can do the same job. In Java, it is a supplier of a messenger.", line=[0]),
             B("`orderLeft` calls the function, and the function makes the messenger.",
               "Order left calls the function, and the function makes the messenger.", line=[2]),
             B("Read `FakeMessenger::new` as: call this constructor. The program gives one constructor, and a test gives a different one.",
               "Read fake messenger, colon colon, new, as: call this constructor. The program gives one constructor, and a test gives a different one.",
               line=[5, 6]),
             B("In Kotlin, the function has the type: no arguments, and a messenger back. The test gives the constructor reference.",
               line=[8, 9]),
             B("Both forms printed: fake, nothing sent.", line=[11, 12]),
             B("Use the function when you only pick a constructor. Keep the subclass when it has more methods to change.",
               line=[0]),
             B("Two names look the same. A static factory method makes objects of its own class, and Factory Method is the pattern.",
               line=[0]),
         ]},
        # ---- part 2: no default in the switch of a factory
        {"part": 2, "title": "An order that nobody knows gets the paper lock",
         "chips": ["A rule for unknown orders", "A new kind of order", "No alarm, no message"],
         "show": ALL,
         "beats": [
             B("Now the order form decides the lock. Each customer writes a kind on the form, and Cedric reads it.",
               mark=["form"], move=[["fc", "req", 0]]),
             B("Your helper writes a rule for the wall: for each order that we do not know, take the paper lock.",
               mark=["form"], notes=[["left", "unknown: take paper", "plain"]]),
             B("Then a new kind of order comes, for a boat gate. Nobody knows it, so Toni gets the paper lock.",
               mark=["toni"], set=PAPER, move=[["fc", "req", 0], ["cl", "kill", 1300, "back"], ["ct", "kill", 2600]]),
             B("Nobody sees an alarm, and nobody gets a message. At night, the gate of her boat is open.",
               mark=["boat"], set={"boat": {"lamp": "off"}}, notes=[["right", "the wrong lock, no error", "danger"]]),
             B("In the code, the rule is the `default` of a `switch`. What occurs without it?",
               "In the code, the rule is the default of a switch. What occurs without it?", mark=["form"]),
         ]},
        {"part": 2, "title": "With no default, the build stops at new cases",
         "chips": ["`switch (c)` with no `default`", "`PIGEON`", "A decision that nobody made"],
         "flat": {"code": {"title": "MessengerFactory.java, and the two builds", "lines": [
             "static Messenger of(Channel c) {",
             "  return switch (c) {",
             "    case SMS -> new SmsMessenger();",
             "    case EMAIL -> new EmailMessenger();",
             "    case FAKE -> new FakeMessenger();",
             "  };",
             "}",
             "",
             "error: the switch expression does not cover all",
             "       possible input values",
             "'when' expression must be exhaustive. Add the",
             "'PIGEON' branch or an 'else' branch.",
             "",
             "with a default:  PIGEON -> fake: nothing sent"]}},
         "beats": [
             B("A factory changes the channel of a customer into a messenger. The `switch` has one case for each channel, and no `default`.",
               "A factory changes the channel of a customer into a messenger. The switch has one case for each channel, and no default.",
               line=[1, 2, 3, 4]),
             B("Now the shop adds a new channel to the enum: pigeon. Make a guess: what occurs?", line=[1]),
             B("The build stopped. Each compiler named the one line that needs a decision.", line=[8, 9, 10, 11]),
             B("The Kotlin message offers two repairs: a branch for pigeon, or an `else` branch. Take the first one.",
               "The Kotlin message offers two repairs: a branch for pigeon, or an else branch. Take the first one.",
               line=[10, 11]),
             B("With a `default` that gives the fake, the build passed. The demo printed: pigeon, fake, nothing sent.",
               "With a default that gives the fake, the build passed. The demo printed: pigeon, fake, nothing sent.",
               line=[13]),
             B("A real customer gets no notice, and no compiler, test or log tells you.", line=[13]),
             B("The same rule is good for a sealed type. For a `String` or an `int`, change the value into an enum at the edge of your program.",
               "The same rule is good for a sealed type. For a string or an int, change the value into an enum at the edge of your program.",
               line=[1]),
         ]},
        # ---- part 3: a factory that returns a result
        {"part": 3, "title": "A bad order gets an answer, not a shout",
         "chips": ["`Slot.parse(\"sat 10\")`", "`sealed interface SlotResult`", "An exception for bad input"],
         "show": ALL,
         "code": {"title": "Output of CompanionFactories", "lines": [
             "parse(\"sat 10\") -> ok: SAT 10:00",
             "parse(\"FRI 23\") -> we deliver from 8 to 19,",
             "                  not at 23",
             "parse(\"MOON 9\") -> no such day 'MOON'"]},
         "beats": [
             B("Toni wants the lock at her boat at a fixed hour. She writes on the form: Friday, twenty-three.",
               mark=["form"], move=[["fc", "req", 0]]),
             B("Before, Cedric shouted at such a form, and the work of the full shop stopped.",
               mark=["ced"], move=[["fc", "kill", 0, "back"]]),
             B("Now he gives one of three answers: yes, no such day, or not at this hour.",
               mark=["ced"], move=[["ct", "back", 0]], notes=[["right", "BadHour: 23", "sand"]]),
             B("In the code, the constructor of `Slot` is private, so `parse` is the only way in.",
               "In the code, the constructor of Slot is private, so parse is the only way in.", mark=["form"], line=[0]),
             B("`parse` returns a sealed result with three types: `Ok`, `BadDay` and `BadHour`.",
               "Parse returns a sealed result with three types: ok, bad day and bad hour.", mark=["ced"], line=[0, 1, 3]),
             B("The shop delivers from eight to nineteen, so Friday at twenty-three gives a bad hour, and nothing throws.",
               mark=["toni"], line=[1, 2]),
             B("A `switch` over the result has no `default`, so the compiler makes sure that the caller handles each type.",
               "A switch over the result has no default, so the compiler makes sure that the caller handles each type.",
               mark=["toni"]),
             B("Bad input from a customer is an answer, so return it. Throw for an error in the program.",
               mark=["ced"], notes=[["left", "bad input: return it", "mint"]]),
         ]},
        {"part": 3, "title": "Kotlin has two more places for a factory",
         "chips": ["`operator fun invoke`", "`Job()`, `MutableStateFlow(0)`", "A call that looks like `new`"],
         "show": ALL,
         "code": {"title": "CompanionFactories.kt", "lines": [
             "companion object {",
             "  operator fun invoke(cents: Int): Fee =",
             "    if (cents == 250) standard",
             "    else Fee(cents)",
             "}",
             "Fee(250) === Fee(250)?  true",
             "Fee(400) === Fee(400)?  false",
             "Job() -> JobImpl"]},
         "beats": [
             B("Kotlin has no static methods. A factory goes into the companion object of the class.", mark=["ced"], line=[0]),
             B("With `operator fun invoke`, the call `Fee(250)` looks like a constructor, and it calls your function.",
               "With operator fun invoke, the call fee of two hundred fifty looks like a constructor, and it calls your function.",
               mark=["ced"], line=[1, 2, 3]),
             B("Two calls with two hundred fifty gave one object. Two calls with four hundred gave two.",
               mark=["lock"], line=[5, 6]),
             B("Use it rarely, because a reader expects a new object.", mark=["toni"], line=[5]),
             B("A factory can also be a function at the top of a file with the name of the interface. `Job()` gave a `JobImpl`.",
               "A factory can also be a function at the top of a file with the name of the interface. Job gave a job impl.",
               mark=["ced"], line=[7]),
             B("She writes a better hour, and the lock comes. But the key in the bag is from a different maker.",
               mark=["toni"], set={"lock": {"k": "#f0796d"}}),
         ]},
        # ---- part 4: Abstract Factory
        {"part": 4, "title": "The lock and the key come from two makers",
         "chips": ["Two courier companies", "A booker and a tracker", "A pair that does not match"],
         "show": ALL,
         "set": {"lock": {"k": "#f0796d"}},
         "code": {"title": "Output of CourierFamilies", "lines": [
             "wrong pair: PP-o-17-2500 is not from",
             "            Big Blue Vans",
             "wrong pair: BB-o-17-2500 is not from",
             "            Pedal Post"]},
         "beats": [
             B("Cedric took the lock from one maker and the key from a different maker. The key does not turn.",
               mark=["lock"], move=[["cl", "kill", 0, "back"]], notes=[["left", "two makers: a wrong pair", "danger"]]),
             B("In the code, the shop has two courier companies: Pedal Post goes by bike, and Big Blue Vans has vans.",
               mark=["ced"]),
             B("Each company gives two services. A booker books a parcel, and a tracker finds the parcel from its reference.",
               mark=["lock"], notes=[["right", "the lock is a booker", "sand"], ["right", "the key is a tracker", "sand"]]),
             B("The reference of one company means nothing to the other company.", mark=["lock"], line=[0, 1]),
             B("When each part of the program picks its own booker and tracker, a wrong pair is possible. The demo made two wrong pairs.",
               mark=["lock"], line=[0, 1, 2, 3]),
         ]},
        {"part": 4, "title": "Abstract Factory: one choice for the full set",
         "chips": ["The roles of Abstract Factory", "`interface CourierServices`", "`ship` names no company"],
         "flat": {"svg": AF},
         "beats": [
             B("So Cedric chooses only one time: the maker. Then the lock and the key come out of one box."),
             B("In the code, this is the pattern Abstract Factory: one interface that makes each object of a set.", hi=["af"]),
             B("`CourierServices` has two methods: `booker` and `tracker`. They are the products of the set.",
               "Courier services has two methods: booker and tracker. They are the products of the set.",
               hi=["af", "mb", "mt", "booker", "tracker"]),
             B("The concrete factories implement it. `CompanyServices` is one company, with a name and the start of its references.",
               "The concrete factories implement it. Company services is one company, with a name and the start of its references.",
               hi=["company", "i1"]),
             B("A test gives its own set, `FakeServices`.", "A test gives its own set, fake services.", hi=["fake", "i2"]),
             B("The client, `ship`, gets the interface and takes both services from it. It never names a company, so it cannot mix two.",
               "The client, ship, gets the interface and takes both services from it. It never names a company, so it cannot mix two.",
               hi=["client", "use", "af"]),
         ]},
        {"part": 4, "title": "New companies are cheap, new services are expensive",
         "chips": ["`forCourier(courier)`", "One branch for a company", "Two errors for a service"],
         "flat": {"code": {"title": "CourierFamilies.java", "lines": [
             "interface CourierServices {",
             "  Booker booker();",
             "  Tracker tracker();",
             "",
             "  static CourierServices forCourier(Courier c) {",
             "    return switch (c) {                    // no default",
             "    case BIKE -> new CompanyServices(\"Pedal Post\", \"PP\");",
             "    case VAN -> new CompanyServices(\"Big Blue Vans\", \"BB\");",
             "    };",
             "  }",
             "}",
             "",
             "BIKE family: Pedal Post: PP-o-17-2500 is on its way"]}},
         "beats": [
             B("One factory picks the company. Its `switch` has no `default`, as before.",
               "One factory picks the company. Its switch has no default, as before.", line=[4, 5]),
             B("You do not need two trees of classes. Each company is one small class with two settings.", line=[6, 7]),
             B("With one choice, the booker and the tracker always match.", line=[12]),
             B("What is cheap, and what is expensive? A new company is cheap: one branch in the factory.", line=[6, 7]),
             B("A new service is expensive. A third method, `canceller`, gave two errors: one for each class that makes a set.",
               "A new service is expensive. A third method, canceller, gave two errors: one for each class that makes a set.",
               line=[1, 2]),
             B("Do you have one set for the full program? Then pick it one time in `main`, and write no factory.",
               "Do you have one set for the full program? Then pick it one time in main, and write no factory.", line=[0]),
         ]},
        {"part": 4, "title": "The key turns, and the boat stays closed",
         "chips": ["A factory picks the class", "No `default` in its `switch`", "One choice for a set"],
         "show": ALL,
         "set": {"lock": {"m": "#8fc07a", "k": "#8fc07a"}, "boat": {"lamp": "on"}},
         "beats": [
             B("The thief comes back to the river at night. The key turns, and the boat of Toni is closed.",
               mark=["boat"], move=[["ct", "back", 0]], notes=[["right", "one maker, one set", "mint"]]),
             B("Toni asked for a lock, and Cedric picked it. A factory picks the class, and the caller only asks.",
               mark=["ced"]),
             B("For a test, pass in a function that makes the fake. A subclass for each class is not necessary.",
               mark=["lock"]),
             B("A bad order gets a typed answer, and an order that nobody knows stops the build.", mark=["form"]),
             B("In your code, look for a `default` in the `switch` of a factory. Look also for parts that pick their own pieces of one set.",
               "In your code, look for a default in the switch of a factory. Look also for parts that pick their own pieces of one set.",
               mark=["ced"], notes=[["left", "a default in a factory?", "sand"], ["low", "pieces that must match?", "sand"]]),
         ]},
    ],
}

out = ROOT / "content/story/pat-02.json"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
print("wrote", out.relative_to(ROOT))
