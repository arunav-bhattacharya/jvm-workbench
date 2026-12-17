#!/usr/bin/env python3
"""The story video of conc-11, "Don't share: immutability, confinement, ThreadLocal": writes content/story/conc-11.json
(rules: brief/STORY.md).

The plan:
- The place: your ski hire shop on a day with much new snow. A price board, a fee card on the counter, an offer folder
  for a school class, receipt pads, a tray for orders to the workshop, and a name card on the counter.
- The people: Martin, who serves the customers; Susan, who writes the prices and prepares the skis; Alice, a customer.
- The stake: a customer gets a mix of old and new prices, the third customer pays a fee of 3,300 cents, a teacher
  changes your offer, receipts and orders are damaged, and Alice pays for the skis of a stranger.
- The steps of the idea: a race needs shared state that changes, so take one away; swap one immutable map; an
  immutable object has no method that changes it; a record with a list is only shallow; confinement (a local object,
  one owner thread); hand an object over through a queue and do not use it again; a pool thread keeps its ThreadLocal
  value; remove() in finally, or a scoped value (the seven parts of the lesson, in order).
- The first fix that fails: a ConcurrentHashMap with putAll; then final on a field with an object that changes; then
  a record that keeps the list of the caller.
- The turn: build the new value where nobody sees it, then publish it in one write; copy in and copy out; one owner
  for each object that changes; remove() in finally.
- The real thing: SnapshotSwap, FeeConstant, ShallowRecord, LocalBuilder, HandOff and ThreadLocalBleed, with code
  and output in code panels, the volatile write, JLS 17.5 for final fields, and the happens-before of a queue.
- The cost or the limit: a new object for each change; the compiler does not check confinement; a larger pool hides
  the ThreadLocal bug; state that changes by its nature, such as a bank balance, still needs a lock.
- The return: the next morning, each customer gets the correct price and the correct name. In your code, look for a
  set of a ThreadLocal with no remove, for an object that a thread uses after the put, and for a record that keeps a
  list with no copy.
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def words_of(code):
    c = code.replace("()", "").replace(".", " ").replace("::", " ")
    c = re.sub(r"([a-z])([A-Z])", r"\1 \2", c)
    c = re.sub(r"([A-Z]+)([A-Z][a-z])", r"\1 \2", c)
    return c.lower()


def B(say, voice=None, **kw):
    b = {"say": say}
    if voice is None and "`" in say:
        voice = re.sub(r"`([^`]+)`", lambda m: words_of(m.group(1)), say)
    if voice:
        b["voice"] = voice
    b.update(kw)
    return b


NOBODY = {"name": "No name", "shirt": "purple", "skin": "light", "hair": "#a5632f"}

STORY = {
    "slug": "conc-11", "lesson": "conc-11", "section": 0,
    "title": "Do not share what changes: immutable values, one owner, and a card to throw away",
    "chapter": "Step",
    "plan": [l.strip("- ") for l in __doc__.split("The plan:")[1].strip().splitlines() if l.startswith("- ")],
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric ski hire shop. A board with prices stands in the middle. Martin at the left reads it, and Susan at the right writes on it.",
    "legend": [["a read", "ping"], ["a write", "write"], ["work", "req"], ["a wrong value", "poison"]],
    "view": {"wide": [-350, -196, 700, 400], "phone": [-170, -208, 340, 432]},
    "slots": {"left": {"wide": [-196, -172]}, "right": {"wide": [196, -172]}, "low": {"wide": [0, 178]}},
    "things": {
        "board": {"kind": "WallBoard", "at": [0, 0], "name": "Price board", "opts": {"rows": ["skis 1", "boots 1"]}},
        "martin": {"kind": "Person", "at": [0, -13], "name": "Martin", "opts": {"face": "right", "shirt": "blue", "skin": "light", "hair": "#3b2a20", "glasses": True}},
        "susan": {"kind": "Person", "at": [13, 0], "name": "Susan", "opts": {"face": "left", "shirt": "orange", "skin": "mid", "hair": "#1f1a17", "bun": True}},
        "fee": {"kind": "BidBoard", "at": [0, 0], "name": "Fee card", "opts": {"value": "300"}},
        "offer": {"kind": "WallBoard", "at": [0, 0], "name": "Offer", "opts": {"rows": ["1 to 9", "10 up"]}},
        "pm": {"kind": "Receipt", "at": [-13, 0], "name": "Pad of Martin"},
        "ps": {"kind": "Receipt", "at": [0, 13], "name": "Pad of Susan"},
        "pad": {"kind": "Receipt", "at": [0, 0], "name": "One receipt pad"},
        "tray": {"kind": "LetterTray", "at": [0, 0], "name": "Orders", "opts": {"letters": 1}},
        "desk": {"kind": "MailDesk", "at": [0, 0], "name": "Counter"},
        "cust": {"kind": "Person", "at": [13, 0], "name": "Customer", "opts": {"face": "left", "shirt": "green", "skin": "deep", "hair": "#1f1a17"}},
    },
    "links": {
        "mb": ["martin", "board"], "sb": ["susan", "board"], "mf": ["martin", "fee"], "cf": ["cust", "fee"],
        "mo": ["martin", "offer"], "co": ["cust", "offer"], "mp": ["martin", "pad"], "sp": ["susan", "pad"],
        "mt": ["martin", "tray"], "st": ["tray", "susan"], "md": ["martin", "desk"], "sd": ["susan", "desk"], "cd": ["cust", "desk"],
    },
    "steps": [
        # ---- part 0: swap one immutable map
        {"part": 0, "title": "Your ski shop changes its prices today",
         "chips": ["One price map for all threads", "One writer, many readers", "A price list that never existed"],
         "show": ["board", "martin", "susan"],
         "beats": [
             B("Much snow fell last night, and many people want skis from your ski hire shop.", mark=["board"]),
             B("Susan writes the new prices on the board, and Martin reads them to the customers.",
               mark=["susan", "martin"], move=[["sb", "write", 0], ["mb", "ping", 1400, "back"]]),
             B("In the code, Susan is the refresher thread, and Martin is a till thread. The board is a map of prices.",
               mark=["board"], notes=[["left", "the board is a shared map", "sand"]]),
             B("A race needs two things: state that threads share, and state that changes. Take one of the two away, and nothing is left to lock.",
               mark=["board"], notes=[["right", "shared + changes = a race", "plain"]]),
         ]},
        {"part": 0, "title": "Martin reads a mix of old and new prices",
         "chips": ["`prices.putAll(fresh)`", "Four puts, one read between", "A mix of two versions"],
         "show": ["board", "martin", "susan"],
         "code": {"title": "SnapshotSwap, and its output", "lines": [
             "prices = new ConcurrentHashMap<>();", "prices.putAll(fresh); // one at a time", "",
             "reads of all four prices: 4,960,119", "  one map, changed in place:",
             "    716,563 reads saw two versions"]},
         "beats": [
             B("First, the board is a `ConcurrentHashMap`. Each put and each get on it is safe.",
               mark=["board"], line=[0]),
             B("Susan changes one number after the other. But Martin reads in the middle of it.",
               mark=["susan"], line=[1], set={"board": {"rows": ["!skis 2", "boots 1"], "torn": True}},
               move=[["sb", "write", 0], ["mb", "ping", 1300, "back"]]),
             B("So he tells a customer one old price and one new price. That price list never existed.",
               mark=["martin"], set={"board": {"rows": ["!skis 2", "boots 1"], "torn": True}}),
             B("A test read all four prices for one second, about five million times. Seven hundred sixteen thousand reads saw two versions.",
               mark=["board"], line=[3, 4, 5], set={"board": {"rows": ["!skis 2", "boots 1"], "torn": True}},
               notes=[["low", "716,563 reads: two versions", "danger"]]),
             B("In three runs, eleven to fourteen percent of the reads saw a mix. Each call was thread-safe, and the result was wrong.",
               mark=["board"], set={"board": {"rows": ["!skis 2", "boots 1"], "torn": True}},
               notes=[["low", "716,563 reads: two versions", "danger"], ["low", "11% to 14% of the reads", "danger"]]),
         ]},
        {"part": 0, "title": "A new board, swapped in one move",
         "chips": ["`volatile` field, `Map.copyOf`", "One write publishes the map", "Two reads of the field"],
         "show": ["board", "martin", "susan"],
         "code": {"title": "SnapshotSwap, the fix", "lines": [
             "volatile Map<String, Long> prices;", "", "void refresh(Map<String, Long> fresh) {",
             "  prices = Map.copyOf(fresh); // one write", "}", "", "immutable map, one write:",
             "  0 reads saw two versions"]},
         "beats": [
             B("So Susan makes a new board in the back room. Then she changes the boards in one move.",
               mark=["susan", "board"], set={"board": {"rows": ["!skis 2", "!boots 2"]}}, move=[["sb", "write", 0]]),
             B("In the code, `Map.copyOf` builds a map that no code can change. That map is immutable.",
               "In the code, map copy of builds a map that no code can change. That map is immutable.",
               mark=["board"], line=[3], notes=[["right", "immutable: nobody changes it", "sand"]]),
             B("One write to a `volatile` field publishes the new map. Each later read of the field sees it.",
               "One write to a volatile field publishes the new map. Each later read of the field sees it.",
               mark=["board"], line=[0, 3]),
             B("Martin gets the old board or the new board, and never a mix. Three runs gave zero mixed reads.",
               mark=["martin"], line=[6, 7], move=[["mb", "ping", 0, "back"]], notes=[["low", "0 mixed reads", "mint"]]),
             B("One rule for Martin: for two prices from one version, he reads the field one time, into a local variable.",
               mark=["martin"], notes=[["low", "0 mixed reads", "mint"], ["low", "read the field one time", "plain"]]),
             B("Is a new map for each change slow? Susan built more than seven hundred eighty thousand maps in one second.",
               mark=["susan"], notes=[["right", "787,637 maps in 1 s", "plain"]]),
         ]},
        # ---- part 1: an immutable object has no method that changes it
        {"part": 1, "title": "The fee card is glued, and its number grows",
         "chips": ["`static final MutableMoney FEE`", "`add` changes the object", "The third customer pays 3,300"],
         "show": ["fee", "martin", "cust"],
         "code": {"title": "FeeConstant, and its output", "lines": [
             "static final MutableMoney FEE =", "    new MutableMoney(300);", "long total = FEE.add(order).cents();", "",
             "mutable class, order 1: total 1,300", "mutable class, order 2: total 2,300",
             "mutable class, order 3: total 3,300", "  fee now 3,300"]},
         "beats": [
             B("A card on the counter shows the delivery fee: three hundred cents. You glued the card to the counter.",
               mark=["fee"], line=[0, 1], notes=[["left", "the glue is final", "sand"]]),
             B("Martin has no paper, so he adds each order of one thousand cents on that card.",
               mark=["martin"], line=[2], move=[["mf", "write", 0]]),
             B("Make a guess: what does the third customer pay?", mark=["cust"]),
             B("Three thousand three hundred cents. The card now shows three thousand three hundred.",
               mark=["cust"], line=[4, 5, 6, 7], set={"fee": {"value": "3,300", "bad": True}}, move=[["cf", "poison", 0, "back"]],
               notes=[["low", "fee now 3,300", "danger"]]),
             B("The word `final` fixes the reference: the field always points to the same object. It does not fix the object.",
               "The word final fixes the reference: the field always points to the same object. It does not fix the object.",
               mark=["fee"], set={"fee": {"value": "3,300", "bad": True}}),
             B("This bug needs only one thread. With more threads, the add also loses updates.",
               mark=["fee"], set={"fee": {"value": "3,300", "bad": True}}),
         ]},
        {"part": 1, "title": "An immutable object has no method that changes it",
         "chips": ["`record Money(long cents)`", "A new object for each result", "A setter on a shared object"],
         "show": ["fee", "martin", "cust"],
         "beats": [
             B("So the new card is printed, and no pencil can change it. For each total, Martin takes a new paper.",
               mark=["fee"], move=[["mf", "ping", 0, "back"]]),
             B("An object is immutable when no code can change it after its constructor ends. Each thread can read it at any time, with no lock.",
               mark=["fee"], notes=[["right", "no change after the constructor", "sand"]]),
             B("Four rules make a class immutable. Each field is final, and the constructor sets it.",
               mark=["fee"]),
             B("The class has no setter, and a method for a new value returns a new object.",
               mark=["fee"]),
             B("The class copies each part that can change. And the constructor does not give `this` to other code.",
               "The class copies each part that can change. And the constructor does not give this to other code.",
               mark=["fee"]),
             B("A Java record has only final fields. With the record, each total is one thousand three hundred, and the fee stays three hundred.",
               mark=["cust"], move=[["cf", "req", 0, "back"]], notes=[["low", "each total 1,300, fee 300", "mint"]]),
             B("Final fields have one more promise, in the Java Language Specification. A thread that gets the object after its constructor sees their correct values.",
               mark=["fee"], notes=[["right", "JLS 17.5: final fields", "plain"]]),
         ]},
        # ---- part 2: a record with a list is only shallow
        {"part": 2, "title": "The teacher changes her paper, and the offer changes",
         "chips": ["`record Quote(item, tiers, signature)`", "Final references, objects that change", "Bread at one cent"],
         "show": ["offer", "martin", "cust"],
         "set": {"cust": {"name": "Teacher"}},
         "code": {"title": "ShallowRecord, and its output", "lines": [
             "record Quote(String item,", "    List<String> tiers, byte[] signature) {}", "",
             "tiers.add(\"10 or more at 0.01\");", "", "shallow: [1 to 9 loaves at 2.50,",
             "  10 or more at 0.01]  signature [0, 0, 7]"]},
         "beats": [
             B("A teacher wants skis for her class, and Martin makes an offer: a folder. In the code, the folder is a record.",
               mark=["offer"], line=[0, 1], move=[["mo", "write", 0]]),
             B("The price list in the folder is the paper of the teacher, with two lines. The folder has no copy.",
               mark=["cust"], move=[["co", "ping", 0, "back"]], notes=[["left", "her list, not a copy", "plain"]]),
             B("Later, she adds a line to her paper: ten or more, for one cent. Now your offer says the same.",
               mark=["offer"], line=[3, 5, 6], set={"offer": {"rows": ["1 to 9", "10 up", "!0.01"], "torn": True}},
               move=[["co", "poison", 0]], notes=[["low", "the quote has 3 tiers", "danger"]]),
             B("In the test, two bytes of the signature also changed. No field of the record got a new value.",
               mark=["offer"], line=[6], set={"offer": {"rows": ["1 to 9", "10 up", "!0.01"], "torn": True}}),
             B("This is shallow immutability: final references to objects that can change.",
               mark=["offer"], set={"offer": {"rows": ["1 to 9", "10 up", "!0.01"], "torn": True}},
               notes=[["right", "shallow immutability", "sand"]]),
         ]},
        {"part": 2, "title": "Copy in, and copy out",
         "chips": ["`List.copyOf`, `clone()`", "The record keeps its own copy", "A read-only view"],
         "show": ["offer", "martin", "cust"],
         "set": {"cust": {"name": "Teacher"}},
         "code": {"title": "ShallowRecord, the fix", "lines": [
             "record Quote(...) {", "  Quote {", "    tiers = List.copyOf(tiers);", "    signature = signature.clone();",
             "  }", "  public byte[] signature() {", "    return signature.clone(); }", "}"]},
         "beats": [
             B("So Martin puts a copy of her paper in the folder. She can write on her own paper, and your offer stays.",
               mark=["martin"], move=[["mo", "write", 0]], notes=[["low", "List.copyOf: 2 tiers", "mint"]]),
             B("In the code, this is a defensive copy, in the compact constructor of the record. It runs before the fields are set.",
               mark=["offer"], line=[1, 2, 3]),
             B("An array has no read-only form. So the record clones it in the constructor, and again when a reader asks for it.",
               mark=["offer"], line=[3, 5, 6]),
             B("Take care: `unmodifiableList` makes only a view of the list of the caller. The new tier showed through it.",
               "Take care: unmodifiable list makes only a view of the list of the caller. The new tier showed through it.",
               mark=["cust"], notes=[["right", "a view is not a copy", "danger"]]),
             B("The elements must be immutable too. A String is immutable, and a Date or an array is not.",
               mark=["offer"]),
         ]},
        # ---- part 3: confinement
        {"part": 3, "title": "Two people write on one pad, and lines mix",
         "chips": ["One `StringBuilder` in a field", "Eight threads, one builder", "Wrong lines, no exception"],
         "show": ["pad", "martin", "susan"],
         "beats": [
             B("The line of customers is long, so Susan also serves. Both write their receipts on one pad, at the same time.",
               mark=["pad"], move=[["mp", "write", 0], ["sp", "write", 300]]),
             B("Martin writes skis, and Susan writes boots in the middle of his line. The receipt is wrong, and no error comes.",
               mark=["martin", "susan"], move=[["mp", "write", 0], ["sp", "write", 900], ["mp", "poison", 2200, "back"]]),
             B("In the code, the pad is one `StringBuilder` in a static field. Eight threads each made one hundred thousand lines.",
               "In the code, the pad is one string builder in a static field. Eight threads each made one hundred thousand lines.",
               mark=["pad"]),
             B("In three runs, the shared builder gave about forty to fifty thousand wrong lines, and no exception.",
               mark=["pad"], notes=[["low", "39,317 to 49,937 wrong", "danger"]]),
             B("A lock can fix this, but then one of them always waits. Is there a way with no wait?", mark=["pad"]),
         ]},
        {"part": 3, "title": "Each person gets a pad of their own",
         "chips": ["A local `StringBuilder`", "One thread owns the object", "A field that leaks it"],
         "show": ["pm", "ps", "martin", "susan", "desk"],
         "code": {"title": "LocalBuilder.java", "lines": [
             "String receiptLine(String item, int c) {", "  StringBuilder sb = new StringBuilder();",
             "  sb.append(item).append(';').append(c);", "  return sb.toString(); // immutable", "}"]},
         "beats": [
             B("So each of them gets a pad of their own. Nobody else can reach that pad, so nobody waits.",
               mark=["pm", "ps"], notes=[["low", "a local builder: 0 wrong", "mint"]]),
             B("That is confinement: only one thread can reach the state. State that one thread owns needs no lock.",
               mark=["pm", "ps"], notes=[["right", "confinement: one owner", "sand"]]),
             B("The simplest form is a local variable. It is on the stack of one thread, and no other thread can see it.",
               mark=["martin"], line=[1]),
             B("Only the immutable String leaves the method. Two rules keep it safe: no field, and no second thread.",
               mark=["pm"], line=[3], notes=[["low", "a local builder: 0 wrong", "mint"], ["low", "no field, no second thread", "plain"]]),
             B("A second form is one owner thread with a queue. Only the writer thread touches the file, and each other thread sends it a message.",
               mark=["susan"]),
             B("The limit: the compiler does not check confinement. One line that stores the builder in a field ends it, and no message tells you.",
               mark=["desk"], notes=[["right", "no check by the compiler", "danger"]]),
         ]},
        # ---- part 4: hand over through a queue
        {"part": 4, "title": "The order moves through the tray to Susan",
         "chips": ["`rail.put(ticket)`", "The cook now owns the ticket", "A waiter who still writes"],
         "show": ["tray", "martin", "susan"],
         "beats": [
             B("But one paper must leave its owner: the order for the workshop.", mark=["tray"]),
             B("Martin puts an order in the tray. Susan takes it out, and she prepares the skis.",
               mark=["tray"], set={"tray": {"letters": 2}}, move=[["mt", "req", 0], ["st", "req", 1400]]),
             B("In the code, the tray is a `BlockingQueue`. The order moves from one thread to a second thread.",
               "In the code, the tray is a blocking queue. The order moves from one thread to a second thread.",
               mark=["tray"], notes=[["right", "the tray is a queue", "sand"]]),
             B("The queue also makes the order visible. Each action before the put happens-before each action of the thread that takes it.",
               mark=["susan"]),
             B("So Susan sees the full order with no lock. After the put, the order belongs to her.",
               mark=["susan"], notes=[["low", "after put: Susan owns it", "mint"]]),
         ]},
        {"part": 4, "title": "Martin uses the paper again, and orders break",
         "chips": ["`-Pargs=reuse`", "Two threads share one list", "Damaged orders"],
         "show": ["tray", "martin", "susan"],
         "code": {"title": "Output of HandOff", "lines": [
             "new ticket each time: 5,000 tickets", "  handed over, 0 damaged", "one ticket, reused: 5,000 tickets",
             "  handed over, 1,833 damaged"]},
         "beats": [
             B("To save paper, Martin cleans the last order, and he writes the next order on the same sheet.",
               mark=["martin"], move=[["mt", "write", 0]]),
             B("But Susan still reads that sheet. Each order has one hundred numbered lines, and Susan checks each order.",
               mark=["susan"], move=[["st", "ping", 0, "back"]]),
             B("Make a guess: how many of five thousand orders were damaged?", mark=["tray"]),
             B("In six runs, one thousand one hundred thirty-one to two thousand five hundred seventy-eight of the five thousand.",
               mark=["susan"], line=[2, 3], move=[["mt", "poison", 0], ["st", "poison", 1100]],
               notes=[["low", "1,131 to 2,578 damaged", "danger"]]),
             B("The tray was safe, and the paper was not. The queue guards the hand-over, and not the object.",
               mark=["tray"], notes=[["right", "it guards the hand-over", "plain"]]),
             B("So Martin takes a new sheet for each order. With a new list each time, three runs gave zero damaged orders.",
               mark=["martin"], line=[0, 1], move=[["mt", "req", 0], ["st", "req", 1300]],
               notes=[["low", "a new list: 0 damaged", "mint"]]),
         ]},
        # ---- part 5: a pool thread keeps its ThreadLocal value
        {"part": 5, "title": "A name card stands on the counter",
         "chips": ["`ThreadLocal<String> USER`", "Each thread has its own value", "A pool thread lives long"],
         "show": ["desk", "martin", "cust"],
         "set": {"cust": {"name": "Alice"}},
         "beats": [
             B("Martin writes the name of each customer on a card, and the card stands on his counter. Each helper of the shop reads it.",
               mark=["desk"], set={"desk": {"note": "alice"}}, move=[["md", "write", 0]]),
             B("In the code, the card is a `ThreadLocal`. It gives each thread its own value for one variable.",
               "In the code, the card is a thread local. It gives each thread its own value for one variable.",
               mark=["desk"], set={"desk": {"note": "alice"}}, notes=[["left", "the card is a ThreadLocal", "sand"]]),
             B("Services keep the user of a request in it. Code far down in the calls reads the user, and no method needs a parameter.",
               mark=["desk"], set={"desk": {"note": "alice"}}),
             B("Each Thread object has its own map of these values. The value stays there while the thread lives.",
               mark=["martin"], set={"desk": {"note": "alice"}}),
             B("Martin is a thread of a pool. He serves one customer after the other, so he lives long.",
               mark=["martin"], set={"desk": {"note": "alice"}}, notes=[["right", "Martin is a pool thread", "plain"]]),
         ]},
        {"part": 5, "title": "Alice goes home, and a stranger gets her name",
         "chips": ["`set` only when a user comes", "The next task reads the old value", "The data of a second customer"],
         "show": ["desk", "martin", "cust"],
         "set": {"cust": {"name": "Alice"}, "desk": {"note": "alice"}},
         "beats": [
             B("Alice pays, and she goes home. Her card stays on the counter.",
               mark=["cust"], move=[["cd", "req", 0, "back"]]),
             B("The next customer gives no name, and the card still says Alice. So Alice pays for the skis of a stranger.",
               mark=["desk"], set={"cust": NOBODY}, move=[["cd", "req", 0], ["md", "poison", 1500, "back"]],
               notes=[["low", "no user, ran as alice", "danger"]]),
             B("In the test, six requests ran on a pool of one thread. The handler sets the user only when the request has one.",
               mark=["martin"], set={"cust": NOBODY}),
             B("The first request with no user ran as Alice, and the next two ran as Bob. Three runs printed the same lines.",
               mark=["desk"], set={"cust": NOBODY, "desk": {"note": "bob"}}),
             B("A larger pool hides the bug. A request with no user must come to a thread that served a user before.",
               mark=["martin"], set={"cust": NOBODY, "desk": {"note": "bob"}}),
             B("So a short test finds nothing, and Alice gets the bill.", mark=["desk"], set={"cust": NOBODY, "desk": {"note": "bob"}}),
         ]},
        # ---- part 6: remove() in finally, or a scoped value
        {"part": 6, "title": "Throw the card away after each customer",
         "chips": ["`USER.remove()` in `finally`", "The thread goes back empty", "`set(null)` is not `remove()`"],
         "show": ["desk", "martin", "cust"],
         "set": {"cust": {"name": "Bob"}, "desk": {"note": "bob"}},
         "code": {"title": "The fix, and its output", "lines": [
             "if (user != null) USER.set(user);", "try {", "  process();", "} finally {",
             "  USER.remove(); // back with no value", "}", "request(null) ran as null"]},
         "beats": [
             B("So Martin gets one more rule. After each customer, he throws the card away, also when something breaks.",
               mark=["martin"], set={"desk": {"note": None}}, move=[["md", "write", 0]]),
             B("In the code, that is `remove` in a finally block. The pool thread goes back with no value.",
               "In the code, that is remove in a finally block. The pool thread goes back with no value.",
               mark=["desk"], line=[1, 3, 4], set={"desk": {"note": None}}),
             B("Now each request with no user ran as null.",
               mark=["desk"], line=[6], set={"desk": {"note": None}, "cust": NOBODY}, move=[["cd", "req", 0]],
               notes=[["low", "no user, ran as null", "mint"]]),
             B("Use `remove`, and not set of null. After set of null, the thread keeps an entry with the value null.",
               "Use remove, and not set of null. After set of null, the thread keeps an entry with the value null.",
               mark=["desk"], set={"desk": {"note": None}, "cust": NOBODY}),
             B("After `remove`, the entry is gone, and `get` gives the first value again. In the test, that value was guest.",
               "After remove, the entry is gone, and get gives the first value again. In the test, that value was guest.",
               mark=["desk"], set={"desk": {"note": "guest"}, "cust": NOBODY}, notes=[["right", "after remove(): guest", "plain"]]),
             B("A call in a call needs care. Code that can nest saves the old value, and puts it back in the finally block.",
               mark=["martin"], set={"desk": {"note": None}, "cust": NOBODY}),
         ]},
        {"part": 6, "title": "A scoped value goes away by itself",
         "chips": ["`ScopedValue.where(USER, u).run(...)`", "A value for one call", "State that must change"],
         "show": ["desk", "martin", "cust"],
         "set": {"cust": {"name": "Bob"}, "desk": {"note": "bob"}},
         "code": {"title": "A scoped value, JDK 25", "lines": [
             "static final ScopedValue<String> USER =", "    ScopedValue.newInstance();", "",
             "ScopedValue.where(USER, user)", "    .run(() -> process()); // this call only"]},
         "beats": [
             B("Java twenty-five also has a card that goes away after the call, on its own. It is a scoped value.",
               mark=["desk"], line=[0, 1], notes=[["left", "ScopedValue, JDK 25", "plain"]]),
             B("A scoped value has its value for one call, and for all code that this call runs. After the call returns, the value is gone.",
               mark=["desk"], line=[3, 4], set={"desk": {"note": None}}),
             B("A `ThreadLocal` has a second use: one copy for each thread of an object that is not thread-safe.",
               "A thread local has a second use: one copy for each thread of an object that is not thread safe.",
               mark=["martin"], set={"desk": {"note": None}}),
             B("Prefer an immutable class there. One `DateTimeFormatter` serves all threads.",
               mark=["martin"], set={"desk": {"note": None}}, notes=[["right", "one DateTimeFormatter", "mint"]]),
             B("The limit: some state is shared and changes by its nature, such as a bank balance. That state still needs a lock.",
               mark=["desk"], set={"desk": {"note": None}}, notes=[["low", "a balance still needs a lock", "plain"]]),
         ]},
        # ---- the return
        {"part": 6, "title": "Each customer gets the correct price and name",
         "chips": ["Immutable, confined, or removed", "Nothing shared that changes", "A set with no remove"],
         "show": ["board", "martin", "susan"],
         "set": {"board": {"rows": ["skis 2", "boots 2"]}},
         "beats": [
             B("The next morning, the snow is deep again. Susan swaps in a new board, and nobody reads a mix.",
               mark=["board"], move=[["sb", "write", 0], ["mb", "ping", 1300, "back"]]),
             B("Each value that threads share does not change. Each value that changes has one owner.",
               mark=["martin", "susan"], notes=[["low", "share it or change it: not both", "mint"]]),
             B("In your code, look for each set of a `ThreadLocal` with no remove. Look also for each object that a thread uses after the put.",
               "In your code, look for each set of a thread local with no remove. Look also for each object that a thread uses after the put.",
               mark=["martin"], notes=[["left", "a set with no remove?", "sand"], ["right", "a use after the put?", "sand"]]),
             B("And look for each record that keeps a list with no copy.",
               mark=["board"], notes=[["right", "a use after the put?", "sand"], ["right", "a list with no copy?", "sand"]]),
         ]},
    ],
}

out = ROOT / "content/story/conc-11.json"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
print("wrote", out.relative_to(ROOT))
