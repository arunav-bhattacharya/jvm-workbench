"""The stage of lesson conc-07: one story in six chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/conc07.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       the reading room of your town library, some days before an exam.
  The people      Grace, the librarian, who has the only key, and Peter, a student with a bus to catch.
  The stake       Peter must read before the exam, and he must not miss the bus. A door with no answer costs him the two.
  The search      who waits at the door, for what, and can that person stop?
  The first fix   all students read together. It looks correct, and then Peter asks for the room alone while he sits in it.
  The turn        Peter leaves the room first, comes in alone, and looks again. For one fast look, he needs no key at all.
  The return      the morning of the exam: the key is on its hook. Does each lock() in your code have its unlock() in finally?

What each object is in code: the key is the lock, each person is a thread, the closing bell is an interrupt, the hook is the
`finally` block, each bench is a `Condition`, the students at the table have the read lock, Grace alone in the room has the
write lock, and the number on the door is the stamp. The old door is `synchronized`. Each number in the text below is a number
of the lesson text.

How code is said: `tryLock` is "try lock", `lockInterruptibly` is "lock interruptibly", `unlock()` is "unlock", `StampedLock`
is "stamped lock", `validate` is "validate", ms is "milliseconds".

The room is in the middle. The people and the key are at its four sides. In chapter 3, the cart stands in its place.
"""

P1, P2, P3, KEY, B1, B2 = "l1", "l2", "l3", "lk", "b1", "b2"
# "req" is a person who asks for the key, "mine" is the key, "kill" is the answer no, "ping" is a bell that wakes a person

ROOM = ["room", "peter", "key"]

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric reading room of a library with bookshelves, a door and a long table. Readers stand at its sides, and one key "
           "hangs on a board behind it.",
    "legend": [["a reader asks for the key", "req"], ["the key", "mine"], ["the answer no", "kill"], ["a bell", "ping"]],
    "view": {"wide": [-350, -190, 700, 366], "phone": [-170, -208, 340, 416]},
    "slots": {
        "left": {"wide": [-200, -166], "phone": [0, -190]},
        "right": {"wide": [200, -166], "phone": [0, -159]},
        "low": {"wide": [0, 152], "phone": [0, 180]},
    },
    "things": {
        "room": {"kind": "ReadingRoom", "at": [0, 0], "phone": [0, 0], "name": "Reading room"},
        "cart": {"kind": "BookCart", "at": [0, 0], "phone": [0, 0], "name": "Cart for one book", "tag": "over", "opts": {"slots": 1}},
        "peter": {"kind": "Person", "at": [0, -13], "phone": [0, -9], "name": "Peter", "opts": {"face": "right", "shirt": "blue", "skin": "mid", "hair": "#3b2a20"}},
        "second": {"kind": "Person", "at": [13, 0], "phone": [9, 0], "name": "Reader 2", "opts": {"face": "left", "shirt": "orange", "skin": "deep", "hair": "#1f1a17"}},
        "third": {"kind": "Person", "at": [-13, 0], "phone": [-9, 0], "name": "Reader 3", "opts": {"face": "right", "shirt": "purple", "skin": "mid", "hair": "#3b2a20", "bun": True}},
        "key": {"kind": "KeyRack", "at": [0, 13], "phone": [0, 9], "name": "Key", "tag": "over", "opts": {"keys": ["*"]}},
        "clock": {"kind": "AlarmClock", "at": [-13, 0], "phone": [-9, 0], "name": "Exam"},
        "grace": {"kind": "Person", "at": [13, 0], "phone": [9, 0], "name": "Grace", "opts": {"role": "librarian", "skin": "light", "face": "left"}},
        "ba": {"kind": "HelperRow", "at": [0, -13], "phone": [0, -8], "name": "Bench", "opts": {"place": "bench"}},
        "bb": {"kind": "HelperRow", "at": [13, 0], "phone": [8, 0], "name": "Bench for a book", "opts": {"place": "bench"}},
    },
    "links": {
        "l1": ["peter", "room"],
        "l2": ["second", "room"],
        "l3": ["third", "room"],
        "lk": ["key", "room", {"variant": "dashed"}],
        "b1": ["cart", "ba", {"variant": "dashed"}],
        "b2": ["cart", "bb", {"variant": "dashed"}],
    },
    "steps": [
        {   # chapter 1, part 1: three readers wait for one key, and two of them can stop
            "part": 0,
            "title": "Peter stops after 200 ms, and the reader at the old door cannot",
            "chips": ["`tryLock(200, MILLISECONDS)`", "The thread gets an answer", "`synchronized` has no way out"],
            "show": ["room", "peter", "second", "third", "key"],
            "set": {"room": {"keeper": True, "closed": True}, "key": {"keys": [""]}},
            "beats": [
                {"say": "Your library has one reading room, and the exam is near. Grace counts the books, with the only key.",
                 "mark": ["room"],
                 "notes": [["left", "the key is a lock", "sand"]]},
                {"say": "Peter wants to read, and he has a bus to catch. So he waits 200 ms at most: that is `tryLock`.",
                 "voice": "Peter wants to read, and he has a bus to catch. So he waits two hundred milliseconds at most: that is try lock.",
                 "mark": ["peter"], "move": [[P1, "req", 400], [P1, "kill", 4200, "back"]],
                 "notes": [["low", "Peter: no key after 201 ms, and he goes", "mint"]]},
                {"say": "Reader 2 waits with no limit. But the closing bell rings, and he stops: `lockInterruptibly`.",
                 "voice": "Reader two waits with no limit. But the closing bell rings, and he stops: that is lock interruptibly.",
                 "mark": ["second"], "move": [[P2, "req", 0], [P2, "ping", 2400, "back"]],
                 "notes": [["right", "the bell is an interrupt", "sand"]]},
                {"say": "Reader 3 stands at the old door, `synchronized`. She hears no bell, and waits 992 ms more.",
                 "voice": "Reader three stands at the old door, synchronized. She hears no bell, and waits almost one second more.",
                 "mark": ["third"], "move": [[P3, "req", 0]],
                 "notes": [["left", "synchronized: 992 ms after the bell", "danger"]]},
                {"say": "Peter gets his bus. But the new key needs a careful hand.",
                 "mark": ["peter"]},
            ],
        },
        {   # chapter 2, part 2: the key in the pocket of Grace
            "part": 1,
            "title": "Grace runs home with the key, and the door stays closed",
            "chips": ["`finally { lock.unlock(); }`", "The key goes back each time", "An exception skips `unlock()`"],
            "callout": ["next", "Rule", "Call `lock()` directly before `try`, and `unlock()` first in `finally`."],
            "show": ["room", "peter", "key"],
            "set": {"room": {"closed": True, "keeper": True}, "key": {"keys": [""]}},
            "beats": [
                {"say": "One evening, a lamp breaks while Grace works in the room. In the code, that is an exception.",
                 "mark": ["room"],
                 "notes": [["left", "an exception in the locked code", "danger"]]},
                {"say": "Grace runs home, and the key is still in her pocket. The room is empty, and the door is closed.",
                 "mark": ["key"], "set": {"room": {"keeper": False}},
                 "notes": [["right", "lock held: true", "danger"]]},
                {"say": "Each later reader waits without end. The old door always took its key back, and the new one does not.",
                 "mark": ["peter"], "move": [[P1, "req", 0]],
                 "notes": [["low", "nobody can release it now", "danger"]]},
                {"say": "So Grace makes a rule. The key always goes back on its hook: that is `finally`.",
                 "voice": "So Grace makes a rule. The key always goes back on its hook: that is finally.",
                 "mark": ["key"], "set": {"key": {"keys": ["*"]}, "room": {"closed": False}}, "move": [[KEY, "mine", 0, "back"]],
                 "notes": [["left", "finally { lock.unlock(); }", "mint"], ["right", "lock held: false", "mint"], ["low", "the next reader gets the key", "mint"]]},
                {"say": "The door opens again. But in front of it, the readers now wait for a cart.",
                 "mark": ["room"]},
            ],
        },
        {   # chapter 3, part 3: one cart, two reasons to wait, two benches
            "part": 2,
            "title": "A bench for each reason to wait, and the bell wakes one person",
            "chips": ["`lock.newCondition()`", "One signal, the correct thread", "One bench wakes everybody"],
            "show": ["cart", "ba", "bb", "key"],
            "set": {"bb": {"people": []}, "ba": {"people": ["idle", "idle", "idle"], "name": "One bench for all"}},
            "beats": [
                {"say": "The cart has room for one book. Some readers bring a book, and some readers want one.",
                 "mark": ["cart"], "set": {"cart": {"books": 1}, "bb": {"name": "Empty bench"}}},
                {"say": "They sit on one bench. Each bell wakes all of them, and most sit down again.",
                 "mark": ["ba"], "move": [[B1, "ping", 1500], [B1, "ping", 1900], [B1, "ping", 2300]],
                 "notes": [["left", "one condition, signalAll()", "plain"]]},
                {"say": "In the test, 42,360 wake-ups or more were for nothing.",
                 "voice": "In the test, more than forty-two thousand wake-ups were for nothing.",
                 "mark": ["ba"],
                 "notes": [["low", "42,360 to 82,026 wasted wake-ups", "danger"]]},
                {"say": "So Grace puts a second bench there. One is for readers who wait for room, and one for readers who wait for a book.",
                 "mark": ["ba", "bb"], "set": {"ba": {"people": ["idle", "idle"], "name": "Bench for room"}, "bb": {"people": ["idle", "idle"], "name": "Bench for a book"}},
                 "notes": [["left", "notFull", "mint"], ["right", "notEmpty", "mint"]]},
                {"say": "Each bench is a `Condition`, and one small bell wakes one correct reader. But the line for the room is long.",
                 "voice": "Each bench is a condition, and one small bell wakes one correct reader. But the line for the room is long.",
                 "mark": ["bb"], "move": [[B2, "ping", 1800]],
                 "notes": [["low", "27 to 35 wasted wake-ups", "mint"]]},
            ],
        },
        {   # chapter 4, part 4: eight students read together
            "part": 3,
            "title": "Eight students read together, and Grace still works alone",
            "chips": ["`ReentrantReadWriteLock`", "Readers share, a writer is alone", "Slower for a very short read"],
            "show": ["room", "peter", "grace", "key", "clock"],
            "set": {"room": {"readers": 1}, "key": {"keys": [""]}},
            "beats": [
                {"say": "Eight students want the room, and each one takes the key alone: 2,642 ms.",
                 "voice": "Eight students want the room, and each one takes the key alone: more than two and a half seconds.",
                 "mark": ["room"], "move": [[P1, "req", 2000]],
                 "notes": [["left", "one key for each reader: 2,642 ms", "danger"]]},
                {"say": "But a reader changes nothing. So all eight read together, in 339 ms.",
                 "voice": "But a reader changes nothing. So all eight read together, in about one third of a second.",
                 "mark": ["room"], "set": {"room": {"readers": 8}}, "remove": ["peter"],
                 "notes": [["left", "a read lock: 339 ms", "mint"]]},
                {"say": "That is the read lock. Grace needs the room alone to move the books: that is the write lock.",
                 "mark": ["grace"],
                 "notes": [["right", "readLock() and writeLock()", "sand"]]},
                {"say": "For a very short read, the door costs more than the read: 25 to 30 times fewer reads.",
                 "voice": "For a very short read, the door costs more than the read: at least twenty-five times fewer reads.",
                 "mark": ["room"],
                 "notes": [["low", "one field: 25 to 30 times fewer reads", "danger"]]},
                {"say": "Peter is one of the eight. Then he finds that a page is missing.",
                 "mark": ["room"]},
            ],
        },
        {   # chapter 5, part 5: the fix that fails: Peter waits for Peter
            "part": 4,
            "title": "Peter waits for an empty room, and he is the one who sits in it",
            "chips": ["`writeLock().lock()`", "It waits until no reader is in", "The thread waits for itself"],
            "callout": ["warn", "Rule", "Release the read lock before you ask for the write lock."],
            "show": ["room", "grace", "key", "clock"],
            "set": {"room": {"readers": 8}, "key": {"keys": [""]}, "grace": {"name": "Grace"}},
            "beats": [
                {"say": "Peter has the page. To put it in, he needs the room alone, so he asks for the write lock.",
                 "mark": ["room"],
                 "notes": [["left", "Peter has the read lock", "plain"], ["right", "Peter wants the write lock", "plain"]]},
                {"say": "He stays at the table, and he waits until the room is empty. Seven others leave.",
                 "mark": ["room"], "set": {"room": {"readers": 1, "closed": True}}},
                {"say": "One reader is still in the room: Peter. He waits for Peter, and the JVM reports no deadlock.",
                 "voice": "One reader is still in the room: Peter. He waits for Peter, and no tool reports a deadlock.",
                 "mark": ["room"],
                 "notes": [["low", "tryLock for 1 second: false", "danger"]]},
                {"say": "So Peter must leave the room first. Then he comes in alone, and he looks for the page again.",
                 "mark": ["peter"], "add": ["peter"], "set": {"room": {"readers": 0, "closed": False}}, "move": [[P1, "req", 2200]],
                 "notes": [["left", "1. release the read lock", "mint"], ["right", "2. take the write lock", "mint"], ["low", "3. read again", "mint"]]},
                {"say": "A second student can bring the page first. And what if Peter needs only one fast look?",
                 "mark": ["peter"]},
            ],
        },
        {   # chapter 6, part 6: a look with no key, the number on the door, and the morning of the exam
            "part": 5,
            "title": "Peter looks with no key, and checks the number on the door",
            "chips": ["`lock.validate(stamp)`", "Read with no lock, then check", "A copy is used too early"],
            "show": ["room", "peter", "grace", "key", "clock"],
            "set": {"room": {"sign": "7"}},
            "beats": [
                {"say": "Grace puts a number on the door, and she changes it each time that she works.",
                 "mark": ["grace"], "set": {"room": {"sign": "1"}},
                 "notes": [["right", "the number is the stamp", "sand"]]},
                {"say": "Peter reads the number, two lines of a page, and the number again. He takes no key.",
                 "mark": ["peter"], "move": [[P1, "back", 600, "back"], [P1, "back", 2200, "back"], [P1, "back", 3800, "back"]],
                 "notes": [["left", "tryOptimisticRead()", "plain"]]},
                {"say": "If the number is different, Grace was there. So he reads again, with the key.",
                 "mark": ["room"], "set": {"room": {"sign": "2"}},
                 "notes": [["left", "validate(stamp): false", "danger"]]},
                {"say": "That is a `StampedLock`. In one run, it caught 38,667 wrong pairs, and 0 passed.",
                 "voice": "That is a stamped lock. In one run, it caught more than thirty-eight thousand wrong pairs, and none passed.",
                 "mark": ["room"],
                 "notes": [["low", "38,667 torn pairs caught, 0 passed", "mint"]]},
                {"say": "On the morning of the exam, the key is on its hook. In your code, does each `lock()` have its `unlock()` in `finally`?",
                 "voice": "On the morning of the exam, the key is on its hook. In your code, does each lock have its unlock in finally?",
                 "mark": ["key"], "set": {"room": {"readers": 8, "sign": "2"}}, "remove": ["peter"],
                 "notes": [["left", "the readers share the room", "mint"]]},
            ],
        },
    ],
}
