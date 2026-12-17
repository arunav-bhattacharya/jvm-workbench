#!/usr/bin/env python3
"""The story video of pat-06, "Composite, Bridge and Flyweight": writes content/story/pat-06.json (rules: brief/STORY.md).

The plan:
- The place: your picnic shop at the edge of a forest.
- The people: Gemma, who packs the hampers, Joel, who wants a hamper for his wedding day, and Ben, the next customer.
- The stake: Joel bought a hamper for ten, and later it has a bottle in it that costs thirty more.
- The steps of the idea: a box asks its contents (Composite); a copy of the list closes the box; two things that
  change get two sides (Bridge); the JDK shares small numbers, and == hides it; one object for each code, also with
  eight threads; the shared box, and the name on the order (Flyweight) (the six parts, in order).
- The first fix that fails: one helper for each pair of message and channel; look, then put, with two helpers; one
  shared hamper with the name on it, where the last name wins.
- The turn: the hamper never changes, so all can share it, and the name goes on the order.
- The real thing: the UML class diagrams of Composite, Bridge and Flyweight, CompositeDemo, BridgeDemo,
  FlyweightDemo, PoolRace and SharedBoxDemo.
- The cost or the limit: deep recursion stops with StackOverflowError; a short test can miss the race of the pool;
  a pool needs a set of keys with a limit.
- The return: Joel gets his hamper with the correct price. Which shared object in your code has a name in it?
"""
import json
import re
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


def shift(svg, hid, dx):
    """Move the link with data-hi=hid sideways by dx, so that it does not lie on a second link between the same boxes."""
    i = svg.index(f'data-hi="{hid}"')
    j = svg.index("</g>", i)
    part = re.sub(r'(\b(?:x|x1|x2)=")([-\d.]+)"', lambda m: f'{m.group(1)}{float(m.group(2)) + dx:.1f}"', svg[i:j])
    part = re.sub(r'([ML])([-\d.]+),', lambda m: f'{m.group(1)}{float(m.group(2)) + dx:.1f},', part)
    return svg[:i] + part + svg[j:]


BASE = ["gem", "ham", "joel"]

# the roles of Composite: the client, the component type, the leaf, and the group that has components
COMPOSITE = shift(uml([
    {"id": "client", "name": "CompositeDemo", "st": "client", "x": 140, "y": 90, "methods": ["price(g): long", "describe(g): String"]},
    {"id": "goods", "name": "Goods", "st": "sealed interface", "x": 470, "y": 90, "methods": ["permits Item, Box"]},
    {"id": "item", "name": "Item", "st": "record, leaf", "x": 250, "y": 340, "fields": ["name: String", "cents: long"]},
    {"id": "box", "name": "Box", "st": "record, composite", "x": 610, "y": 340, "fields": ["contents: List<Goods>"], "methods": ["Box { List.copyOf }"]},
], [
    {"id": "use", "from": "client", "to": "goods", "kind": "uses"},
    {"id": "ii", "from": "item", "to": "goods", "kind": "implements"},
    {"id": "ib", "from": "box", "to": "goods", "kind": "implements"},
    {"id": "cont", "from": "box", "to": "goods", "kind": "has", "label": "contents"},
], label="A UML class diagram of Composite: Item and Box implement the sealed interface Goods; a Box has a list of "
         "Goods; CompositeDemo uses only Goods."), "cont", 46)

# the roles of Bridge: the abstraction side, the implementor side, and the field between them
BRIDGE = uml([
    {"id": "notice", "name": "Notice", "st": "sealed interface", "x": 200, "y": 90, "methods": ["channel(): Channel", "send(to): String"]},
    {"id": "channel", "name": "Channel", "st": "interface", "x": 600, "y": 90, "methods": ["deliver(to, body): String"]},
    {"id": "onway", "name": "OnItsWay", "st": "record", "x": 105, "y": 340, "fields": ["channel: Channel", "orderNo, courier"]},
    {"id": "sold", "name": "SoldOut", "st": "record", "x": 300, "y": 340, "fields": ["channel: Channel", "item, days"]},
    {"id": "sms", "name": "Sms", "st": "record", "x": 515, "y": 340, "methods": ["deliver(to, body)"]},
    {"id": "email", "name": "Email", "st": "record", "x": 700, "y": 340, "methods": ["deliver(to, body)"]},
], [
    {"id": "i1", "from": "onway", "to": "notice", "kind": "implements"},
    {"id": "i2", "from": "sold", "to": "notice", "kind": "implements"},
    {"id": "i3", "from": "sms", "to": "channel", "kind": "implements"},
    {"id": "i4", "from": "email", "to": "channel", "kind": "implements"},
    {"id": "br", "from": "notice", "to": "channel", "kind": "has", "label": "the bridge"},
], label="A UML class diagram of Bridge: OnItsWay and SoldOut implement Notice; Sms and Email implement Channel; each "
         "Notice has a field with a Channel.")

# the roles of Flyweight: the clients, the factory with its pool, and the shared object
FLY = uml([
    {"id": "client", "name": "Order lines", "st": "client", "x": 150, "y": 90, "fields": ["quantity: int"], "methods": ["Product.of(\"T-1001\")"]},
    {"id": "pool", "name": "Product.of", "st": "factory", "x": 560, "y": 90, "fields": ["POOL: Map<String, Product>"], "methods": ["computeIfAbsent(code, ...)"]},
    {"id": "prod", "name": "Product", "st": "flyweight", "x": 560, "y": 355, "fields": ["final String code"], "methods": ["private Product(code)"]},
], [
    {"id": "ask", "from": "client", "to": "pool", "kind": "uses", "label": "of(code)"},
    {"id": "keep", "from": "pool", "to": "prod", "kind": "has", "label": "one per code"},
    {"id": "share", "from": "client", "to": "prod", "kind": "depends", "label": "shares"},
], label="A UML class diagram of Flyweight: the order lines ask Product.of for a code; the factory keeps one Product for "
         "each code in a pool; many order lines share one Product.")

STORY = {
    "slug": "pat-06", "lesson": "pat-06", "section": 0,
    "title": "One hamper, many orders: Composite, Bridge and Flyweight",
    "chapter": "Step",
    "plan": [l.strip("- ") for l in __doc__.split("The plan:")[1].strip().splitlines() if l.startswith("- ")],
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric picnic shop. An open hamper with bread, jam and a small box stands between a woman at a table and a customer.",
    "legend": [["a question", "req"], ["an answer", "back"], ["a wrong change", "kill"]],
    "view": {"wide": [-350, -206, 700, 424], "phone": [-170, -220, 340, 442]},
    "slots": {"left": {"wide": [-196, -186]}, "right": {"wide": [196, -186]}, "low": {"wide": [0, 196]}},
    "things": {
        "gem": {"kind": "GiftTable", "at": [-13, 0], "name": "Gemma", "opts": {"empty": True, "shirt": "green", "skin": "light", "hair": "#a5632f", "bun": True}},
        "ham": {"kind": "Hamper", "at": [0, 0], "name": "Hamper"},
        "joel": {"kind": "Person", "at": [13, 0], "name": "Joel", "opts": {"shirt": "blue", "skin": "mid", "hair": "#2a211b", "face": "left"}},
        "post": {"kind": "PostBox", "at": [0, 13], "name": "By letter", "tag": "over"},
        "tel": {"kind": "Telephone", "at": [0, -13], "name": "By telephone"},
        "tags": {"kind": "TagDrawer", "at": [0, 13], "name": "Number tags", "tag": "over"},
        "help": {"kind": "PickerTeam", "at": [0, -13], "name": "Helpers", "opts": {"baskets": False}},
        "order": {"kind": "OrderPaper", "at": [0, -13], "name": "Joel's order", "opts": {"lines": 2}},
    },
    "links": {
        "gh": ["gem", "ham"], "hj": ["ham", "joel"], "hp": ["ham", "post"], "ht": ["ham", "tel"], "hd": ["ham", "tags"],
        "kh": ["help", "ham", {"variant": "dashed"}], "oh": ["order", "ham", {"variant": "dashed"}],
    },
    "steps": [
        # ---- part 0: Composite
        {"part": 0, "title": "Joel asks the price, and the hamper asks inside",
         "chips": ["A picnic shop", "A hamper for a wedding", "A box in a box"],
         "show": BASE,
         "beats": [
             B("Your picnic shop is at the edge of a forest. Gemma packs the hampers, and Joel wants one for his wedding day.",
               mark=["joel"]),
             B("In it are bread, jam, and a small box with tea. He asks for the price, and Gemma asks the hamper.",
               mark=["gem"], move=[["hj", "req", 0, "back"], ["gh", "req", 1500]]),
             B("The hamper asks each thing in it. The small box does the same, and the answers come back.",
               mark=["ham"], move=[["gh", "back", 0, "back"], ["hj", "back", 1300]], notes=[["left", "10.00 for the hamper", "mint"]]),
             B("Joel pays 10.00, and the hamper waits for him. He comes on Saturday.",
               "Joel pays ten, and the hamper waits for him. He comes on Saturday.", mark=["joel"]),
             B("Before Saturday, a bottle that costs 30.00 goes into his hamper, and nobody touched his order. How?",
               "Before Saturday, a bottle that costs thirty goes into his hamper, and nobody touched his order. How?",
               mark=["ham"], notes=[["right", "later: 30.00 more", "danger"]]),
         ]},
        {"part": 0, "title": "Composite: a group has the type of one item",
         "chips": ["The roles of Composite", "A leaf and a group", "`sealed interface Goods`"],
         "flat": {"svg": COMPOSITE},
         "beats": [
             B("Here are the roles of Composite in a class diagram."),
             B("`Goods` is a sealed interface. It permits two types: `Item` and `Box`.",
               "Goods is a sealed interface. It permits two types: item and box.", hi=["goods"]),
             B("An item is a leaf. It knows its price, and nothing is in it.", hi=["item", "ii"]),
             B("A box is goods too, and it has a list of goods. Some of them are boxes.", hi=["box", "ib", "cont"]),
             B("The client sees only `Goods`. It does not know if it has one item or a big tree.",
               "The client sees only goods. It does not know if it has one item or a big tree.", hi=["client", "use"]),
             B("So one function prices an item, a box, and a box in a box.", hi=["client"]),
         ]},
        {"part": 0, "title": "One function prices the tree",
         "chips": ["`CompositeDemo`", "No `default` in the switch", "100,000 levels"],
         "flat": {"code": {"title": "CompositeDemo.java, and its output", "lines": [
             "static long price(Goods g) {",
             "  return switch (g) {          // no default",
             "    case Item i -> i.cents();",
             "    case Box b -> b.contents().stream()",
             "        .mapToLong(CompositeDemo::price).sum();",
             "  };",
             "}",
             "",
             "box: (bread 2.50 + jam 3.00 + (tea 4.50))",
             "price: 1000 cents",
             "a box of two breakfast boxes: 2000 cents",
             "with Deal: the switch expression does not cover",
             "           all possible input values"]}},
         "beats": [
             B("An item gives its cents. A box asks each thing in it with `price`, and adds the answers.",
               "An item gives its cents. A box asks each thing in it with price, and adds the answers.", line=[2, 3, 4]),
             B("The function calls itself, so it is recursive. The breakfast box costs 1000 cents.",
               "The function calls itself, so it is recursive. The breakfast box costs one thousand cents.", line=[8, 9]),
             B("A box of two breakfast boxes cost 2000 cents, and it needed no new code.",
               "A box of two breakfast boxes cost two thousand cents, and it needed no new code.", line=[10]),
             B("The switch has no default, because `Goods` is sealed. The compiler knows each subtype.",
               "The switch has no default, because goods is sealed. The compiler knows each subtype.", line=[1]),
             B("Add a third type, `Deal`. Then javac gives two errors, one in `price` and one in `describe`.",
               "Add a third type, deal. Then java c gives two errors, one in price and one in describe.", line=[11, 12]),
             B("The recursion has a limit. A tree with 100,000 levels stopped with `StackOverflowError`.",
               "The recursion has a limit. A tree with one hundred thousand levels stopped with a stack overflow error.",
               line=[4]),
             B("If the tree comes from a user, check its depth first.", line=[0]),
         ]},
        # ---- part 1: copy the list
        {"part": 1, "title": "A bottle goes into a sold hamper",
         "chips": ["`List.copyOf(contents)`", "Copy when you build the box", "The caller still has the list"],
         "show": BASE,
         "code": {"title": "CompositeDemo.java", "lines": [
             "Goods small = new Box(extras);   // tea",
             "extras.add(new Item(\"champagne\", 3_000));",
             "",
             "record Box(List<Goods> contents) {",
             "  Box { contents = List.copyOf(contents); }",
             "}",
             "no copy: (tea 4.50 + champagne 30.00)",
             "copy:    (tea 4.50)"]},
         "beats": [
             B("On Friday, a helper writes champagne on Gemma's list. The hamper is not closed, so a bottle goes in.",
               mark=["gem"], move=[["gh", "kill", 0]], line=[1]),
             B("Now the sold hamper costs 30.00 more, and no line of code touched the hamper.",
               "Now the sold hamper costs thirty more, and no line of code touched the hamper.",
               mark=["ham"], set={"ham": {"champagne": True}}, line=[6], notes=[["left", "no copy: 30.00 more", "danger"]]),
             B("In the code, the small box kept the list of the caller. The caller still has that list, and it can change it.",
               mark=["ham"], line=[0]),
             B("So Gemma copies the list when she packs, and then she puts tape on the lid.",
               mark=["ham"], set={"ham": {"champagne": False, "closed": True}}, move=[["gh", "req", 0]], line=[4]),
             B("In Java, the copy goes in the compact constructor. It runs before the record keeps its values.",
               mark=["ham"], line=[3, 4, 5], notes=[["right", "with the copy: tea only", "mint"]]),
             B("In Kotlin, the type `List` is not sufficient. It can be the mutable list of the caller, so call `toList`.",
               "In Kotlin, the type list is not sufficient. It can be the mutable list of the caller, so call to list.",
               mark=["ham"], line=[7]),
             B("A tree from copies has no loops. Many threads can read it with no lock, because nobody writes to it.",
               mark=["ham"], line=[7]),
         ]},
        # ---- part 2: Bridge
        {"part": 2, "title": "Two messages, two ways, and no row of copies",
         "chips": ["`SoldOut(Channel channel)`", "Two sides, one field between", "A class for each pair"],
         "show": BASE + ["post", "tel"],
         "set": {"ham": {"closed": True}},
         "beats": [
             B("Gemma has two messages: it is ready, and it is sold out. Each goes by telephone or by letter.",
               mark=["gem"], move=[["ht", "req", 0], ["hp", "req", 1200]]),
             B("With one helper for each pair, she needs four. A third way, such as a postcard, costs two more.",
               mark=["post"], notes=[["left", "third channel: 2 more", "danger"]]),
             B("In the code, these helpers are classes such as `SoldOutSms` and `SoldOutEmail`. They are almost copies.",
               "In the code, these helpers are classes such as sold out S M S and sold out email. They are almost copies.",
               mark=["tel"]),
             B("So she divides the work. One person finds the words, and one person brings them.",
               mark=["tel"], notes=[["right", "with a bridge: 1 more", "mint"]]),
             B("In the code, this is a bridge. Two things change for different reasons, with an interface between them.",
               mark=["gem"]),
         ]},
        {"part": 2, "title": "Bridge: each notice has a channel",
         "chips": ["The roles of Bridge", "What to say, how it travels", "A field between the sides"],
         "flat": {"svg": BRIDGE},
         "beats": [
             B("Here are the roles of Bridge in a class diagram. It has two sides."),
             B("On the left is what to say. `OnItsWay` and `SoldOut` implement `Notice`.",
               "On the left is what to say. On its way and sold out implement notice.", hi=["notice", "onway", "sold", "i1", "i2"]),
             B("On the right is how it travels. `Sms` and `Email` implement `Channel`.",
               "On the right is how it travels. S M S and email implement channel.", hi=["channel", "sms", "email", "i3", "i4"]),
             B("Each notice has a field with a channel. That field is the bridge.", hi=["br"]),
             B("Think of a remote control and a TV. The remote says more sound, and the TV knows how.",
               hi=["notice", "channel"]),
             B("Nobody builds a new remote for each TV. A postcard is one more class on the right.", hi=["sms", "email"]),
         ]},
        {"part": 2, "title": "A new channel, and no notice changes",
         "chips": ["`BridgeDemo`", "Four lines, then six", "Bridge or adapter?"],
         "flat": {"code": {"title": "BridgeDemo.java, and its output", "lines": [
             "interface Channel {",
             "  String deliver(String to, String body); }",
             "",
             "record SoldOut(Channel channel, String item, int days)",
             "    implements Notice {",
             "  public String send(String to) {",
             "    return channel.deliver(to,",
             "      item + \" is sold out, back in \" + days + \" days\");",
             "  }",
             "}",
             "",
             "SMS   to Ben: rye bread is sold out, back in 2 days",
             "two notices, two channels: 4 lines",
             "with a postcard: 6 lines, no notice changed"]}},
         "beats": [
             B("The notice writes the words, and then it gives them to its channel.", line=[5, 6, 7]),
             B("`BridgeDemo` printed four lines: two notices, each on two channels.",
               "Bridge demo printed four lines: two notices, each on two channels.", line=[11, 12]),
             B("With a postcard, it printed six lines, and no notice changed. In Kotlin, the postcard is one lambda.",
               line=[13]),
             B("Is this not an adapter? The structure is the same, and the moment is different.", line=[0]),
             B("You plan a bridge before you write the code. You write an adapter later, for a class that does not fit.",
               line=[0]),
             B("If all notices go by email, only one side changes. Then a field with the mail server is sufficient.",
               line=[3, 4]),
         ]},
        # ---- part 3: Integer cache
        {"part": 3, "title": "Tag 127 is shared, and 128 is new",
         "chips": ["`Integer.valueOf(127)`", "Small numbers are shared", "`==` on two objects"],
         "show": BASE + ["tags"],
         "set": {"ham": {"closed": True}, "tags": {"tags": ["127"]}},
         "code": {"title": "FlyweightDemo.java, and its output", "lines": [
             "Integer a = 127, b = 127;",
             "Integer c = 128, d = 128;",
             "a == b        // true",
             "c == d        // false",
             "c.equals(d)   // true",
             "",
             "the cache of Integer.valueOf: -128 to 127"]},
         "beats": [
             B("Gemma has a drawer with number tags. For a small number, she uses the same tag again and again.",
               mark=["tags"], move=[["hd", "back", 0, "back"]], line=[0]),
             B("For a large number, she writes a new tag each time. Two tags with 128 look equal, and they are two tags.",
               "For a large number, she writes a new tag each time. Two tags with one hundred twenty-eight look equal, and they are two tags.",
               mark=["tags"], set={"tags": {"tags": ["128", "128"]}}, line=[1, 3],
               notes=[["left", "127 == 127: true", "mint"], ["right", "128 == 128: false", "danger"]]),
             B("In Java, `Integer.valueOf` keeps ready objects for the numbers from -128 to 127.",
               "In Java, integer value of keeps ready objects for the numbers from minus one hundred twenty-eight to one hundred twenty-seven.",
               mark=["tags"], line=[6]),
             B("On objects, `==` asks: is it the same object? The method `equals` asks: is it the same value?",
               "On objects, equals equals asks: is it the same object? The method equals asks: is it the same value?",
               mark=["tags"], line=[2, 3, 4]),
             B("A stock check compared 2,500 g with `==`, and got false. With 100 g, it got true.",
               "A stock check compared two thousand five hundred grams with equals equals, and got false. With one hundred grams, it got true.",
               mark=["tags"], line=[3]),
             B("So the test with a small number passes, and the shop has the error. Compare boxed numbers with `equals`.",
               "So the test with a small number passes, and the shop has the error. Compare boxed numbers with equals.",
               mark=["tags"], line=[4]),
             B("The shared tag is a flyweight: one object that never changes, with many users.", mark=["ham"]),
         ]},
        {"part": 3, "title": "Flyweight: one shared object for each code",
         "chips": ["The roles of Flyweight", "`Product.of(code)`", "A private constructor"],
         "flat": {"svg": FLY},
         "code": {"title": "FlyweightDemo.java", "lines": [
             "final class Product {",
             "  static final Map<String, Product> POOL",
             "      = new ConcurrentHashMap<>();",
             "  final String code;",
             "  private Product(String code) { ... }",
             "  static Product of(String code) {",
             "    return POOL.computeIfAbsent(",
             "        code, Product::new); } }"]},
         "beats": [
             B("Here are the roles of Flyweight in a class diagram, with the products of the shop."),
             B("Thousands of order lines name one of a few hundred products. The shop wants one object for each code.",
               hi=["client"]),
             B("The constructor of `Product` is private, so `of` is the only way in.",
               "The constructor of product is private, so of is the only way in.", hi=["ask", "prod"], line=[4, 5]),
             B("The pool is a map from the code to the object. It gives the same object for the same code.",
               hi=["pool", "keep"], line=[1, 2, 6, 7]),
             B("The product keeps only its code, and the code never changes. Each order line keeps its own quantity.",
               hi=["prod", "share", "client"], line=[3]),
             B("Two calls with the same code gave one object. The demo counted one instance.", hi=["prod"], line=[5]),
             B("The JDK has more flyweights. `Currency.getInstance` gives one object, and each enum constant exists one time.",
               "The J D K has more flyweights. Currency get instance gives one object, and each enum constant exists one time.",
               hi=["prod"]),
         ]},
        # ---- part 4: eight threads
        {"part": 4, "title": "Two helpers write two tags for one product",
         "chips": ["`pool.computeIfAbsent(...)`", "Look and put are one step", "A test that finds nothing"],
         "show": BASE + ["tags", "help"],
         "set": {"ham": {"closed": True}, "tags": {"tags": []}},
         "code": {"title": "PoolRace, output on the test Mac", "lines": [
             "1000 codes, 8 threads",
             "get, then put:   1001 to 1012 objects",
             "computeIfAbsent: 1000 objects"]},
         "beats": [
             B("On a busy day, two helpers look for the tag of a new product. The place is empty for both.",
               mark=["help"], set={"tags": {"tags": [], "open": True}}, move=[["kh", "req", 0], ["kh", "req", 600]]),
             B("So each one writes a tag, and the shop has two tags for one product.",
               mark=["tags"], set={"tags": {"tags": ["p7", "p7"]}}, move=[["hd", "kill", 0], ["hd", "kill", 800]],
               line=[1], notes=[["left", "look, then put: extras", "danger"]]),
             B("The new rule: the drawer lets one hand in. The second helper finds the tag of the first one.",
               mark=["tags"], set={"tags": {"tags": ["p7"]}}, line=[2], notes=[["right", "one step: 1000", "mint"]]),
             B("In the code, the helpers are threads, and the rule is `computeIfAbsent`.",
               "In the code, the helpers are threads, and the rule is compute if absent.", mark=["help"], line=[0]),
         ]},
        {"part": 4, "title": "Look and put are one step",
         "chips": ["`PoolRace`", "Eight threads, 1,000 codes", "Two rules for a pool"],
         "flat": {"code": {"title": "PoolRace.java", "lines": [
             "static Product lookThenPut(Map<String, Product> pool,",
             "                           String code) {",
             "  Product found = pool.get(code);",
             "  if (found == null) {             // both threads: null",
             "    found = new Product(code);",
             "    pool.put(code, found);",
             "  }",
             "  return found;",
             "}",
             "",
             "static Product oneStep(Map<String, Product> pool,",
             "                       String code) {",
             "  return pool.computeIfAbsent(code, Product::new);",
             "}"]}},
         "beats": [
             B("This version of `of` looks correct. Two threads ask for the same new code at the same time.",
               "This version of of looks correct. Two threads ask for the same new code at the same time.", line=[0, 2]),
             B("Each thread looks, and each thread finds nothing. Then each thread builds an object.", line=[3, 4, 5]),
             B("`computeIfAbsent` does the look and the put as one step for the key. The second thread waits for the first.",
               "Compute if absent does the look and the put as one step for the key. The second thread waits for the first.",
               line=[12]),
             B("In `PoolRace`, eight threads asked for 1,000 codes. The first version built 1,001 to 1,012 objects in eight runs.",
               "In pool race, eight threads asked for a thousand codes. The first version built up to one thousand and twelve objects in eight runs.",
               line=[0]),
             B("The second version built 1,000 each time. The error is rare, so a short test can miss it.",
               "The second version built one thousand each time. The error is rare, so a short test can miss it.",
               line=[10, 12]),
             B("A pool has two rules. The objects never change, and the set of keys has a limit.", line=[12]),
             B("A catalog is good. Names that customers type are not, because the pool keeps each one.", line=[12]),
         ]},
        # ---- part 5: the name on the order
        {"part": 5, "title": "One hamper for all, and the last name wins",
         "chips": ["`record Order(customer, box)`", "Shared: only what is equal", "A name in the shared object"],
         "show": BASE + ["order"],
         "code": {"title": "SharedBoxDemo, its output", "lines": [
             "name in the box:   Ben, Ben",
             "name in the order: Ana 1000, Ben 2000",
             "one box for both:  true"]},
         "beats": [
             B("It works so well that you share the hamper too. One hamper stands in the window, and all orders point to it.",
               mark=["ham"], set={"ham": {"closed": True}}, move=[["oh", "req", 0]]),
             B("Gemma writes the name of the customer on it: Joel.", mark=["ham"], set={"ham": {"closed": True, "card": "Joel"}}),
             B("Then the next customer, Ben, comes, and she writes his name. Joel's name is gone.",
               mark=["ham"], set={"ham": {"closed": True, "card": "Ben"}}, move=[["gh", "kill", 0]], line=[0],
               notes=[["left", "in the box: Ben, Ben", "danger"]]),
             B("There is one hamper, so there is one card, and the last write wins.", mark=["ham"], line=[0]),
             B("So the name goes on the order, and the hamper keeps only what is the same for all.",
               mark=["order"], set={"ham": {"closed": True, "card": ""}}, line=[1, 2],
               notes=[["right", "name in the order", "mint"]]),
         ]},
        {"part": 5, "title": "The box is shared, the order keeps the rest",
         "chips": ["`SharedBoxDemo`", "Intrinsic and extrinsic state", "A name in the shared box"],
         "flat": {"code": {"title": "SharedBoxDemo.java", "lines": [
             "static final class NamedBox { String orderedBy; }  // wrong",
             "",
             "record Box(List<Item> contents) {",
             "  Box { contents = List.copyOf(contents); }",
             "  long price() { return contents.stream()",
             "      .mapToLong(Item::cents).sum(); }",
             "}",
             "record Order(String customer, String address,",
             "             int boxes, Box box) {",
             "  long price() { return boxes * box.price(); }",
             "}",
             "static final Box BREAKFAST = new Box(...);"]}},
         "beats": [
             B("A colleague put the field `orderedBy` in the shared box, and both orders showed Ben.",
               "A colleague put the field ordered by in the shared box, and both orders showed Ben.", line=[0]),
             B("Intrinsic state is in the shared object: the contents and the prices.", line=[2, 3, 4, 5]),
             B("Extrinsic state belongs to one use: the customer, the address, the number of boxes. The order keeps it.",
               line=[7, 8]),
             B("One order has one box, and one has two. They cost 1000 and 2000 cents, and they point at one box.",
               "One order has one box, and one has two. They cost one thousand and two thousand cents, and they point at one box.",
               line=[9, 11]),
             B("Many threads can use the box with no lock. Its fields are final, its list is a copy, and nobody writes to it.",
               line=[3, 11]),
             B("Think of a stencil for a letter. The shape is in it, and the place of each letter is not.", line=[2]),
         ]},
        {"part": 5, "title": "Joel gets his hamper at the correct price",
         "chips": ["A box asks its contents", "A bridge between two sides", "Share only what never changes"],
         "show": BASE + ["order"],
         "set": {"ham": {"closed": True}},
         "beats": [
             B("On Saturday, Joel gets his hamper. The price is 10.00, and no bottle is in it.",
               "On Saturday, Joel gets his hamper. The price is ten, and no bottle is in it.",
               mark=["joel"], move=[["hj", "back", 0]], notes=[["right", "Joel pays 10.00", "mint"]]),
             B("A composite asks its contents, and a copy of the list closes the box.", mark=["ham"]),
             B("A bridge puts an interface between two things that change for different reasons.", mark=["gem"]),
             B("A flyweight is shared, so it never changes, and the name of the customer stays on the order.",
               mark=["order"], move=[["oh", "req", 0]]),
             B("In your code, which shared object has the name of one user in it?",
               mark=["ham"], notes=[["left", "a name in it?", "sand"]]),
         ]},
    ],
}

out = ROOT / "content/story/pat-06.json"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
print("wrote", out.relative_to(ROOT))
