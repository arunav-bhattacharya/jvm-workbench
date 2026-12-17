#!/usr/bin/env python3
"""The story video of conc-12, "Classic problems: producer-consumer, philosophers, readers-writers": writes
content/story/conc-12.json (rules: brief/STORY.md).

The plan:
- The place: your toy workshop, on the last evening before the holiday. A belt carries orders from two clerks to
  three workers, five people eat noodles at a round table at noon, and the plan of the day hangs on a board.
- The people: Diana, the leader of the workshop; Frank, one of the workers; the clerks and the other workers have no
  names.
- The stake: workers wait at an empty belt all night, no toy is made, orders are lost, the lunch table freezes, and
  Diana cannot write the plan.
- The steps of the idea: producers, consumers and a bounded queue; one poison pill for each consumer; three rules for
  the pills; an interrupt and a poll loop also stop the consumers, at a cost; five philosophers freeze in a circle;
  two fixes, one lock order or one seat less; readers and one writer, and who waits (the six parts of the lesson, in
  order).
- The first fix that fails: one CLOSED card for three workers; then three cards before the first order; then a bell.
- The turn: one card for each worker, after the last clerk ended; the lower number first; a new reader stands behind
  a writer that waits.
- The real thing: PoisonPills, ClosingTime, Philosophers and ReadersWriters, with code and output in code panels, the
  identity test of the pill, findDeadlockedThreads, and the rule of ReentrantReadWriteLock.
- The cost or the limit: the poll loop ends one second late, the interrupt loses orders, each deadlock fix removes one
  condition only, a fair lock does less work, and no tool shows that the code is correct under load.
- The return: the last evening again; each worker takes a card and goes home. In your code, look at how each loop
  round a take call ends.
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


SHOP = ["belt", "clerks", "frank", "pair", "diana"]
THREE_CARDS = [["db", "poison", 0], ["db", "poison", 500], ["db", "poison", 1000],
               ["bf", "poison", 1300], ["bp", "poison", 1800], ["bp", "poison", 2300]]

STORY = {
    "slug": "conc-12", "lesson": "conc-12", "section": 0,
    "title": "Closing cards, chopsticks and a plan board: three classic problems of threads",
    "chapter": "Step",
    "plan": [l.strip("- ") for l in __doc__.split("The plan:")[1].strip().splitlines() if l.startswith("- ")],
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric toy workshop. A belt with boxes runs from two clerks to the workers. Diana, the leader, and Frank, a worker, stand at two corners.",
    "legend": [["an order", "req"], ["a CLOSED card", "poison"], ["a look", "ping"], ["a stop", "kill"]],
    "view": {"wide": [-350, -206, 700, 412], "phone": [-170, -214, 340, 442]},
    "slots": {"left": {"wide": [-196, -184]}, "right": {"wide": [196, -184]}, "low": {"wide": [0, 182]}},
    "things": {
        "belt": {"kind": "Conveyor", "at": [0, 0], "name": "Belt", "opts": {"cells": 6, "items": ["orange", "blue"]}},
        "clerks": {"kind": "Crowd", "at": [0, -13], "name": "Two clerks", "opts": {"people": 2, "from": 4, "face": "right"}},
        "frank": {"kind": "Person", "at": [0, 13], "name": "Frank", "opts": {"face": "left", "shirt": "orange", "skin": "light", "hair": "#a5632f"}},
        "pair": {"kind": "Crowd", "at": [13, 0], "name": "Two workers", "opts": {"people": 2, "from": 2, "face": "left"}},
        "diana": {"kind": "Person", "at": [-13, 0], "name": "Diana", "opts": {"face": "right", "shirt": "purple", "skin": "deep", "hair": "#1f1a17", "bun": True}},
        "bell": {"kind": "Bell", "at": [-13, 0], "name": "Bell of Diana"},
        "table": {"kind": "RoundTable", "at": [0, 0], "name": "Lunch table"},
        "plan": {"kind": "WallBoard", "at": [0, 0], "name": "Plan board", "opts": {"rows": ["dolls", "trains"]}},
        "crew": {"kind": "Crowd", "at": [0, -13], "name": "Readers", "opts": {"people": 4, "face": "right"}},
        "boss": {"kind": "Person", "at": [13, 0], "name": "Diana", "opts": {"face": "left", "shirt": "purple", "skin": "deep", "hair": "#1f1a17", "bun": True}},
    },
    "links": {
        "cb": ["clerks", "belt"], "bf": ["belt", "frank"], "bp": ["belt", "pair"],
        "db": ["diana", "belt", {"variant": "dashed"}], "lb": ["bell", "belt", {"variant": "dashed"}],
        "rp": ["crew", "plan"], "dp": ["boss", "plan"],
    },
    "steps": [
        # ---- part 0: producers, consumers, one pill for each consumer
        {"part": 0, "title": "Your toy workshop has one last evening",
         "chips": ["Producers, a queue, consumers", "Orders go from clerks to workers", "Workers who never go home"],
         "show": SHOP,
         "beats": [
             B("It is the last evening before the holiday in your toy workshop. Two clerks put orders on a belt, and three workers take them.",
               mark=["belt"], move=[["cb", "req", 0], ["bf", "req", 1300], ["cb", "req", 700], ["bp", "req", 2000]]),
             B("Diana leads the workshop, and Frank is one of the three workers.", mark=["diana", "frank"]),
             B("In the code, each clerk and each worker is a thread. A thread that puts work into a queue is a producer.",
               mark=["clerks"], notes=[["left", "a clerk is a producer", "sand"]]),
             B("A thread that takes work out is a consumer. And the belt is a `BlockingQueue` with room for four orders.",
               "A thread that takes work out is a consumer. And the belt is a blocking queue with room for four orders.",
               mark=["frank", "pair"], notes=[["left", "a clerk is a producer", "sand"], ["left", "a worker is a consumer", "sand"]]),
             B("At the end of the evening, each worker must go home, and no order may stay on the belt. How?",
               mark=["belt"]),
         ]},
        {"part": 0, "title": "A full belt slows the clerks down",
         "chips": ["`rail.put(t)`, `rail.take()`", "`put` waits when the belt is full", "A queue with no limit"],
         "show": SHOP,
         "set": {"belt": {"items": ["orange", "blue", "green", "orange"]}},
         "beats": [
             B("The belt is full. So a clerk with a new order waits in `put` until a worker takes an order.",
               "The belt is full. So a clerk with a new order waits in put until a worker takes an order.",
               mark=["clerks"], move=[["cb", "req", 0], ["cb", "kill", 1000, "back"]]),
             B("A fast clerk slows down to the speed of the workers. That is backpressure.",
               mark=["clerks"], notes=[["right", "backpressure", "sand"]]),
             B("A queue with no limit grows until the memory is full.", mark=["belt"], notes=[["right", "backpressure", "sand"], ["right", "no limit: memory full", "danger"]]),
             B("On the other side, a worker at an empty belt waits in `take` until a `put` wakes him.",
               "On the other side, a worker at an empty belt waits in take until a put wakes him.",
               mark=["frank"], set={"belt": {"items": []}}),
             B("After the last clerk left, no put comes. An empty belt does not tell a worker that the work is over.",
               mark=["frank", "pair"], set={"belt": {"items": []}}),
         ]},
        {"part": 0, "title": "One closed card, and two workers wait all night",
         "chips": ["One pill for three cooks", "A pill is an item: taken one time", "Two cooks wait in `take()`"],
         "show": SHOP,
         "set": {"belt": {"items": []}},
         "code": {"title": "Output of PoisonPills -Pargs=onepill", "lines": [
             "cook-1 got its pill after 975 orders", "orders cooked: 2,000 of 2,000", "cooks still waiting: 2 (WAITING in take)",
             "waiters still waiting: 0"]},
         "beats": [
             B("So Diana puts a card with the word closed on the belt. A card is a special item that means: no more work.",
               mark=["diana"], move=[["db", "poison", 0]]),
             B("In the code, that card is a poison pill. Frank takes it, and he goes home.",
               mark=["frank"], line=[0], move=[["bf", "poison", 0]], notes=[["right", "the card is a poison pill", "sand"]]),
             B("But he took the only card. Make a guess: what do the two other workers do?",
               mark=["pair"], dim=["frank"]),
             B("They wait at an empty belt all night. A test with two thousand orders cooked each order, and two cooks still waited in `take`.",
               "They wait at an empty belt all night. A test with two thousand orders cooked each order, and two cooks still waited in take.",
               mark=["pair"], dim=["frank"], line=[1, 2], notes=[["low", "1 pill: 2 cooks still wait", "danger"]]),
             B("A pill is an item, and the cook that takes it removes it. Code that joins these cooks waits with them.",
               mark=["belt"], dim=["frank"]),
         ]},
        {"part": 0, "title": "One card for each worker closes the workshop",
         "chips": ["`if (ticket == PILL) break;`", "Each cook stops at its own pill", "A pill for some cooks only"],
         "show": SHOP,
         "set": {"belt": {"items": []}},
         "code": {"title": "PoisonPills.java, and its output", "lines": [
             "while (true) {", "  String ticket = rail.take();", "  if (ticket == PILL) break; // stop",
             "  cook(ticket);", "}", "orders cooked: 2,000 of 2,000", "cooks still waiting: 0"]},
         "beats": [
             B("So each worker needs a card. Diana puts three cards on the belt, one for each worker.",
               mark=["diana"], move=THREE_CARDS),
             B("In the loop of a cook, `take` gets the next ticket. When the ticket is the pill, the cook stops.",
               "In the loop of a cook, take gets the next ticket. When the ticket is the pill, the cook stops.",
               mark=["frank"], line=[0, 1, 2, 3]),
             B("Each cook stopped at its own pill, and no order was lost.",
               mark=["frank", "pair"], line=[5, 6], notes=[["low", "3 pills: 0 cooks wait", "mint"]]),
             B("The number of orders for each cook changes from run to run, because a free cook takes the next ticket.",
               mark=["pair"], notes=[["right", "1065, 357 and 578 orders", "plain"]]),
         ]},
        # ---- part 1: three rules for the pills
        {"part": 1, "title": "Early cards, and no toy is made",
         "chips": ["`-Pargs=early`", "Pills before the orders", "Waiters wait in `put()`"],
         "show": SHOP,
         "set": {"belt": {"items": []}},
         "beats": [
             B("The next year, Diana wants to be fast. She puts her three cards on the belt before the first order.",
               mark=["diana"], move=[["db", "poison", 0], ["db", "poison", 500], ["db", "poison", 1000]]),
             B("Each worker takes a card, and all three go home. No toy is made.",
               mark=["frank", "pair"], move=[["bf", "poison", 0], ["bp", "poison", 400], ["bp", "poison", 800]],
               notes=[["low", "0 of 2,000 orders", "danger"]]),
             B("The clerks put four orders on the belt, and it is full. Now the two clerks wait in `put` with no end.",
               "The clerks put four orders on the belt, and it is full. Now the two clerks wait in put with no end.",
               mark=["clerks"], dim=["frank", "pair"], set={"belt": {"items": ["orange", "blue", "green", "orange"]}},
               move=[["cb", "req", 0], ["cb", "kill", 1300, "back"]]),
             B("Backpressure with no consumer is a wait that does not stop. Three runs printed these lines.",
               mark=["belt"], dim=["frank", "pair"], set={"belt": {"items": ["orange", "blue", "green", "orange"]}}),
         ]},
        {"part": 1, "title": "Three rules make the cards work",
         "chips": ["Join, then pills, then join", "Each pill behind each ticket", "A real ticket with the text PILL"],
         "show": SHOP,
         "set": {"belt": {"items": ["orange"]}},
         "code": {"title": "PoisonPills.java", "lines": [
             "for (Thread w : waiters) w.join();", "for (Thread c : cooks) rail.put(PILL);",
             "for (Thread c : cooks) c.join();", "", "static final String PILL =", "    new String(\"PILL\"); // not the literal",
             "if (ticket == PILL) break; // identity"]},
         "beats": [
             B("Rule one: put the cards after the last producer ended. Then each card lies behind each real order.",
               mark=["diana"], line=[0], move=[["cb", "req", 0], ["db", "poison", 1400]], notes=[["low", "the clerks end, then the cards", "mint"]]),
             B("In the code, `main` joins each waiter first. Then it puts the pills, and then it joins each cook.",
               "In the code, main joins each waiter first. Then it puts the pills, and then it joins each cook.",
               mark=["diana"], line=[0, 1, 2]),
             B("Rule two: one card for each consumer, because each card is taken one time.",
               mark=["frank", "pair"], line=[1]),
             B("Rule three is about the data. A person can type the text of your pill on a real order.",
               mark=["clerks"]),
             B("So the pill is a new object, and the cook compares by identity. That is two equal signs in Java, and three in Kotlin.",
               mark=["frank"], line=[4, 5, 6], notes=[["right", "compare by identity", "sand"]]),
             B("A real order with the text PILL is equal to the pill, but it is a different object. So the cook makes that toy.",
               mark=["frank"], line=[6]),
         ]},
        # ---- part 2: an interrupt and a poll loop, at a cost
        {"part": 2, "title": "A bell stops everybody, and orders are lost",
         "chips": ["`cook.interrupt()`", "`take()` throws at once", "Orders left on the belt"],
         "show": ["belt", "clerks", "frank", "pair", "bell"],
         "set": {"belt": {"items": ["orange", "blue", "green"]}},
         "beats": [
             B("Frank asks a question: is a bell not faster than all these cards?", mark=["frank"]),
             B("Diana rings a bell, and all the workers go home at once. In the code, the bell is an interrupt.",
               mark=["bell"], set={"bell": {"ringing": True}}, move=[["lb", "kill", 0]], notes=[["left", "the bell is an interrupt", "sand"]]),
             B("`interrupt` ends the wait in `take` with an `InterruptedException`. The cook throws before it looks at the belt, also when orders are there.",
               "Interrupt ends the wait in take with an interrupted exception. The cook throws before it looks at the belt, also when orders are there.",
               mark=["frank", "pair"], set={"bell": {"ringing": True}}),
             B("The test had two hundred orders. The cooks ended after zero milliseconds, and fifty tickets stayed on the belt.",
               mark=["belt"], dim=["frank", "pair"], set={"bell": {"ringing": False}}),
             B("With the three orders in work, fifty-three orders were lost. No exception told the customers.",
               mark=["belt"], dim=["frank", "pair"], notes=[["low", "interrupt: 53 orders lost", "danger"]]),
         ]},
        {"part": 2, "title": "A wait of one second ends one second late",
         "chips": ["`poll(1, SECONDS)` and a flag", "Each order cooked", "One second at the end"],
         "show": ["belt", "clerks", "frank", "pair", "diana"],
         "set": {"belt": {"items": ["orange", "blue"]}},
         "code": {"title": "ClosingTime, and its output", "lines": [
             "String t = rail.poll(1, TimeUnit.SECONDS);", "if (t == null) {   // no ticket for 1 s",
             "  if (closed) break; // a volatile flag", "  continue;", "}", "",
             "poll(1 s) and a flag : 200 of 200, 1,060 ms", "one pill for each cook: 200 of 200, 50 ms"]},
         "beats": [
             B("Her second idea: each worker waits one second for an order, and then he looks at a sign.",
               mark=["frank", "pair"], line=[0, 1, 2], move=[["bf", "ping", 0, "back"], ["bp", "ping", 300, "back"]]),
             B("In the code, `poll` with a time limit returns null when no ticket came. Then the cook reads a volatile flag.",
               "In the code, poll with a time limit returns null when no ticket came. Then the cook reads a volatile flag.",
               mark=["frank"], line=[0, 1, 2]),
             B("Each toy is made, but the end comes about one second late. Each cook waits one full second for a ticket that does not come.",
               mark=["belt"], line=[6], set={"belt": {"items": []}}, notes=[["low", "poll: 1,058 to 1,061 ms", "plain"]]),
             B("With one card for each worker, each toy is made, and the end came after fifty milliseconds.",
               mark=["diana"], line=[7], set={"belt": {"items": []}}, move=THREE_CARDS,
               notes=[["low", "poll: 1,058 to 1,061 ms", "plain"], ["low", "pills: 49 to 50 ms", "mint"]]),
             B("An interrupt is still the correct tool for a stop that cannot wait. `shutdownNow` of a thread pool interrupts its threads.",
               "An interrupt is still the correct tool for a stop that cannot wait. Shutdown now of a thread pool interrupts its threads.",
               mark=["diana"], notes=[["right", "interrupt: the last step", "plain"]]),
             B("So the cards stay, and the bell is for a fire. Make the interrupt the last step, after the cards and a time limit.",
               mark=["diana"], notes=[["right", "interrupt: the last step", "plain"]]),
         ]},
        # ---- part 3: five philosophers freeze in a circle
        {"part": 3, "title": "Five people hold one chopstick each, and nobody eats",
         "chips": ["Left lock, then right lock", "Each thread waits for a neighbour", "A deadlock of five threads"],
         "show": ["table"],
         "code": {"title": "Philosophers, and its output", "lines": [
             "forks[left].lock();", "try {", "  forks[right].lock();", "  try { eat(); }",
             "  finally { forks[right].unlock(); }", "} finally { forks[left].unlock(); }", "",
             "naive: 0 of 1,000 meals in 3,040 ms"]},
         "beats": [
             B("At noon, five people eat noodles at a round table. One chopstick lies between each two neighbours.",
               mark=["table"]),
             B("To eat, a person needs two: the left one and the right one. Each person takes the left one first.",
               mark=["table"], set={"table": {"hold": [0, None, None, None, None]}}),
             B("In the code, each person is a thread, and each chopstick is a `ReentrantLock`. This is the problem of the dining philosophers.",
               "In the code, each person is a thread, and each chopstick is a reentrant lock. This is the problem of the dining philosophers.",
               mark=["table"], line=[0, 2], set={"table": {"hold": [0, None, None, None, None]}}, notes=[["left", "a chopstick is a lock", "sand"]]),
             B("On most days, this works. Today, all five take the left one at the same time.",
               mark=["table"], set={"table": {"hold": [0, 1, 2, 3, 4]}}),
             B("Now no chopstick is on the table. Each person waits for a neighbour, and the circle has no end.",
               mark=["table"], set={"table": {"hold": [0, 1, 2, 3, 4]}}),
             B("The test had a pause of one millisecond between the two chopsticks. It ate zero of one thousand meals in three seconds.",
               mark=["table"], line=[7], set={"table": {"hold": [0, 1, 2, 3, 4]}}, notes=[["low", "0 of 1,000 meals", "danger"]]),
         ]},
        {"part": 3, "title": "Four conditions hold, and the circle closes",
         "chips": ["`findDeadlockedThreads()`", "The JVM names the threads", "No thread ever moves again"],
         "show": ["table"],
         "set": {"table": {"hold": [0, 1, 2, 3, 4]}},
         "beats": [
             B("This is a deadlock: threads that each hold one lock, and wait for the next lock in a circle.",
               mark=["table"], notes=[["right", "a deadlock", "sand"]]),
             B("Four conditions all hold. Each chopstick has one owner at a time.", mark=["table"]),
             B("Each person holds one chopstick while she waits for a second one.", mark=["table"]),
             B("Nobody takes a chopstick from the hand of a neighbour. And the waits go round the table in a circle.",
               mark=["table"], notes=[["right", "a deadlock", "sand"], ["right", "4 conditions", "plain"]]),
             B("A `ReentrantLock` has an owner, so the JVM can follow the circle. `findDeadlockedThreads` named all five threads, in four runs of four.",
               "A reentrant lock has an owner, so the Java Virtual Machine can follow the circle. Find deadlocked threads named all five threads, in four runs of four.",
               mark=["table"], notes=[["low", "5 deadlocked threads", "danger"]]),
             B("The noodles get cold. So who must change what?", mark=["table"]),
         ]},
        # ---- part 4: one order, or one seat less
        {"part": 4, "title": "The lower number first, and one person eats",
         "chips": ["`forks[Math.min(left, right)]`", "No circle can close", "Locks with no number"],
         "show": ["table"],
         "set": {"table": {"numbers": True}},
         "code": {"title": "Philosophers -Pargs=ordered", "lines": [
             "int left = seat, right = (seat + 1) % 5;", "first = forks[Math.min(left, right)];",
             "second = forks[Math.max(left, right)];", "", "ordered: 1,000 of 1,000 meals in 1,474 ms,",
             "  deadlocked philosophers: 0"]},
         "beats": [
             B("Frank gives each chopstick a number, from zero to four. The new rule: take the lower number first.",
               mark=["table"], line=[1, 2], notes=[["right", "the lower number first", "sand"]]),
             B("Four people still take the left one first. But the last person sits between four and zero, so she starts with zero.",
               mark=["table"], line=[0, 1], set={"table": {"hold": [0, 1, 2, 3, None]}}),
             B("A neighbour has zero, so she waits with an empty hand. Number four stays free, and one person eats.",
               mark=["table"], set={"table": {"hold": [0, 1, 2, 3, 3], "eat": [3]}}),
             B("Now a person with a chopstick always waits for a higher number. A circle needs one wait for a lower number, so no circle can close.",
               mark=["table"], set={"table": {"hold": [0, 1, 2, 3, 3], "eat": [3]}}),
             B("This is resource ordering. All one thousand meals were eaten, in seven runs of seven.",
               mark=["table"], line=[4, 5], set={"table": {"hold": [0, 1, 2, 3, 3], "eat": [3]}},
               notes=[["low", "1,000 of 1,000 meals", "mint"]]),
         ]},
        {"part": 4, "title": "Or one seat less, and nobody waits forever",
         "chips": ["`new Semaphore(4)`", "Four people at five chopsticks", "`tryLock` with no pause"],
         "show": ["table"],
         "code": {"title": "Philosophers -Pargs=waiter", "lines": [
             "Semaphore seats = new Semaphore(5 - 1);", "seats.acquire();", "try {", "  eatWithTwoForks();",
             "} finally {", "  seats.release();", "}", "waiter: 1,000 of 1,000 meals in 1,399 ms"]},
         "beats": [
             B("The second fix: Diana lets only four of the five people sit down.",
               mark=["table"], set={"table": {"seats": 4}}),
             B("Four people at five chopsticks cannot all wait. One of them can always get two.",
               mark=["table"], set={"table": {"seats": 4, "hold": [0, 0, 2, 2, None], "eat": [0, 2]}}),
             B("In the code, the chairs are a `Semaphore` with one permit less than the seats.",
               "In the code, the chairs are a semaphore with one permit less than the seats.",
               mark=["table"], line=[0, 1, 5], set={"table": {"seats": 4, "hold": [0, 0, 2, 2, None], "eat": [0, 2]}},
               notes=[["right", "new Semaphore(4)", "mint"]]),
             B("All one thousand meals were eaten again. Each fix removes a different condition.",
               mark=["table"], line=[7], set={"table": {"seats": 4, "hold": [0, 0, 2, 2, None], "eat": [0, 2]}}),
             B("The number order removes the circle. Use it when your locks have a number, such as an account number.",
               mark=["table"], set={"table": {"seats": 4, "hold": [0, 0, 2, 2, None], "eat": [0, 2]}}),
             B("The chairs remove the moment in which each person holds one chopstick. Use them when your locks have no number.",
               mark=["table"], set={"table": {"seats": 4, "hold": [0, 0, 2, 2, None], "eat": [0, 2]}}),
             B("A third fix, `tryLock`, puts the first chopstick down after a failure. With no random pause, the people repeat the same moves and eat nothing.",
               "A third fix, try lock, puts the first chopstick down after a failure. With no random pause, the people repeat the same moves and eat nothing.",
               mark=["table"], set={"table": {"seats": 5, "hold": [None, None, None, None, None], "eat": []}},
               notes=[["low", "that is a livelock", "danger"]]),
         ]},
        # ---- part 5: readers and one writer
        {"part": 5, "title": "The readers always come first, and Diana waits",
         "chips": ["A readers-first lock", "Readers share, a writer is alone", "A writer in starvation"],
         "show": ["plan", "crew", "boss"],
         "code": {"title": "Output of ReadersWriters", "lines": [
             "readers-first lock:           writer", "  waited 1376 ms", "ReentrantReadWriteLock:       writer",
             "  waited 3 ms", "ReentrantReadWriteLock(true): writer", "  waited 2 ms"]},
         "beats": [
             B("The plan of the day is on a board, and the workers read it together. A read changes nothing, so readers can share.",
               mark=["plan"], move=[["rp", "ping", 0, "back"], ["rp", "ping", 600, "back"]]),
             B("To write a change, Diana needs the board alone. Then no reader sees half of a change.",
               mark=["boss"], move=[["dp", "write", 0]]),
             B("Who waits when readers and a writer want the board? The old rule: readers first.",
               mark=["crew"], notes=[["right", "readers first", "plain"]]),
             B("One reader leaves, and the next one comes. The count of readers never gets to zero, so Diana stays out.",
               mark=["boss"], move=[["rp", "ping", 0, "back"], ["rp", "ping", 700, "back"], ["rp", "ping", 1400, "back"], ["dp", "kill", 2100, "back"]]),
             B("In the test, four readers overlapped for one and a half seconds. The writer waited one thousand three hundred seventy-six milliseconds.",
               mark=["boss"], line=[0, 1], notes=[["low", "readers first: 1,376 ms", "danger"]]),
             B("A thread that stays out while the program works is in starvation. Writers first only moves the starvation to the readers.",
               mark=["boss"], notes=[["right", "readers first", "plain"], ["right", "a writer in starvation", "danger"]]),
         ]},
        {"part": 5, "title": "A new reader stands behind Diana",
         "chips": ["`new ReentrantReadWriteLock()`", "A new reader waits for a writer", "A lock that readers do not need"],
         "show": ["plan", "crew", "boss"],
         "code": {"title": "The lock of the JDK", "lines": [
             "new ReentrantReadWriteLock();", "  // a new reader waits if a writer is", "  // first in the queue",
             "new ReentrantReadWriteLock(true);", "  // fair: near the order of arrival"]},
         "beats": [
             B("The new rule: a new reader stands behind Diana. Now she waits three milliseconds at most.",
               mark=["boss", "plan"], set={"plan": {"rows": ["dolls", "trains", "!bears"]}}, move=[["dp", "write", 0]],
               notes=[["low", "the JDK lock: 0 to 3 ms", "mint"]]),
             B("In the code, that rule is in the `ReentrantReadWriteLock`. A new reader waits if the first thread in the queue is a writer.",
               "In the code, that rule is in the reentrant read write lock. A new reader waits if the first thread in the queue is a writer.",
               mark=["plan"], line=[0, 1, 2]),
             B("The fair mode gives an order near the order of arrival. The documentation says that the default mode normally does more work in a second.",
               mark=["plan"], line=[3, 4]),
             B("Before you choose a rule, ask if the readers need a lock at all.", mark=["crew"]),
             B("If Diana replaces the full board, use an immutable snapshot in a volatile field. Then readers take no lock, and nobody starves.",
               mark=["boss"], notes=[["right", "a snapshot: no lock", "mint"]]),
         ]},
        # ---- the return
        {"part": 5, "title": "Each worker takes a card and goes home",
         "chips": ["Join, pills, join", "Each loop ends at its own pill", "A take with no way out"],
         "show": SHOP,
         "set": {"belt": {"items": []}},
         "beats": [
             B("The last evening again. The toys are ready, and the clerks are done.", mark=["clerks"]),
             B("Diana puts one card on the belt for each worker. Each worker takes a card and goes home.",
               mark=["diana", "frank", "pair"], move=THREE_CARDS, notes=[["low", "one pill for each consumer", "mint"]]),
             B("Each tool fixes one shape of problem. No tool shows that your code is correct under load: that needs a test that makes threads collide.",
               mark=["belt"], notes=[["right", "test under load", "plain"]]),
             B("In your code, look at each loop round a `take` call. How does it end?",
               "In your code, look at each loop round a take call. How does it end?",
               mark=["frank"], notes=[["right", "test under load", "plain"], ["right", "how does the loop end?", "sand"]]),
         ]},
    ],
}

out = ROOT / "content/story/conc-12.json"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
print("wrote", out.relative_to(ROOT))
