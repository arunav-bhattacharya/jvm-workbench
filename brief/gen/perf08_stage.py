"""The stage of lesson perf-08: one story in seven chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/perf-08.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       your pancake house, on a morning when no food comes out.
  The people      Nellie, who takes the orders, and Hal, the cook with the order book in his hand.
  The stake       the room is full of hungry children. Whom do you send home?
  The search      all people stand still, and each one says: it is not me.
  The first fix   you want to close the house and open it again. Then the same thing comes back tomorrow.
  The turn        a photo, and one question: who has the book? The line is not the problem. Hal has it, and he waits for the milk.
  The return      pancakes come out, and nobody went home. Do you take the dump before the restart?

What each object is in code: a photo is a thread dump, a person is a thread, the order book is a lock, the milk is the answer of the document store,
and the children in the garden are virtual threads.
Each number in the text below is a number of the lesson text.

Hal is in the middle, between Nellie and the hungry room. The milk is at the upper right, and the thing of the chapter is in front.
"""

# "req" is a look or a question, "back" is a plate of pancakes, "kill" is a person who must wait, "write" is an entry in the book

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric pancake house. A cook with a striped cap stands behind a hot plate with a pan. A waitress, a group of hungry children and a milk van are around him.",
    "legend": [["a look", "req"], ["a plate of pancakes", "back"], ["a person who waits", "kill"], ["an entry", "write"]],
    "view": {"wide": [-350, -206, 700, 424], "phone": [-170, -220, 340, 442]},
    "slots": {
        "left": {"wide": [-190, -186], "phone": [0, -202]},
        "right": {"wide": [190, -186], "phone": [0, -171]},
        "low": {"wide": [0, 196], "phone": [0, 206]},
    },
    "things": {
        "nellie": {"kind": "Visitor", "at": [-13, 0], "phone": [-8, 0], "name": "Nellie", "tag": "over", "opts": {"shirt": "yellow", "skin": "light", "hair": "#8a4b2a", "bun": True, "face": "right"}},
        "hal": {"kind": "PancakeCook", "at": [0, 0], "phone": [0, 0], "name": "Hal", "opts": {"stack": 0, "book": True, "skin": "deep", "hair": "#2a211b"}},
        "room": {"kind": "Crowd", "at": [13, 0], "phone": [8, 0], "name": "Hungry room", "opts": {"people": 5}},
        "milk": {"kind": "Van", "at": [0, 13], "phone": [0, 8], "name": "Milk van", "tag": "over"},
        "photo": {"kind": "OldCamera", "at": [0, -13], "phone": [0, -8], "name": "Camera"},
        "pot": {"kind": "Burner", "at": [0, -13], "phone": [0, -8], "name": "Pot"},
        "queue": {"kind": "Crowd", "at": [0, -13], "phone": [0, -8], "name": "Waiters", "opts": {"people": 4, "from": 3}},
        "book": {"kind": "LogBook", "at": [0, -13], "phone": [0, -8], "name": "Order book", "opts": {"lines": 3}},
        "pair": {"kind": "Crowd", "at": [0, -13], "phone": [0, -8], "name": "Two boys", "opts": {"people": 2, "from": 2}},
        "three": {"kind": "Form", "at": [0, -13], "phone": [0, -8], "name": "Three photos", "opts": {"rows": [{}, {}, {}]}},
        "garden": {"kind": "Crowd", "at": [0, -13], "phone": [0, -8], "name": "Garden", "opts": {"people": 8}},
    },
    "links": {
        "nh": ["nellie", "hal"],
        "hr": ["hal", "room"],
        "mh": ["milk", "hal", {"variant": "dashed"}],
        "ph": ["photo", "hal", {"variant": "dashed"}],
        "oh": ["pot", "hal", {"variant": "dashed"}],
        "qh": ["queue", "hal"],
        "bh": ["book", "hal"],
        "rh": ["pair", "hal", {"variant": "dashed"}],
        "fh": ["three", "hal", {"variant": "dashed"}],
        "gh": ["garden", "hal", {"variant": "dashed"}],
    },
    "steps": [
        {   # chapter 1, part 1: a dump has all threads at one moment. The stake
            "part": 0,
            "title": "Before you send all people home, take a photo",
            "chips": ["`jcmd <pid> Thread.print -l`", "A restart throws the cause away", "Name, state, your line, the lock"],
            "show": ["nellie", "hal", "room", "milk", "photo"],
            "beats": [
                {"say": "No pancake comes out this morning, and the room is full of hungry children. All people stand still.",
                 "mark": ["room"], "move": [["hr", "kill", 700, "back"]]},
                {"say": "You want to send them home, and open again in an hour. Then the same thing comes back tomorrow.",
                 "mark": ["nellie"]},
                {"say": "So first, you take a photo through the door. It shows each person at one moment.",
                 "mark": ["photo"], "set": {"photo": {"flash": True}}, "move": [["ph", "req", 900]]},
                {"say": "In the code, the photo is a thread dump. The service stops only for the blink of an eye.",
                 "mark": ["photo"],
                 "notes": [["left", "38 threads: 5 to 19 ms", "plain"]]},
                {"say": "On the photo, two cooks look busy. Are they?",
                 "mark": ["hal"]},
            ],
        },
        {   # chapter 2, part 2: RUNNABLE does not mean busy
            "part": 1,
            "title": "Two cooks look busy, and only one of them works",
            "chips": ["`RUNNABLE` in the dump", "The word does not mean busy", "Compare the time in two dumps"],
            "show": ["nellie", "hal", "room", "milk", "pot"],
            "beats": [
                {"say": "At the stove, a boy stirs a pot that nobody ordered. Hal stands with the order book, and looks awake too.",
                 "mark": ["pot", "hal"]},
                {"say": "A photo cannot show who moves. So you take a second one, and compare.",
                 "mark": ["nellie"], "move": [["nh", "req", 600]]},
                {"say": "The boy's spoon is in a new place. Hal did not move a finger.",
                 "mark": ["hal"],
                 "notes": [["left", "index-rebuild: cpu 1381 to 6100 ms", "sand"], ["right", "catalog-refresh: 0 ms of work", "danger"]]},
                {"say": "In the code, both threads say that they can run. The first burns a processor, and the second waits for the network.",
                 "mark": ["pot"]},
                {"say": "The boy is a waste, but he stops nobody. Who does?",
                 "mark": ["room"]},
            ],
        },
        {   # chapter 3, part 3: follow the lock to its owner
            "part": 2,
            "title": "Four waiters want the book, and Hal has it",
            "chips": ["`- waiting to lock <0x...>`", "Search the same address", "One thread says: locked"],
            "callout": ["next", "Rule", "Follow the lock to the one who holds it."],
            "show": ["nellie", "hal", "room", "milk", "queue"],
            "beats": [
                {"say": "Four waiters stand in a line, and they are the first that you see. You nearly shout at them.",
                 "mark": ["queue"], "move": [["qh", "kill", 900, "back"]]},
                {"say": "But ask them what they want. All four want the same book.",
                 "mark": ["queue"], "move": [["qh", "req", 700]],
                 "notes": [["left", "4 threads: BLOCKED", "danger"]]},
                {"say": "In the code, the book is a lock with an address. Search the dump for the one thread that has it.",
                 "mark": ["hal"],
                 "notes": [["right", "locked: catalog-refresh", "sand"]]},
                {"say": "It is Hal. He took the book, and then he asked the van for milk.",
                 "mark": ["hal", "milk"], "move": [["mh", "kill", 1400]]},
                {"say": "The van does not answer. So one man waits for the milk, and the full house waits for him.",
                 "mark": ["milk"]},
            ],
        },
        {   # chapter 4, part 4: repair the owner: no slow call inside a lock
            "part": 3,
            "title": "Hal asks for the milk first, and takes the book later",
            "chips": ["`synchronized (catalog) {`", "Ask the store before the lock", "Give each call a time limit"],
            "show": ["nellie", "hal", "room", "milk", "book"],
            "set": {"hal": {"book": False}},
            "beats": [
                {"say": "Hal puts the book back on its table. He asks for the milk with empty hands.",
                 "mark": ["book"]},
                {"say": "The van is as slow as before. But now only Hal waits for it, and the waiters write.",
                 "mark": ["milk"], "set": {"hal": {"stack": 3}}, "move": [["bh", "write", 500], ["hr", "back", 1700]],
                 "notes": [["left", "call inside the lock: 0 reports", "danger"], ["right", "call outside the lock: 240 reports", "mint"]]},
                {"say": "In the code, the slow call goes out of the lock. Only the short step with the result stays in.",
                 "mark": ["book"]},
                {"say": "And he does not wait for the van until the evening. After two seconds, he takes the milk of yesterday.",
                 "mark": ["hal"]},
                {"say": "The first plates come out. Then two boys at the table start to shout.",
                 "mark": ["room"]},
            ],
        },
        {   # chapter 5, part 5: a deadlock is a circle, and the JVM finds it
            "part": 4,
            "title": "Two boys hold what the other one wants",
            "chips": ["`Found one Java-level deadlock`", "Each has one, and wants two", "The same order for all"],
            "show": ["nellie", "hal", "room", "milk", "pair"],
            "set": {"hal": {"book": False, "stack": 3}},
            "beats": [
                {"say": "The first boy has the syrup, and wants the fork. The second one has the fork, and wants the syrup.",
                 "mark": ["pair"], "move": [["rh", "kill", 900, "back"]]},
                {"say": "No photo helps here, and no patience. They can sit there until they are old.",
                 "mark": ["pair"]},
                {"say": "In the code, this is a deadlock. The JVM finds the circle for you, at the end of the dump.",
                 "mark": ["pair"],
                 "notes": [["left", "merge-A wants the lock of merge-B", "danger"], ["right", "merge-B wants the lock of merge-A", "danger"]]},
                {"say": "Nellie makes a rule: first the syrup, then the fork, for each child. Then the second boy waits with empty hands.",
                 "mark": ["nellie"]},
                {"say": "How do you know who is stuck, and who only rests?",
                 "mark": ["nellie"]},
            ],
        },
        {   # chapter 6, part 6: three dumps: stuck, hot, or idle
            "part": 5,
            "title": "Three photos, and one word for each person",
            "chips": ["`for i in 1 2 3; do jcmd ...`", "Same line in all three: stuck", "No line of yours: idle"],
            "show": ["nellie", "hal", "room", "milk", "three"],
            "set": {"hal": {"book": False, "stack": 5}},
            "beats": [
                {"say": "You take three photos, some seconds apart, and put them side by side.",
                 "mark": ["three"], "move": [["fh", "req", 600]]},
                {"say": "Same place and no work: stuck. New work each time: hot, as the boy with the pot.",
                 "mark": ["three"], "set": {"three": {"rows": [{"mark": "bad"}, {"mark": "bad"}, {}]}}},
                {"say": "A girl sits next to the door, with nothing to do. Do not wake her, she waits for the next order.",
                 "mark": ["three"], "set": {"three": {"rows": [{"mark": "bad"}, {"mark": "bad"}, {"mark": "ok"}]}},
                 "notes": [["left", "idle: LinkedBlockingQueue.take", "mint"]]},
                {"say": "In the code, look for a line of your own. No code of yours means no work of yours.",
                 "mark": ["three"]},
                {"say": "Only the garden is left, and it is not on any photo.",
                 "mark": ["milk"]},
            ],
        },
        {   # chapter 7, part 7: virtual threads: a different command, and a count. The return
            "part": 6,
            "title": "The garden is full of children, so you count them",
            "chips": ["`jcmd <pid> Thread.dump_to_file`", "Virtual threads need this one", "Nobody reads it, so count"],
            "show": ["nellie", "hal", "room", "milk", "garden"],
            "set": {"hal": {"book": False, "stack": 7, "steam": True}},
            "beats": [
                {"say": "Through the back door you see the garden, and it is full. You cannot read so many faces.",
                 "mark": ["garden"]},
                {"say": "So you only count them: how many stand at which door?",
                 "mark": ["garden"], "move": [["gh", "req", 700, "back"]],
                 "notes": [["left", "line 62: 10000 threads", "danger"], ["right", "line 65: 200 threads", "plain"]]},
                {"say": "In the code, these are virtual threads. The usual dump does not show them, and a second command does.",
                 "mark": ["garden"]},
                {"say": "Hal opens that door, and the plates go out. Nobody went home today.",
                 "mark": ["hal"], "move": [["hr", "back", 500]]},
                {"say": "Do you take the photo before the restart, or after it?",
                 "mark": ["nellie"]},
            ],
        },
    ],
}
