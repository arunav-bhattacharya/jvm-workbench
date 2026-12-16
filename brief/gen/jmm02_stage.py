"""The stage of lesson jmm-02: one story in five chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/jmm02.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       the children's ward of your hospital, in the evening, when the day nurse goes home.
  The people      Wendy, the day nurse, and Victor, the night nurse. Later Jill, a student, helps him. You lead the ward.
  The stake       a child with a fever needs a new dose, and Victor must not give the old one.
  The search      Wendy wrote first, and Victor read later. So why does he read the old dose?
  The first fix   a lock for each nurse. Each one locks with care, but each one has a cabinet of their own.
  The turn        one cabinet for the two: she locks it, and he opens the same one. That is a link, and it carries all that she wrote before.
  The return      the next evening, Wendy rings the bell, Victor reads the new dose, and the child sleeps. Where is the link in your code?

What each object is in code: the two nurses are threads, the dose is a plain field, the cabinet is a lock, the lamp on it is a `volatile`
field, Jill is a thread that Victor starts and joins, her 20 rooms are the 20 shops of the demo, and the bell is a `CountDownLatch`.
Each number in the text below is a number of the lesson text.

How code is said: `start()` is "start", `join()` is "join", `sleep` is "sleep", `volatile` is "volatile", `CountDownLatch` is "countdown
latch", ms is "milliseconds".

The link between the two nurses is in the middle: first nothing but the bed, then the cabinet, then the bell.
"""

# "write" is a note with the data, "ping" is a look, "mine" is the take of a lock, "kill" is a look that gives nothing

WENDY = {"shirt": "purple", "skin": "light", "hair": "#a5632f", "bun": True, "face": "right"}
VICTOR = {"shirt": "blue", "skin": "deep", "hair": "#1f1a17", "face": "left"}
JILL = {"shirt": "green", "skin": "mid", "hair": "#3b2a20", "bun": True, "face": "left"}

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric hospital ward in the evening. A day nurse and a night nurse stand at the two sides of a steel cabinet. "
           "A child lies in a bed.",
    "legend": [["a note", "write"], ["the key", "mine"], ["a look", "ping"], ["a look that gives nothing", "kill"]],
    "view": {"wide": [-350, -190, 700, 404], "phone": [-170, -214, 340, 424]},
    "slots": {
        "left": {"wide": [-196, -170], "phone": [0, -196]},
        "right": {"wide": [196, -170], "phone": [0, -165]},
        "low": {"wide": [0, 190], "phone": [0, 192]},
    },
    "things": {
        "wendy": {"kind": "Nurse", "at": [-13, 0], "phone": [-8, 0], "name": "Wendy", "opts": dict(WENDY, note="new")},
        "victor": {"kind": "Nurse", "at": [13, 0], "phone": [8, 0], "name": "Victor", "opts": dict(VICTOR, note="old")},
        # the two nurses of chapter 2: in the phone drawing they stand farther from the two cabinets
        "wendy2": {"kind": "Nurse", "at": [-13, 0], "phone": [-10, 0], "name": "Wendy", "opts": dict(WENDY, note="new")},
        "victor2": {"kind": "Nurse", "at": [13, 0], "phone": [10, 0], "name": "Victor", "opts": dict(VICTOR, note="old")},
        "bed0": {"kind": "SickBed", "at": [0, 0], "phone": [0, 0], "name": "Child"},
        "cab": {"kind": "DrugCabinet", "at": [0, 0], "phone": [0, 0], "name": "Cabinet"},
        "own": {"kind": "DrugCabinet", "at": [-4, 0], "phone": [-4, 0], "name": "Her cabinet"},
        "his": {"kind": "DrugCabinet", "at": [4, 0], "phone": [4, 0], "name": "His cabinet"},
        "bed": {"kind": "SickBed", "at": [0, -12], "phone": [3, -10], "name": "Child"},
        "rooms": {"kind": "FrontDoor", "at": [-13, 0], "phone": [-8, 0], "name": "20 rooms", "opts": {"open": True}},
        "jill": {"kind": "Nurse", "at": [0, 0], "phone": [0, 0], "name": "Jill", "opts": JILL},
        "bell": {"kind": "Bell", "at": [0, 0], "phone": [0, 0], "name": "Bell"},
    },
    "links": {
        "wv": ["wendy", "bed0", {"variant": "dashed"}], "vb": ["victor", "bed0", {"variant": "dashed"}],
        "wo": ["wendy2", "own"], "vh": ["victor2", "his"], "wd": ["wendy2", "cab"], "vd": ["victor2", "cab"],
        "wc": ["wendy", "cab"], "vc": ["victor", "cab"],
        "vj": ["victor", "jill"], "jr": ["jill", "rooms"],
        "wl": ["wendy", "bell"], "lv": ["bell", "victor"],
    },
    "steps": [
        {   # chapter 1, part 1: the order on the clock is no promise
            "part": 0,
            "title": "Wendy wrote first, and Victor still reads the old dose",
            "chips": ["`balance = 12_000;`", "The read needs a link to the write", "A later read, with no link"],
            "callout": ["warn", "Rule", "For each shared field, name the link between the write and the read."],
            "show": ["wendy", "victor", "bed0"],
            "set": {"bed0": {"bad": True}},
            "beats": [
                {"say": "It is evening in the children's ward. Wendy, the day nurse, goes home, and Victor comes for the night.",
                 "mark": ["wendy", "victor"], "set": {"wendy": {"note": ""}, "victor": {"note": ""}}},
                {"say": "A child has a fever, so Wendy writes a new dose on her sheet. Later, Victor reads the old dose on his sheet.",
                 "mark": ["victor"], "set": {"wendy": {"note": "new"}, "victor": {"note": "old"}}, "move": [["wv", "write", 2200], ["vb", "kill", 5400]],
                 "notes": [["low", "a full second later: still the old value", "danger"]]},
                {"say": "Her write came first. But the two never met, and the clock gives no promise.",
                 "mark": ["wendy"]},
                {"say": "In the code, the nurses are threads, and the dose is a plain field. A read needs a link to the write: happens-before.",
                 "mark": ["wendy", "victor"],
                 "notes": [["low", "no link: a data race", "danger"]]},
                {"say": "So you want a link. Is a lock sufficient?", "mark": ["bed0"]},
            ],
        },
        {   # chapter 2, part 2: the same lock. The first fix that fails
            "part": 1,
            "title": "Two nurses lock with care, and each one has a cabinet",
            "chips": ["`synchronized (LEDGER_LOCK)`", "The same lock links two threads", "A lock on a new object"],
            "show": ["wendy2", "victor2", "own", "his"],
            "beats": [
                {"say": "You buy steel cabinets with a lock. Wendy puts her sheet into her cabinet, and she locks it.",
                 "mark": ["own"], "set": {"wendy2": {"note": ""}}, "move": [["wo", "write", 2600], ["wo", "mine", 4600]]},
                {"say": "Victor is careful too. He opens his own cabinet with his own key, and finds nothing new.",
                 "mark": ["his"], "set": {"his": {"open": True}}, "move": [["vh", "mine", 1200], ["vh", "kill", 3600, "back"]],
                 "notes": [["low", "a lock of its own: still running after 3 s", "danger"]]},
                {"say": "Two locks, and no link. So you sell his cabinet, and the two nurses use one.",
                 "mark": ["cab"], "remove": ["own", "his"], "add": ["cab", "bed"], "set": {"bed": {"bad": True}}},
                {"say": "Wendy locks it, and Victor opens the same one. Now he reads the new dose.",
                 "mark": ["cab"], "set": {"cab": {"open": True, "sheets": 1}, "victor2": {"note": "new"}}, "move": [["wd", "mine", 300], ["vd", "mine", 2000]],
                 "notes": [["low", "the same lock: the reader saw the write", "mint"]]},
                {"say": "In the code, she releases the lock, and he acquires it. But the night is long, and Victor needs help.", "mark": ["cab"]},
            ],
        },
        {   # chapter 3, part 3: start, join and sleep
            "part": 2,
            "title": "A long coffee is no meeting with Jill",
            "chips": ["`worker.join();`", "All that the worker wrote is visible", "`Thread.sleep(50)` links nothing"],
            "show": ["victor", "jill", "rooms"],
            "set": {"victor": {"note": ""}},
            "beats": [
                {"say": "Victor gives Jill, a student, a list with 20 rooms. She must count the pills in all of them.",
                 "voice": "Victor gives Jill, a student, a list with twenty rooms. She must count the pills in all of them.",
                 "mark": ["jill"], "move": [["vj", "write", 800], ["jr", "ping", 3600]]},
                {"say": "All that he wrote on the list before she left, she knows. That is the rule of `start()`.",
                 "voice": "All that he wrote on the list before she left, she knows. That is the rule of start.",
                 "mark": ["jill"],
                 "notes": [["left", "start(): the writes before it", "mint"]]},
                {"say": "Then he drinks a coffee, and looks for the total. It is zero.",
                 "mark": ["victor"], "set": {"victor": {"note": "0"}}, "move": [["vj", "kill", 2200]],
                 "notes": [["low", "after sleep(50): total = 0", "danger"]]},
                {"say": "A longer coffee gives the correct total, but no promise. A coffee links nobody.",
                 "mark": ["victor"]},
                {"say": "So he waits until Jill stands in front of him with her list: that is `join()`. But what about the many sheets of Wendy?",
                 "voice": "So he waits until Jill stands in front of him with her list: that is join. But what about the many sheets of Wendy?",
                 "mark": ["jill"], "set": {"jill": {"note": "full"}, "victor": {"note": "full"}}, "move": [["vj", "write", 1800, "back"]],
                 "notes": [["low", "join(): total = 2,000,000", "mint"]]},
            ],
        },
        {   # chapter 4, part 4: one link carries each write before it
            "part": 3,
            "title": "The lamp comes last, and it covers all the sheets",
            "chips": ["`rates = ...; ready = true;`", "One flag covers the plain writes", "The flag first, the data after it"],
            "show": ["wendy", "cab", "victor", "bed"],
            "set": {"cab": {"open": True, "sheets": 0}, "victor": {"note": ""}, "wendy": {"note": ""}},
            "beats": [
                {"say": "You put a lamp on the cabinet. In the code, the lamp is a `volatile` flag, and the sheets are plain fields.",
                 "voice": "You put a lamp on the cabinet. In the code, the lamp is a volatile flag, and the sheets are plain fields.",
                 "mark": ["cab"]},
                {"say": "Wendy puts in all her sheets, and then she turns on the lamp. When Victor sees the light, each sheet is there.",
                 "mark": ["cab"], "set": {"cab": {"sheets": 3, "lamp": "on"}, "victor": {"note": "new"}}, "move": [["wc", "write", 300], ["wc", "write", 900], ["wc", "write", 1500], ["vc", "ping", 4600]],
                 "notes": [["low", "the data first: 0 empty reads of 200,000", "mint"]]},
                {"say": "One evening, she is in a hurry. She turns on the lamp first, and Victor opens an empty cabinet.",
                 "mark": ["cab"], "set": {"cab": {"sheets": 0}, "victor": {"note": ""}, "bed": {"bad": True}}, "move": [["vc", "kill", 4200]],
                 "notes": [["low", "the flag first: 440 empty reads of 200,000", "danger"]]},
                {"say": "The next evening, the same mistake does no harm. That is the worst part: nobody sees it.",
                 "mark": ["wendy"], "set": {"cab": {"sheets": 3}, "victor": {"note": "new"}, "bed": {"bad": False}},
                 "notes": [["right", "a later run: 0 of 200,000", "plain"]]},
                {"say": "And all night, Victor only stares at a lamp.", "mark": ["victor"]},
            ],
        },
        {   # chapter 5, part 5: java.util.concurrent, and the return
            "part": 4,
            "title": "The bell wakes Victor, and the new dose is there",
            "chips": ["`countDown()` and `await()`", "A release and an acquire, ready", "A change after the release"],
            "show": ["wendy", "bell", "victor", "bed"],
            "set": {"wendy": {"note": "new"}, "victor": {"note": ""}, "bed": {"bad": True}},
            "beats": [
                {"say": "A man who stares helps no child. So you replace the lamp with a bell.",
                 "mark": ["victor"],
                 "notes": [["right", "while (!done) { }: one full core", "danger"]]},
                {"say": "Now Victor can rest. In the code, the bell is a countdown latch, and his thread sleeps.",
                 "mark": ["victor"], "set": {"victor": {"sleep": True}},
                 "notes": [["right", "done.await(): no core in use", "mint"]]},
                {"say": "Java has more of these ready links: a queue, an executor, a future. Each one names its two sides.",
                 "mark": ["bell"]},
                {"say": "The next evening, Wendy writes the new dose, and only then she rings. Victor wakes up, reads it, and the child sleeps.",
                 "mark": ["bell"], "set": {"bell": {"ringing": True}, "victor": {"sleep": False, "note": "new"}, "bed": {"bad": False}}, "move": [["wl", "write", 2400], ["lv", "write", 4200]],
                 "notes": [["low", "write, countDown(), await(), read", "mint"]]},
                {"say": "In your code, two threads share a field. Can you name the link between them?", "mark": ["wendy", "victor"]},
            ],
        },
    ],
}
