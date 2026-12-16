"""The stage of lesson vt-04: one story in six chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/vt04.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       your small animal clinic on a Sunday, with one doctor.
  The people      Hazel, the animal doctor, and Milo, her assistant. A cat waits for a blood result, and a dog has a hurt paw.
  The stake       the dog needs only a short visit against the pain, and Hazel cannot come.
  The search      Hazel may leave a pet that only waits. So what holds her in the room of the cat?
  The first fix   the tag of the room moves from Hazel's coat to the collar of the cat. It helps, and a telephone call holds her again.
  The turn        a log that writes down each time that something held her, with the reason. Then the causes go one by one.
  The return      long operations go to the pet hospital, Hazel is free, and the dog runs home. What holds the carrier in your code?

What each object is in code: Hazel is the carrier, a pet is a virtual thread, the tag is the monitor of `synchronized`, the telephone call
is a frame of the JVM or of native code, the log is JFR, the scales are a `ThreadLocal`, and the hospital is a pool of platform threads.
Each number in the text below is a number of the lesson text.

How code is said: `synchronized` is "synchronized", `ThreadLocal` is "thread local", JFR is "J F R", JDK is "J D K".

Hazel is in the middle, between the cat and the dog. The thing that holds her, or helps her, is at the upper right.
"""

# "req" is a visit, "ping" is a call for help, "kill" is the thing that holds Hazel, "write" is a line in the log or a result

HAZEL = {"shirt": "blue", "skin": "light", "hair": "#a5632f", "bun": True, "face": "left"}
MILO = {"shirt": "orange", "skin": "deep", "hair": "#2a211b", "face": "right"}

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric animal clinic. A doctor in a white coat stands in the middle. A cat sits on a table, and a dog with a hurt paw "
           "waits on a cushion. An assistant stands in front.",
    "legend": [["a visit", "req"], ["a call for help", "ping"], ["what holds Hazel", "kill"], ["a result or a line", "write"]],
    "view": {"wide": [-350, -206, 700, 424], "phone": [-170, -220, 340, 442]},
    "slots": {
        "left": {"wide": [-196, -186], "phone": [0, -202]},
        "right": {"wide": [196, -186], "phone": [0, -171]},
        "low": {"wide": [0, 196], "phone": [0, 206]},
    },
    "things": {
        "cat": {"kind": "VetTable", "at": [-13, 0], "phone": [-9, 1], "name": "Cat", "tag": "over"},
        "hazel": {"kind": "Vet", "at": [0, 0], "phone": [0, 0], "name": "Hazel", "opts": HAZEL},
        "dog": {"kind": "Pet", "at": [13, 0], "phone": [8, 0], "name": "Dog", "opts": {"hurt": True}},
        "milo": {"kind": "Person", "at": [0, -13], "phone": [1, -9], "name": "Milo", "opts": MILO},
        "lab": {"kind": "PostBox", "at": [0, 13], "phone": [0, 8], "name": "Blood results", "tag": "over"},
        "phone": {"kind": "Telephone", "at": [0, 13], "phone": [0, 8], "name": "Outside call", "opts": {"state": "ring"}},
        "log": {"kind": "WallBoard", "at": [0, 13], "phone": [-1, 9], "name": "Log", "tag": "over", "opts": {"rows": ["how long", "why", "where"]}},
        "scales": {"kind": "Scales", "at": [0, 13], "phone": [0, 8], "name": "Scales", "tag": "over"},
        "hospital": {"kind": "DoctorHouse", "at": [0, 13], "phone": [0, 8], "name": "Pet hospital", "tag": "over"},
    },
    "links": {
        "hc": ["hazel", "cat"], "hd": ["hazel", "dog"],
        "lh": ["lab", "hazel", {"variant": "dashed"}],
        "ph": ["phone", "hazel"],
        "gh": ["hazel", "log"],
        "sh": ["scales", "hazel", {"variant": "dashed"}],
        "oh": ["hazel", "hospital"],
        "mh": ["milo", "hazel", {"variant": "dashed"}],
    },
    "steps": [
        {   # chapter 1, part 1: synchronized pins on JDK 21. The first fix
            "part": 0,
            "title": "Hazel's coat has the tag, so she stays with a cat that waits",
            "chips": ["`public synchronized ... rate()`", "Up to JDK 23, the carrier stays", "The other threads wait too"],
            "show": ["cat", "hazel", "dog", "milo", "lab"],
            "beats": [
                {"say": "It is Sunday, and Hazel is alone in your animal clinic. Her rule: when a pet only waits, she takes the next one.",
                 "mark": ["hazel"], "move": [["hc", "req", 4200]]},
                {"say": "The cat waits for a blood result. But the tag of the room hangs on Hazel's coat, and with the tag, nobody can leave.",
                 "mark": ["cat"], "set": {"hazel": {"tag": True}}},
                {"say": "So she stands there. A dog with a hurt paw cries in front of the door.",
                 "mark": ["dog"], "move": [["hd", "ping", 1800, "back"]],
                 "notes": [["left", "JDK 21: 337 ms between two ticks", "danger"]]},
                {"say": "In the code, Hazel is the carrier, and the tag is the monitor of `synchronized`. She is pinned.",
                 "voice": "In the code, Hazel is the carrier, and the tag is the monitor of synchronized. She is pinned.",
                 "mark": ["hazel"]},
                {"say": "Milo hangs the tag on the cat's collar.", "mark": ["milo"], "set": {"hazel": {"tag": False}, "cat": {"tag": True}},
                 "notes": [["right", "JDK 25: 60 ms", "mint"]]},
            ],
        },
        {   # chapter 2, part 2: what still pins
            "part": 1,
            "title": "The tag is gone, and a telephone call holds her again",
            "chips": ["`static final ... = loadFrom()`", "A frame that cannot move", "A slow call in a static block"],
            "show": ["cat", "hazel", "dog", "milo", "phone"],
            "set": {"cat": {"tag": True}, "phone": {"state": "up"}},
            "beats": [
                {"say": "Now she can go. Then the telephone rings: a call from outside.",
                 "mark": ["phone"], "set": {"phone": {"state": "ring"}}, "move": [["ph", "ping", 3200]]},
                {"say": "The other person says: one moment, please. Hazel cannot put the call down, or give it to the cat.",
                 "mark": ["hazel", "phone"], "set": {"phone": {"state": "up"}}, "move": [["ph", "kill", 1200]]},
                {"say": "In the code, the call is a frame that is not Java. The JVM runs a class initializer, or native code calls you.",
                 "mark": ["phone"],
                 "notes": [["left", "a class initializer: 217 ms, also on JDK 25", "danger"], ["right", "a native frame: 128 ms", "danger"]]},
                {"say": "Java frames can go to the heap. Such a frame cannot, so the virtual thread stays.",
                 "mark": ["cat"]},
                {"say": "The fix is short: no slow work during such a call. But how do you find all of them?", "mark": ["milo"]},
            ],
        },
        {   # chapter 3, part 3: JFR. The turn
            "part": 2,
            "title": "Milo writes down each time that something holds Hazel",
            "chips": ["`jdk.VirtualThreadPinned`", "The time, the reason, the line", "An old tool that says nothing"],
            "show": ["cat", "hazel", "dog", "milo", "log"],
            "beats": [
                {"say": "In the evening, all say that nothing held her today. The dog does not agree.",
                 "mark": ["dog"], "move": [["hd", "ping", 3700, "back"]]},
                {"say": "So Milo hangs up a log. He writes a line when Hazel stands still for too long.",
                 "mark": ["log"], "move": [["gh", "write", 900]],
                 "notes": [["left", "default: each pin over 20 ms", "sand"]]},
                {"say": "Each line has three things: how long, why, and in which room.",
                 "mark": ["log"],
                 "notes": [["right", "duration = 206 ms", "mint"]]},
                {"say": "In the code, the log is JFR, the recorder in the JVM. The line shows your own code.",
                 "voice": "In the code, the log is J F R, the recorder in the JVM. The line shows your own code.",
                 "mark": ["log"]},
                {"say": "On a new JDK, the old trace property prints nothing, so do not trust it. What else costs time?",
                 "voice": "On a new J D K, the old trace property prints nothing, so do not trust it. What else costs time?",
                 "mark": ["milo"]},
            ],
        },
        {   # chapter 4, part 4: the ThreadLocal cache
            "part": 3,
            "title": "Each pet gets new scales, and uses them one time",
            "chips": ["`ThreadLocal.withInitial(...)`", "One object for each task", "A cache that never helps"],
            "show": ["cat", "hazel", "dog", "milo", "scales"],
            "beats": [
                {"say": "The log has no line for this. Milo sees it in the bin: it is full of scales.",
                 "mark": ["milo"]},
                {"say": "In the old clinic, each doctor had her own scales, for years. That was clever.",
                 "mark": ["hazel", "scales"], "move": [["sh", "write", 1200]],
                 "notes": [["left", "pool of 8 threads: 8 formatters", "mint"]]},
                {"say": "Here, each pet gets its own scales. They weigh one cat, and they go into the bin.",
                 "mark": ["cat", "scales"], "move": [["sh", "kill", 2600]],
                 "notes": [["right", "virtual threads: 100,000 formatters", "danger"]]},
                {"say": "In the code, this is a cache in a thread local. Each task has a new thread, so it builds a new object.",
                 "mark": ["scales"]},
                {"say": "So use one pair of scales for all. Then comes the first operation.", "mark": ["scales"],
                 "notes": [["low", "one shared DateTimeFormatter: 1", "mint"]]},
            ],
        },
        {   # chapter 5, part 5: work that only calculates
            "part": 4,
            "title": "An operation takes as long as before",
            "chips": ["SHA-256 of a buffer of 1 MB", "The same time on each thread", "Speed that does not come"],
            "show": ["cat", "hazel", "dog", "milo", "lab"],
            "beats": [
                {"say": "The cat needs an operation. You hope that the good rule makes it faster, because it made all other visits so easy.",
                 "mark": ["cat"], "move": [["hc", "req", 400]]},
                {"say": "It does not. An operation has no moment to wait, so Hazel's hands are busy from the first minute to the last.",
                 "mark": ["hazel"], "move": [["hc", "req", 300], ["hc", "req", 2300], ["hc", "req", 4300]]},
                {"say": "In the code, this is work that only calculates. Each calculation needs a core for its full time.",
                 "mark": ["hazel", "cat"],
                 "notes": [["left", "pool of 12 platform threads: 68 ms", "plain"], ["right", "virtual threads: 70 ms", "plain"]]},
                {"say": "Virtual threads make a wait cheap. They do not make a hand faster.",
                 "mark": ["lab"]},
                {"say": "And who looks at the dog during the operation?", "mark": ["dog"], "move": [["hd", "ping", 400, "back"]]},
            ],
        },
        {   # chapter 6, part 6: a long calculation holds its carrier, and the return
            "part": 5,
            "title": "The operation goes to the hospital, and the dog runs home",
            "chips": ["`cpu.submit(...).get()`", "A pool for long calculations", "No time sharing for carriers"],
            "callout": ["next", "Rule", "Send a long calculation to a pool of platform threads, and wait for the result."],
            "show": ["cat", "hazel", "dog", "milo", "hospital"],
            "beats": [
                {"say": "Nobody does. No rule takes Hazel away from an operation, so the dog waits until the end.",
                 "mark": ["dog"], "move": [["hd", "ping", 700, "back"]],
                 "notes": [["left", "a small request waited 970 ms", "danger"]]},
                {"say": "So the cat goes to the pet hospital. It has doctors who do only operations.",
                 "mark": ["hospital"], "set": {"cat": {"pet": "none", "name": "Table"}}, "move": [["hc", "req", 500, "back"], ["oh", "req", 1900]]},
                {"say": "In the code, the hospital is a pool of platform threads. The virtual thread waits for the result, and the carrier is free.",
                 "mark": ["hospital", "hazel"],
                 "notes": [["right", "with the pool: 3 ms", "mint"]]},
                {"say": "Hazel helps the dog. It takes one minute, and he runs home on four good legs.",
                 "mark": ["dog"], "set": {"dog": {"hurt": False}}, "move": [["hd", "req", 700]]},
                {"say": "In your code, what holds the carrier: a lock, a call from outside, or a long calculation?", "mark": ["hazel"]},
            ],
        },
    ],
}
