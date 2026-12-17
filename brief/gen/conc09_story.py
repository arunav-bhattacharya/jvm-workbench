#!/usr/bin/env python3
"""The story video of conc-09, "Concurrent collections": writes content/story/conc-09.json (rules: brief/STORY.md).

The plan:
- The place: your swimming club on a busy day. Each member has a card with points for a free ticket. The cards are in
  a cabinet with six drawers, the members are on a list, and the notices hang on a board at the pool.
- The people: Simon and Laura, the two clerks, and the members and swimmers with no names.
- The stake: in the evening, some members have fewer points than they earned, and nobody sees an error.
- The steps of the idea: one call is atomic for its key (a plain map breaks, get then put loses deposits, merge keeps
  all); the function of compute runs with a lock on one bin (the slow telephone call, the rate table); the function
  must not change the map (the card of the sister); ConcurrentModificationException is a check of the iterator (Laura
  alone, two clerks with no error); a copy-on-write list for many loops and few writes (the notice board and its
  price); a blocking queue with a capacity (the tray of forms, the four ways, the queue with no limit). The six parts
  of the lesson, in order.
- The first fix that fails: a ConcurrentHashMap with get and then put, because each call is safe but the pair is two
  steps.
- The turn: one call for the full change of one key (merge, compute, computeIfAbsent, putIfAbsent, replace).
- The real thing: MapShootout, SlowCompute, RecursiveUpdate, FailFast and QueueMethods, with their output in code
  panels, and the CompletableFuture of the rate table.
- The cost or the limit: the function of a compute call holds the lock of a bin; a copy-on-write list copies the full
  array for each write; the exception of the iterator finds no races; a full queue makes the producer wait.
- The return: the same club, and no points are gone. In your code, look for a get before a put on the same concurrent
  map, for a LinkedBlockingQueue with no capacity, and for a slow call in the function of computeIfAbsent.
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def words_of(code):
    """Code for the voice: computeIfAbsent -> compute if absent, join() -> join."""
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


def person(shirt, face, skin, hair, **kw):
    o = {"face": face, "shirt": shirt, "skin": skin, "hair": hair}
    o.update(kw)
    return o


CLERKS = ["cab", "simon", "laura"]

STORY = {
    "slug": "conc-09", "lesson": "conc-09", "section": 0,
    "title": "One drawer, one call: how concurrent collections keep each change",
    "chapter": "Step",
    "plan": [l.strip("- ") for l in __doc__.split("The plan:")[1].strip().splitlines() if l.startswith("- ")],
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric front desk of a swimming club: a wide cabinet with six drawers of cards, and two clerks, Simon and Laura.",
    "legend": [["a look", "ping"], ["a write", "write"], ["a form", "req"], ["an error", "kill"]],
    "view": {"wide": [-350, -196, 700, 400], "phone": [-170, -208, 340, 432]},
    "slots": {
        "left": {"wide": [-196, -172]}, "right": {"wide": [196, -172]}, "low": {"wide": [0, 178]},
    },
    "things": {
        "cab": {"kind": "CardCabinet", "at": [0, 0], "name": "Cabinet"},
        "simon": {"kind": "Person", "at": [0, -14], "name": "Simon", "opts": person("blue", "right", "light", "#a5632f")},
        "laura": {"kind": "Person", "at": [14, 0], "name": "Laura", "opts": person("orange", "left", "deep", "#1f1a17", bun=True)},
        "tel": {"kind": "Telephone", "at": [-13, 0], "name": "Main office", "tag": "over", "opts": {"state": "up"}},
        "clock": {"kind": "AlarmClock", "at": [0, 13], "name": "120 ms", "tag": "over"},
        "list": {"kind": "WallBoard", "at": [0, 0], "name": "List of members", "opts": {"rows": ["Mia", "Leo", "Kim"]}},
        "news": {"kind": "WallBoard", "at": [0, 0], "name": "Notice board", "opts": {"rows": ["Mon", "Tue"]}},
        "s1": {"kind": "Person", "at": [0, -14], "name": "Swimmer 1", "opts": person("green", "right", "deep", "#1f1a17")},
        "s2": {"kind": "Person", "at": [14, 0], "name": "Swimmer 2", "opts": person("purple", "left", "light", "#5a3a24")},
        "tray": {"kind": "LetterTray", "at": [0, 0], "name": "Tray for forms", "opts": {"letters": 1}},
        "fam": {"kind": "Crowd", "at": [0, -13], "name": "New members", "opts": {"people": 4, "face": "right"}},
        # added for the deeper steps
        "eight": {"kind": "Crowd", "at": [0, -14], "name": "Eight clerks", "opts": {"people": 8, "face": "right"}},
        "watch": {"kind": "Stopwatch", "at": [0, 13], "name": "The price of a copy", "tag": "over"},
    },
    "links": {
        "ls": ["simon", "cab"], "ll": ["laura", "cab"], "lt": ["simon", "list"], "lu": ["laura", "list"],
        "n1": ["s1", "news", {"variant": "dashed"}], "n2": ["s2", "news", {"variant": "dashed"}],
        "t1": ["fam", "tray"], "t2": ["laura", "tray"],
        "e8": ["eight", "cab"], "st": ["simon", "tel", {"variant": "dashed", "heads": "none"}],
    },
    "steps": [
        # ---- part 0: one call is atomic for its key
        {"part": 0, "title": "Your swimming club loses points, with no error",
         "chips": ["A map of points for each member", "Many clerks write at once", "Points are gone, no error"],
         "show": CLERKS,
         "beats": [
             B("It is a busy day at your swimming club. Each member has a card with points for a free ticket.",
               mark=["cab"], notes=[["low", "points for a free ticket", "plain"]]),
             B("The cards are in this cabinet with six drawers. Simon and Laura are the clerks, and they write the points.",
               mark=["simon", "laura"], move=[["ls", "write", 0], ["ll", "write", 900]]),
             B("In the evening, some members have fewer points than they earned. Nobody saw an error.",
               mark=["cab"], notes=[["low", "points gone, no error", "danger"]]),
             B("Where do the points go? And which tool of Java keeps each point?", mark=["simon", "laura"]),
         ]},
        {"part": 0, "title": "A plain map breaks when eight clerks write",
         "chips": ["`HashMap.merge` on eight threads", "The map is not for threads", "Most deposits are gone"],
         "show": ["cab", "eight"],
         "code": {"title": "Output of MapShootout", "lines": [
             "HashMap.merge", "  total 100,009 of 800,000",
             "  threw ConcurrentModificationException", "ConcurrentHashMap get then put",
             "  total 752,939 of 800,000", "ConcurrentHashMap.merge", "  total 800,000 of 800,000"]},
         "beats": [
             B("In the code, the cabinet is a map, and each clerk is a thread. The key is a member, and the value is a count.",
               mark=["cab", "eight"], notes=[["left", "the cabinet is a map", "sand"], ["left", "a clerk is a thread", "sand"]]),
             B("A test has eight clerks. They record eight hundred thousand deposits of points for one thousand members.",
               mark=["eight"], move=[["e8", "write", 0], ["e8", "write", 500], ["e8", "write", 1000]],
               notes=[["low", "8 threads, 800,000 deposits", "plain"]]),
             B("First, the cabinet is a plain `HashMap`. A `HashMap` is not made for more than one thread.",
               mark=["cab"], line=[0]),
             B("It kept only about one hundred thousand of the eight hundred thousand deposits. Then it threw an exception.",
               mark=["cab"], line=[1, 2], notes=[["low", "kept 99,900 to 100,027", "danger"]]),
             B("Next, the cabinet is a `ConcurrentHashMap`. The documentation says that each of its calls is safe for many threads.",
               mark=["cab"], line=[3], notes=[["right", "each call is safe", "mint"]]),
             B("The clerks read a count with `get`, and then they write the new count with `put`. How many deposits does it keep?",
               mark=["eight"], line=[3]),
         ]},
        {"part": 0, "title": "Both clerks read 500, and twenty points are gone",
         "chips": ["`put(k, get(k) + 1)`", "Two calls are two steps", "A write between the calls"],
         "show": CLERKS,
         "beats": [
             B("It kept seven hundred fifty-two thousand nine hundred thirty-nine. In three runs, tens of thousands of deposits were gone.",
               mark=["cab"], notes=[["low", "lost: 31,491 to 47,362", "danger"]]),
             B("Look at one card. Simon reads it, and he sees five hundred.",
               mark=["simon"], set={"cab": {"open": [[1, "500"]]}}, move=[["ls", "ping", 0, "back"]]),
             B("Laura reads the same card before he writes. She also sees five hundred.",
               mark=["laura"], move=[["ll", "ping", 0, "back"]]),
             B("Simon adds twenty, and he writes five hundred twenty. Laura adds thirty, and she writes five hundred thirty over it.",
               mark=["cab"], set={"cab": {"open": [[1, "530"]]}}, move=[["ls", "write", 0], ["ll", "write", 1800]]),
             B("The twenty points of Simon are gone. Each call was safe, but the gap between the two calls was not.",
               mark=["simon"], notes=[["right", "the gap between two calls", "danger"]]),
             B("In the code, `get` and `put` are two calls. A second thread can write between them.",
               "In the code, get and put are two calls. A second thread can write between them.",
               mark=["cab"]),
         ]},
        {"part": 0, "title": "One call reads, adds and writes one key",
         "chips": ["`merge`, `compute`, `putIfAbsent`", "One step for one key", "Two calls for one change"],
         "show": CLERKS,
         "code": {"title": "Calls of ConcurrentHashMap", "lines": [
             "balances.merge(account, cents, Long::sum);", "balances.putIfAbsent(account, 0L);",
             "map.computeIfAbsent(k, f);", "map.compute(k, f);", "map.replace(k, expected, next);"]},
         "beats": [
             B("Now Simon reads, adds and writes in one visit to the drawer. Laura waits until he closes it.",
               mark=["simon"], set={"cab": {"open": [[1, "520"]]}}, move=[["ls", "ping", 0, "back"], ["ls", "write", 1400]]),
             B("In the code, that visit is one call: `merge`. The map reads, adds and writes as one step for that key.",
               "In the code, that visit is one call: merge. The map reads, adds and writes as one step for that key.",
               mark=["cab"], line=[0], notes=[["right", "merge: one call", "mint"]]),
             B("With `merge`, the map kept all eight hundred thousand deposits, in each of three runs.",
               "With merge, the map kept all eight hundred thousand deposits, in each of three runs.",
               mark=["cab"], line=[0], notes=[["low", "merge: 800,000 of 800,000", "mint"]]),
             B("We say that one call is atomic for its key. No second thread can change that key in the middle.",
               mark=["cab"], notes=[["right", "atomic for its key", "sand"]]),
             B("The map has more such calls. `putIfAbsent` inserts a value only when the key is absent.",
               mark=["cab"], line=[1]),
             B("`computeIfAbsent` computes a value only when the key is absent. `compute` replaces the value with a function of the old value.",
               mark=["cab"], line=[2, 3]),
             B("`replace` with an expected value is a compare-and-set. It writes only if the value did not change.",
               "Replace with an expected value is a compare and set. It writes only if the value did not change.",
               mark=["cab"], line=[4]),
         ]},
        # ---- part 1: the function in compute runs with a lock on one bin
        {"part": 1, "title": "Simon phones, and his drawer stays locked",
         "chips": ["`compute(\"acct-1\", f)`", "`f` runs with a lock on one bin", "A slow call in `f`"],
         "show": CLERKS + ["tel", "clock"],
         "code": {"title": "Output of SlowCompute (cut)", "lines": [
             "get(acct-1), a read            0 ms", "merge acct-2, other bin        0 ms",
             "merge acct-60, same bin      101 ms", "merge acct-1, same key       101 ms", "acct-1 at the end: 550"]},
         "beats": [
             B("A map has an array of bins. In the cabinet, a drawer is a bin, and it holds the cards of some members.",
               mark=["cab"], notes=[["right", "a drawer is a bin", "sand"]]),
             B("The hash code of a key selects its bin. A hash code is a number that the map computes from the key.",
               mark=["cab"], set={"cab": {"open": [[1, "500"]]}}),
             B("For a write, a `ConcurrentHashMap` locks one bin only, and not the full map.",
               mark=["cab"], notes=[["right", "a write locks one bin", "plain"]]),
             B("Simon calls `compute` on a card. In the function, he phones the main office, and the call takes one hundred twenty milliseconds.",
               mark=["simon", "tel"], set={"clock": {"ringing": True}}, move=[["st", "req", 0], ["st", "req", 1500, "back"]]),
             B("Laura needs a different card in the same drawer. She waits one hundred one milliseconds.",
               mark=["laura"], line=[2, 3], move=[["ll", "write", 300], ["ll", "kill", 1500, "back"]],
               notes=[["low", "the same bin: 101 ms", "danger"]]),
             B("A write in a different drawer waits zero milliseconds. A read never waits, and it gets the old value five hundred.",
               mark=["cab"], line=[0, 1], set={"cab": {"open": [[1, "500"], [5, "530"]]}}, move=[["ll", "ping", 0, "back"]],
               notes=[["left", "another bin: 0 ms", "mint"], ["left", "a read: 0 ms", "mint"]]),
             B("So a slow function stops more than its own key.", mark=["simon"]),
         ]},
        {"part": 1, "title": "Do the slow work first, then call the map",
         "chips": ["`CompletableFuture` in the map", "The bin is free at once", "`getOrPut` in Kotlin"],
         "show": CLERKS + ["tel"],
         "set": {"tel": {"name": "Rate service", "state": "down"}},
         "code": {"title": "The rate table", "lines": [
             "rates.computeIfAbsent(pair,", "    rateService::lookup); // 120 ms, locked", "",
             "f = rates.computeIfAbsent(pair, p ->", "  supplyAsync(() -> lookup(p), slowCalls));",
             "return f.join(); // waits, no map lock"]},
         "beats": [
             B("The documentation of `compute` asks for a function that is short and simple.",
               mark=["cab"], notes=[["right", "short and simple", "mint"]]),
             B("A table of exchange rates loads each pair from a rate service. One lookup takes one hundred twenty milliseconds.",
               mark=["tel"], line=[0, 1], set={"tel": {"state": "up"}}, move=[["st", "req", 0]]),
             B("With the lookup in the function, each write to the same bin waits for it. And if the function throws, the map stores nothing.",
               mark=["laura"], line=[1], set={"tel": {"state": "up"}}),
             B("The fix stores a `CompletableFuture`: an object that gets its result later. The function only makes it, so the bin is free at once.",
               mark=["cab"], line=[3, 4], notes=[["right", "the bin is free at once", "mint"]]),
             B("Each caller then waits in `join`, with no lock of the map. Eight threads asked for one pair, and the lookup ran one time.",
               mark=["simon", "laura"], line=[5], notes=[["low", "8 threads, 1 lookup", "mint"]]),
         ]},
        # ---- part 2: do not change the map in the function
        {"part": 2, "title": "Simon asks the cabinet again, and it stops him",
         "chips": ["`computeIfAbsent` in its own function", "The map finds its own caller", "`IllegalStateException`"],
         "show": CLERKS,
         "code": {"title": "RecursiveUpdate.java, and its output", "lines": [
             "long fib(int n) {", "  if (n < 2) return n;", "  return memo.computeIfAbsent(n,",
             "      k -> fib(k - 1) + fib(k - 2));", "ConcurrentHashMap: threw",
             "  IllegalStateException: Recursive update", "HashMap: threw", "  ConcurrentModificationException"]},
         "beats": [
             B("Simon makes a new card for a boy. The boy gets half of the points of his sister.",
               mark=["simon"], set={"cab": {"open": [[1, "new"]]}}, move=[["ls", "write", 0]]),
             B("So Simon holds the drawer of the boy open. Then he asks the same cabinet for the card of the sister.",
               mark=["cab"], set={"cab": {"open": [[1, "new"], [5, "?"]]}}, move=[["ls", "write", 0]],
               notes=[["left", "a call in a call", "plain"]]),
             B("The documentation says that the function of a compute call must not change the map.",
               mark=["cab"], notes=[["right", "the function: no map change", "sand"]]),
             B("A function for Fibonacci numbers breaks this rule. `fib` of thirty calls `computeIfAbsent`, and its function calls it again for twenty-nine.",
               "A function for Fibonacci numbers breaks this rule. Fib of thirty calls compute if absent, and its function calls it again for twenty-nine.",
               mark=["simon"], line=[0, 1, 2, 3], move=[["ls", "write", 0], ["ls", "kill", 1400, "back"]]),
             B("The `ConcurrentHashMap` threw an `IllegalStateException`, with the words: recursive update.",
               mark=["simon"], line=[4, 5], notes=[["low", "IllegalStateException", "danger"]]),
             B("The `HashMap` threw a `ConcurrentModificationException`.",
               mark=["cab"], line=[6, 7]),
             B("That exception is help, and not a promise. The map throws it only when it can find the problem.",
               mark=["cab"], notes=[["low", "help, not a promise", "plain"]]),
         ]},
        {"part": 2, "title": "Read the sister first, then write the boy",
         "chips": ["`putIfAbsent` after the work", "No compute call in a compute call", "A loader that reads the map"],
         "show": CLERKS,
         "code": {"title": "RecursiveUpdate.java", "lines": [
             "// fix 1: compute the value first", "map.putIfAbsent(k, value);", "",
             "// fix 2: fill from the smallest key up", "for (int n = 2; n <= 30; n++)",
             "  table.put(n, table.get(n - 1)", "             + table.get(n - 2));",
             "bottom-up: fib(30) = 832040"]},
         "beats": [
             B("The rule has two fixes. First, compute the value before the call of the map. Then store it with `putIfAbsent`.",
               "The rule has two fixes. First, compute the value before the call of the map, then store it with put if absent.",
               mark=["cab"], line=[0, 1]),
             B("So Simon reads the card of the sister first. Then he writes the card of the boy.",
               mark=["simon"], set={"cab": {"open": [[5, "800"]]}}, move=[["ls", "ping", 0, "back"], ["ls", "write", 2000]],
               notes=[["left", "first the value", "mint"], ["left", "then putIfAbsent", "mint"]]),
             B("Second, fill the table from the smallest key up, with `put` and no compute call.",
               "Second, fill the table from the smallest key up, with put and no compute call.",
               mark=["cab"], line=[3, 4, 5, 6]),
             B("That version printed the correct result: `fib` of thirty is eight hundred thirty-two thousand forty.",
               "That version printed the correct result: fib of thirty is eight hundred thirty-two thousand forty.",
               mark=["cab"], line=[7], notes=[["low", "fib(30) = 832040", "mint"]]),
             B("The same rule is true for the loader of a cache. Load the second value first.",
               mark=["simon"], set={"cab": {"open": []}}),
         ]},
        # ---- part 3: ConcurrentModificationException is a check of the iterator
        {"part": 3, "title": "Laura removes a name, and the list stops her",
         "chips": ["`for (p : list) list.remove(p)`", "The iterator checks a count", "An exception with one thread"],
         "show": ["list", "laura", "simon"],
         "beats": [
             B("Now the list of members. Laura reads it name by name, with her finger on the list.",
               mark=["laura"], move=[["lu", "ping", 0, "back"], ["lu", "ping", 1300, "back"]]),
             B("In the code, her finger is an iterator. It is the object that a for-each loop uses to go through a collection.",
               mark=["laura"], notes=[["left", "the finger is an iterator", "sand"]]),
             B("Leo is an old member, so she removes his name in the loop. The lines move up, and her finger is wrong.",
               mark=["list"], set={"list": {"rows": ["Mia", "Kim"], "torn": True}}, move=[["lu", "write", 0]]),
             B("The list stops her with a `ConcurrentModificationException`. Its name says concurrent, but Laura is alone.",
               mark=["laura"], move=[["lu", "kill", 0, "back"]], notes=[["low", "one thread is sufficient", "danger"]]),
             B("The iterators of `ArrayList` and `HashMap` are fail-fast. The list counts its changes, and the iterator checks that count at each step.",
               "The iterators of array list and hash map are fail fast. The list counts its changes, and the iterator checks that count at each step.",
               mark=["list"], notes=[["right", "fail-fast: it checks a count", "plain"]]),
             B("The fix for one thread is one call: `removeIf`. It removes all the old names, and the list stays correct.",
               mark=["list"], set={"list": {"rows": ["Mia", "Kim"], "torn": False}}, move=[["lu", "write", 0]],
               notes=[["right", "list.removeIf(old)", "mint"]]),
         ]},
        {"part": 3, "title": "Two clerks add names, and nothing warns them",
         "chips": ["Two threads, one `ArrayList`", "A race with no exception", "Names are gone in silence"],
         "show": ["list", "laura", "simon"],
         "set": {"list": {"rows": ["Mia", "Kim", "Ava"]}},
         "beats": [
             B("Now Simon and Laura add names to one `ArrayList` at the same time. Each clerk adds one hundred thousand names.",
               mark=["simon", "laura"], move=[["lt", "write", 0], ["lu", "write", 200], ["lt", "write", 1300], ["lu", "write", 1500]]),
             B("Make a guess: does the list warn them?", mark=["list"]),
             B("One run kept one hundred eight thousand five hundred thirty-seven of two hundred thousand names. No exception came.",
               mark=["list"], notes=[["low", "108,537 of 200,000", "danger"], ["low", "no exception in 6 runs", "danger"]]),
             B("So this exception does not find races. The documentation of `ArrayList` says that the check is best-effort only.",
               "So this exception does not find races. The documentation of array list says that the check is best effort only.",
               mark=["list"], notes=[["right", "best-effort only", "plain"]]),
             B("Concurrent collections never throw it. The iterator of a `ConcurrentHashMap` is weakly consistent: a change in the loop can show, or not.",
               mark=["list"], notes=[["right", "weakly consistent", "sand"]]),
         ]},
        # ---- part 4: a copy-on-write list
        {"part": 4, "title": "A new notice means a new board",
         "chips": ["`CopyOnWriteArrayList`", "A loop reads its own array", "A write copies the array"],
         "show": ["news", "s1", "s2"],
         "code": {"title": "FailFast.java, and its output", "lines": [
             "List<String> hooks =", "  new CopyOnWriteArrayList<>(", "      List.of(\"a\", \"b\", \"c\"));",
             "for (String h : hooks)", "  hooks.add(h + \"+\");  // a new array", "",
             "loop saw 3 items, list now has 6"]},
         "beats": [
             B("At the pool, the notice board is a list that many swimmers read. It changes only a few times.",
               mark=["news"], move=[["n1", "ping", 0, "back"], ["n2", "ping", 300, "back"]]),
             B("For a new notice, you copy the full board, add a line, and hang up the new board.",
               mark=["news"], set={"news": {"rows": ["Mon", "Tue", "!Wed"]}}, notes=[["right", "a copy for each write", "plain"]]),
             B("A swimmer who started before that reads the old board to its end. Nobody waits.",
               mark=["s1"], set={"news": {"rows": ["Mon", "Tue", "!Wed"]}}, move=[["n1", "ping", 0, "back"], ["n2", "ping", 400, "back"]],
               notes=[["left", "the old board: no wait", "mint"]]),
             B("In the code, this is a `CopyOnWriteArrayList`. Each write makes a new copy of the array.",
               mark=["news"], line=[1], notes=[["right", "a copy for each write", "plain"]]),
             B("Each loop reads the array of its start, and it takes no lock.",
               mark=["s1", "s2"], line=[3]),
             B("In the test, the loop added one item for each item that it saw. It saw three items, and the list then had six.",
               mark=["news"], line=[4, 6], notes=[["low", "saw 3, now 6", "mint"]]),
         ]},
        {"part": 4, "title": "Each copy has a price",
         "chips": ["`add` on a copy-on-write list", "Ten times the items", "A list that grows with traffic"],
         "show": ["news", "s1", "s2", "watch"],
         "set": {"news": {"rows": ["Mon", "Tue", "Wed"]}},
         "beats": [
             B("Each copy has a price. One thread added ten thousand items to an empty list, one by one.",
               mark=["watch"]),
             B("The copy-on-write list needed twenty to twenty-two milliseconds. A plain `ArrayList` needed zero milliseconds.",
               "The copy on write list needed twenty to twenty-two milliseconds. A plain array list needed zero milliseconds.",
               mark=["watch"], notes=[["right", "10,000 adds: 20 to 22 ms", "plain"]]),
             B("Make a guess: how long do one hundred thousand items take?", mark=["watch"]),
             B("Nine hundred seventy-five to nine hundred ninety-three milliseconds. Ten times the items took more than forty times the time.",
               mark=["watch"], notes=[["right", "10,000 adds: 20 to 22 ms", "plain"], ["right", "100,000 adds: 975 to 993 ms", "danger"]]),
             B("So choose by the work. A small list with many loops and few writes fits a copy-on-write list.",
               "So choose by the work. A small list with many loops and few writes fits a copy on write list.",
               mark=["news"], notes=[["low", "few writes: copy-on-write", "mint"]]),
             B("Many reads and writes by key go to a `ConcurrentHashMap`. Work for a different thread goes to a blocking queue.",
               mark=["news"], notes=[["low", "few writes: copy-on-write", "mint"], ["low", "by key: ConcurrentHashMap", "mint"],
                                     ["low", "handoff: a blocking queue", "mint"]]),
         ]},
        # ---- part 5: a BlockingQueue with a capacity
        {"part": 5, "title": "A full tray asks: wait, fail, or give up",
         "chips": ["`ArrayBlockingQueue<>(2)`", "Four ways for a full queue", "A caller with no plan"],
         "show": ["tray", "fam", "laura"],
         "set": {"tray": {"letters": 2}},
         "code": {"title": "Output of QueueMethods (cut)", "lines": [
             "add:    throws IllegalStateException", "offer:  false", "offer(300 ms):  false after 311 ms",
             "put:    the waiter is WAITING", "take:   ticket-1 (frees a slot)"]},
         "beats": [
             B("New members put their forms in a tray, and Laura takes them out. In the code, the tray is a blocking queue between threads.",
               mark=["tray"], move=[["t1", "req", 0], ["t2", "req", 1600, "back"]], notes=[["right", "the tray is a queue", "sand"]]),
             B("This tray has room for two forms, and it is full. What must the next member do?",
               mark=["fam"], move=[["t1", "req", 0]]),
             B("The queue has four answers. `add` throws an exception, and `offer` returns false at once.",
               "The queue has four answers. Add throws an exception, and offer returns false at once.",
               mark=["fam"], line=[0, 1], move=[["t1", "kill", 0, "back"]], notes=[["left", "add: throws", "danger"], ["left", "offer: false", "plain"]]),
             B("`offer` with a time limit waits, and then it returns false. Here, it waited three hundred eleven milliseconds.",
               "Offer with a time limit waits, and then it returns false. Here, it waited three hundred eleven milliseconds.",
               mark=["fam"], line=[2], notes=[["left", "add: throws", "danger"], ["left", "offer: false", "plain"], ["left", "offer(300 ms): false", "plain"]]),
             B("`put` waits until a slot opens. The thread in `put` is in the state waiting.",
               "Put waits until a slot opens. The thread in put is in the state waiting.",
               mark=["fam"], line=[3], notes=[["left", "add: throws", "danger"], ["left", "offer: false", "plain"], ["left", "offer(300 ms): false", "plain"], ["left", "put: waits", "mint"]]),
             B("Laura calls `take`, and she frees a slot. Then the member who waits puts the form in.",
               "Laura calls take, and she frees a slot. Then the member who waits puts the form in.",
               mark=["laura"], line=[4], move=[["t2", "req", 0, "back"], ["t1", "req", 1300]]),
             B("So decide what a full queue means. A caller can wait with `put`, or it can get false and tell the member to come back.",
               "So decide what a full queue means. A caller can wait with put, or it can get false and tell the member to come back.",
               mark=["tray"]),
         ]},
        {"part": 5, "title": "A queue with no capacity grows to millions",
         "chips": ["`new LinkedBlockingQueue<>()`", "`put` never waits", "A slow consumer, a huge queue"],
         "show": ["tray", "fam", "laura"],
         "code": {"title": "QueueMethods, and a test on the test Mac", "lines": [
             "new LinkedBlockingQueue<>()", "  capacity: 2147483647", "  after 1 s: 31 to 41 million", "",
             "new ArrayBlockingQueue<>(1000)", "  after 1 s: 1,000 at most"]},
         "beats": [
             B("The first tray had no limit. In the code, a new `LinkedBlockingQueue` with no argument has a capacity of more than two billion.",
               mark=["tray"], line=[0, 1], notes=[["right", "capacity: 2147483647", "danger"]]),
             B("So its `put` never waits. A producer put forms for one second, and Laura took one form each millisecond.",
               "So its put never waits. A producer put forms for one second, and Laura took one form each millisecond.",
               mark=["fam"], set={"tray": {"letters": 3}, "fam": {"people": 8}},
               move=[["t1", "req", 0], ["t1", "req", 400], ["t1", "req", 800], ["t1", "req", 1200], ["t2", "req", 1600, "back"]]),
             B("Make a guess: how many forms were in the tray after that one second?", mark=["tray"], set={"tray": {"letters": 3}, "fam": {"people": 8}}),
             B("Thirty-one to forty-one million forms, in three runs.",
               mark=["tray"], line=[2], set={"tray": {"letters": 3}, "fam": {"people": 8}},
               notes=[["right", "capacity: 2147483647", "danger"], ["right", "31 to 41 million", "danger"]]),
             B("The new tray is an `ArrayBlockingQueue` with room for one thousand forms. When it is full, the next member waits in `put`.",
               "The new tray is an array blocking queue with room for one thousand forms. When it is full, the next member waits in put.",
               mark=["tray"], line=[4, 5], set={"fam": {"people": 4}}, notes=[["low", "1,000 forms at most", "mint"]]),
             B("That wait is backpressure. When the consumer is slow, the producer slows down, and the queue does not grow.",
               mark=["fam"], move=[["t2", "req", 0, "back"], ["t1", "req", 1200]], notes=[["low", "1,000 forms at most", "mint"], ["low", "the wait is backpressure", "sand"]]),
         ]},
        # ---- the return
        {"part": 5, "title": "Each change of one key is one call",
         "chips": ["`merge`, `removeIf`, a capacity", "No gap between two calls", "A get before a put"],
         "show": CLERKS,
         "beats": [
             B("Back in your swimming club. Each clerk now changes a card in one call, and no points are gone.",
               mark=["simon", "laura"], move=[["ls", "write", 0], ["ll", "write", 1500]],
               notes=[["low", "merge: 800,000 of 800,000", "mint"]]),
             B("The function in a call is short, and it does not use the cabinet again.",
               mark=["cab"]),
             B("The list of members changes with `removeIf`, and the tray of forms has a limit.",
               "The list of members changes with remove if, and the tray of forms has a limit.",
               mark=["cab"]),
             B("In your code, look for a `get` before a `put` on the same concurrent map.",
               "In your code, look for a get before a put on the same concurrent map.",
               mark=["cab"], notes=[["right", "a get before a put?", "sand"]]),
             B("Also look for a queue with no capacity, and for a slow call in a compute function.",
               mark=["cab"], notes=[["right", "a get before a put?", "sand"], ["right", "a queue with no capacity?", "sand"],
                                    ["right", "a slow call in a compute?", "sand"]]),
         ]},
    ],
}

out = ROOT / "content/story/conc-09.json"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
print("wrote", out.relative_to(ROOT))
