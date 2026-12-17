#!/usr/bin/env python3
"""The story video of conc-10, "Synchronizers: latch, barrier, semaphore, phaser": writes content/story/conc-10.json
(rules: brief/STORY.md).

The plan:
- The place: your museum, on the day that it opens. A school class waits at the door, three helpers fill the last
  three rooms, three ticket desks count the money each evening, and an old balcony has the best view.
- The people: David, the door keeper; Emily, at the slowest ticket desk; the helpers and the visitors have no names.
- The stake: the class walks into an empty room; a total of the day is wrong; the balcony carries too many people.
- The steps of the idea: a CountDownLatch waits for events, not for a time; countDown in finally and await with a
  limit; a CyclicBarrier makes a fixed group meet each round; a barrier breaks when a party does not come; a
  Semaphore lets five in at one time; a permit has no owner; a Phaser for a group that changes (the seven parts of the
  lesson, in order).
- The first fix that fails: a clock (a sleep of 250 ms); then one latch for three rounds; then acquire() in the try.
- The turn: a number over the door that counts events; a door that closes again after each round; tokens on a board
  that only a person who took one gives back.
- The real thing: LatchDemo, MissedCountDown, LatchRounds, BarrierDemo, SemaphoreDemo, PermitLeak and PhaserDemo, with
  their code and output in code panels, and the happens-before promise of the latch and the barrier.
- The cost or the limit: a latch opens one time and says nothing about failures; a barrier waits for each party; a
  semaphore makes callers wait, counts in one program only, and accepts each release.
- The return: the next morning, the door opens on time and each room is full. In your code, look for each await with
  no time limit, each countDown outside finally, and each acquire inside the try.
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


DOOR = ["gate", "david", "team", "clock", "kids"]
DESKS = ["gate", "d0", "d1", "emily", "total"]
BALC = ["balc", "rack", "vis"]
HELP = ["gate", "h0", "h1", "h2", "total"]

STORY = {
    "slug": "conc-10", "lesson": "conc-10", "section": 0,
    "title": "A number over the door: latches, barriers, semaphores and phasers",
    "chapter": "Step",
    "plan": [l.strip("- ") for l in __doc__.split("The plan:")[1].strip().splitlines() if l.startswith("- ")],
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric door of a museum with a number over it. A door keeper with an alarm clock and three helpers stand round it, and a school class waits.",
    "legend": [["arrives", "req"], ["a look", "ping"], ["a token", "msg"], ["goes away", "kill"]],
    "view": {"wide": [-350, -214, 700, 428], "phone": [-170, -214, 340, 448]},
    "slots": {"left": {"wide": [-196, -192]}, "right": {"wide": [196, -192]}, "low": {"wide": [0, 190]}},
    "things": {
        "gate": {"kind": "CountGate", "at": [0, 0], "name": "Museum door", "opts": {"count": ""}},
        "david": {"kind": "Person", "at": [0, -13], "name": "David", "opts": {"face": "right", "shirt": "blue", "skin": "deep", "hair": "#1f1a17"}},
        "team": {"kind": "Crowd", "at": [12, 0], "name": "Three helpers", "opts": {"people": 3, "face": "left"}},
        "clock": {"kind": "AlarmClock", "at": [-13, 0], "name": "Clock"},
        "kids": {"kind": "Crowd", "at": [0, 12], "name": "School class", "opts": {"people": 4, "from": 3, "face": "left"}},
        "d0": {"kind": "ServiceDesk", "at": [0, -13], "name": "Desk 0", "opts": {"sign": "Tickets", "shirt": "green", "skin": "light", "hair": "#a5632f"}},
        "d1": {"kind": "ServiceDesk", "at": [-13, 0], "name": "Desk 1", "opts": {"sign": "Tickets", "shirt": "orange", "skin": "mid", "hair": "#3b2a20"}},
        "emily": {"kind": "ServiceDesk", "at": [13, 0], "name": "Desk 2: Emily", "opts": {"sign": "Tickets", "shirt": "purple", "skin": "deep", "hair": "#1f1a17", "bun": True}},
        "total": {"kind": "BidBoard", "at": [0, 13], "name": "Total", "opts": {"value": ""}},
        "balc": {"kind": "Balcony", "at": [0, 0], "name": "Balcony", "opts": {"people": 0, "limit": "5"}},
        "rack": {"kind": "TokenRack", "at": [0, -13], "name": "Tokens", "opts": {"tokens": 5}},
        "vis": {"kind": "Crowd", "at": [13, 0], "name": "Visitors", "opts": {"people": 8, "face": "left"}},
        "h0": {"kind": "Person", "at": [0, -13], "name": "Helper 0", "opts": {"face": "right", "shirt": "green", "skin": "light", "hair": "#a5632f"}},
        "h1": {"kind": "Person", "at": [-13, 0], "name": "Helper 1", "opts": {"face": "right", "shirt": "orange", "skin": "mid", "hair": "#3b2a20", "bun": True}},
        "h2": {"kind": "Person", "at": [13, 0], "name": "Helper 2", "opts": {"face": "left", "shirt": "purple", "skin": "deep", "hair": "#1f1a17", "bun": True}},
    },
    "links": {
        "lk": ["clock", "gate", {"variant": "dashed"}], "ld": ["david", "gate"], "lt": ["team", "gate"],
        "c0": ["d0", "gate"], "c1": ["d1", "gate"], "c2": ["emily", "gate"], "ct": ["gate", "total", {"variant": "dashed"}],
        "vr": ["rack", "balc", {"variant": "dashed"}], "vb": ["vis", "balc"],
        "p0": ["h0", "gate"], "p1": ["h1", "gate"], "p2": ["h2", "gate"],
    },
    "steps": [
        # ---- part 0: CountDownLatch
        {"part": 0, "title": "Your museum opens when three rooms are ready",
         "chips": ["Three loads on three threads", "One thread opens the door", "A class in an empty room"],
         "show": DOOR,
         "beats": [
             B("Your museum opens today, and a school class waits at the door. David, the door keeper, must open it.",
               mark=["david", "kids"]),
             B("Three helpers fill the last three rooms. The rooms need two hundred, four hundred and three hundred milliseconds.",
               mark=["team"], move=[["lt", "req", 0]], notes=[["low", "200, 400 and 300 ms", "plain"]]),
             B("In the code, each helper is a thread, and David is a fourth thread. He must not open before all three rooms are ready.",
               mark=["team", "david"], notes=[["left", "a helper is a thread", "sand"]]),
             B("When can David open the door?", mark=["gate"]),
         ]},
        {"part": 0, "title": "A clock is a guess, and it opens early",
         "chips": ["`Thread.sleep(250)`", "The door opens at a time", "Two rooms are empty"],
         "show": DOOR,
         "beats": [
             B("David sets a clock for two hundred fifty milliseconds. When it rings, he opens the door.",
               mark=["clock"], set={"clock": {"ringing": True}}, move=[["lk", "ping", 300]]),
             B("The door opened at two hundred seventy milliseconds. Two rooms were still empty, in three runs of three.",
               mark=["gate"], set={"clock": {"ringing": True}, "gate": {"open": True}}, move=[["ld", "req", 0]],
               notes=[["low", "2 rooms not ready", "danger"]]),
             B("A longer sleep is still a guess. The time of a load changes with the computer and the network.",
               mark=["clock"], set={"clock": {"ringing": False}, "gate": {"open": True}}),
             B("David must wait for three events, and not for a time.", mark=["david"], set={"gate": {"open": False}}),
         ]},
        {"part": 0, "title": "A number over the door counts the events",
         "chips": ["`new CountDownLatch(3)`", "`countDown()`, then `await()`", "A count that never reaches zero"],
         "show": DOOR,
         "set": {"gate": {"count": "3"}},
         "code": {"title": "LatchDemo.java, and its output", "lines": [
             "loaded = new CountDownLatch(3);", "loaded.countDown();  // each loader",
             "loaded.await();      // the door thread", "openDoors();", "",
             "  420 ms  stock counts loaded", "  421 ms  doors open, lists not loaded: 0"]},
         "beats": [
             B("So the door gets a number, and the number is three.",
               mark=["gate"], notes=[["right", "the number is a latch", "sand"]]),
             B("Each helper lowers the number by one when a room is ready. David waits until the number is zero.",
               mark=["team"], set={"gate": {"count": "1"}}, move=[["lt", "req", 0], ["lt", "req", 900]]),
             B("In the code, this door is a `CountDownLatch` of three.",
               "In the code, this door is a count down latch of three.", mark=["gate"], line=[0]),
             B("`countDown` lowers the counter by one. `await` waits until the counter is zero.",
               "Count down lowers the counter by one. Await waits until the counter is zero.",
               mark=["gate"], line=[1, 2]),
             B("The door opened at four hundred twenty-one milliseconds, one millisecond after the last room.",
               mark=["gate"], line=[5, 6], set={"gate": {"count": "0", "open": True}}, move=[["ld", "req", 0]],
               notes=[["low", "open at 420 to 423 ms", "mint"]]),
         ]},
        {"part": 0, "title": "The latch counts events, and it shows the data",
         "chips": ["`await()` in place of `join()`", "Happens-before at the latch", "A pool thread never ends"],
         "show": DOOR,
         "set": {"gate": {"count": "0", "open": True}},
         "beats": [
             B("Why not `join`? `join` waits for the end of a thread.",
               "Why not join? Join waits for the end of a thread.", mark=["team"]),
             B("A latch counts events. Three threads can count down one time each, or one thread can count down three times.",
               mark=["gate"], notes=[["right", "it counts events", "plain"]]),
             B("A thread of a thread pool does not end after its task. So `join` does not fit there, and a latch does.",
               "A thread of a thread pool does not end after its task. So join does not fit there, and a latch does.",
               mark=["team"]),
             B("The latch also makes the data visible. Each action of a helper before `countDown` happens-before the return of `await`.",
               "The latch also makes the data visible. Each action of a helper before count down happens before the return of await.",
               mark=["gate"], notes=[["right", "it counts events", "plain"], ["right", "happens-before", "sand"]]),
             B("So David sees each full room, and he needs no lock to look.", mark=["david"]),
         ]},
        # ---- part 1: countDown in finally, await with a limit
        {"part": 1, "title": "A latch opens one time only",
         "chips": ["A second `await()`", "Zero stays zero", "No reset"],
         "show": DOOR,
         "set": {"gate": {"count": "0", "open": True}},
         "beats": [
             B("A latch opens one time. After zero, a later `await` returns at once, and a later `countDown` changes nothing.",
               "A latch opens one time. After zero, a later await returns at once, and a later count down changes nothing.",
               mark=["gate"]),
             B("The class has no reset. And the number goes down only when a thread calls `countDown`.",
               "The class has no reset. And the number goes down only when a thread calls count down.",
               mark=["gate"], notes=[["right", "no reset", "plain"]]),
             B("So what if a helper never gets to that call?", mark=["team"]),
         ]},
        {"part": 1, "title": "Helper 2 runs out, and the number stays",
         "chips": ["`countDown()` after the load", "A failed load does not count", "`await()` with no limit"],
         "show": ["gate", "david", "h1", "h2", "total"],
         "set": {"gate": {"count": "3"}},
         "code": {"title": "MissedCountDown.java, and its output", "lines": [
             "load(name, ms);", "loaded.countDown(); // a failure skips it", "",
             "loaded.await(2, TimeUnit.SECONDS);", "", " 2014 ms  await returned false, count=1,",
             "          failed=[stock counts]"]},
         "beats": [
             B("The next morning, a lamp falls in the room of Helper 2. She runs out, and she does not lower the number.",
               "The next morning, a lamp falls in the room of helper two. She runs out, and she does not lower the number.",
               mark=["h2"], set={"gate": {"count": "1"}}, move=[["p1", "req", 300], ["p2", "kill", 1500, "back"]]),
             B("In the code, the load throws an exception, so the line with `countDown` never runs.",
               "In the code, the load throws an exception, so the line with count down never runs.",
               mark=["h2"], line=[0, 1], set={"gate": {"count": "1"}}),
             B("David waits with a limit of two seconds. Then `await` returns false, and the count is still one.",
               "David waits with a limit of two seconds. Then await returns false, and the count is still one.",
               mark=["david"], line=[3, 5], set={"gate": {"count": "1"}}, move=[["ld", "ping", 0, "back"]],
               notes=[["low", "2,014 ms: false, count=1", "danger"]]),
             B("With a plain `await`, David waits with no limit, and no error tells anybody about the wait.",
               "With a plain await, David waits with no limit, and no error tells anybody about the wait.",
               mark=["gate"], set={"gate": {"count": "1"}}),
         ]},
        {"part": 1, "title": "Count down in finally, and keep the failures",
         "chips": ["`countDown()` in `finally`", "The latch opens on time", "An open door, a failed load"],
         "show": ["gate", "david", "h1", "h2", "total"],
         "set": {"gate": {"count": "1"}, "total": {"name": "Failures"}},
         "code": {"title": "MissedCountDown with -Pargs=finally", "lines": [
             "try {", "    load(name, ms);", "} finally {", "    loaded.countDown(); // also on failure",
             "}", "", "  426 ms  await returned true, count=0,", "          failed=[stock counts]"]},
         "beats": [
             B("So a new rule: each helper lowers the number on the way out, also when a lamp falls.",
               mark=["h2"], move=[["p2", "req", 0]], set={"gate": {"count": "0", "open": True}}),
             B("In the code, `countDown` goes in a `finally` block. A finally block runs also after an exception.",
               "In the code, count down goes in a finally block. A finally block runs also after an exception.",
               mark=["gate"], line=[0, 1, 2, 3], set={"gate": {"count": "0", "open": True}}),
             B("Now the latch opened after four hundred nineteen to four hundred twenty-six milliseconds, in three runs.",
               mark=["gate"], line=[6], set={"gate": {"count": "0", "open": True}}, notes=[["low", "open at 419 to 426 ms", "mint"]]),
             B("But read the line again: `await` returned true, and one load failed. An open door does not say that each room is good.",
               "But read the line again: await returned true, and one load failed. An open door does not say that each room is good.",
               mark=["gate"], line=[6, 7], set={"gate": {"count": "0", "open": True}}),
             B("So each failure goes on a list, and David reads the list after `await`.",
               "So each failure goes on a list, and David reads the list after await.",
               mark=["total"], set={"gate": {"count": "0", "open": True}, "total": {"value": "lamp", "bad": True}},
               notes=[["right", "read the failures", "mint"]]),
         ]},
        # ---- part 2: CyclicBarrier
        {"part": 2, "title": "The door stays open, and day three is wrong",
         "chips": ["One latch for three days", "The latch is open from day one", "A wrong total"],
         "show": DESKS,
         "set": {"gate": {"count": "3"}},
         "code": {"title": "Output of LatchRounds (cut)", "lines": [
             "day 1 closed by till-0: sales 6,000", "  (correct: 6,000)", "day 2 closed by till-0: sales 7,000",
             "  (correct: 12,000)", "day 3 closed by till-0: sales 8,000", "  (correct: 18,000)"]},
         "beats": [
             B("Each evening, three ticket desks add up their money, day by day. Emily has the slowest desk.",
               mark=["emily"], notes=[["low", "20, 150 and 200 ms", "plain"]]),
             B("At the end of each day, one desk adds the three numbers into the total. No desk can start the next day before that.",
               mark=["total"]),
             B("First, they meet at a latch of three. On day one, the total is correct: six thousand.",
               mark=["gate"], line=[0, 1], set={"gate": {"count": "0", "open": True}, "total": {"value": "6,000"}},
               move=[["c0", "req", 0], ["c1", "req", 500], ["c2", "req", 1000]]),
             B("Then the latch stays open. On day two, desk zero does not wait, and it adds its new number to old numbers.",
               mark=["d0"], line=[2, 3], set={"gate": {"count": "0", "open": True}, "total": {"value": "7,000", "bad": True}},
               move=[["c0", "req", 0], ["ct", "req", 1200]]),
             B("Make a guess: what total does day three show?",
               mark=["total"], set={"gate": {"count": "0", "open": True}, "total": {"value": "7,000", "bad": True}}),
             B("Eight thousand, and not eighteen thousand. Three runs gave the same wrong totals.",
               mark=["total"], line=[4, 5], set={"gate": {"count": "0", "open": True}, "total": {"value": "8,000", "bad": True}},
               notes=[["low", "day 3: 8,000, not 18,000", "danger"]]),
         ]},
        {"part": 2, "title": "A barrier closes again after each round",
         "chips": ["`new CyclicBarrier(3, action)`", "The last party runs the action", "A latch for many rounds"],
         "show": DESKS,
         "set": {"gate": {"count": "3"}},
         "code": {"title": "BarrierDemo, and its output", "lines": [
             "CyclicBarrier endOfDay =", "  new CyclicBarrier(3, () -> report(sum));", "sales[me] = addUp(me, day);",
             "endOfDay.await(); // the last one: action", "", "day 1 closed by till-2: sales 6,000",
             "day 2 closed by till-2: sales 12,000", "day 3 closed by till-2: sales 18,000"]},
         "beats": [
             B("The desks need a door that closes again after each day. In the code, that door is a `CyclicBarrier`.",
               "The desks need a door that closes again after each day. In the code, that door is a cyclic barrier.",
               mark=["gate"], line=[0, 1], notes=[["right", "the door is a barrier", "sand"]]),
             B("You give it the number of parties: the threads that must meet. Here, the parties are three desks.",
               mark=["d0", "d1", "emily"], line=[1]),
             B("Each desk calls `await`, and it waits until the last party arrives.",
               "Each desk calls await, and it waits until the last party arrives.",
               mark=["gate"], line=[3], set={"gate": {"count": "1"}}, move=[["c0", "req", 0], ["c1", "req", 600]]),
             B("Then the barrier runs its action one time, on the thread that arrived last. Emily is the slowest, so she adds the total each day.",
               mark=["emily"], line=[5, 6, 7], set={"gate": {"count": "3"}, "total": {"value": "18,000"}},
               move=[["c2", "req", 0], ["ct", "req", 1200]], notes=[["low", "day 3: 18,000", "mint"]]),
             B("The action needs no lock. Each desk writes only its own slot, before its `await`, and that write happens-before the action.",
               "The action needs no lock. Each desk writes only its own slot, before its await, and that write happens before the action.",
               mark=["total"], line=[2]),
             B("Now each day waits for all three desks. And what if one desk does not come?", mark=["gate"]),
         ]},
        # ---- part 3: a party that does not come
        {"part": 3, "title": "Emily goes home, and the round breaks",
         "chips": ["`await(300, MILLISECONDS)`", "One timeout breaks the barrier", "A wait with no limit"],
         "show": DESKS,
         "set": {"gate": {"count": "3"}, "total": {"value": "18,000"}},
         "code": {"title": "Output of BarrierDemo (day 4)", "lines": [
             "endOfDay.await(300, TimeUnit.MILLISECONDS);", "", "  967 ms  till-0: TimeoutException",
             "  967 ms  till-1: BrokenBarrierException"]},
         "beats": [
             B("On day four, Emily does not feel well, and she goes home before the count.",
               mark=["emily"], set={"emily": {"clerk": False}}),
             B("The two other desks arrive, and the number shows one. The number does not say who is not there.",
               mark=["gate"], set={"emily": {"clerk": False}, "gate": {"count": "1"}}, move=[["c0", "req", 0], ["c1", "req", 600]]),
             B("Each desk waits three hundred milliseconds at most. Desk zero gets a `TimeoutException`.",
               "Each desk waits three hundred milliseconds at most. Desk zero gets a timeout exception.",
               mark=["d0"], line=[0, 2], set={"emily": {"clerk": False}, "gate": {"count": "1"}}, move=[["c0", "kill", 0, "back"]],
               notes=[["left", "TimeoutException", "danger"]]),
             B("That timeout breaks the barrier. In the same millisecond, desk one gets a `BrokenBarrierException`.",
               "That timeout breaks the barrier. In the same millisecond, desk one gets a broken barrier exception.",
               mark=["d1"], line=[3], set={"emily": {"clerk": False}, "gate": {"count": "!"}}, move=[["c1", "kill", 0, "back"]],
               notes=[["right", "BrokenBarrierException", "danger"]]),
             B("Why does the second desk fail too? A round cannot end when a party does not come.",
               mark=["gate"], set={"emily": {"clerk": False}, "gate": {"count": "!"}}),
         ]},
        {"part": 3, "title": "A broken barrier stays broken until a reset",
         "chips": ["`isBroken()`, then `reset()`", "All or none", "A plain `await()`"],
         "show": DESKS,
         "set": {"emily": {"clerk": False}, "gate": {"count": "!"}, "total": {"value": "18,000"}},
         "beats": [
             B("The documentation calls this all or none. If one thread leaves early, each thread that waits leaves with an exception.",
               mark=["gate"], notes=[["right", "all or none", "sand"]]),
             B("Three events break a barrier: an interrupt, the end of a time limit, and an exception in the barrier action.",
               mark=["gate"]),
             B("A broken barrier stays broken. Each later `await` throws at once, until `reset` makes the barrier good again.",
               "A broken barrier stays broken. Each later await throws at once, until reset makes the barrier good again.",
               mark=["gate"], notes=[["low", "barrier.reset()", "plain"]]),
             B("But a thread that ends before its `await` breaks nothing. The barrier has only a count, and it does not know its threads.",
               "But a thread that ends before its await breaks nothing. The barrier has only a count, and it does not know its threads.",
               mark=["emily"]),
             B("So give each wait on a latch or a barrier a time limit. With a plain `await`, the desks wait with no end.",
               "So give each wait on a latch or a barrier a time limit. With a plain await, the desks wait with no end.",
               mark=["d0", "d1"], notes=[["low", "barrier.reset()", "plain"], ["low", "each await: a time limit", "mint"]]),
         ]},
        # ---- part 4: Semaphore
        {"part": 4, "title": "Five tokens keep the balcony safe",
         "chips": ["`new Semaphore(5)`", "Five calls at one time", "A sixth call"],
         "show": BALC,
         "code": {"title": "A semaphore in front of a service", "lines": [
             "Semaphore bankPermits = new Semaphore(5);", "", "bankPermits.acquire();    // before the try",
             "try {", "    return bank.check(p); // at most 5", "} finally {", "    bankPermits.release();", "}"]},
         "beats": [
             B("The old balcony has the best view, and it carries five people. Now twenty visitors come at the same time.",
               mark=["balc", "vis"], notes=[["low", "a limit of 5, and 20 visitors", "plain"]]),
             B("In the code, the balcony is a service that accepts five calls at one time, such as a bank.",
               mark=["balc"], notes=[["right", "the balcony is a service", "sand"]]),
             B("So David hangs five tokens on a board, and nobody goes up with no token. In the code, a token is a permit.",
               mark=["rack"], line=[0], notes=[["left", "a token is a permit", "sand"]]),
             B("The board is a `Semaphore`. `acquire` takes one permit, and it waits while no permit is free.",
               "The board is a semaphore. Acquire takes one permit, and it waits while no permit is free.",
               mark=["rack"], line=[2], set={"rack": {"tokens": 0}, "balc": {"people": 5}}, move=[["vr", "msg", 0], ["vb", "req", 600]]),
             B("`release` gives one permit back. It goes in the finally block, and `acquire` stands on the line before the try.",
               "Release gives one permit back. It goes in the finally block, and acquire stands on the line before the try.",
               mark=["rack"], line=[2, 5, 6], set={"rack": {"tokens": 1}, "balc": {"people": 4}}, move=[["vr", "msg", 0, "back"]]),
         ]},
        {"part": 4, "title": "The limit keeps the balcony up, and costs time",
         "chips": ["`tryAcquire(2, SECONDS)`", "Callers wait for a permit", "One limit for each copy"],
         "show": BALC,
         "set": {"rack": {"tokens": 0}, "balc": {"people": 5}},
         "beats": [
             B("A test sends twenty calls of one hundred twenty milliseconds. With twenty permits, no call waits.",
               mark=["vis"], notes=[["low", "20 permits: 142 ms", "plain"]]),
             B("But the service gets twenty calls at one time, and it accepts only five.",
               mark=["balc"], set={"balc": {"people": 8, "crack": True}}),
             B("With five permits, the most was five at one time. The twenty calls took about half a second: four groups of five.",
               mark=["balc"], set={"balc": {"people": 5, "crack": False}}, notes=[["low", "20 permits: 142 ms", "plain"], ["low", "5 permits: 520 to 528 ms", "mint"]]),
             B("A visitor can wait long. `tryAcquire` with a limit of two seconds returns false if no permit came free.",
               "A visitor can wait long. Try acquire with a limit of two seconds returns false if no permit came free.",
               mark=["vis"]),
             B("A fair semaphore gives the permits in the order of the calls.", mark=["rack"]),
             B("And a semaphore counts in one program only. Three copies of the program with five permits each send fifteen calls.",
               mark=["rack"], notes=[["right", "3 copies: 15 calls", "danger"]]),
         ]},
        # ---- part 5: a permit has no owner
        {"part": 5, "title": "Three visitors hang back tokens that they never took",
         "chips": ["`acquire()` in the `try`", "A permit has no owner", "A limit that grows"],
         "show": BALC,
         "set": {"rack": {"tokens": 0}, "balc": {"people": 5}, "vis": {"people": 3}},
         "code": {"title": "The usual bug", "lines": [
             "try {", "    bankPermits.acquire();  // wrong: in try", "    return bank.check(p);", "} finally {",
             "    bankPermits.release();  // also after", "}                           // a throw"]},
         "beats": [
             B("A lock knows its owner, and a semaphore does not. It is only a counter, and it accepts each `release`.",
               "A lock knows its owner, and a semaphore does not. It is only a counter, and it accepts each release.",
               mark=["rack"], notes=[["right", "a permit has no owner", "sand"]]),
             B("A test made a semaphore of five, and called `release` one time with no `acquire`. Now it had six permits.",
               "A test made a semaphore of five, and called release one time with no acquire. Now it had six permits.",
               mark=["rack"], notes=[["low", "one release(): 6 permits", "danger"]]),
             B("Five visitors are on the balcony, and the board is empty. Three more visitors wait for a token.",
               mark=["vis"], move=[["vb", "req", 0]]),
             B("Their bus leaves, so they must go. In the code, each of them gets an interrupt in `acquire`.",
               "Their bus leaves, so they must go. In the code, each of them gets an interrupt in acquire.",
               mark=["vis"], line=[1], move=[["vb", "kill", 0, "back"]]),
             B("The usual bug puts `acquire` in the try block. So the finally block releases a permit that the caller never took.",
               "The usual bug puts acquire in the try block. So the finally block releases a permit that the caller never took.",
               mark=["rack"], line=[1, 4], set={"rack": {"tokens": 3}}, move=[["vr", "msg", 0, "back"]],
               notes=[["low", "3 release() with no acquire()", "danger"]]),
         ]},
        {"part": 5, "title": "A limit of five becomes eight, with no error",
         "chips": ["`acquire()` before the `try`", "The limit stays at five", "A silent leak of permits"],
         "show": BALC,
         "set": {"rack": {"tokens": 3}, "balc": {"people": 5}, "vis": {"people": 3}},
         "beats": [
             B("The five others come down, and now the board has eight tokens. Make a guess: how many people go up?",
               mark=["rack"], set={"rack": {"tokens": 8}, "balc": {"people": 0}}, move=[["vr", "msg", 0, "back"]]),
             B("Eight people go up, and the balcony cracks. Each of three runs printed eight.",
               mark=["balc"], set={"rack": {"tokens": 0}, "balc": {"people": 8, "crack": True}}, move=[["vr", "msg", 0]],
               notes=[["low", "a limit of 5, and 8 at one time", "danger"]]),
             B("In the code, the service gets eight calls at one time, and it refuses three. No exception and no log line shows the cause.",
               mark=["balc"], set={"rack": {"tokens": 0}, "balc": {"people": 8, "crack": True}}),
             B("The fix: `acquire` on the line before the try. Then the two numbers were five, in three runs.",
               "The fix: acquire on the line before the try. Then the two numbers were five, in three runs.",
               mark=["rack"], set={"rack": {"tokens": 5}, "balc": {"people": 0}}, notes=[["low", "acquire() before the try: 5", "mint"]]),
             B("So release only a permit that your thread took. A result of `tryAcquire` that the code ignores is the same bug.",
               "So release only a permit that your thread took. A result of try acquire that the code ignores is the same bug.",
               mark=["rack"], set={"rack": {"tokens": 5}, "balc": {"people": 0}}),
         ]},
        # ---- part 6: Phaser
        {"part": 6, "title": "Helper 2 signs out, and two helpers go on",
         "chips": ["`phaser.arriveAndDeregister()`", "The group can change", "A fixed number of parties"],
         "show": HELP,
         "set": {"gate": {"count": "3"}, "total": {"name": "Phase", "value": "count"}},
         "code": {"title": "PhaserDemo, and its output", "lines": [
             "phaser.register();          // join", "phaser.arriveAndAwaitAdvance(); // meet",
             "phaser.arriveAndDeregister();   // leave", "", "  phase 0 (count) done, 3 parties",
             "  phase 1 (check) done, 2 parties", "  phase 2 (report) done, 2 parties", "terminated: true"]},
         "beats": [
             B("One time each year, three helpers count all the objects, check the counts, and write a report. They meet after each phase.",
               mark=["total"], move=[["p0", "req", 0], ["p1", "req", 300], ["p2", "req", 600]]),
             B("Helper 2 only counts, and then she goes home. A barrier of three waits for her at the end of the next phase.",
               "Helper two only counts, and then she goes home. A barrier of three waits for her at the end of the next phase.",
               mark=["h2"], set={"gate": {"count": "1"}}, move=[["p2", "kill", 0, "back"]], notes=[["low", "a barrier of 3 waits", "danger"]]),
             B("So at this door, a helper can sign out. In the code, the door is a `Phaser`: a barrier with a group that can change.",
               "So at this door, a helper can sign out. In the code, the door is a phaser: a barrier with a group that can change.",
               mark=["gate"], notes=[["right", "the door is a phaser", "sand"]]),
             B("`register` adds one party, and `arriveAndAwaitAdvance` ends the phase of this party and waits for the others.",
               "Register adds one party, and arrive and await advance ends the phase of this party and waits for the others.",
               mark=["h0", "h1"], line=[0, 1]),
             B("`arriveAndDeregister` ends the phase of this party, and it removes the party.",
               "Arrive and deregister ends the phase of this party, and it removes the party.",
               mark=["h2"], line=[2], set={"gate": {"count": "2"}, "total": {"value": "check"}}),
             B("The output shows three parties in the first phase, and two parties after that. The two others go on.",
               mark=["gate"], line=[4, 5, 6], dim=["h2"], set={"gate": {"count": "0", "open": True}, "total": {"value": "report"}},
               move=[["p0", "req", 0], ["p1", "req", 200]], notes=[["low", "3 parties, then 2", "mint"]]),
         ]},
        {"part": 6, "title": "Choose the door for the group",
         "chips": ["`new Phaser(1)` for `main`", "A fixed group: a barrier", "An `await()` with no limit"],
         "show": DOOR,
         "set": {"gate": {"count": "0", "open": True}},
         "beats": [
             B("In the demo, the phaser starts with one party: the thread `main`. No phase ends while `main` still starts helpers.",
               "In the demo, the phaser starts with one party: the thread main. No phase ends while main still starts helpers.",
               mark=["gate"]),
             B("If the group is fixed, use a `CyclicBarrier`. Its code is shorter, and its name says what it does.",
               "If the group is fixed, use a cyclic barrier. Its code is shorter, and its name says what it does.",
               mark=["gate"]),
             B("Back at your museum, the next morning. The number counts three rooms, and the door opens on time.",
               mark=["kids"], move=[["lt", "req", 0], ["ld", "req", 900]], notes=[["low", "the door waits for 3 events", "mint"]]),
             B("The class walks in, and each room is full.", mark=["kids"]),
             B("In your code, look for each `await` with no time limit, and for each `countDown` outside a finally block.",
               "In your code, look for each await with no time limit, and for each count down outside a finally block.",
               mark=["gate"], notes=[["left", "an await with no limit?", "sand"], ["right", "countDown outside finally?", "sand"]]),
             B("And look for each `acquire` inside a try block.",
               "And look for each acquire inside a try block.",
               mark=["gate"], notes=[["right", "countDown outside finally?", "sand"], ["right", "acquire() inside the try?", "sand"]]),
         ]},
    ],
}

out = ROOT / "content/story/conc-10.json"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
print("wrote", out.relative_to(ROOT))
