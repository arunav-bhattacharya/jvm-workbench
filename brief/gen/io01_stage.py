"""The stage of lesson io-01: one story in six chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/io-01.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       your post office in a mountain village, on the last day before the winter holiday.
  The people      Alma, your best clerk, and Percy, who must send medicine to his sister.
  The stake       the last bus takes the parcels at noon, and Percy stands in the snow, because no clerk is free.
  The search      all the clerks are "busy", and nobody works. Who holds them?
  The first fix   hire more clerks. It helps until the room is full.
  The turn        a wall of boxes with a lamp on each box: Alma serves only the boxes with a light.
  The return      Percy gets a clerk of his own again, and that clerk costs almost nothing while he writes. The medicine is on the bus.
                  Which threads of your server only wait?

What each object is in code: a customer is a client with an open connection, a clerk is a platform thread, the form that the customer fills in is
the data that did not arrive yet, the wall is a selector, and the two benches at the end are carriers with virtual threads.
Each number in the text below is a number of the lesson text.

How code is said: `read` is "read", `RUNNABLE` is "runnable", C10K is "C ten K".

The counter is in the middle. Percy is at the right, the other customers are at the left, the clerks are at the back, and the wall comes there later.
"""

# "req" is a customer or a parcel, "ping" is a question, "write" is a completed form, "kill" is a person who gets no clerk

ALMA = {"shirt": "purple", "skin": "light", "hair": "#8a8f99", "bun": True, "glasses": True, "face": "left"}
PERCY = {"shirt": "orange", "skin": "deep", "hair": "#2a211b", "face": "left"}

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric post office. A clerk stands behind a counter in the middle. Customers wait at the left, a man with a parcel waits "
           "at the right, and a row of clerks stands at the back.",
    "legend": [["a customer or a parcel", "req"], ["a question", "ping"], ["a completed form", "write"], ["nobody is free", "kill"]],
    "view": {"wide": [-350, -206, 700, 424], "phone": [-170, -220, 340, 442]},
    "slots": {
        "left": {"wide": [-196, -186], "phone": [0, -202]},
        "right": {"wide": [196, -186], "phone": [0, -171]},
        "low": {"wide": [0, 196], "phone": [0, 206]},
    },
    "things": {
        "line": {"kind": "Crowd", "at": [-13, 0], "phone": [-9, 1], "name": "Customers", "opts": {"people": 4, "face": "right"}},
        "desk": {"kind": "ServiceDesk", "at": [0, 0], "phone": [0, 0], "name": "Alma", "opts": dict(ALMA, sign="post")},
        "percy": {"kind": "Person", "at": [13, 0], "phone": [8, 0], "name": "Percy", "opts": PERCY},
        "clerks": {"kind": "ClerkRow", "at": [0, 13], "phone": [-1, 9], "name": "Clerks", "tag": "over", "opts": {"n": 4}},
        "wall": {"kind": "LightWall", "at": [0, 13], "phone": [-1, 9], "name": "Wall of boxes", "tag": "over"},
        "parcel": {"kind": "Parcel", "at": [0, -13], "phone": [1, -9], "name": "Medicine"},
        "bus": {"kind": "Van", "at": [0, -13], "phone": [1, -9], "name": "Last bus"},
        "door": {"kind": "ShopDoor", "at": [0, -13], "phone": [1, -9], "name": "Door", "opts": {"closed": True}},
    },
    "links": {
        "ld": ["line", "desk"], "pd": ["percy", "desk"], "cd": ["clerks", "desk", {"variant": "dashed"}],
        "wd": ["wall", "desk"], "db": ["desk", "bus"], "dp": ["desk", "parcel", {"variant": "dashed"}],
    },
    "steps": [
        {   # chapter 1, part 1: a blocked read holds one thread
            "part": 0,
            "title": "Each customer holds a clerk, also when the customer only writes",
            "chips": ["`in.readLine()`", "The thread waits for a line", "One thread for each client"],
            "show": ["line", "desk", "percy", "clerks", "parcel"],
            "beats": [
                {"say": "It is the last day before the holiday. Percy has medicine for his sister, and the last bus leaves at noon.",
                 "mark": ["percy"]},
                {"say": "Your rule is kind: each customer gets a clerk for the full visit. So Alma waits while a man writes his form.",
                 "mark": ["desk"], "move": [["ld", "req", 400], ["ld", "ping", 4300, "back"]]},
                {"say": "He writes slowly. The other clerks also wait, and nobody is free for Percy.",
                 "mark": ["clerks"], "set": {"clerks": {"n": 8, "idle": True}}, "move": [["pd", "kill", 4000]]},
                {"say": "In the code, a clerk is a thread, and the form is a line that did not arrive. The read waits for it.",
                 "mark": ["desk"], "notes": [["left", "2,000 silent clients: 2,007 threads", "danger"]]},
                {"say": "But does one of them work?", "mark": ["clerks"]},
            ],
        },
        {   # chapter 2, part 2: a waiting thread reports RUNNABLE
            "part": 1,
            "title": "The list says that all clerks are busy, and nobody works",
            "chips": ["`SocketDispatcher.read0`", "A wait with the state `RUNNABLE`", "You believe the state"],
            "show": ["line", "desk", "percy", "clerks", "parcel"],
            "set": {"clerks": {"n": 8, "idle": True}},
            "beats": [
                {"say": "You ask for the list of the clerks. Next to each name, it says: busy.",
                 "mark": ["clerks"], "move": [["cd", "ping", 600]]},
                {"say": "Then you look at the hands. Alma looks at the ceiling, and eight clerks do the same.",
                 "mark": ["desk"]},
                {"say": "In the code, the list is a thread dump, and busy is the state `RUNNABLE`. The thread waits in native code, and the JVM cannot see that.",
                 "voice": "In the code, the list is a thread dump, and busy is the state runnable. The thread waits in native code, and the JVM cannot see that.",
                 "mark": ["clerks"], "notes": [["left", "300 of 300 threads: RUNNABLE, in read0", "danger"]]},
                {"say": "So count the threads that stand in a read, and look at the load of the processor.",
                 "mark": ["clerks"], "notes": [["right", "an idle processor: they all wait", "plain"]]},
                {"say": "Percy looks at the clock. How many clerks do you need?", "mark": ["percy"]},
            ],
        },
        {   # chapter 3, part 3: Little's law. The first fix: more clerks
            "part": 2,
            "title": "The same customers with slower pens need four times the clerks",
            "chips": ["requests x seconds", "The wait decides the count", "A pool that is too small"],
            "show": ["line", "desk", "percy", "clerks", "parcel"],
            "set": {"clerks": {"n": 4, "idle": True}},
            "beats": [
                {"say": "You can calculate it. Take the customers of each second, and multiply by the seconds that one customer stays.",
                 "mark": ["line"], "move": [["ld", "req", 500], ["ld", "req", 1700], ["ld", "req", 2900]],
                 "notes": [["left", "800 each second x 0.15 s = 120", "plain"]]},
                {"say": "Then the pens freeze, and each form takes longer. The same number of people come, and you need four times the clerks.",
                 "mark": ["clerks"], "set": {"clerks": {"n": 8}}, "notes": [["right", "800 each second x 0.63 s = 504", "danger"]]},
                {"say": "In the code, this is Little's law. A pool of 200 threads was full, and the other requests stood in a line.",
                 "voice": "In the code, this is Little's law. A pool of two hundred threads was full, and the other requests stood in a line.",
                 "mark": ["line"], "set": {"line": {"people": 8}}, "notes": [["low", "pool of 200: 1,676 wait in the queue", "danger"]]},
                {"say": "The snow falls on Percy's hat. So you do the thing that each office does: you hire.", "mark": ["percy"]},
            ],
        },
        {   # chapter 4, part 4: C10K. The first fix fails
            "part": 3,
            "title": "You hire more clerks until no clerk fits through the door",
            "chips": ["`OutOfMemoryError`", "The system gives no new thread", "The limit is not the memory"],
            "show": ["line", "desk", "percy", "clerks", "door"],
            "set": {"line": {"people": 8}, "clerks": {"n": 8, "idle": True}},
            "beats": [
                {"say": "Ten more clerks come, then a hundred, then a thousand. Each one stands at a counter, and each one waits.",
                 "mark": ["clerks"], "move": [["cd", "ping", 600], ["cd", "ping", 2200], ["cd", "ping", 3800]]},
                {"say": "Then the door does not open again. The house has a limit for people.",
                 "mark": ["door"], "notes": [["left", "stopped at 8,161 threads", "danger"]]},
                {"say": "In the code, the error says: out of memory. The true cause is a limit for threads.",
                 "mark": ["door"], "notes": [["right", "limit of the test Mac: 8,192", "plain"]]},
                {"say": "This problem is old, and it has a name: C10K, ten thousand clients at one time.",
                 "voice": "This problem is old, and it has a name: C ten K, ten thousand clients at one time.",
                 "mark": ["line"]},
                {"say": "Percy is still outside. What if a clerk does not wait at all?", "mark": ["percy"]},
            ],
        },
        {   # chapter 5, part 5: readiness. The turn
            "part": 4,
            "title": "A lamp on each box, and Alma goes only to the light",
            "chips": ["`selector.select()`", "The kernel says who is ready", "A stop at one box stops all"],
            "callout": ["next", "Rule", "One thread can watch all sockets, and it must never wait for one of them."],
            "show": ["line", "desk", "percy", "wall", "parcel"],
            "beats": [
                {"say": "You send the clerks home, and you build a wall of boxes. Each customer gets one box, and each box has a lamp.",
                 "mark": ["wall"], "notes": [["left", "2,000 boxes, 1 clerk", "sand"]]},
                {"say": "A customer writes in peace, and he puts the completed form into his box. The lamp goes on, and Alma goes there.",
                 "mark": ["wall", "desk"], "set": {"wall": {"lit": [7]}}, "move": [["wd", "write", 3600]]},
                {"say": "In the code, the wall is a selector. It tells one thread which connections have data.",
                 "mark": ["wall"], "notes": [["right", "2,000 idle clients: 7 threads", "mint"]]},
                {"say": "The price: Alma must never stop to talk, because each lamp waits for her. And who remembers where each customer was?",
                 "mark": ["desk"], "set": {"wall": {"lit": [1, 7, 13]}}},
            ],
        },
        {   # chapter 6, part 6: virtual threads, and the return
            "part": 5,
            "title": "Percy gets his own clerk again, and the medicine is on the bus",
            "chips": ["`newVirtualThreadPerTask...`", "A wait holds no big thread", "No request gets faster"],
            "show": ["line", "desk", "percy", "wall", "bus"],
            "set": {"wall": {"lit": []}},
            "beats": [
                {"say": "So you take the old rule back, with a change. Each customer has a clerk again, but this clerk is cheap.",
                 "mark": ["desk"], "move": [["pd", "req", 1200]]},
                {"say": "While Percy writes, his clerk leaves the counter free. The wall calls the clerk back when Percy is ready.",
                 "mark": ["percy"], "set": {"wall": {"lit": [12]}}, "move": [["wd", "ping", 4200]]},
                {"say": "In the code, this is a virtual thread. You keep the simple code that waits, and the JVM watches the wall for you.",
                 "mark": ["wall"], "notes": [["left", "2,000 idle clients: 22 threads", "mint"]]},
                {"say": "Nobody writes faster than before. But nobody stands in the snow, and the medicine is on the bus.",
                 "mark": ["bus"], "move": [["db", "req", 4600]]},
                {"say": "In your server, how many threads only wait?", "mark": ["desk"]},
            ],
        },
    ],
}
