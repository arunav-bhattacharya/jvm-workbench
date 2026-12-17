#!/usr/bin/env python3
"""The story video of pat-09, "State and Chain of Responsibility": writes content/story/pat-09.json (rules: brief/STORY.md).

The plan:
- The place: your teapot shop, with a board of five columns for the orders, a counter for complaints, a book of
  complaints and a teapot on a table.
- The people: Edna (an old customer), Nathan (the assistant at the counter, up to five) and Vivian (the manager, up to
  fifty).
- The stake: Edna cancels her teapot, and the van still brings it; later, she hears "we sorted this already", and
  nobody did; then she gets two teapots for one complaint.
- The steps of the idea: the rules of an order in one pure function (State); no default on a switch over the states
  (the compiler lists your work); a chain of handlers that answer or call next (Chain of Responsibility); the order of
  the list is a rule; call next one time, and never answer with null; work for the way back goes in finally (the six
  parts of the lesson, in order).
- The first fix that fails: each button checks what its author remembered; then a default label; then the check that
  writes before the check that reads; then a retry at the front of the chain.
- The turn: sealed states and one transition function; each state its own case; a list in a fixed order with a test;
  a retry next to the one call; a finally block for the book.
- The real thing: OrderButtonsDemo, OrderLifeDemo, DefaultLabelDemo, ComplaintDeskDemo, RetryDeskDemo and
  BookFinallyDemo, in UML, a sequence diagram, code panels and large code steps.
- The cost or the limit: the compiler checks only when you compile (a null still comes at run time); no compiler finds
  a wrong order of handlers; a finally block does not catch the exception, and a return in it hides the exception.
- The return: one good teapot, and each visit in the book. In your code, look for a default that gives an answer for
  a new state.
"""
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from flat import uml, seq  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]


def B(say, voice=None, **kw):
    b = {"say": say}
    if voice:
        b["voice"] = voice
    b.update(kw)
    return b


SHOP = ["edna", "nat", "plan", "pot"]
LINE = ["edna", "nat", "viv", "book", "pot"]

STATE_UML = uml(
    [{"id": "st", "name": "OrderState", "st": "sealed interface", "x": 400, "y": 70, "methods": ["orderNo()"]},
     {"id": "s1", "name": "Placed", "st": "record", "x": 90, "y": 330, "fields": ["orderNo"]},
     {"id": "s2", "name": "Packed", "st": "record", "x": 245, "y": 330, "fields": ["orderNo", "parcels"]},
     {"id": "s3", "name": "OutForDelivery", "st": "record", "x": 420, "y": 330, "fields": ["orderNo", "parcels", "courier"]},
     {"id": "s4", "name": "Delivered", "st": "record", "x": 590, "y": 330, "fields": ["orderNo", "signedBy"]},
     {"id": "s5", "name": "Cancelled", "st": "record", "x": 730, "y": 330, "fields": ["orderNo", "reason"]}],
    [{"id": f"i{k}", "from": f"s{k}", "to": "st", "kind": "implements"} for k in range(1, 6)],
    label="UML: State. A sealed interface OrderState with five records: Placed, Packed, OutForDelivery, Delivered and Cancelled.")

CHAIN_UML = uml(
    [{"id": "h", "name": "Handler", "st": "interface", "x": 220, "y": 90, "methods": ["handle(c, next): Reply"]},
     {"id": "c", "name": "Chain", "st": "interface", "x": 600, "y": 90, "methods": ["passOn(c): Reply"]},
     {"id": "book", "name": "book", "st": "handler", "x": 100, "y": 360, "methods": ["next, then write"]},
     {"id": "asst", "name": "assistant", "st": "handler", "x": 275, "y": 360, "methods": ["<= 5.00 or next"]},
     {"id": "mgr", "name": "manager", "st": "handler", "x": 455, "y": 360, "methods": ["<= 50.00 or next"]},
     {"id": "last", "name": "head office", "st": "last stop", "x": 665, "y": 360, "methods": ["always answers"]}],
    [{"id": "next", "from": "h", "to": "c", "kind": "uses", "label": "next"},
     {"id": "i1", "from": "book", "to": "h", "kind": "implements"},
     {"id": "i2", "from": "asst", "to": "h", "kind": "implements"},
     {"id": "i3", "from": "mgr", "to": "h", "kind": "implements"},
     {"id": "i4", "from": "last", "to": "c", "kind": "implements"}],
    label="UML: Chain of Responsibility. Handlers implement handle(c, next); next is a Chain, the rest of the list; head office is the last stop.")

ORDER_SEQ = seq(
    ["book", "oncePerOrder", "receipt", "assistant"],
    [{"from": "book", "to": "oncePerOrder", "label": "passOn(7782)"},
     {"from": "oncePerOrder", "to": "oncePerOrder", "label": "add 7782"},
     {"from": "oncePerOrder", "to": "receipt", "label": "passOn(7782)"},
     {"from": "receipt", "to": "book", "label": "bring the receipt", "kind": "reply"},
     {"from": "book", "to": "oncePerOrder", "label": "passOn(7782), with receipt"},
     {"from": "oncePerOrder", "to": "book", "label": "sorted this one already", "kind": "reply"}],
    label="A sequence diagram: with oncePerOrder before receipt, the first visit writes 7782 into the set and is turned away; the second visit is refused.")

STORY = {
    "slug": "pat-09", "lesson": "pat-09", "section": 0,
    "title": "One function has the rules of a state, and a chain passes a request on",
    "chapter": "Step",
    "plan": [l.strip("- ") for l in __doc__.split("The plan:")[1].strip().splitlines() if l.startswith("- ")],
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric teapot shop. Nathan sits at a desk between Edna, an old customer, and the desk of Vivian, the "
           "manager. A board with five columns stands behind him, and a teapot is on a table.",
    "legend": [["a complaint", "req"], ["an answer", "back"], ["an error", "kill"]],
    "view": {"wide": [-350, -206, 700, 424], "phone": [-170, -220, 340, 442]},
    "slots": {"left": {"wide": [-196, -186], "phone": [0, -202]}, "right": {"wide": [196, -186], "phone": [0, -171]},
              "low": {"wide": [0, 196], "phone": [0, 206]}},
    "things": {
        "edna": {"kind": "Visitor", "at": [-13, 0], "phone": [-9, 1], "name": "Edna", "tag": "over",
                 "opts": {"shirt": "pink", "skin": "light", "hair": "#8d8d93", "bun": True, "glasses": True, "face": "right"}},
        "nat": {"kind": "ServiceDesk", "at": [0, 0], "phone": [0, 0], "name": "Nathan", "opts": {"sign": "to 5.00", "clerk": True}},
        "viv": {"kind": "StampDesk", "at": [13, 0], "phone": [9, -1], "name": "Vivian: to 50.00",
                "opts": {"shirt": "orange", "skin": "light", "hair": "#a5632f", "bun": True, "paper": True}},
        "plan": {"kind": "PlanBoard", "at": [0, 13], "phone": [-1, 9], "name": "Board of the orders", "tag": "over", "opts": {"at": 1}},
        "book": {"kind": "Ledger", "at": [0, 13], "phone": [-1, 9], "name": "Book of complaints", "tag": "over"},
        "pot": {"kind": "Teapot", "at": [0, -13], "phone": [1, -9], "name": "Teapot"},
    },
    "links": {"en": ["edna", "nat"], "nv": ["nat", "viv"], "np": ["nat", "plan"], "nb": ["nat", "book"],
              "pn": ["pot", "nat", {"variant": "dashed"}]},
    "steps": [
        # ---- part 0: State
        {"part": 0, "title": "Edna cancels, and the van still brings the teapot",
         "chips": ["Four buttons, one status field", "Each button checks its own rule", "A cancel on the road"],
         "show": SHOP,
         "code": {"title": "Output of OrderButtonsDemo", "lines": [
             "pack     -> PACKED", "ship     -> OUT_FOR_DELIVERY", "cancel   -> CANCELLED", "deliver  -> DELIVERED",
             "pack     -> DELIVERED"]},
         "beats": [
             B("This is your teapot shop. Each order has a card on this board, and the card moves from column to column.",
               mark=["plan"], set={"plan": {"at": 1}}),
             B("The screen has four buttons: pack, ship, deliver and cancel. Nathan clicks them.",
               mark=["nat"], move=[["np", "req", 300]]),
             B("Edna ordered a teapot. It is packed, and it leaves in the van.",
               mark=["edna"], set={"plan": {"at": 3}}, line=[0, 1]),
             B("Then she cancels it. Nathan clicks cancel, and the card moves to the last column.",
               mark=["edna"], set={"plan": {"at": 5}}, move=[["en", "req", 300], ["np", "req", 1300]], line=[2]),
             B("But the teapot was in the van already. The driver delivers it, and the card moves again.",
               mark=["plan"], set={"plan": {"at": 4, "bad": True}}, line=[3],
               notes=[["left", "cancel on the road: accepted", "danger"]]),
             B("The author of the cancel button forgot the van. Each button knew only its own part of the rules.",
               mark=["nat"]),
         ]},
        {"part": 0, "title": "State: one card has all the moves",
         "chips": ["`sealed interface OrderState`", "A record for each state", "The compiler knows the full list"],
         "flat": {"svg": STATE_UML},
         "beats": [
             B("So take the rules out of the buttons, and hang one card over the board with all the moves.",
               hi=["st"]),
             B("A state says where the order is, and it has the data of that place.", hi=["s1", "s2", "s3", "s4", "s5"]),
             B("Out for delivery has a courier. Placed has none.", hi=["s3", "s1"]),
             B("The states are records under a sealed interface. Sealed means that the compiler knows the full list of types.",
               hi=["st", "i1", "i2", "i3", "i4", "i5"]),
             B("An event is a thing that happens, such as a click on ship or on cancel.", hi=["s3"]),
             B("The transition function takes a state and an event, and it gives the next state. This plan is State.",
               hi=["st"]),
         ]},
        {"part": 0, "title": "The function refuses a cancel on the road",
         "chips": ["`switch` on the state, then the event", "A guard: `when !who.isBlank()`", "A pure function"],
         "flat": {"code": {"title": "OrderLifeDemo.java", "lines": [
             "case Packed(var no, var parcels) -> switch (e) {",
             "    case Ship(var courier) ->",
             "        new OutForDelivery(no, parcels, courier);",
             "    case Cancel(var reason) -> new Cancelled(no, reason);",
             "    default -> throw illegal(s, e);",
             "};",
             "case OutForDelivery(var no, var parcels, var c) ->",
             "    switch (e) {",
             "    case Deliver(var who) when !who.isBlank() ->",
             "        new Delivered(no, who);",
             "    default -> throw illegal(s, e);   // Cancel comes here",
             "};",
             "",
             "Cancel   -> refused: Cancel not allowed in OutForDelivery"]}},
         "beats": [
             B("Here are two of the five states. The outer case is the state.", line=[0, 6]),
             B("The inner case is an event that this state accepts. A packed order can ship, or it can be cancelled.",
               line=[1, 2, 3]),
             B("An order out for delivery accepts only deliver. A cancel comes to the default, and it throws.",
               line=[8, 9, 10]),
             B("A guard is one more condition. With an empty name, the deliver case does not match.", line=[8]),
             B("For the same five clicks, the third line is now: cancel refused in out for delivery.", line=[13]),
             B("The function is pure: it changes nothing outside itself. So a test needs no courier.", line=[0, 6]),
             B("A loop over the old events gives you the state again.", line=[13]),
         ]},
        # ---- part 1: no default
        {"part": 1, "title": "A new column comes, and the old label is wrong",
         "chips": ["A new state: `OnHold`", "A label with a `default`", "The screen says binned"],
         "show": SHOP,
         "set": {"plan": {"at": 2}},
         "beats": [
             B("The shop also has returns. A return waits for approval, and later it goes back on the shelf or into the bin.",
               mark=["plan"]),
             B("Some returns must wait, so you add a new column: on hold. Which labels and rules must change now?",
               mark=["plan"]),
             B("Nathan has a label for each card that he does not know: it is in the bin. So the board says that about Edna's return.",
               mark=["plan"], set={"plan": {"at": 5, "bad": True, "card": "in bin"}},
               notes=[["left", "with a default: no build error", "danger"]]),
             B("She reads it, and she is not pleased. Her return is on a shelf, and it waits.",
               mark=["edna"], move=[["en", "kill", 300, "back"]]),
         ]},
        {"part": 1, "title": "With no default, the compiler lists your work",
         "chips": ["An exhaustive `switch`", "Two errors, one for each function", "A `default` that hides one"],
         "flat": {"code": {"title": "DefaultLabelDemo.java", "lines": [
             "static String label(State s) {",
             "    return switch (s) {",
             "        case Requested r -> \"waiting for approval\";",
             "        case Approved a -> \"approved\";",
             "        default -> \"binned\";   // correct until OnHold came",
             "    };",
             "}",
             "",
             "rt-31: binned",
             "rt-33: binned           // rt-33 is on hold",
             "",
             "javac: the switch expression does not cover all",
             "       possible input values"]}},
         "beats": [
             B("The demo has two functions with a `switch` over the states. `next` has the rules, and `label` gives the words for the screen.",
               "The demo has two functions with a switch over the states. Next has the rules, and label gives the words for the screen.",
               line=[0, 1]),
             B("With no `default`, the new state stopped the build with two errors, one for each function.",
               "With no default, the new state stopped the build with two errors, one for each function.", line=[11, 12]),
             B("These errors are your list of work. When the build is green, each place has an answer.", line=[11, 12]),
             B("A switch that covers each type is exhaustive, and the compiler makes sure of that.", line=[1]),
             B("This label has a `default`. It was correct before on hold came.",
               "This label has a default. It was correct before on hold came.", line=[4]),
             B("Now it says binned for return thirty-three, and that return is on hold. The build gave no message.",
               line=[8, 9]),
             B("The inner switch of the order has a default, and it throws. That is correct, because most events are not allowed in most states.",
               line=[4]),
             B("So the rule is: no `default` on the side that you expect to grow. A null can still come at run time.",
               "So the rule is: no default on the side that you expect to grow. A null can still come at run time.",
               line=[1, 5]),
         ]},
        # ---- part 2: the chain
        {"part": 2, "title": "Nathan cannot answer, so he asks Vivian",
         "chips": ["A complaint of 18.00", "Answer, or pass it on", "Nobody knows the full line"],
         "show": LINE,
         "beats": [
             B("Then Edna opens a different parcel, and the teapot has a crack. It cost eighteen.",
               mark=["pot"], set={"pot": {"crack": True}}),
             B("She comes to the counter. Nathan can settle a complaint of five or less.",
               mark=["edna"], move=[["en", "req", 300]], set={"pot": {"crack": True}}),
             B("So he passes it on to Vivian, the manager. She can go up to fifty, and she says yes.",
               mark=["viv"], set={"pot": {"crack": True}}, move=[["nv", "req", 300]]),
             B("The answer comes back through Nathan. On its way back, it goes into the book of complaints.",
               mark=["book"], set={"pot": {"crack": True}}, move=[["nv", "back", 300, "back"], ["nb", "req", 1300], ["en", "back", 2300, "back"]],
               notes=[["left", "after next: the reply is there", "plain"]]),
             B("Nobody must know the full line. Each person knows one job, and that somebody comes after them.",
               mark=["nat"], set={"pot": {"crack": True}}),
             B("This plan is Chain of Responsibility. Each handler gives an answer, or it calls the next one.",
               mark=["nat"], set={"pot": {"crack": True}}, notes=[["low", "a chain of handlers", "sand"]]),
         ]},
        {"part": 2, "title": "Chain: each handler gets the rest of the line",
         "chips": ["`Handler`: `(c, next) -> Reply`", "`next` is the rest of the chain", "The caller sees one function"],
         "flat": {"svg": CHAIN_UML},
         "beats": [
             B("Here are the roles. A handler is a function of the complaint and `next`.",
               "Here are the roles. A handler is a function of the complaint and next.", hi=["h"]),
             B("`next` is a chain: the rest of the line after this handler.",
               "Next is a chain: the rest of the line after this handler.", hi=["c", "next"]),
             B("The book, the assistant and the manager are handlers in a list.",
               hi=["book", "asst", "mgr", "i1", "i2", "i3"]),
             B("Head office is the last stop. It always answers, so the chain always ends.", hi=["last", "i4"]),
             B("The builder starts at the last stop, and it puts each handler around it, from the last one to the first.",
               hi=["last", "mgr", "asst", "book"]),
             B("You call the result like one function. The caller does not see the handlers in it.", hi=["c"]),
         ]},
        {"part": 2, "title": "Code before next runs in, code after next runs back",
         "chips": ["`next.passOn(c)`", "The book writes after the reply", "No call of `next`: the trip ends"],
         "show": LINE,
         "set": {"pot": {"crack": True}},
         "code": {"title": "ComplaintDeskDemo.java", "lines": [
             "Handler assistant = (c, next) ->", "  c.worthCents() <= 500", "    ? sort(\"assistant\")",
             "    : next.passOn(c);", "Handler book = (c, next) -> {", "  Reply r = next.passOn(c);",
             "  System.out.println(\"  book: \" ...);", "  return r; };"]},
         "beats": [
             B("In the code, the assistant answers when the value is five hundred cents or less. Else he calls `next`.",
               "In the code, the assistant answers when the value is five hundred cents or less. Else he calls next.",
               mark=["nat"], line=[0, 1, 2, 3]),
             B("The book is the first handler. It calls `next` first, and it writes its line after that.",
               "The book is the first handler. It calls next first, and it writes its line after that.",
               mark=["book"], line=[4, 5, 6, 7]),
             B("So the place of a line in a handler has a meaning. Code before `next` runs on the way in.",
               "So the place of a line in a handler has a meaning. Code before next runs on the way in.",
               mark=["nat"], move=[["en", "req", 300], ["nv", "req", 1300]]),
             B("Code after `next` runs on the way back, when the reply is there. With no call of `next`, the trip ends there.",
               "Code after next runs on the way back, when the reply is there. With no call of next, the trip ends there.",
               mark=["book"], line=[6], move=[["nv", "back", 300, "back"], ["nb", "req", 1300]]),
             B("The demo printed: book, seven seven eight one, cracked teapot, manager. Then: manager, sorted.",
               mark=["viv"], notes=[["right", "manager: sorted", "mint"]]),
         ]},
        # ---- part 3: the order of the list
        {"part": 3, "title": "The wrong order uses up Edna's only complaint",
         "chips": ["`receipt` and `oncePerOrder`", "A check that writes, then a check that reads", "1 of 2 complaints sorted"],
         "show": LINE,
         "beats": [
             B("More people join this line. One check wants a receipt, and one check permits one complaint for each order.",
               mark=["nat"]),
             B("Edna brings stale bread for two fifty, and her receipt is at home.",
               mark=["edna"], move=[["en", "req", 300]]),
             B("The check for one complaint comes first, and it writes down her order number. Then the receipt check sends her home.",
               mark=["edna"], move=[["nb", "req", 300], ["en", "kill", 1500, "back"]]),
             B("She comes back with the receipt, and she hears: we sorted this one already. Nobody did.",
               mark=["edna"], move=[["en", "req", 300], ["en", "kill", 1500, "back"]],
               notes=[["left", "write first: 1 of 2 sorted", "danger"]]),
             B("Put the check that only reads first. With the receipt check first, both visits were sorted.",
               mark=["book"], notes=[["right", "read first: 2 of 2 sorted", "mint"]]),
         ]},
        {"part": 3, "title": "The order of the list is a rule of the shop",
         "chips": ["The same handlers, a new order", "No compiler finds it", "A test with the two visits"],
         "flat": {"svg": ORDER_SEQ},
         "beats": [
             B("Here is the wrong order, call by call. The book passes the first visit on.", n=1, hi=["m0"]),
             B("The check for one complaint adds seven seven eight two to its set, and it passes the visit on.",
               n=3, hi=["m1", "m2"]),
             B("The receipt check turns Edna away: please bring the receipt.", n=4, hi=["m3"]),
             B("At the second visit, the number is in the set. The answer is: we sorted this one already.",
               n=6, hi=["m4", "m5"]),
             B("Each handler is correct, and only the list is wrong. No compiler finds this error.", n=6,
               hi=["p:oncePerOrder", "p:receipt"]),
             B("So write a test with the two visits, and keep it next to the list.", n=6),
             B("A good start: first the handlers that must see each request, such as the book. Then the checks that only read.",
               n=6, hi=["p:book", "p:receipt"]),
             B("Then the checks that write, and last the handlers that do the work.", n=6,
               hi=["p:oncePerOrder", "p:assistant"]),
         ]},
        # ---- part 4: next one time
        {"part": 4, "title": "The whole line starts again, and Edna gets two teapots",
         "chips": ["A retry at the front", "`next` two times", "Two teapots sent"],
         "show": LINE,
         "set": {"pot": {"crack": True}},
         "code": {"title": "RetryDeskDemo.java", "lines": [
             "Handler retry = (c, next) -> {", "  Reply r = next.passOn(c);", "  return r.says().equals(\"line busy\")",
             "    ? next.passOn(c) : r;", "};", "", "retry first: teapots sent: 2", "retry last:  teapots sent: 1"]},
         "beats": [
             B("Vivian says yes, and she calls head office. The line is busy.",
               mark=["viv"], move=[["nv", "req", 300], ["nv", "kill", 1300, "back"]]),
             B("Nathan is kind, so he tries again. But he starts the full line again, from the front.",
               mark=["nat"], line=[0, 1, 2, 3], move=[["en", "req", 300], ["nv", "req", 1300]]),
             B("Each time, a person in the line puts a new teapot in the post. So Edna gets two.",
               mark=["pot"], set={"pot": {"crack": False, "n": 2}}, line=[6], notes=[["left", "retry first: 2 sent", "danger"]]),
             B("In the code, `next` is not the next person. It is the full rest of the chain.",
               "In the code, next is not the next person. It is the full rest of the chain.", mark=["nat"], line=[3]),
             B("Put the retry next to the one call that it repeats. With the retry at the end, one teapot went out.",
               mark=["viv"], set={"pot": {"crack": False, "n": 1}}, line=[7], notes=[["right", "retry last: 1 sent", "mint"]]),
         ]},
        {"part": 4, "title": "An empty answer is not an answer",
         "chips": ["`return null` in a handler", "The error names the book", "Kotlin does not compile it"],
         "show": LINE,
         "set": {"pot": {"crack": True}},
         "code": {"title": "Output of ComplaintDeskDemo", "lines": [
             "Cannot invoke \"...Reply.from()\"", "  because \"r\" is null", "", "Kotlin:", "Return type mismatch:",
             "  expected 'Reply', actual 'Reply?'"]},
         "beats": [
             B("What if a handler has no answer, and does not call `next`? In Java, return null compiles.",
               "What if a handler has no answer, and does not call next? In Java, return null compiles.", mark=["nat"]),
             B("With null from the assistant, the demo stopped with a null pointer exception.",
               mark=["nat"], line=[0, 1], move=[["nb", "kill", 300]]),
             B("The stack trace names a line of the book. The book is correct, and the error is in the assistant.",
               mark=["book"], line=[0, 1], notes=[["left", "the error names the book", "danger"]]),
             B("In Kotlin, the same change does not compile, because a reply cannot be null.", mark=["nat"], line=[3, 4, 5]),
             B("So a handler that cannot answer says that in a reply, such as: ask at the counter.", mark=["nat"],
               notes=[["right", "a reply, never null", "mint"]]),
         ]},
        # ---- part 5: finally
        {"part": 5, "title": "The cash box is locked, and the book stays empty",
         "chips": ["An exception after `next`", "The book has no line", "Nobody knows Edna was there"],
         "show": LINE,
         "set": {"pot": {"crack": True}},
         "beats": [
             B("One morning, Vivian finds no answer at all. She goes to the cash box, and the box is locked.",
               mark=["viv"], move=[["nv", "req", 300]]),
             B("The bad news goes back through the line, and it goes past the book. The page stays empty.",
               mark=["book"], move=[["nv", "kill", 300, "back"], ["en", "kill", 1500, "back"]],
               notes=[["left", "plain book: no line", "danger"]]),
             B("Nobody knows that Edna was there. In a book of complaints, that is the visit you want to read about.",
               mark=["edna"]),
             B("In the code, the bad news is an exception, and it skips each line after the call of `next`.",
               "In the code, the bad news is an exception, and it skips each line after the call of next.", mark=["book"]),
         ]},
        {"part": 5, "title": "Work for the way back goes in finally",
         "chips": ["`try { next } finally { log }`", "The exception still goes on", "A `return` in `finally`"],
         "flat": {"code": {"title": "BookFinallyDemo.java", "lines": [
             "static final Handler safeBook = (c, next) -> {",
             "    String from = \"no reply\";",
             "    try {",
             "        Reply r = next.passOn(c);",
             "        from = r.from();",
             "        return r;",
             "    } finally {",
             "        lines.add(c.orderNo() + \" -> \" + from);",
             "    }",
             "};",
             "",
             "plain book:   [], caller gets: the cash box is locked",
             "with finally: [7781 -> no reply],",
             "              caller gets: the cash box is locked"]}},
         "beats": [
             B("The safe book calls `next` in a `try` block, and it writes its line in `finally`.",
               "The safe book calls next in a try block, and it writes its line in finally.", line=[2, 3, 6, 7]),
             B("The line comes after a reply, and also after an exception. Now the book has seven seven eight one, no reply.",
               line=[7, 12]),
             B("Look at the end of the two lines. The caller gets the exception each time.", line=[11, 12, 13]),
             B("A `finally` block does not catch the exception. It does its work, and the exception goes on to the caller.",
               "A finally block does not catch the exception. It does its work, and the exception goes on to the caller.",
               line=[6, 7]),
             B("Three jobs belong in `finally`: write the line in a log, stop a timer, and give back a lock or a connection.",
               "Three jobs belong in finally: write the line in a log, stop a timer, and give back a lock or a connection.",
               line=[6, 7, 8]),
             B("Do not write `return` in a `finally` block. In a test, the caller got that reply, and the exception was gone.",
               "Do not write return in a finally block. In a test, the caller got that reply, and the exception was gone.",
               line=[6]),
             B("Change an exception into a reply for the customer in one handler at the front, after the book.", line=[0]),
         ]},
        {"part": 5, "title": "One good teapot, and each visit in the book",
         "chips": ["State and Chain of Responsibility", "One function, one line of handlers", "A default for a new state"],
         "show": LINE,
         "beats": [
             B("The next day, the box is open. Edna drinks her tea from one good teapot.",
               mark=["pot"], set={"pot": {"crack": False, "n": 1}}),
             B("The book has each visit, also the visit with no answer.", mark=["book"], move=[["nb", "req", 300]]),
             B("Keep the rules of an order in one pure function, and give each state its own case.", mark=["nat"],
               notes=[["low", "one function for the rules", "sand"]]),
             B("In a chain, answer or call next one time, test the order of the list, and write the log in finally.",
               mark=["nat"], move=[["en", "req", 300], ["nv", "req", 1300], ["nv", "back", 2300, "back"]]),
             B("In your code, which `default` gives an answer for a state that is new?",
               "In your code, which default gives an answer for a state that is new?", mark=["nat"],
               notes=[["left", "a default for a new state?", "sand"]]),
         ]},
    ],
}

out = ROOT / "content/story/pat-09.json"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
print("wrote", out.relative_to(ROOT))
