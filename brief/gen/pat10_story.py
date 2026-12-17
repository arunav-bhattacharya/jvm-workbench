#!/usr/bin/env python3
"""The story video of pat-10, "Visitor, Iterator, Mediator and Memento": writes content/story/pat-10.json
(rules: brief/STORY.md).

The plan:
- The place: the pantry of your youth hostel, which opens on Saturday. A shelf with bread, jam and milk, a farm van
  with crates, a photo of the shelf, and later a dispatcher with a telephone.
- The people: Agatha (the inspector, the visitor), Brian (the cook, who unpacks the crates) and Lorraine (the
  dispatcher, the mediator).
- The stake: without Agatha's yes, the hostel cannot open; on the way, the tea goes missing, the gate stays open, the
  photo is empty, and a heavy box finds no van.
- The steps of the idea: a visitor and double dispatch; a new job is cheap, a new kind is expensive (the expression
  problem); a sealed switch with no visitor; an iterator that gets a page when the reader needs it (while, not if);
  each walk starts again and can stop early (the caller closes the connection); a memento is a copy; a mediator has the
  rules between many parts (the seven parts of the lesson, in order).
- The first fix that fails: a method in each class for each job; an if in hasNext; a finally in the walk; a photo that
  keeps the list of the shelf; parts that call each other.
- The turn: a visitor or a sealed switch, by what grows; a while in hasNext; the caller opens and closes; copy on save
  and on restore; one dispatcher with the rules.
- The real thing: VisitorVsSwitch, GoodsJobsDemo, PagingDemo, StoppedWalkDemo, MementoDemo and DispatcherDemo, in UML,
  code panels and large code steps.
- The cost or the limit: a new kind opens each visitor; a sequence keeps no item, so a second walk fetches again; each
  photo uses memory; a mediator that does the work of the others.
- The return: on Saturday, the shelf is full, and Agatha says yes. In your code, look for a copy that still shares its
  list.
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


PANTRY = ["aga", "shelf", "bri", "list"]
FARM = ["aga", "shelf", "bri", "van"]
YARD = ["shelf", "bri", "van", "gate"]
DESK = ["aga", "lor", "van2", "bike", "shelf2"]

VISITOR_UML = uml(
    [{"id": "g", "name": "Goods", "st": "sealed interface", "x": 130, "y": 80, "methods": ["accept(v): R"]},
     {"id": "item", "name": "Item", "st": "record", "x": 70, "y": 330, "methods": ["accept(v)"]},
     {"id": "fresh", "name": "Fresh", "st": "record", "x": 215, "y": 330, "fields": ["daysLeft"], "methods": ["accept(v)"]},
     {"id": "box", "name": "Box", "st": "record", "x": 360, "y": 330, "fields": ["contents"], "methods": ["accept(v)"]},
     {"id": "v", "name": "GoodsVisitor<R>", "st": "interface", "x": 600, "y": 95,
      "methods": ["visitItem(i): R", "visitFresh(f): R", "visitBox(b): R"]},
     {"id": "price", "name": "Price", "st": "concrete visitor", "x": 600, "y": 345,
      "methods": ["visitItem(i)", "visitFresh(f)", "visitBox(b)"]}],
    [{"id": "i1", "from": "item", "to": "g", "kind": "implements"},
     {"id": "i2", "from": "fresh", "to": "g", "kind": "implements"},
     {"id": "i3", "from": "box", "to": "g", "kind": "implements"},
     {"id": "ip", "from": "price", "to": "v", "kind": "implements"},
     {"id": "acc", "from": "g", "to": "v", "kind": "depends", "label": "accept(v)"}],
    label="UML: Visitor. The goods Item, Fresh and Box implement accept(v); the visitor Price implements GoodsVisitor with one method for each kind.")

ITERATOR_UML = uml(
    [{"id": "reader", "name": "reader", "st": "client", "x": 100, "y": 90, "methods": ["for (item : stock)"]},
     {"id": "it", "name": "Iterator<String>", "st": "interface", "x": 360, "y": 90, "methods": ["hasNext()", "next()"]},
     {"id": "ible", "name": "Iterable<String>", "st": "interface", "x": 680, "y": 90, "methods": ["iterator()"]},
     {"id": "pi", "name": "PagedIterator", "st": "concrete iterator", "x": 360, "y": 360,
      "fields": ["- cursor: Integer", "- current: Iterator"], "methods": ["hasNext(): while ..."]},
     {"id": "page", "name": "StockPage", "st": "record", "x": 690, "y": 360, "fields": ["items", "next"]}],
    [{"id": "use", "from": "reader", "to": "it", "kind": "uses"},
     {"id": "ipi", "from": "pi", "to": "it", "kind": "implements"},
     {"id": "mk", "from": "ible", "to": "it", "kind": "depends", "label": "a new one"},
     {"id": "fetch", "from": "pi", "to": "page", "kind": "uses", "label": "fetch(cursor)"}],
    label="UML: Iterator. The reader uses Iterator; PagedIterator implements it and fetches a StockPage by its cursor; Iterable gives a new iterator.")

MEMENTO_UML = uml(
    [{"id": "shelf", "name": "Shelf", "st": "originator", "x": 170, "y": 110, "fields": ["- items: List", "- sign"],
      "methods": ["save(): Memento", "restore(m)"]},
     {"id": "m", "name": "Memento", "st": "interface", "x": 560, "y": 110},
     {"id": "photo", "name": "Photo(items, sign)", "st": "private record", "x": 560, "y": 350},
     {"id": "caller", "name": "caller", "st": "caretaker", "x": 170, "y": 360, "fields": ["keeps the photo"]}],
    [{"id": "mk", "from": "shelf", "to": "m", "kind": "depends", "label": "makes, reads"},
     {"id": "ip", "from": "photo", "to": "m", "kind": "implements"},
     {"id": "keep", "from": "caller", "to": "m", "kind": "holds", "label": "keeps only"}],
    label="UML: Memento. The shelf makes and reads a Memento; the private record Photo implements it; the caller only keeps it.")

MEDIATOR_UML = uml(
    [{"id": "d", "name": "Dispatcher", "st": "mediator", "x": 400, "y": 90,
      "fields": ["- rules: Map<message, parts>"], "methods": ["on(message, part)", "send(message)"]},
     {"id": "stock", "name": "stock room", "st": "part", "x": 100, "y": 370, "methods": ["says packed"]},
     {"id": "bike", "name": "Bike", "st": "part", "x": 300, "y": 370, "fields": ["limit 10 kg"], "methods": ["says too heavy"]},
     {"id": "van", "name": "van", "st": "part", "x": 500, "y": 370, "methods": ["hears too heavy"]},
     {"id": "counter", "name": "counter", "st": "part", "x": 700, "y": 370, "methods": ["hears packed"]}],
    [{"id": "l1", "from": "stock", "to": "d", "kind": "uses"},
     {"id": "l2", "from": "bike", "to": "d", "kind": "uses"},
     {"id": "l3", "from": "d", "to": "van", "kind": "uses"},
     {"id": "l4", "from": "d", "to": "counter", "kind": "uses"}],
    label="UML: Mediator. The stock room, the bike, the van and the counter know only the Dispatcher; it has the rules: who hears what.")

STORY = {
    "slug": "pat-10", "lesson": "pat-10", "section": 0,
    "title": "A checklist, a crate at a time, a photo and a dispatcher: four patterns in one pantry",
    "chapter": "Step",
    "plan": [l.strip("- ") for l in __doc__.split("The plan:")[1].strip().splitlines() if l.startswith("- ")],
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric pantry of a youth hostel. A shelf with bread, jam and milk stands between Agatha, the inspector, "
           "and Brian, the cook. Later, Lorraine at a telephone stands in the middle.",
    "legend": [["a question or a call", "req"], ["an answer", "back"], ["an error", "kill"]],
    "view": {"wide": [-350, -206, 700, 424], "phone": [-170, -220, 340, 442]},
    "slots": {"left": {"wide": [-196, -186], "phone": [0, -202]}, "right": {"wide": [196, -186], "phone": [0, -171]},
              "low": {"wide": [0, 196], "phone": [0, 206]}},
    "things": {
        "aga": {"kind": "Visitor", "at": [-13, 0], "phone": [-9, 1], "name": "Agatha", "tag": "over",
                "opts": {"shirt": "green", "skin": "light", "hair": "#8d8d93", "bun": True, "glasses": True, "face": "right"}},
        "shelf": {"kind": "PantryShelf", "at": [0, 0], "phone": [0, 0], "name": "Pantry"},
        "bri": {"kind": "Person", "at": [13, 0], "phone": [9, -1], "name": "Brian",
                "opts": {"shirt": "orange", "skin": "deep", "hair": "#2a211b", "face": "left"}},
        "list": {"kind": "WallBoard", "at": [0, 13], "phone": [-1, 9], "name": "Agatha's lists", "tag": "over",
                 "opts": {"rows": ["price", "", ""]}},
        "van": {"kind": "Van", "at": [0, -13], "phone": [1, -9], "name": "Farm van"},
        "photo": {"kind": "Photo", "at": [0, -13], "phone": [1, -9], "name": "Photo"},
        "lor": {"kind": "CallDesk", "at": [0, 0], "phone": [0, 0], "name": "Lorraine",
                "opts": {"talk": True, "shirt": "purple", "skin": "light", "hair": "#c98a2e"}},
        "bike": {"kind": "Bicycle", "at": [0, -13], "phone": [1, -9], "name": "Bike"},
        "van2": {"kind": "Van", "at": [13, 0], "phone": [9, -1], "name": "Van"},
        "shelf2": {"kind": "PantryShelf", "at": [0, 13], "phone": [-1, 9], "name": "Pantry", "tag": "over"},
        # added for the deeper steps
        "gate": {"kind": "Gate", "at": [0, 13], "phone": [-1, 9], "name": "Gate of the yard", "tag": "over",
                 "opts": {"state": "closed"}},
    },
    "links": {"as": ["aga", "shelf"], "sb": ["shelf", "bri"], "sl": ["shelf", "list"], "vs": ["van", "shelf"],
              "ps": ["photo", "shelf", {"variant": "dashed"}], "al": ["aga", "lor"], "lb": ["lor", "bike"],
              "lv": ["lor", "van2"], "ls": ["lor", "shelf2"], "vg": ["van", "gate", {"variant": "dashed"}]},
    "steps": [
        # ---- part 0: Visitor
        {"part": 0, "title": "Agatha has one list, and each food picks its line",
         "chips": ["One checklist, three kinds of food", "The food says its kind", "Half price on the last day"],
         "show": PANTRY,
         "beats": [
             B("Your youth hostel opens on Saturday. Agatha, the inspector, comes to the pantry, and you need her yes.",
               mark=["aga"], move=[["as", "req", 300]]),
             B("Brian, the cook, filled the shelf: bread, jam, milk, and a breakfast box with more food in it.",
               mark=["bri", "shelf"]),
             B("Today, her list is for the price. At each food, she asks what it is, and the milk says: I am fresh food.",
               mark=["shelf"], move=[["as", "req", 300], ["as", "back", 1500, "back"]]),
             B("So she reads the line for fresh food. It is the last day of the milk, so it costs half.",
               mark=["list"], move=[["sl", "req", 300]], notes=[["left", "milk: 120, last day: 60", "plain"]]),
             B("At the box, she opens it, and she starts again inside. The food does not know what is on her list.",
               mark=["aga"], notes=[["right", "the full box: 1060 cents", "mint"]]),
         ]},
        {"part": 0, "title": "Visitor: the goods pick the method, the visitor has the job",
         "chips": ["`GoodsVisitor<R>` and `accept`", "Double dispatch", "A job in one class"],
         "flat": {"svg": VISITOR_UML},
         "beats": [
             B("Here are the roles. The goods are three records: an item, fresh food with its days left, and a box.",
               hi=["g", "item", "fresh", "box", "i1", "i2", "i3"]),
             B("The visitor is an interface with one method for each kind of goods.", hi=["v"]),
             B("Each job is a class that implements it. The price is one job, and Agatha is the visitor.",
               hi=["price", "ip"]),
             B("Each kind of goods has one small method, `accept`. It calls the correct method of the visitor.",
               "Each kind of goods has one small method, accept. It calls the correct method of the visitor.",
               hi=["acc", "item", "fresh", "box"]),
             B("The goods do not know the job, so a new job is one new class. This plan is Visitor.",
               hi=["price"]),
         ]},
        {"part": 0, "title": "Two types choose the code: double dispatch",
         "chips": ["`breakfast.accept(new Price())`", "`accept` picks the kind", "1060 cents"],
         "flat": {"code": {"title": "VisitorVsSwitch.java", "lines": [
             "record Fresh(String name, long cents, int daysLeft)",
             "        implements Goods {",
             "    public <R> R accept(GoodsVisitor<R> v) {",
             "        return v.visitFresh(this); } }",
             "class Price implements GoodsVisitor<Long> {",
             "    public Long visitFresh(Fresh f) {",
             "        return f.daysLeft() == 0 ? f.cents() / 2",
             "                                 : f.cents(); }",
             "    public Long visitBox(Box b) {",
             "        long sum = 0;",
             "        for (Goods g : b.contents()) sum += g.accept(this);",
             "        return sum; } }",
             "",
             "breakfast box: 1060 cents (visitor) = 1060 cents (switch)"]}},
         "beats": [
             B("Follow one call: the breakfast box accepts a new price visitor.", line=[13]),
             B("First, `accept` runs on the box. The box knows its own kind, so it calls `visitBox`.",
               "First, accept runs on the box. The box knows its own kind, so it calls visit box.", line=[8]),
             B("Then `visitBox` runs on the price. It asks each thing in the box to accept the same visitor.",
               "Then visit box runs on the price. It asks each thing in the box to accept the same visitor.", line=[10]),
             B("The milk is fresh, so its `accept` calls `visitFresh`, and the last day gives half the price.",
               "The milk is fresh, so its accept calls visit fresh, and the last day gives half the price.", line=[2, 3, 5, 6, 7]),
             B("So two types choose the code: the goods and the job. The name for that is double dispatch.", line=[3, 10]),
             B("A normal call looks at one type only, the object before the dot. The demo printed one thousand sixty cents.",
               line=[13]),
         ]},
        # ---- part 1: the expression problem
        {"part": 1, "title": "A new list is cheap, and a new food changes each list",
         "chips": ["A table of kinds and jobs", "Frozen peas: a new kind", "Six changes for four visitors"],
         "show": PANTRY,
         "set": {"list": {"rows": ["price", "", ""]}},
         "beats": [
             B("After lunch, Agatha comes back with a new list, for the dates. You change nothing in the pantry.",
               mark=["list"], set={"list": {"rows": ["price", "!dates", ""]}}, notes=[["left", "a new job: 1 new class", "mint"]]),
             B("Then Brian puts frozen peas on the shelf. Not one of her lists has a line for them.",
               mark=["bri"], set={"shelf": {"peas": True}, "list": {"rows": ["price", "dates", ""]}},
               move=[["sb", "req", 300, "back"], ["sl", "kill", 1500]]),
             B("So she must write a new line on each list. With four visitors, a new kind costs six changes.",
               mark=["list"], set={"shelf": {"peas": True}, "list": {"rows": ["price", "dates", "!frozen"]}},
               notes=[["right", "a new kind, 4 visitors: 6 changes", "danger"]]),
             B("Draw a table. Each kind of goods is a row, each job is a column, and each cell is a small piece of code.",
               mark=["list"], set={"shelf": {"peas": True}}),
             B("A method in each class cuts the table by row. A visitor cuts it by column.",
               mark=["shelf"], set={"shelf": {"peas": True}}),
             B("So a visitor makes a new job cheap and a new kind expensive. A method in each class does the opposite.",
               mark=["aga"], set={"shelf": {"peas": True}}, notes=[["low", "the expression problem", "sand"]]),
         ]},
        {"part": 1, "title": "The compiler tells you the cost, one step at a time",
         "chips": ["`Frozen` needs `visitFrozen`", "`javac` in rounds", "`visitUnknown` in the JDK"],
         "show": PANTRY,
         "set": {"shelf": {"peas": True}, "list": {"rows": ["price", "dates", "!frozen"]}},
         "code": {"title": "javac on the test Mac", "lines": [
             "error: cannot find symbol", "  symbol:   method visitFrozen(Frozen)", "",
             "error: Price is not abstract and does", "  not override abstract method",
             "  visitFrozen(Frozen) in GoodsVisitor"]},
         "beats": [
             B("In the code, the new kind `Frozen` needs three changes: `accept`, a method in the interface, and a method in `Price`.",
               "In the code, the new kind Frozen needs three changes: accept, a method in the interface, and a method in Price.",
               mark=["shelf"]),
             B("The Java compiler told it in steps. First: cannot find symbol, visit frozen.", mark=["list"], line=[0, 1]),
             B("After that change: price is not abstract, and it does not override visit frozen.", mark=["list"], line=[3, 4, 5]),
             B("No plan of these two makes the two changes cheap. This is the expression problem.", mark=["aga"]),
             B("The JDK has the same problem. Its element visitor has a method, visit unknown, for a kind that came later.",
               mark=["aga"]),
             B("So ask one question first: what grows, the kinds or the jobs? In the hostel, a new job comes each month.",
               mark=["aga"], notes=[["low", "what grows?", "sand"]]),
         ]},
        # ---- part 2: a sealed switch
        {"part": 2, "title": "A sealed switch does the job with no visitor",
         "chips": ["`switch` over a sealed type", "No `accept`, no interface", "One error for each job"],
         "flat": {"code": {"title": "VisitorVsSwitch.java", "lines": [
             "static long price(Goods g) {",
             "    return switch (g) {",
             "        case Item(var name, var cents) -> cents;",
             "        case Fresh(var n, var cents, var days)",
             "            when days == 0 -> cents / 2;  // last day",
             "        case Fresh(var n, var cents, var days) -> cents;",
             "        case Box(var contents) -> contents.stream()",
             "            .mapToLong(VisitorVsSwitch::price).sum();",
             "    };",
             "}",
             "",
             "javac: the switch expression does not cover all",
             "       possible input values"]}},
         "beats": [
             B("The pantry is yours, so you know each kind of food. The goods are a sealed type, and the list is closed.",
               line=[0]),
             B("Then each job is one function with a `switch`. You need no visitor and no `accept`.",
               "Then each job is one function with a switch. You need no visitor and no accept.", line=[1, 2, 3, 4, 5, 6, 7]),
             B("The check of the inspector is one more function in the same form. No class of the goods changes for it.",
               line=[0]),
             B("And the frozen peas? The two functions have no `default`, so the build gives one error for each.",
               "And the frozen peas? The two functions have no default, so the build gives one error for each.", line=[11, 12]),
             B("The authors of pattern matching in Java wrote: the Visitor pattern is almost completely unnecessary.",
               line=[1]),
             B("Use a visitor when a library gives you one, or when other teams add kinds in code that you do not compile.",
               line=[0]),
         ]},
        {"part": 2, "title": "The narrow case comes first",
         "chips": ["A guard: `when days == 0`", "A case that hides the next one", "Kotlin: 270, not 120"],
         "show": PANTRY,
         "set": {"shelf": {"peas": True}, "list": {"rows": ["price", "dates", ""]}},
         "code": {"title": "GoodsJobsDemo", "lines": [
             "case Gift(Fresh f, var paper) -> ...", "", "Java, wrong order:", "  this case label is dominated by",
             "  a preceding case label", "Kotlin, wrong order:", "  milk: 270 cents, not 120"]},
         "beats": [
             B("A pattern can also look into a pattern: a gift with fresh food in it.", mark=["shelf"], line=[0]),
             B("On a page, the line for the last day comes before the line for all fresh food.", mark=["list"]),
             B("In Java, the other order does not compile. The case label is dominated by a preceding case label.",
               mark=["list"], line=[2, 3, 4], notes=[["left", "Java: does not compile", "mint"]]),
             B("Kotlin compiled the wrong order with no message, and the milk in the gift cost two hundred seventy cents, not one hundred twenty.",
               mark=["shelf"], line=[5, 6], notes=[["left", "Java: does not compile", "mint"], ["right", "Kotlin: 270, not 120", "danger"]]),
             B("So put the narrow case first. The pantry is in order, but it needs more food.", mark=["bri"]),
         ]},
        # ---- part 3: Iterator
        {"part": 3, "title": "One crate is empty, and the tea is in the next one",
         "chips": ["Pages from the warehouse", "An empty page", "The tea is gone, with no error"],
         "show": FARM,
         "set": {"shelf": {"milk": False}},
         "beats": [
             B("The farm sends its food in crates. Brian asks for one crate, unpacks it, and asks for the next one only when he needs it.",
               mark=["bri"], move=[["vs", "req", 300], ["vs", "req", 2300]]),
             B("The first crate has rye bread and jam. The second crate is empty.", mark=["van"]),
             B("A new helper thinks: that is the end. He sends the van home.",
               mark=["van"], move=[["vs", "kill", 300]], notes=[["left", "with if: the tea is gone", "danger"]]),
             B("But the tea was in the third crate, and nobody saw an error.", mark=["shelf"]),
             B("In the code, the crates are pages, and Brian is an iterator. The reader sees one item at a time, and never the pages.",
               mark=["bri"], notes=[["low", "Brian: an iterator", "sand"]]),
             B("This plan is Iterator. With all pages in one list, the first item waits for the last page.", mark=["bri"]),
         ]},
        {"part": 3, "title": "Iterator: the reader sees items, never pages",
         "chips": ["`Iterator`: `hasNext`, `next`", "A page only when needed", "`Iterable` gives a new one"],
         "flat": {"svg": ITERATOR_UML},
         "beats": [
             B("Here are the roles. The reader knows only the interface iterator, with two methods: has next and next.",
               hi=["reader", "use", "it"]),
             B("The paged iterator implements it. It keeps the cursor and the items of the current page.", hi=["pi", "ipi"]),
             B("It asks the warehouse for a page only when the current page has no more items.", hi=["fetch", "page"]),
             B("For a for loop over your own type, make it iterable. Its method gives a new iterator for each walk.",
               hi=["ible", "mk"]),
         ]},
        {"part": 3, "title": "Ask in a loop until food comes or the crates end",
         "chips": ["`hasNext()` with `while`", "`sequence` and `yieldAll`", "One page for two items"],
         "show": FARM,
         "set": {"shelf": {"milk": False}},
         "code": {"title": "PagingDemo", "lines": [
             "public boolean hasNext() {", "  while (!current.hasNext()", "         && cursor != null) {",
             "    StockPage page = fetch.apply(cursor);", "    current = page.items().iterator();",
             "    cursor = page.next(); }", "  return current.hasNext(); }", "first two: [rye bread, jam]"]},
         "beats": [
             B("Each page has some items and a cursor: the number of the next page, or null on the last page.", mark=["van"], line=[5]),
             B("Look at the `while` in `hasNext`. With an `if`, Java printed rye bread and jam, and the tea was gone.",
               "Look at the while in has next. With an if, Java printed rye bread and jam, and the tea was gone.",
               mark=["bri"], line=[1, 2]),
             B("With a `while`, it asks for pages until it finds an item, or until the cursor is null.",
               "With a while, it asks for pages until it finds an item, or until the cursor is null.",
               mark=["bri"], line=[1, 2, 3, 4, 5], move=[["vs", "req", 300], ["vs", "req", 1300], ["vs", "req", 2300]],
               notes=[["right", "with while: 3 pages, all items", "mint"]]),
             B("For the first two items, the warehouse sent only one page. For the full list, it sent three.",
               mark=["van"], line=[7]),
             B("In Kotlin, you write a loop in `sequence`, and `yieldAll` gives the items of a page and then pauses.",
               "In Kotlin, you write a loop in sequence, and yield all gives the items of a page and then pauses.", mark=["bri"]),
             B("The loop goes on when the reader asks for one more item. An empty page gives nothing, so you cannot make this error.",
               mark=["bri"]),
         ]},
        # ---- part 4: walks
        {"part": 4, "title": "Brian stops after one bread, and the gate stays open",
         "chips": ["A walk that stops early", "A `finally` that does not run", "The connection stays open"],
         "show": YARD,
         "set": {"shelf": {"milk": False}},
         "beats": [
             B("The rule of the farm was: who unpacks the last crate closes the gate of the yard.",
               mark=["gate"], set={"gate": {"state": "open"}}),
             B("Today, Brian needs only one bread. He takes it from the first crate, and he leaves.",
               mark=["bri"], set={"gate": {"state": "open"}}, move=[["vs", "req", 300]]),
             B("So nobody closes the gate, and the goats walk into the yard.",
               mark=["gate"], set={"gate": {"state": "open"}}, notes=[["left", "1 item: no closed line", "danger"]]),
             B("In the code, the gate is a connection. The sequence opens it, and a `finally` closes it at the end.",
               "In the code, the gate is a connection. The sequence opens it, and a finally closes it at the end.",
               mark=["gate"], set={"gate": {"state": "open"}}),
             B("The reader took one item and left. So the code after that item did not run, and the `finally` did not run.",
               "The reader took one item and left. So the code after that item did not run, and the finally did not run.",
               mark=["bri"], set={"gate": {"state": "open"}}),
         ]},
        {"part": 4, "title": "The caller opens the gate, so the caller closes it",
         "chips": ["`Connection().use { }`", "Each walk starts again", "Six pages for two walks"],
         "show": YARD,
         "set": {"shelf": {"milk": False}},
         "code": {"title": "StoppedWalkDemo", "lines": [
             "count: 3, pages sent: 3", "a second walk, pages sent: 6", "", "Connection().use {",
             "  println(stock(::fetch).first())", "}", "  connection: closed"]},
         "beats": [
             B("Give the connection to somebody who always gets to the end of a block: the caller.",
               mark=["bri"], set={"gate": {"state": "open"}}),
             B("The caller opens it with `use` in Kotlin, or with try with resources in Java. Then it is closed for one item and for all.",
               "The caller opens it with use in Kotlin, or with try with resources in Java. Then it is closed for one item and for all.",
               mark=["gate"], set={"gate": {"state": "closed"}}, line=[3, 4, 5, 6], notes=[["right", "the caller closes it", "mint"]]),
             B("One more fact about walks: Brian counts the items two times. How many pages does the warehouse send?",
               mark=["van"]),
             B("The first walk asked for three pages. The second walk asked again, so six pages in all.",
               mark=["van"], line=[0, 1], move=[["vs", "req", 300], ["vs", "req", 1300], ["vs", "req", 2300]]),
             B("A sequence keeps no item, and each walk starts at page zero. If you need the items two times, keep them with `toList`.",
               "A sequence keeps no item, and each walk starts at page zero. If you need the items two times, keep them with to list.",
               mark=["bri"], line=[1]),
         ]},
        # ---- part 5: Memento
        {"part": 5, "title": "The photo shares the shelf, so it gets empty too",
         "chips": ["A photo before a change", "`save()` keeps the same list", "`restored: []`"],
         "show": ["aga", "shelf", "bri", "photo"],
         "set": {"shelf": {"milk": False, "jam": False}},
         "code": {"title": "Output of MementoDemo", "lines": [
             "changed:  [rye bread, jam] sign=Autumn sale", "restored: [rye bread] sign=", "",
             "with the shared list:", "restored: [] sign="]},
         "beats": [
             B("After the goats, the pantry is a mess, and Brian wants to arrange the shelf again.", mark=["shelf"]),
             B("First he takes a photo, so he can go back. Then he puts jam in front, and it looks bad.",
               mark=["photo"], set={"shelf": {"milk": False, "jam": True}}, move=[["ps", "req", 300, "back"]], line=[0]),
             B("He clears the shelf, and looks at the photo. It is empty, because it was only a window to the shelf.",
               mark=["photo"], set={"shelf": {"bread": False, "jam": False, "milk": False}}, line=[3, 4],
               notes=[["left", "a shared list: restored: []", "danger"]]),
             B("That is worse than no undo. The photo and the shelf had one list, and the clear emptied the two.",
               mark=["photo"], set={"shelf": {"bread": False, "jam": False, "milk": False}}),
             B("Nobody can write the opposite of arrange the full shelf again. A photo works for each change.",
               mark=["photo"], set={"shelf": {"bread": False, "jam": False, "milk": False}}),
             B("So copy the list when you save, and again when you go back. Now the bread is there.",
               mark=["shelf"], set={"shelf": {"bread": True, "jam": False, "milk": False}}, line=[1],
               move=[["ps", "back", 300], ["ps", "back", 1500]], notes=[["right", "copied: [rye bread]", "mint"]]),
         ]},
        {"part": 5, "title": "Memento: a copy that only the shelf can read",
         "chips": ["`save()` and `restore(m)`", "A private record `Photo`", "A history with no limit"],
         "flat": {"svg": MEMENTO_UML},
         "code": {"title": "MementoDemo.java", "lines": [
             "Memento save() {", "  return new Photo(List.copyOf(items),", "                   sign); }", "void restore(Memento m) {",
             "  Photo p = (Photo) m;", "  items.clear();", "  items.addAll(p.items());  // copy back in",
             "  sign = p.sign(); }"]},
         "beats": [
             B("Here are the roles. The shelf is the originator: it makes the photo, and it reads the photo.",
               hi=["shelf", "mk"]),
             B("The type `Memento` is empty for the caller. The caller only keeps it.",
               "The type Memento is empty for the caller. The caller only keeps it.", hi=["m", "caller", "keep"]),
             B("The record `Photo` behind it is private, so no other code can read the photo or change it.",
               "The record Photo behind it is private, so no other code can read the photo or change it.", hi=["photo", "ip"]),
             B("`save` copies the list. Later changes of the shelf must not go into the photo.",
               "Save copies the list. Later changes of the shelf must not go into the photo.", hi=["shelf"], line=[0, 1, 2]),
             B("`restore` clears the shelf, and it copies the items back in. Then you can use the same photo again.",
               "Restore clears the shelf, and it copies the items back in. Then you can use the same photo again.",
               hi=["shelf"], line=[5, 6]),
             B("Each photo uses memory, so keep only the newest ones. If the state is an immutable record, the old record is the photo.",
               hi=["caller"]),
         ]},
        # ---- part 6: Mediator
        {"part": 6, "title": "Lorraine knows who must hear what",
         "chips": ["Four parts, six lines", "One dispatcher with the rules", "The bike names no van"],
         "show": DESK,
         "beats": [
             B("On Friday, the last heavy box must come. A bike, a van, the counter and the stock room each have a part.",
               mark=["bike", "van2"]),
             B("If each part calls each other part, four parts have six lines between them. A fifth part adds four more.",
               mark=["lor"], notes=[["left", "4 parts: 6 lines", "danger"]]),
             B("So the hostel has a dispatcher with a telephone: Lorraine. Each part knows only her, and she knows the rules.",
               mark=["lor"], move=[["lb", "req", 300], ["lv", "req", 300], ["ls", "req", 300]]),
             B("The bike rider looks at the box: thirty kilograms, and his limit is ten. He does not know who has a van.",
               mark=["bike"], notes=[["right", "30 kg, limit 10 kg", "plain"]]),
             B("He calls Lorraine and says: too heavy. She calls the van, and the van comes for the parcel.",
               mark=["lor"], move=[["lb", "req", 300, "back"], ["lv", "req", 1500]],
               notes=[["right", "van: comes for the parcel", "mint"]]),
         ]},
        {"part": 6, "title": "Mediator: the rules live in one place",
         "chips": ["`dispatcher.on(message, part)`", "A new rule is one line", "A mediator that does the work"],
         "flat": {"svg": MEDIATOR_UML},
         "code": {"title": "DispatcherDemo.java", "lines": [
             "dispatcher.on(\"packed\",", "    new Bike(dispatcher, 30));", "dispatcher.on(\"packed\", counter);",
             "dispatcher.on(\"too heavy\", van);", "", "bike says: too heavy", "  van: comes for the parcel",
             "  counter: sends a text to the customer"]},
         "beats": [
             B("In the code, Lorraine is a mediator. The parts know only the dispatcher.", hi=["d"]),
             B("The rules are lines at the dispatcher: who hears which message.", hi=["d"], line=[0, 1, 2, 3]),
             B("The bike sends too heavy, and it names no van. The dispatcher gives the message to the van.",
               hi=["bike", "l2", "l3", "van"], line=[3, 5, 6]),
             B("A new rule is one new line. For a text on too heavy, add one line, and the bike and the van stay the same.",
               hi=["d", "counter"], line=[2]),
             B("The code is almost the same as Observer. But a mediator sits between many parts, and the rules are its work.",
               hi=["d"]),
             B("A mediator has one danger: it gets the prices, the routes and the addresses. Let it send messages, and keep the work in the parts.",
               hi=["bike"]),
         ]},
        {"part": 6, "title": "On Saturday, Agatha says yes",
         "chips": ["Visitor, Iterator, Memento, Mediator", "Each pattern, one job", "A copy that shares its list"],
         "show": DESK,
         "beats": [
             B("On Saturday, the box is there, the shelf is full, and Agatha says yes.",
               mark=["aga"], move=[["al", "req", 300], ["ls", "req", 1300]]),
             B("A visitor or a sealed switch for the jobs, by what grows. An iterator that asks until the crates end.",
               mark=["shelf2"]),
             B("A photo that is a real copy, and one dispatcher with the rules. The first guests have breakfast.",
               mark=["lor"]),
             B("In your code, look for a copy that still shares its list, and for a walk that closes what it opened.",
               mark=["shelf2"], notes=[["left", "a copy that shares a list?", "sand"], ["right", "a walk that closes?", "sand"]]),
         ]},
    ],
}

out = ROOT / "content/story/pat-10.json"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
print("wrote", out.relative_to(ROOT))
