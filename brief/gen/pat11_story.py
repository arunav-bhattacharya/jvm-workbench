#!/usr/bin/env python3
"""The story video of pat-11, "Concurrency patterns that tie it all together": writes content/story/pat-11.json
(rules: brief/STORY.md).

The plan:
- The place: your yard of fir trees on a Saturday in December. A rail with order slips, a team of packers, a yard of
  trees with a sign, a room with telephones, a fuse box and the vans.
- The people: Louise (at the desk: she takes the orders and calls the couriers) and Vic (the packer, with his team).
- The stake: all families want a tree today. Slips fill the yard, two counts give two numbers, two hundred calls stop
  the courier, the families wait for a "no" from the vans, and three people call the vans at one moment.
- The steps of the idea: threads share a queue with a limit (Producer-Consumer, one closing card for each consumer);
  if the job runs, return (Balking, compareAndSet); a busy tone (Bulkhead, a semaphore); after three failures, stop the
  calls (Circuit Breaker, three states and a clock); one thread wins the probe (compareAndSet again); names for the
  plans that you know, and the border of one program (the six parts of the lesson, in order).
- The first fix that fails: one closing card for four packers; look, then write a flag; wait for a line; look, then
  write the state of the breaker.
- The turn: one card for each consumer or close(); compareAndSet for the flag and for the probe; tryAcquire with
  release in finally; a breaker with a clock that a test moves.
- The real thing: ProducerConsumerDemo, StockCountDemo, BulkheadDemo, BreakerStatesDemo, ProbeRaceDemo and PickupDemo,
  with sequence diagrams where calls cross threads, a UML diagram of the breaker, code panels and a large code step.
- The cost or the limit: a fast "no" refuses work; a breaker counts only what you tell it; look, then write is right
  most of the time, and that is the danger; each plan lives in the memory of one program.
- The return: in the evening, the last tree goes into its net, and each packer goes home. In your code, look for a
  place where you look first and act later.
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


YARD = ["lou", "rail", "vic", "trees"]
CALLS = ["lou", "phones", "taxi", "trees"]
FUSE = ["lou", "phones", "taxi", "trees", "fuse"]
STOP = {"n": "X", "kind": "stop"}

PC_UML = uml(
    [{"id": "prod", "name": "counter", "st": "producer", "x": 110, "y": 100, "methods": ["rail.put(card)"]},
     {"id": "q", "name": "BlockingQueue<Card>", "st": "interface", "x": 400, "y": 100, "fields": ["capacity 16"],
      "methods": ["put(card): waits if full", "take(): waits if empty"]},
     {"id": "cons", "name": "packer", "st": "consumer", "x": 690, "y": 100, "methods": ["rail.take()"]},
     {"id": "card", "name": "Card", "st": "sealed interface", "x": 400, "y": 330},
     {"id": "slip", "name": "Slip(order)", "st": "record", "x": 230, "y": 400},
     {"id": "closed", "name": "Closed", "st": "record", "x": 570, "y": 400}],
    [{"id": "u1", "from": "prod", "to": "q", "kind": "uses", "label": "put"},
     {"id": "u2", "from": "cons", "to": "q", "kind": "uses", "label": "take"},
     {"id": "h", "from": "q", "to": "card", "kind": "holds"},
     {"id": "i1", "from": "slip", "to": "card", "kind": "implements"},
     {"id": "i2", "from": "closed", "to": "card", "kind": "implements"}],
    label="UML: Producer-Consumer. The counter puts and the packer takes Card objects through a BlockingQueue with room for 16; a Card is a Slip or Closed.")

PC_SEQ = seq(
    ["counter", "rail (16)", "packer 1", "packer 2"],
    [{"from": "counter", "to": "rail (16)", "label": "put(slip 1)"},
     {"from": "packer 1", "to": "rail (16)", "label": "take()"},
     {"from": "rail (16)", "to": "packer 1", "label": "slip 1", "kind": "reply"},
     {"from": "counter", "to": "rail (16)", "label": "put(Closed)"},
     {"from": "packer 2", "to": "rail (16)", "label": "take()"},
     {"from": "rail (16)", "to": "packer 2", "label": "Closed: go home", "kind": "reply"},
     {"from": "packer 1", "to": "rail (16)", "label": "take(): waits"}],
    label="A sequence diagram: the counter puts slips and one Closed card on the rail; packer 2 takes the card and goes home; packer 1 waits.")

BALK_SEQ = seq(
    ["timer thread", "running flag", "button thread"],
    [{"from": "timer thread", "to": "running flag", "label": "get()"},
     {"from": "running flag", "to": "timer thread", "label": "false", "kind": "reply"},
     {"from": "button thread", "to": "running flag", "label": "get()"},
     {"from": "running flag", "to": "button thread", "label": "false", "kind": "reply"},
     {"from": "timer thread", "to": "running flag", "label": "set(true)"},
     {"from": "button thread", "to": "running flag", "label": "set(true)"},
     {"from": "timer thread", "to": "timer thread", "label": "count"},
     {"from": "button thread", "to": "button thread", "label": "count"}],
    label="A sequence diagram: the timer and the button both read false before either writes true, so both start a count.")

PROBE_SEQ = seq(
    ["thread A", "breaker state", "thread B", "vans"],
    [{"from": "thread A", "to": "breaker state", "label": "get(): OPEN"},
     {"from": "thread B", "to": "breaker state", "label": "get(): OPEN"},
     {"from": "thread A", "to": "breaker state", "label": "set(HALF_OPEN)"},
     {"from": "thread B", "to": "breaker state", "label": "set(HALF_OPEN)"},
     {"from": "thread A", "to": "vans", "label": "probe 1", "kind": "async"},
     {"from": "thread B", "to": "vans", "label": "probe 2", "kind": "async"}],
    label="A sequence diagram: threads A and B both read OPEN, both write HALF_OPEN, and both send a probe to the vans.")

BREAKER_UML = uml(
    [{"id": "br", "name": "Breaker", "x": 190, "y": 120,
      "fields": ["- state: AtomicReference", "- clock: Clock", "- limit = 3, openFor = 30 s"], "methods": ["call(op)"]},
     {"id": "st", "name": "BreakerState", "st": "sealed interface", "x": 590, "y": 90},
     {"id": "c", "name": "Closed", "st": "record", "x": 420, "y": 350, "fields": ["failures"]},
     {"id": "o", "name": "Open", "st": "record", "x": 570, "y": 350, "fields": ["until"]},
     {"id": "h", "name": "HalfOpen", "st": "record", "x": 710, "y": 350}],
    [{"id": "has", "from": "br", "to": "st", "kind": "has", "label": "one at a time"},
     {"id": "ic", "from": "c", "to": "st", "kind": "implements"},
     {"id": "io", "from": "o", "to": "st", "kind": "implements"},
     {"id": "ih", "from": "h", "to": "st", "kind": "implements"}],
    label="UML: the circuit breaker. Breaker has an AtomicReference to a sealed BreakerState: Closed, Open or HalfOpen, and a Clock.")

STORY = {
    "slug": "pat-11", "lesson": "pat-11", "section": 0,
    "title": "A rail, a sign, a busy tone and a fuse: patterns for threads that share",
    "chapter": "Step",
    "plan": [l.strip("- ") for l in __doc__.split("The plan:")[1].strip().splitlines() if l.startswith("- ")],
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric yard with fir trees. A rail with order slips hangs between Louise at a desk and Vic, who puts a "
           "tree into a net. Later, a room with telephones, a fuse box and the vans.",
    "legend": [["an order or a call", "req"], ["an answer", "back"], ["a no", "kill"]],
    "view": {"wide": [-350, -206, 700, 424], "phone": [-170, -220, 340, 442]},
    "slots": {"left": {"wide": [-196, -186], "phone": [0, -202]}, "right": {"wide": [196, -186], "phone": [0, -171]},
              "low": {"wide": [0, 196], "phone": [0, 206]}},
    "things": {
        "lou": {"kind": "StampDesk", "at": [-13, 0], "phone": [-9, 1], "name": "Louise",
                "opts": {"shirt": "pink", "skin": "mid", "hair": "#3b2a20", "bun": True}},
        "rail": {"kind": "Rail", "at": [0, 0], "phone": [0, 0], "name": "Rail", "opts": {"orders": ["1", "2", "3"], "slots": 4}},
        "vic": {"kind": "TreePacker", "at": [13, 0], "phone": [9, -1], "name": "Vic",
                "opts": {"shirt": "green", "skin": "light", "hair": "#a5632f", "face": "left"}},
        "trees": {"kind": "TreeYard", "at": [0, -13], "phone": [1, -9], "name": "Trees"},
        "phones": {"kind": "PhoneRoom", "at": [0, 0], "phone": [0, 0], "name": "Telephones", "opts": {"calls": 2}},
        "fuse": {"kind": "FuseBox", "at": [0, 13], "phone": [-1, 9], "name": "Breaker", "tag": "over", "opts": {"state": "closed"}},
        "taxi": {"kind": "Van", "at": [13, 0], "phone": [9, -1], "name": "Vans"},
    },
    "links": {"lr": ["lou", "rail"], "rv": ["rail", "vic"], "tr": ["trees", "rail", {"variant": "dashed"}],
              "lp": ["lou", "phones"], "pf": ["phones", "fuse"], "px": ["phones", "taxi"],
              "tp": ["trees", "phones", {"variant": "dashed"}]},
    "steps": [
        # ---- part 0: Producer-Consumer
        {"part": 0, "title": "Louise and Vic share one rail, and nothing else",
         "chips": ["Orders faster than packers", "A rail between the two sides", "Nobody knows the other side"],
         "show": YARD,
         "beats": [
             B("It is a Saturday in December, and all families want a tree today. This is your yard of fir trees.",
               mark=["trees"]),
             B("Louise takes the orders at the desk. Vic and his team of four put each tree into a net.",
               mark=["lou", "vic"]),
             B("The orders come faster than anybody can pack them. Louise does not run to a packer.",
               mark=["lou"], move=[["lr", "req", 300]]),
             B("She puts each slip on a rail, and the next free packer takes it.",
               mark=["rail"], move=[["lr", "req", 300], ["rv", "req", 1500]]),
             B("Louise knows no packer, and no packer knows Louise. They share only the rail.",
               mark=["rail"], notes=[["low", "they share only the rail", "sand"]]),
         ]},
        {"part": 0, "title": "A full rail makes the fast side wait",
         "chips": ["`BlockingQueue` or `Channel`", "Room for 16 slips", "No limit: memory fills up"],
         "show": YARD,
         "code": {"title": "ProducerConsumerDemo.java", "lines": [
             "while (true) {", "  Card c = rail.take();", "  if (c instanceof Closed) return null;",
             "  packed.incrementAndGet();", "}", "for (int i = 0; i < orders; i++)", "  rail.put(new Slip(i));",
             "packed 1000 of 1000"]},
         "beats": [
             B("In Java, the rail is a blocking queue, and in Kotlin, it is a channel. The two have room for sixteen slips.",
               mark=["rail"], line=[1, 6]),
             B("Each packer is a thread. It takes a slip, and it packs one tree.", mark=["vic"], line=[0, 1, 3]),
             B("Louise is the producer, and she puts the slips in.", mark=["lou"], line=[5, 6]),
             B("If the rail is full, `put` waits. So a fast producer gets slower, and the name for that is backpressure.",
               "If the rail is full, put waits. So a fast producer gets slower, and the name for that is backpressure.",
               mark=["rail"], set={"rail": {"orders": ["1", "2", "3", "4"]}}, line=[6], move=[["lr", "slow", 300]],
               notes=[["left", "full rail: put waits", "plain"]]),
             B("With no limit, the slips use more and more memory, and nobody sees the problem.", mark=["rail"]),
             B("This plan is Producer-Consumer. On the test Mac, the demo packed one thousand of one thousand slips in each run.",
               mark=["vic"], line=[7], notes=[["right", "packed 1000 of 1000", "mint"]]),
         ]},
        {"part": 0, "title": "Producer-Consumer: two sides and one queue",
         "chips": ["`BlockingQueue<Card>`", "`put` and `take` wait", "A card that ends the work"],
         "flat": {"svg": PC_UML},
         "beats": [
             B("Here are the roles. The producer puts work in, and the consumer takes work out.", hi=["prod", "cons", "u1", "u2"]),
             B("Between them is the queue with a limit. `put` waits when it is full, and `take` waits when it is empty.",
               "Between them is the queue with a limit. Put waits when it is full, and take waits when it is empty.", hi=["q"]),
             B("The queue holds cards. A card is a slip with an order, or a card that says closed.",
               hi=["card", "h", "slip", "closed", "i1", "i2"]),
             B("The two sides share the queue, and nothing else.", hi=["q"]),
         ]},
        {"part": 0, "title": "Each packer needs its own closing card",
         "chips": ["`put(new Closed())` for each packer", "One `take`, one card", "Three packers wait"],
         "flat": {"svg": PC_SEQ},
         "code": {"title": "ProducerConsumerDemo", "lines": [
             "for (int p = 0; p < packers; p++)", "  rail.put(new Closed());  // one EACH", "",
             "one card for four packers:", "packed 1000 of 1000,", "  all packers finished: false", "",
             "rail.close()   // Kotlin: all go home"]},
         "beats": [
             B("In the evening, how does a packer know that the yard is closed? A thread that waits in `take` sees nothing.",
               "In the evening, how does a packer know that the yard is closed? A thread that waits in take sees nothing.",
               n=3),
             B("So Louise puts a special card on the rail: closed.", n=4, hi=["m3"], line=[1]),
             B("The second packer takes that card, and he goes home.", n=6, hi=["m4", "m5"]),
             B("But one take removes one card. The first packer asks again, and he waits all night.",
               n=7, hi=["m6", "p:packer 1"], line=[3, 4, 5]),
             B("With one card for four packers, all slips were packed, but the demo said: all packers finished, false.",
               n=7, line=[4, 5]),
             B("So put one card for each packer on the rail.", n=7, hi=["m3"], line=[0, 1]),
             B("Kotlin needs no card. `close` ends the loop of each packer when the rail is empty.",
               "Kotlin needs no card. Close ends the loop of each packer when the rail is empty.", n=7, line=[7]),
             B("Do not use consume each in a team. It cancels the channel when one packer stops.", n=7),
         ]},
        # ---- part 1: Balking
        {"part": 1, "title": "Two counts at one time give two numbers",
         "chips": ["A flag: a count runs", "A timer and a button", "Look, then write"],
         "show": YARD,
         "beats": [
             B("At closing time, somebody counts the trees. A timer starts the count, and the manager has a button for it too.",
               mark=["trees"], move=[["tr", "req", 300]]),
             B("Two counts at the same time are bad. They read the same trees, and they write two different lists.",
               mark=["trees"], move=[["tr", "req", 300], ["tr", "req", 700]], notes=[["left", "two counts: two lists", "danger"]]),
             B("So there is a sign: a count runs. Who sees the sign goes away.",
               mark=["trees"], set={"trees": {"sign": True}}),
             B("Vic sees no sign, and he goes to get it. At that moment, Louise sees no sign either, so both count.",
               mark=["vic", "lou"], set={"trees": {"sign": True}}),
         ]},
        {"part": 1, "title": "Look and write in one step, or two threads win",
         "chips": ["`get()` then `set(true)`", "`compareAndSet(false, true)`", "ran 1, balked 7"],
         "flat": {"svg": BALK_SEQ},
         "code": {"title": "StockCountDemo.java", "lines": [
             "if (!running.compareAndSet(false, true))", "  return false;        // balk", "try {",
             "  count.run(); return true;", "} finally {", "  running.set(false);", "}",
             "ran 1, balked 7, most counts at once: 1"]},
         "beats": [
             B("Here is the bug, call by call. The timer thread reads the flag, and it gets false.", n=2, hi=["m0", "m1"]),
             B("Before the timer writes true, the button thread reads false too.", n=4, hi=["m2", "m3"]),
             B("Then the two write true, and the two start a count.", n=8, hi=["m4", "m5", "m6", "m7"]),
             B("To look and then to write are two steps, and another thread can come between them.", n=8, hi=["m2", "m3"]),
             B("`compareAndSet` does the two in one step. It writes true only if the value is false, and it tells you if it did.",
               "Compare and set does the two in one step. It writes true only if the value is false, and it tells you if it did.",
               n=8, line=[0, 1]),
             B("Eight threads started the count at the same moment. One ran, and seven balked.", n=8, line=[7]),
             B("This plan is Balking: if the job already runs, return. The flag goes back in `finally`, also when the count throws.",
               "This plan is Balking: if the job already runs, return. The flag goes back in finally, also when the count throws.",
               n=8, line=[4, 5]),
         ]},
        # ---- part 2: Bulkhead
        {"part": 2, "title": "All lines are busy, and a fast no is better than a wait",
         "chips": ["Twenty lines at the courier", "Two hundred bookings", "A busy tone"],
         "show": CALLS,
         "code": {"title": "BulkheadDemo, 200 bookings", "lines": [
             "acquire, wait:     200 served,   0 refused", "                   313 to 375 ms",
             "tryAcquire, no:     20 served, 180 refused", "                   26 to 32 ms"]},
         "beats": [
             B("The count says: more trees must come. Louise takes the telephone to book the bike courier.",
               mark=["lou"], move=[["lp", "req", 300]]),
             B("The bike courier has twenty lines. All the families want a booking at the same moment, and that is two hundred calls.",
               mark=["phones"], set={"phones": {"calls": 4}}, move=[["lp", "req", 300], ["lp", "req", 900]]),
             B("Cheap threads make this worse. One virtual thread for each message is a good plan, but the courier still has twenty lines.",
               mark=["phones"], set={"phones": {"calls": 4}}),
             B("With a wait for a line, all two hundred calls were served, in about three hundred milliseconds.",
               mark=["phones"], set={"phones": {"calls": 4}}, line=[0, 1]),
             B("With a busy tone, twenty were served and one hundred eighty heard no at once, in about thirty milliseconds.",
               mark=["lou"], set={"phones": {"calls": 4}}, line=[2, 3], move=[["lp", "kill", 300, "back"]],
               notes=[["left", "busy tone: 20 served, 180 refused", "plain"]]),
             B("For a job at night, let the calls wait. For a family at the desk, a fast no is better, and Louise can ask the vans.",
               mark=["lou"], set={"phones": {"calls": 4}}),
         ]},
        {"part": 2, "title": "The lines are the permits of a semaphore",
         "chips": ["`permits.tryAcquire()`", "`release()` in `finally`", "A line lost each time"],
         "show": CALLS,
         "set": {"phones": {"calls": 4}},
         "code": {"title": "BulkheadDemo.java", "lines": [
             "if (!permits.tryAcquire())", "  throw new BulkheadFull();  // busy tone", "try {", "  return op.get();",
             "} finally {", "  permits.release();  // also after an error", "}"]},
         "beats": [
             B("In the code, a line is a permit of a semaphore. `tryAcquire` takes a permit, or it says no at once.",
               "In the code, a line is a permit of a semaphore. Try acquire takes a permit, or it says no at once.",
               mark=["phones"], line=[0, 1]),
             B("`release` gives the permit back, in a `finally`. With no release after an exception, you lose one line each time.",
               "Release gives the permit back, in a finally. With no release after an exception, you lose one line each time.",
               mark=["phones"], line=[4, 5]),
             B("Use the limit of the service, and not the number of your threads. In the two plans, the courier never had more than twenty calls.",
               mark=["phones"]),
             B("This plan is Bulkhead. A bulkhead is a wall in a ship, and water behind one wall does not fill the ship.",
               mark=["phones"], notes=[["low", "a bulkhead: a wall in a ship", "sand"]]),
         ]},
        # ---- part 3: Circuit breaker
        {"part": 3, "title": "After three bad calls, the fuse opens",
         "chips": ["The vans do not answer", "Each family waits for a no", "A fuse box"],
         "show": FUSE,
         "beats": [
             B("So Louise calls the vans. At ten o'clock, the booking line of the vans goes quiet.",
               mark=["taxi"], move=[["px", "req", 300]]),
             B("Each call rings and rings, and then it fails. She tries again for each family, and all wait for the same no.",
               mark=["taxi"], move=[["px", "kill", 300], ["px", "kill", 1300], ["px", "kill", 2300]]),
             B("The yard has a fuse box. After three bad calls in a row, the fuse opens.",
               mark=["fuse"], set={"fuse": {"state": "open"}}, notes=[["left", "3 failures: open", "danger"]]),
             B("For thirty seconds, each family gets the no at once, and the vans get no call.",
               mark=["fuse"], set={"fuse": {"state": "open"}}, move=[["pf", "kill", 300, "back"]],
               notes=[["right", "open: no call to the vans", "mint"]]),
             B("Then the fuse is half open, and one call can go through. That call is the probe.",
               mark=["fuse"], set={"fuse": {"state": "half"}}, move=[["px", "req", 300]]),
             B("The probe works, so the fuse closes again. This plan is Circuit Breaker.",
               mark=["fuse"], set={"fuse": {"state": "closed"}}, move=[["px", "back", 300, "back"]]),
         ]},
        {"part": 3, "title": "A breaker is a state and one function",
         "chips": ["`sealed interface BreakerState`", "Closed, Open, HalfOpen", "A `Clock` in the constructor"],
         "flat": {"svg": BREAKER_UML},
         "code": {"title": "Breaker.java", "lines": [
             "return switch (s) {", "  case Closed(var n) when n + 1 < limit ->", "      new Closed(n + 1);",
             "  case Closed c ->   // one failure too many", "    new Open(clock.instant().plus(openFor));",
             "  case HalfOpen h -> // the probe failed", "    new Open(clock.instant().plus(openFor));",
             "  case Open o -> o; };"]},
         "beats": [
             B("In the code, the breaker has three states. Closed: calls go through, and it counts failures in a row.",
               hi=["c", "ic"], line=[1, 2]),
             B("Open: calls get a no at once. Half open: the time is over, and one call goes through.",
               hi=["o", "h", "io", "ih"]),
             B("The names come from the wire. A closed wire lets the power through.", hi=["c"]),
             B("After a failure, one function gives the new state. A closed breaker with one failure too many opens.",
               hi=["st"], line=[3, 4]),
             B("A half open breaker whose probe failed opens again.", hi=["h"], line=[5, 6]),
             B("The breaker gets a clock in its constructor. A test moves that clock by hand, so thirty seconds take no time.",
               hi=["br"], line=[4]),
         ]},
        {"part": 3, "title": "The fourth family gets a fast no",
         "chips": ["Output of `BreakerStatesDemo`", "The count of calls stays 3", "Failures of a healthy service"],
         "show": FUSE,
         "set": {"fuse": {"state": "open"}},
         "code": {"title": "Output of BreakerStatesDemo", "lines": [
             "line is down, calls to the vans: 1,", "  Closed[failures=1]", "line is down, calls to the vans: 2,",
             "  Closed[failures=2]", "line is down, calls to the vans: 3,", "  Open[until=2026-01-10T10:00:30Z]",
             "the breaker is open, calls to the vans: 3"]},
         "beats": [
             B("The demo has a limit of three failures and an open time of thirty seconds.",
               mark=["fuse"], set={"fuse": {"state": "closed"}}, line=[0, 1, 2, 3]),
             B("The third failure opens the breaker until thirty seconds later.", mark=["fuse"], line=[4, 5],
               move=[["px", "kill", 300]]),
             B("In the last line, the count of the calls stays three. The fourth family got a fast answer, and the vans got no call.",
               mark=["lou"], line=[6], move=[["pf", "kill", 300, "back"]]),
             B("Count only failures that mean: the service is sick. No van is free in your area is an answer of a healthy service.",
               mark=["taxi"]),
             B("And do not try again when the breaker says no. The next try gets the same no.", mark=["fuse"],
               notes=[["low", "no retry after a no", "sand"]]),
         ]},
        # ---- part 4: the probe
        {"part": 4, "title": "Eight people see the half-open fuse",
         "chips": ["Eight threads, one probe", "Look, then write", "Two or three calls to the vans"],
         "show": FUSE,
         "set": {"fuse": {"state": "open"}, "phones": {"calls": 4}},
         "beats": [
             B("The thirty seconds are over, and eight people stand at the telephones. Each one thinks: I can call now.",
               mark=["phones"]),
             B("If they look first and then move the switch, two or three of them call. For vans that just came back, that is too much.",
               mark=["taxi"], set={"fuse": {"state": "half"}}, move=[["px", "kill", 300], ["px", "kill", 800]],
               notes=[["left", "two or three probes", "danger"]]),
             B("It is the rule of the sign at the trees. Look and move with one step, and one person wins.",
               mark=["fuse"], set={"fuse": {"state": "half"}}, move=[["px", "req", 300]],
               notes=[["right", "one step: one probe", "mint"]]),
             B("The seven others get the same no as in the open state, and they do not wait.", mark=["lou"],
               set={"fuse": {"state": "half"}}),
         ]},
        {"part": 4, "title": "One thread wins the probe",
         "chips": ["`compareAndSet(OPEN, HALF_OPEN)`", "500 rounds of 8 threads", "443 of 500 is the danger"],
         "flat": {"svg": PROBE_SEQ},
         "code": {"title": "Output of ProbeRaceDemo", "lines": [
             "get, then set", "  one call in 443 of 500 rounds,", "  most calls in one round: 3", "compareAndSet",
             "  one call in 500 of 500 rounds,", "  most calls in one round: 1"]},
         "beats": [
             B("Here is a bad round. Thread A reads open, and thread B reads open too.", n=2, hi=["m0", "m1"]),
             B("Both write half open, and both send a probe to the vans.", n=6, hi=["m2", "m3", "m4", "m5"]),
             B("The demo put eight threads in this place five hundred times. With get, then set, four hundred forty-three rounds made one call.",
               n=6, line=[0, 1, 2]),
             B("Most rounds were good, and that is the danger. In fifty-seven rounds of this run, two or three threads called the vans.",
               n=6, line=[1, 2], hi=["m4", "m5"]),
             B("With `compareAndSet`, one thread wins, and five hundred of five hundred rounds made one call.",
               "With compare and set, one thread wins, and five hundred of five hundred rounds made one call.",
               n=6, line=[3, 4, 5], hi=["m0", "m2", "m4"]),
             B("In twelve runs, `compareAndSet` had no bad round.",
               "In twelve runs, compare and set had no bad round.", n=6, line=[4]),
         ]},
        {"part": 4, "title": "The state after a call changes in one step too",
         "chips": ["`updateAndGet(fn)`", "The function only gives a state", "Three patterns in one breaker"],
         "show": FUSE,
         "set": {"fuse": {"state": "half"}},
         "code": {"title": "In the lab", "lines": [
             "state.updateAndGet(s -> afterFailure(s))", "", "// the states: the State pattern",
             "// call(op): a rule around an operation", "// the holder: AtomicReference"]},
         "beats": [
             B("The state after a call must change in one step too. In the lab, `updateAndGet` does that.",
               "The state after a call must change in one step too. In the lab, update and get does that.",
               mark=["fuse"], line=[0]),
             B("It takes the old state, calls your function, and writes the new state. If another thread was faster, it starts again.",
               mark=["fuse"], line=[0]),
             B("So the function must do nothing else than give a state.", mark=["fuse"]),
             B("The breaker has three patterns in it. The states come from the State pattern.", mark=["fuse"], line=[2]),
             B("`call` puts a rule around an operation, as a decorator does. The safe holder of the state is an atomic reference.",
               "Call puts a rule around an operation, as a decorator does. The safe holder of the state is an atomic reference.",
               mark=["fuse"], line=[3, 4]),
         ]},
        # ---- part 5: names
        {"part": 5, "title": "Names for the plans that you know",
         "chips": ["Who can change it?", "What if a thread comes too early?", "One program, one memory"],
         "flat": {"code": {"title": "Two questions, seven names", "lines": [
             "Immutable object   nobody changes it      record",
             "Active object      one worker changes it  executor of 1",
             "Read-write lock    many read, one writes  ReadWriteLock",
             "Guarded suspension too early: wait        CompletableFuture",
             "Balking            it runs: return        compareAndSet",
             "Future             the result is later    async",
             "Worker pool        a team takes jobs      ExecutorService",
             "",
             "7781: Pedal Post",
             "7782: Big Blue Vans",
             "7783: no answer in 100 ms"]}},
         "beats": [
             B("Ask two questions about each thing that threads share: who can change it, and what does a thread do when it comes too early?",
               line=[0, 1, 2]),
             B("You know most of the answers. Here are their names.", line=[0, 1, 2, 3, 4, 5, 6]),
             B("Guarded suspension is the opposite of balking. Too early, so wait until it is ready.", line=[3, 4]),
             B("Louise asks who comes for an order. For the first order, the answer came after the wait started.", line=[8]),
             B("For the second order, it came before, and the future kept it.", line=[9]),
             B("For the third order, nobody answered, and the time limit ended the wait after one hundred milliseconds.",
               line=[10]),
             B("Each wait needs such a limit. Without one, a thread can wait until the program stops.", line=[3, 10]),
         ]},
        {"part": 5, "title": "In the evening, each packer goes home",
         "chips": ["Each plan lives in one program", "Two copies, two limits", "Look first, act later"],
         "show": YARD,
         "beats": [
             B("All the plans of this yard have one border: the memory of one program.", mark=["rail"]),
             B("If the shop runs two copies of its program, there are two flags, two limits and two breakers.",
               mark=["rail"], notes=[["left", "2 copies: 40 calls", "danger"]]),
             B("Then the courier with twenty lines can get forty calls. For a limit across copies, the copies must share something, such as a row in a database.",
               mark=["rail"]),
             B("In the evening, the last tree goes into its net. Each packer gets a card, and goes home.",
               mark=["vic"], set={"rail": {"orders": [STOP, STOP, STOP, STOP], "closed": True}}, move=[["rv", "req", 300]],
               notes=[["right", "all packers finished: true", "mint"]]),
             B("In your code, look for a place where you look first and act later. Make it one step.",
               mark=["trees"], notes=[["low", "look, then act?", "sand"]]),
         ]},
    ],
}

out = ROOT / "content/story/pat-11.json"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
print("wrote", out.relative_to(ROOT))
