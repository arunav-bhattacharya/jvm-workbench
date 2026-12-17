#!/usr/bin/env python3
"""The story video of pat-08, "Observer and Command": writes content/story/pat-08.json (rules: brief/STORY.md).

The plan:
- The place: your windmill, where bread orders come in. A bell hangs behind the mill, a board shows the last sale, and
  a metal pin holds paper slips.
- The people: Della (the miller: the order desk, the subject) and Ernest (the baker down in the valley), and a helper
  who writes letters.
- The stake: an order comes in, and Ernest hears nothing and bakes nothing; later, he bakes four breads for an order
  of two.
- The steps of the idea: one bell and many listeners (Observer, a try for each listener); a listener that never leaves
  (a lapsed listener, a handle to close); a slow listener makes each order slow (the bus runs on one thread); a board
  that drops an equal value (StateFlow and SharedFlow); slips on a pin (Command, record after it worked); a slip that
  leaves the program (transactional outbox, at-least-once, a receiver that checks) (the six parts of the lesson).
- The first fix that fails: Della calls each person by name; then one try around the whole loop; then a slip on the
  pin before the work; then the mark before the send.
- The turn: a bell with a list, a try around each call, a handle for each listener, a slip on the pin only after the
  work, and an order number that Ernest keeps.
- The real thing: EventBusDemo, LapsedDemo, SlowListenerDemo, StateVsShared, UndoDemo and SlipDemo, in UML, a sequence
  diagram, code panels and a large code step.
- The cost or the limit: a listener on its own thread loses errors and order; a StateFlow skips values; an outbox
  sends a slip two times, so the receiver must check; a command that left the program needs a compensation.
- The return: the bell rings, and Ernest bakes two breads. In your code, look for a listener that does work that must
  not be lost.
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


MILL = ["ears", "mill", "ern", "bell"]

OBSERVER_UML = uml(
    [{"id": "subj", "name": "EventBus<E>", "st": "subject", "x": 200, "y": 120,
      "fields": ["- listeners: List"], "methods": ["subscribe(listener)", "publish(event)"]},
     {"id": "lis", "name": "Consumer<E>", "st": "interface", "x": 590, "y": 120, "methods": ["accept(event)"]},
     {"id": "a", "name": "stock view", "st": "listener", "x": 130, "y": 380, "methods": ["accept(event)"]},
     {"id": "b", "name": "sales chart", "st": "listener", "x": 400, "y": 380, "methods": ["accept(event)"]},
     {"id": "c", "name": "email sender", "st": "listener", "x": 670, "y": 380, "methods": ["accept(event)"]}],
    [{"id": "has", "from": "subj", "to": "lis", "kind": "holds", "label": "0 or more"},
     {"id": "ia", "from": "a", "to": "lis", "kind": "implements"},
     {"id": "ib", "from": "b", "to": "lis", "kind": "implements"},
     {"id": "ic", "from": "c", "to": "lis", "kind": "implements"}],
    label="UML: Observer. EventBus holds a list of Consumer listeners; the stock view, the sales chart and the email sender implement it.")

SLOW_SEQ = seq(
    ["order desk", "stock view", "email", "mailer thread"],
    [{"from": "order desk", "to": "stock view", "label": "accept(order)"},
     {"from": "stock view", "to": "order desk", "label": "return", "kind": "reply"},
     {"from": "order desk", "to": "email", "label": "accept(order)"},
     {"from": "email", "to": "email", "label": "mail: 300 ms"},
     {"from": "email", "to": "order desk", "label": "return", "kind": "reply"},
     {"from": "order desk", "to": "email", "label": "accept(order)"},
     {"from": "email", "to": "mailer thread", "label": "submit(mail)", "kind": "async"},
     {"from": "email", "to": "order desk", "label": "return at once", "kind": "reply"}],
    label="A sequence diagram: the order desk calls each listener in turn on its own thread; the email waits 300 ms, or hands the mail to a mailer thread.")

COMMAND_UML = uml(
    [{"id": "inv", "name": "History", "st": "invoker", "x": 150, "y": 110,
      "fields": ["- history: Deque"], "methods": ["run(c, shelf)", "undo(shelf)"]},
     {"id": "cmd", "name": "Command", "st": "interface", "x": 480, "y": 110, "methods": ["apply(shelf)", "undo(shelf)"]},
     {"id": "sell", "name": "Sell(units)", "st": "record", "x": 400, "y": 370, "methods": ["apply(s)", "undo(s)"]},
     {"id": "rest", "name": "Restock(units)", "st": "record", "x": 640, "y": 370, "methods": ["apply(s)", "undo(s)"]},
     {"id": "shelf", "name": "Shelf", "st": "receiver", "x": 130, "y": 370, "fields": ["units: int"]}],
    [{"id": "h", "from": "inv", "to": "cmd", "kind": "holds", "label": "the pin"},
     {"id": "i1", "from": "sell", "to": "cmd", "kind": "implements"},
     {"id": "i2", "from": "rest", "to": "cmd", "kind": "implements"},
     {"id": "u", "from": "sell", "to": "shelf", "kind": "uses", "label": "changes"}],
    label="UML: Command. History holds Command objects; Sell and Restock implement apply and undo, and change the Shelf.")

STORY = {
    "slug": "pat-08", "lesson": "pat-08", "section": 0,
    "title": "Ring one bell for news, and pin a slip only after the work",
    "chapter": "Step",
    "plan": [l.strip("- ") for l in __doc__.split("The plan:")[1].strip().splitlines() if l.startswith("- ")],
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric windmill in the middle. Listeners stand on one side, and Ernest the baker is on the other side. "
           "A bell, a board or a pin with paper slips is behind the mill.",
    "legend": [["news or a slip", "req"], ["an answer", "back"], ["an error", "kill"]],
    "view": {"wide": [-350, -206, 700, 424], "phone": [-170, -220, 340, 442]},
    "slots": {"left": {"wide": [-196, -186], "phone": [0, -202]}, "right": {"wide": [196, -186], "phone": [0, -171]},
              "low": {"wide": [0, 196], "phone": [0, 206]}},
    "things": {
        "ears": {"kind": "Crowd", "at": [-13, 0], "phone": [-9, 1], "name": "Listeners", "opts": {"people": 3}},
        "mill": {"kind": "Windmill", "at": [0, 0], "phone": [0, 0], "name": "Della's mill"},
        "ern": {"kind": "Cook", "at": [13, 0], "phone": [9, -1], "name": "Ernest",
                "opts": {"station": "board", "shirt": "orange", "skin": "light", "hair": "#8d8d93", "face": "left"}},
        "bell": {"kind": "Bell", "at": [0, 13], "phone": [-1, 9], "name": "Bell", "tag": "over"},
        "board": {"kind": "WallBoard", "at": [0, 13], "phone": [-1, 9], "name": "Board: last sale", "tag": "over",
                  "opts": {"rows": ["nothing", "", ""]}},
        "pin": {"kind": "SlipPin", "at": [0, 13], "phone": [-1, 9], "name": "Pin", "tag": "over", "opts": {"slips": []}},
        # added for the deeper steps
        "helper": {"kind": "Person", "at": [0, -13], "phone": [1, -9], "name": "Letter helper",
                   "opts": {"shirt": "green", "skin": "mid", "hair": "#2a211b", "face": "right", "hold": "book"}},
    },
    "links": {"me": ["mill", "ears"], "mr": ["mill", "ern"], "bm": ["mill", "bell"], "mb": ["mill", "board"],
              "mp": ["mill", "pin"], "eh": ["ears", "helper", {"variant": "dashed"}]},
    "steps": [
        # ---- part 0: Observer
        {"part": 0, "title": "Della runs to each person by name",
         "chips": ["`place` calls three parts by name", "One part fails", "The others get nothing"],
         "show": ["ears", "mill", "ern"],
         "beats": [
             B("Bread orders come to your windmill. Della, the miller, takes each order.", mark=["mill"]),
             B("Three people want to know about each order: the stock view, the sales chart, and the email to the customer.",
               mark=["ears"]),
             B("Ernest, the baker, also needs each order, because he bakes the bread.", mark=["ern"]),
             B("So Della runs to each person and tells each one by name.",
               mark=["mill"], move=[["me", "req", 300], ["me", "req", 1300], ["mr", "req", 2300]]),
             B("One day, the second person is ill, and she stops at his door. The email and Ernest hear nothing.",
               mark=["ern"], move=[["me", "kill", 300]], notes=[["left", "one fails, all stop", "danger"]]),
             B("And for a fourth person, Della must learn one more name. How can she tell all, and know none?",
               mark=["mill"]),
         ]},
        {"part": 0, "title": "One bell, and each listener comes",
         "chips": ["`publish(event)`", "A `try` around each listener", "A listener that throws"],
         "show": MILL,
         "code": {"title": "Output of EventBusDemo", "lines": [
             "stock view got   Ordered[customer=Ana,", "                  item=rye bread]",
             "  (a listener failed: the sales chart", "   is down)", "email sender got Ordered[customer=Ana,",
             "                  item=rye bread]"]},
         "beats": [
             B("So you hang up a bell. Della rings it one time, and each person who wants to know listens.",
               mark=["bell"], set={"bell": {"ringing": True}}, move=[["bm", "req", 300], ["me", "req", 1500], ["mr", "req", 1500]]),
             B("A person can come or go, and Della changes nothing. She does not know who listens.",
               mark=["ears"]),
             B("This plan is Observer. The object with the list is the subject, and each name on the list is a listener.",
               mark=["mill"], notes=[["low", "the bell: an observer", "sand"]]),
             B("In the demo, the second listener always throws an exception. The stock view gets the order.",
               mark=["ears"], line=[0, 1]),
             B("Then the sales chart fails, and the bus prints one line about it.",
               mark=["ears"], line=[2, 3], move=[["me", "kill", 300]]),
             B("The email sender still gets the order. No listener can stop the others.",
               mark=["ears"], line=[4, 5], notes=[["right", "a try for each listener", "mint"]]),
         ]},
        {"part": 0, "title": "Observer: a subject with a list of listeners",
         "chips": ["`Consumer<E>`, `(E) -> Unit`", "The bus calls each listener", "A try around the loop"],
         "flat": {"svg": OBSERVER_UML},
         "code": {"title": "EventBusDemo.java", "lines": [
             "void publish(E event) {", "  for (Consumer<? super E> l : listeners) {", "    try {",
             "      l.accept(event);", "    } catch (RuntimeException e) {", "      // isolate each listener",
             "    }", "  }"]},
         "beats": [
             B("Here are the roles. The subject is a small event bus with a list of listeners.",
               hi=["subj", "has"]),
             B("A listener needs no interface of its own. In Java, it is a `Consumer`, a function that takes an event.",
               "A listener needs no interface of its own. In Java, it is a consumer, a function that takes an event.",
               hi=["lis"]),
             B("In Kotlin, the same listener is a function type, from the event to Unit.", hi=["lis"]),
             B("The stock view, the sales chart and the email sender are three listeners on the list.",
               hi=["a", "b", "c", "ia", "ib", "ic"]),
             B("`publish` calls each listener in a loop. Look at the `try`: it is in the loop, and not around the loop.",
               "Publish calls each listener in a loop. Look at the try: it is in the loop, and not around the loop.",
               hi=["subj"], line=[1, 2, 3, 4]),
             B("Without it, the demo printed the first line, and then it stopped with an illegal state exception. The email got nothing.",
               hi=["c"], line=[3]),
             B("The name of the event is in the past: `Ordered`. It says what happened, and not what to do.",
               "The name of the event is in the past: Ordered. It says what happened, and not what to do.",
               hi=["subj"]),
         ]},
        # ---- part 1: the lapsed listener
        {"part": 1, "title": "The guests went home, and the bell still calls them",
         "chips": ["One listener for each visit", "Nobody leaves the list", "A memory leak"],
         "show": MILL,
         "beats": [
             B("Visitors of the mill also listen for news, and then they go home.",
               mark=["ears"], set={"ears": {"people": 8}}),
             B("But each name stays on the list. Della keeps a chair and a coat for each one, and the mill gets full.",
               mark=["mill"], move=[["me", "req", 300], ["me", "req", 900], ["me", "req", 1500]]),
             B("In the code, the website makes one object for each visit, and the object subscribes to the bus.",
               mark=["ears"]),
             B("The listener uses a field of that object, so the garbage collector cannot free it. This is a lapsed listener.",
               mark=["ears"], notes=[["low", "a lapsed listener", "sand"]]),
             B("The demo made one thousand visits. Then one order made one thousand calls, and the visits held one hundred one megabytes.",
               mark=["mill"], notes=[["left", "1,000 calls, 101 MB", "danger"]]),
         ]},
        {"part": 1, "title": "A ticket takes the name off the list",
         "chips": ["`subscribe` returns `AutoCloseable`", "`close()` removes the listener", "A list that changes in the loop"],
         "show": MILL,
         "set": {"ears": {"people": 3}},
         "code": {"title": "LapsedDemo.java", "lines": [
             "AutoCloseable subscribe(", "    Consumer<String> listener) {", "  listeners.add(listener);",
             "  return () -> listeners.remove(listener);", "}", "",
             "nobody leaves: 1000 calls, 101 MB", "each one leaves: 0 calls, 0 MB"]},
         "beats": [
             B("So each visitor gets a ticket. At the door, the ticket takes the name off the list.",
               mark=["ears"], move=[["me", "back", 300, "back"]]),
             B("In the code, `subscribe` returns a handle. `close` on the handle removes the listener.",
               "In the code, subscribe returns a handle. Close on the handle removes the listener.",
               mark=["ears"], line=[0, 1, 2, 3]),
             B("The owner keeps the handle, and it closes the handle when its own life ends. Then one order made zero calls.",
               mark=["mill"], line=[6, 7], notes=[["right", "each one leaves: 0 calls, 0 MB", "mint"]]),
             B("A listener can also leave while the bus calls it. Then the loop of `publish` is not at its end.",
               "A listener can also leave while the bus calls it. Then the loop of publish is not at its end.",
               mark=["ears"]),
             B("With a copy on write array list, this works, because the loop reads a copy of the list.",
               mark=["ears"], notes=[["left", "CopyOnWriteArrayList: works", "mint"]]),
             B("With a plain array list, the demo stopped with a concurrent modification exception.",
               mark=["ears"], notes=[["left", "CopyOnWriteArrayList: works", "mint"], ["left", "ArrayList: an exception", "danger"]]),
             B("Each subscribe makes a new copy, and that is slow for a list that changes all the time. Listeners come and go rarely, so it is a good choice.",
               mark=["mill"]),
         ]},
        # ---- part 2: the order waits for each listener
        {"part": 2, "title": "Della waits, because one listener writes a letter",
         "chips": ["`publish` is a plain loop", "The email takes 300 ms", "Each order is slow"],
         "show": MILL + ["helper"],
         "code": {"title": "Output of SlowListenerDemo", "lines": [
             "a fast listener          0.01 ms", "the email as a listener  302.18 ms",
             "the email on its own", "  thread                  0.12 ms"]},
         "beats": [
             B("Why is Della so slow today? She rings, and then she stands still.",
               mark=["mill"], set={"bell": {"ringing": True}}),
             B("One listener writes a letter to the customer, and she waits for the last word.",
               mark=["ears"], move=[["me", "req", 300], ["me", "back", 2600, "back"]]),
             B("The mail server needs three hundred milliseconds. Make a guess: how long does one order need?",
               mark=["mill"]),
             B("With a fast listener, one order needed one hundredth of a millisecond. With the email as a listener, it needed three hundred two milliseconds.",
               mark=["mill"], line=[0, 1], notes=[["left", "email as a listener: 302 ms", "danger"]]),
             B("Give the letter to a helper, and the listener comes back at once. The order then needed about one tenth of a millisecond.",
               mark=["helper"], line=[2, 3], move=[["eh", "req", 300]], notes=[["right", "own thread: 0.12 ms", "mint"]]),
         ]},
        {"part": 2, "title": "The bus calls one listener after the other",
         "chips": ["One thread for all listeners", "`mailer.submit(...)`", "Lost errors, lost order, lost tasks"],
         "flat": {"svg": SLOW_SEQ},
         "code": {"title": "SlowListenerDemo.java", "lines": [
             "handOff.subscribe(item ->", "    mailer.submit(() -> mail(item)));"]},
         "beats": [
             B("Here is the order of the calls. `publish` is a normal loop of normal method calls, with no second thread.",
               "Here is the order of the calls. Publish is a normal loop of normal method calls, with no second thread.",
               n=0),
             B("The order desk calls the stock view, and it waits for the return.", n=2, hi=["m0", "m1"]),
             B("Then it calls the email. The email talks to the mail server for three hundred milliseconds, and the order desk waits.",
               n=5, hi=["m2", "m3", "m4"]),
             B("Two emails of this kind gave six hundred twenty milliseconds, because the times add up.", n=5, hi=["m3"]),
             B("The fix gives the slow work to an executor. The listener only submits a task, and it returns at once.",
               n=8, hi=["m5", "m6", "m7"], line=[0, 1]),
             B("This has a price. An exception in the task goes into a future, and nobody reads it.",
               n=8, hi=["p:mailer thread"]),
             B("The order of two emails is not sure. And if the program stops, the tasks that wait are lost.",
               n=8, hi=["m6"]),
             B("So a listener does work that is quick and that you can lose, such as a point on a chart.", n=8, hi=["p:stock view"]),
         ]},
        # ---- part 3: StateFlow and SharedFlow
        {"part": 3, "title": "The board shows the last sale, and one bread is missing",
         "chips": ["`StateFlow` and `SharedFlow`", "An equal value is dropped", "One sale too few"],
         "show": ["ears", "mill", "ern", "board"],
         "code": {"title": "Output of StateVsShared", "lines": [
             "StateFlow collector saw:", "  [nothing yet, rye bread, jam]", "SharedFlow collector saw:",
             "  [rye bread, rye bread, jam]"]},
         "beats": [
             B("Ernest wants to see the sales, not only hear them. So Della writes each sale on a board.",
               mark=["board"]),
             B("A rye bread goes out, then one more rye bread, and then jam.",
               mark=["board"], set={"board": {"rows": ["rye", "", ""]}}, move=[["mb", "req", 300], ["mb", "req", 1300], ["mb", "req", 2300]]),
             B("For the second rye bread, the board does not change. Ernest counts one rye bread, and he is wrong.",
               mark=["ern"], set={"board": {"rows": ["jam", "", ""]}}, move=[["mr", "kill", 300]],
               notes=[["left", "StateFlow: 2 of 3 sales", "danger"]]),
             B("In Kotlin, the board is a `StateFlow`. It keeps the current value, and it drops a value that is equal to the old one.",
               "In Kotlin, the board is a state flow. It keeps the current value, and it drops a value that is equal to the old one.",
               mark=["board"], line=[0, 1]),
             B("A `SharedFlow` gives each event to each collector. Its collector saw the two rye breads.",
               "A shared flow gives each event to each collector. Its collector saw the two rye breads.",
               mark=["ern"], line=[2, 3], notes=[["right", "SharedFlow: 3 of 3 sales", "mint"]]),
             B("For a guest who looks now and then, the last value is sufficient. For Ernest, each sale counts.",
               mark=["ears"]),
         ]},
        {"part": 3, "title": "Use a StateFlow for a value, a SharedFlow for events",
         "chips": ["`state.value = update`", "A slow collector skips updates", "A late collector misses events"],
         "show": ["ears", "mill", "ern", "board"],
         "set": {"board": {"rows": ["jam", "", ""]}},
         "code": {"title": "StateVsShared.kt and Java", "lines": [
             "state.value = update  // drops an equal one", "events.emit(update)    // each value",
             "", "synchronized void set(T next) {", "  if (Objects.equals(value, next)) return;",
             "  value = next;", "  observers.forEach(o -> o.accept(next));", "}"]},
         "beats": [
             B("These two flows are subjects with the list already in them. A collector leaves when its coroutine is cancelled.",
               mark=["board"], line=[0, 1]),
             B("A `StateFlow` also skips fast updates for a slow collector. With five quick values, a slow collector saw only zero, three and five.",
               "A state flow also skips fast updates for a slow collector. With five quick values, a slow collector saw only zero, three and five.",
               mark=["ern"], notes=[["left", "slow collector: 0, 3, 5", "danger"]]),
             B("A `SharedFlow` with no replay has one more rule. A collector that starts late gets only new events.",
               "A shared flow with no replay has one more rule. A collector that starts late gets only new events.",
               mark=["ears"]),
             B("The Java library has no `StateFlow`. The demo has a small class, and one line drops an equal value.",
               "The Java library has no state flow. The demo has a small class, and one line drops an equal value.",
               mark=["board"], line=[3, 4, 5, 6]),
             B("So put the current value in a `StateFlow`, and the events in a `SharedFlow`. Do not change the two.",
               "So put the current value in a state flow, and the events in a shared flow. Do not change the two.",
               mark=["board"], notes=[["low", "value: StateFlow; events: SharedFlow", "sand"]]),
         ]},
        # ---- part 4: Command
        {"part": 4, "title": "A slip on the pin before the work goes wrong",
         "chips": ["A request as an object", "Record first, then apply", "Undo puts back bread that nobody took"],
         "show": ["ears", "mill", "ern", "pin"],
         "beats": [
             B("News is for all. For work, Della writes paper slips: put twelve on the shelf, sell five.",
               mark=["pin"], set={"pin": {"slips": ["put 12", "sell 5"]}}),
             B("A slip is a request on paper. You can keep it, do it later, or undo it.", mark=["pin"]),
             B("After the work, the slip goes on a metal pin. To undo, take the top slip and do the opposite.",
               mark=["pin"], move=[["mp", "req", 300]]),
             B("One helper puts the slip on the pin first. Then he tries to sell forty, and the shelf has only seven.",
               mark=["pin"], set={"pin": {"slips": ["put 12", "sell 5", "sell 40"], "bad": 2}}, move=[["mp", "kill", 300]]),
             B("He takes the top slip to undo it, and he puts back forty breads that nobody took. The shelf says forty-seven.",
               mark=["mill"], notes=[["left", "record first: 47 after one undo", "danger"]]),
             B("This plan is Command. A slip is a command, and the pin is the history.",
               mark=["pin"], set={"pin": {"slips": ["put 12", "sell 5"], "bad": None}}, notes=[["low", "a slip: a command", "sand"]]),
         ]},
        {"part": 4, "title": "Command: each slip knows how to do and undo",
         "chips": ["`interface Command`", "`apply` and `undo`", "A history that lies"],
         "flat": {"svg": COMMAND_UML},
         "beats": [
             B("Here are the roles. `Command` is an interface with two methods, `apply` and `undo`.",
               "Here are the roles. Command is an interface with two methods, apply and undo.", hi=["cmd"]),
             B("`Sell` and `Restock` are records with their data, the number of units. Each one knows how to do its work and how to undo it.",
               "Sell and Restock are records with their data, the number of units. Each one knows how to do its work and how to undo it.",
               hi=["sell", "rest", "i1", "i2"]),
             B("The shelf is the receiver. The command changes it.", hi=["shelf", "u"]),
             B("The history is the pin. It keeps the last commands, and that gives you undo.", hi=["inv", "h"]),
             B("An event says: this happened, and many can listen. A command says: do this, and one receiver does it.",
               hi=["cmd"]),
         ]},
        {"part": 4, "title": "Apply first, and record only after it worked",
         "chips": ["`run(c, s)`", "Check, then change", "`Runnable` is a command too"],
         "flat": {"code": {"title": "UndoDemo.java", "lines": [
             "record Sell(int units) implements Command {",
             "    public void apply(Shelf s) {",
             "        if (s.units < units)",
             "            throw new IllegalStateException(\"not enough\");",
             "        s.units -= units;",
             "    }",
             "    public void undo(Shelf s) { s.units += units; }",
             "}",
             "void run(Command c, Shelf s) {",
             "    c.apply(s);           // 1. apply first",
             "    history.push(c);      // 2. record only after it worked",
             "}",
             "units 7, history [Sell[units=5], Restock[units=12]]",
             "after one undo: units 12, history [Restock[units=12]]"]}},
         "beats": [
             B("The order of two lines in `run` is the important part. First apply the command, and then put it in the history.",
               "The order of two lines in run is the important part. First apply the command, and then put it in the history.",
               line=[8, 9, 10]),
             B("The sale of forty throws, so it never goes into the history.", line=[2, 3, 9]),
             B("After one undo, the shelf has twelve again, and the history has only the restock.",
               line=[12, 13]),
             B("Change the two lines, and one undo put back forty breads. The demo printed units forty-seven, with no error message.",
               line=[9, 10]),
             B("`Sell` also checks first, and only then it changes the shelf. So a command that fails changes nothing.",
               "Sell also checks first, and only then it changes the shelf. So a command that fails changes nothing.",
               line=[2, 3, 4]),
             B("You do not always need a class. A `Runnable` that you give to an executor is a command too.",
               "You do not always need a class. A runnable that you give to an executor is a command too."),
             B("Write a record when you need to read the command in a log, save it, compare it or undo it.", line=[0]),
         ]},
        # ---- part 5: the outbox
        {"part": 5, "title": "The slip comes two times, and Ernest bakes four",
         "chips": ["A slip saved with the order", "A job sends it, then marks it", "A crash between the two"],
         "show": ["ears", "mill", "ern", "pin"],
         "set": {"pin": {"name": "Pin: the outbox"}},
         "code": {"title": "Output of SlipDemo", "lines": [
             "the bakery bakes each slip", "  bakery: bake 2 for order 7781", "  the job stopped before the mark",
             "  bakery: bake 2 for order 7781", "  loaves: 4"]},
         "beats": [
             B("A listener and a history live in memory. If the program stops, they are gone.", mark=["mill"]),
             B("But Ernest must bake two breads for order seven seven eight one, also after a crash.",
               mark=["ern"], notes=[["right", "order 7781: bake 2", "plain"]]),
             B("So Della writes the slip in the same transaction as the order. The two are saved, or none of them is.",
               mark=["pin"], set={"pin": {"slips": ["bake 2"]}}),
             B("A job reads the table, sends each slip, and marks it as sent. This plan is a transactional outbox.",
               mark=["pin"], move=[["mr", "req", 300]], notes=[["low", "a transactional outbox", "sand"]]),
             B("A storm stops the job after the send and before the mark. The job starts again, finds no mark, and sends again.",
               mark=["ern"], line=[1, 2, 3], move=[["mr", "req", 300], ["mr", "req", 1700]]),
             B("Ernest bakes four breads for an order of two. This is at least once delivery.",
               mark=["ern"], set={"ern": {"state": "work"}}, line=[4], notes=[["left", "loaves: 4", "danger"]]),
             B("Can the job make the mark first? Then a crash loses the slip, and the demo printed zero loaves.",
               mark=["pin"], notes=[["left", "loaves: 4", "danger"], ["left", "mark first: loaves 0", "danger"]]),
         ]},
        {"part": 5, "title": "Ernest keeps the order numbers",
         "chips": ["A receiver that checks", "A command safe to repeat", "A compensation to undo"],
         "show": ["ears", "mill", "ern", "pin"],
         "set": {"pin": {"name": "Pin: the outbox", "slips": ["bake 2"]}},
         "code": {"title": "SlipDemo.java", "lines": [
             "if (checks && !done.add(order)) {", "  System.out.println(\"  bakery: order \"", "      + order + \" is done, skip it\");",
             "  return;", "}", "", "  bakery: order 7781 is done, skip it", "  loaves: 2"]},
         "beats": [
             B("No order of the two steps is good alone. So the repair is at the receiver.", mark=["ern"]),
             B("Ernest writes down the number of each order that he baked.", mark=["ern"], line=[0]),
             B("The second slip has a number that he knows, so he skips it. The customer gets two breads.",
               mark=["ern"], line=[6, 7], move=[["mr", "req", 300], ["mr", "back", 1500, "back"]],
               notes=[["right", "with the check: loaves 2", "mint"]]),
             B("Now the command is safe to repeat.", mark=["ern"]),
             B("How do you undo a command that left the program? If the bread is at the customer, the shop sends a new command: collect the parcel.",
               mark=["mill"]),
             B("A new command that reverses an old one is a compensation. It can fail too, so save it in the same way.",
               mark=["pin"], notes=[["low", "undo: a compensation", "sand"]]),
         ]},
        {"part": 5, "title": "One bell for news, one pin for work",
         "chips": ["Observer and Command", "News for all, work for one", "A listener that must not lose work"],
         "show": MILL,
         "beats": [
             B("Back at your windmill. An order comes in, and Della rings the bell one time.",
               mark=["bell"], set={"bell": {"ringing": True}}, move=[["bm", "req", 300], ["me", "req", 1300], ["mr", "req", 1300]]),
             B("Each listener has a try around it and a ticket to leave, and the quick ones stay quick.", mark=["ears"]),
             B("The work for Ernest goes on a slip, saved with the order, and he checks each order number.",
               mark=["ern"], notes=[["right", "Ernest bakes 2", "mint"]]),
             B("In your code, ask this for each listener: what happens if the program stops one moment after the order is saved?",
               mark=["ears"]),
             B("If a point on a chart is missing, keep the listener. If the customer gets no bread, save a slip.",
               mark=["ears"], notes=[["left", "a chart point: a listener", "sand"], ["right", "the bread: a saved slip", "sand"]]),
         ]},
    ],
}

out = ROOT / "content/story/pat-08.json"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
print("wrote", out.relative_to(ROOT))
