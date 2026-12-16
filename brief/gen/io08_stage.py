"""The stage of lesson io-08: one story in six chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/io-08.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       your sawmill at a lake, on the day after a storm took the roofs of a village.
  The people      Bruce, who carries the planks, and Ellen, who drives the truck.
  The stake       it can rain tonight, and the village has no roofs.
  The search      what is slow: the hands of Bruce, the slide, the motor, the wait, or the saws?
  The first fix   a better slide and a new motor. The planks move with no hands, and the roofs do not come faster.
  The turn        the wait is at the four saws. So count the trucks that may come at one time.
  The return      the last roof is on, and it starts to rain. Where does your service wait?

What each object is in code: the planks are the bytes of a file, Bruce is your program, the slide is `transferTo`, the truck is the socket,
the motor is the transport, the village is full of virtual threads, and the saws are the database.
Each number in the text below is a number of the lesson text.

How code is said: `transferTo` is "transfer to", `sendfile` is "send file", `io_uring` is "I O U ring", `epoll` is "E poll", `kqueue` is "K queue".

The slide is in the middle. The planks are at the upper left, the truck at the lower right, Bruce at the upper right, and Ellen or the village at the lower left.
"""

# "req" is a plank, "heavy" is a plank in the hands of Bruce, "ping" is a call, "kill" is a thing that goes wrong

BRUCE = {"shirt": "orange", "skin": "mid", "hair": "#2a211b", "face": "left"}
ELLEN = {"shirt": "teal", "skin": "light", "hair": "#a5632f", "bun": True, "face": "right"}

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric sawmill. A wooden slide with a motor goes from a pile of planks to a truck. A man stands behind it, and a woman or a "
           "small village is in front.",
    "legend": [["a plank", "req"], ["a plank in the hands", "heavy"], ["a call", "ping"], ["it goes wrong", "kill"]],
    "view": {"wide": [-350, -206, 700, 424], "phone": [-170, -220, 340, 442]},
    "slots": {
        "left": {"wide": [-196, -186], "phone": [0, -202]},
        "right": {"wide": [196, -186], "phone": [0, -171]},
        "low": {"wide": [0, 196], "phone": [0, 206]},
    },
    "things": {
        "pile": {"kind": "PlankPile", "at": [-13, 0], "phone": [-9, 1], "name": "Planks"},
        "slide": {"kind": "PlankSlide", "at": [0, 0], "phone": [0, 0], "name": "Slide"},
        "saws": {"kind": "SawTable", "at": [0, 0], "phone": [0, 0], "name": "Saws"},
        "bruce": {"kind": "Visitor", "at": [0, 13], "phone": [-1, 9], "name": "Bruce", "tag": "over", "opts": BRUCE},
        "truck": {"kind": "LoadTruck", "at": [13, 0], "phone": [8, 0], "name": "Truck", "opts": {"load": "plank", "fill": 0}},
        "ellen": {"kind": "Person", "at": [0, -13], "phone": [1, -9], "name": "Ellen", "opts": ELLEN},
        "village": {"kind": "Village", "at": [0, -13], "phone": [1, -9], "name": "Village"},
    },
    "links": {
        "ps": ["pile", "slide"], "st": ["slide", "truck"], "bs": ["bruce", "slide", {"variant": "dashed"}],
        "es": ["ellen", "slide", {"variant": "dashed"}], "vs": ["village", "slide", {"variant": "dashed"}],
        "pw": ["pile", "saws"], "wt": ["saws", "truck"], "bw": ["bruce", "saws", {"variant": "dashed"}], "vw": ["village", "saws", {"variant": "dashed"}],
    },
    "steps": [
        {   # chapter 1, part 1: transferTo
            "part": 0,
            "title": "The planks go past Bruce, and not through his hands",
            "chips": ["`f.transferTo(pos, n, out)`", "No byte in your program", "You must change the bytes"],
            "show": ["pile", "slide", "truck", "bruce", "ellen"],
            "beats": [
                {"say": "A storm took the roofs of a village, and it can rain tonight. Ellen's truck stands at your sawmill.",
                 "mark": ["ellen", "truck"]},
                {"say": "Bruce takes a plank, carries it through the office, and puts it on the truck. Then he goes back for the next one.",
                 "mark": ["bruce"], "move": [["bs", "heavy", 500], ["st", "heavy", 2600]], "notes": [["left", "read and write: 2,048 calls", "danger"]]},
                {"say": "Why does each plank come through the office? So he opens the slide, from the pile directly to the truck.",
                 "mark": ["slide"], "set": {"slide": {"planks": 3}, "truck": {"fill": 1}}, "move": [["ps", "req", 4200], ["st", "req", 5200]],
                 "notes": [["right", "transferTo: 1 call, 0 bytes in a buffer", "mint"]]},
                {"say": "In the code, the office is your program, and the slide is transfer to. If you must cut a plank, it needs your hands again.",
                 "mark": ["pile"]},
            ],
        },
        {   # chapter 2, part 2: a partial transfer
            "part": 1,
            "title": "The truck is full, and the slide moves nothing more",
            "chips": ["`sent += f.transferTo(...)`", "One call moves a part", "A loop that never waits"],
            "callout": ["next", "Rule", "Put transferTo in a loop, and use the number that it returns."],
            "show": ["pile", "slide", "truck", "bruce", "ellen"],
            "set": {"slide": {"planks": 3}, "truck": {"fill": 2}},
            "beats": [
                {"say": "Bruce pulls the rope one time, goes for coffee, and thinks: all of them are on the truck.",
                 "mark": ["bruce"], "move": [["st", "req", 900]]},
                {"say": "They are not. The truck is full, the bar is down, and most of the planks are still at home.",
                 "mark": ["truck"], "set": {"truck": {"fill": 4}, "slide": {"stop": True, "planks": 1}}, "links": {"st": "off"},
                 "notes": [["left", "4 calls: 1,742,920 of 67,108,864 bytes", "danger"]]},
                {"say": "He pulls and pulls, and nothing comes. That is not an error, only a full truck.",
                 "mark": ["slide"], "notes": [["right", "call 5 moved 0 bytes", "danger"]]},
                {"say": "In the code, the system call behind it is send file, and it returns how much it moved. At zero, wait until the socket is ready.",
                 "mark": ["truck"]},
                {"say": "So Ellen must call him. But what does she say?", "mark": ["ellen"], "move": [["es", "ping", 700]]},
            ],
        },
        {   # chapter 3, part 3: readiness and completion
            "part": 2,
            "title": "The truck is ready, or the truck is loaded: two different calls",
            "chips": ["`epoll` or `io_uring`", "Ready, or already done", "You mix the two events"],
            "show": ["pile", "slide", "truck", "bruce", "ellen"],
            "set": {"truck": {"fill": 0}, "slide": {"planks": 0}},
            "beats": [
                {"say": "Ellen can say: the truck is ready. Then no plank is on it, and Bruce still has to pull the rope.",
                 "mark": ["ellen"], "move": [["es", "ping", 500], ["bs", "ping", 4200]],
                 "notes": [["left", "ready, after 206 ms: 0 bytes in the buffer", "plain"]]},
                {"say": "Or he gives her the whole list in the morning. She loads, and she calls only when all is done.",
                 "mark": ["truck"], "set": {"truck": {"fill": 4}}, "move": [["st", "req", 2300]],
                 "notes": [["right", "done: 11 bytes in the buffer", "mint"]]},
                {"say": "In the code, the first call is readiness, as in `epoll` and `kqueue`. The second one is completion, as in `io_uring`.",
                 "voice": "In the code, the first call is readiness, as in E poll and K queue. The second one is completion, as in I O U ring.",
                 "mark": ["ellen"]},
                {"say": "With a list, one talk is enough for many planks. Then a salesman shows Bruce a new motor.",
                 "mark": ["bruce"]},
            ],
        },
        {   # chapter 4, part 4: the transport is one factory
            "part": 3,
            "title": "A new motor for the slide, and no clear winner",
            "chips": ["`NioIoHandler.newFactory()`", "One factory, one channel class", "You trust one run"],
            "show": ["pile", "slide", "truck", "bruce", "ellen"],
            "set": {"slide": {"planks": 2}, "truck": {"fill": 1}},
            "beats": [
                {"say": "Two screws, and the blue motor is in. The slide, the planks and the truck are the same.",
                 "mark": ["slide"], "set": {"slide": {"motor": "electric"}}},
                {"say": "In the code, this is the transport of Netty. You change one factory and one channel class, and your handlers stay.",
                 "mark": ["slide"], "move": [["st", "req", 2800]]},
                {"say": "Is it faster? Bruce measures it one time, and he is very happy.",
                 "mark": ["bruce"], "notes": [["left", "kqueue: 17 to 58 ms", "plain"]]},
                {"say": "Ellen measures it three times. Sometimes the old one wins.",
                 "mark": ["ellen"], "notes": [["right", "NIO: 22 to 91 ms", "plain"]]},
                {"say": "So measure more than one round, with your own planks. But the roofs do not come faster, because the wait is in a different place.",
                 "mark": ["truck"]},
            ],
        },
        {   # chapter 5, part 5: the poller under the virtual threads
            "part": 4,
            "title": "The village sleeps, and one person listens for all of them",
            "chips": ["A blocked `read()` is parked", "One Read-Poller for all", "You fear many connections"],
            "show": ["pile", "slide", "truck", "bruce", "village"],
            "set": {"slide": {"motor": "electric", "planks": 1}, "truck": {"fill": 2}, "village": {"lit": True}},
            "beats": [
                {"say": "Is it the people who wait? In the village, two thousand people want to know when their planks come.",
                 "mark": ["village"], "move": [["vs", "ping", 2400]]},
                {"say": "They do not stand at your gate. They go home and sleep, and Bruce has one list with all the names.",
                 "mark": ["village", "bruce"], "set": {"village": {"lit": False}}, "notes": [["left", "2,000 readers: 21 platform threads", "mint"]]},
                {"say": "When a plank comes, he rings at that one house.",
                 "mark": ["bruce"], "set": {"village": {"lit": True}}, "move": [["vs", "ping", 600, "back"]]},
                {"say": "In the code, the people are virtual threads, parked in a read. Bruce is the poller of the JDK: one thread that waits for all sockets.",
                 "voice": "In the code, the people are virtual threads, parked in a read. Bruce is the poller of the J D K: one thread that waits for all sockets.",
                 "mark": ["village"], "notes": [["right", "500 readers: also 21", "plain"]]},
                {"say": "So the wait costs almost nothing. Where is the true line?", "mark": ["pile"]},
            ],
        },
        {   # chapter 6, part 6: choose the model, and add a limit. The turn and the return
            "part": 5,
            "title": "Four saws: let four trucks in, and the roofs come in time",
            "chips": ["`new Semaphore(4)`", "A limit before each wait", "Virtual threads have no limit"],
            "show": ["pile", "saws", "truck", "bruce", "village"],
            "set": {"pile": {"n": 1}, "saws": {"busy": 4}, "truck": {"fill": 1}},
            "beats": [
                {"say": "Bruce walks to the end of the hall, and there it is. Four saws, and twenty trucks at the same moment.",
                 "mark": ["saws"], "move": [["wt", "req", 4300]]},
                {"say": "All of them shout, all the saws get hot, and one starts to smoke.",
                 "mark": ["saws"], "set": {"saws": {"hot": True}}, "notes": [["left", "no limit: 20 queries at one moment", "danger"]]},
                {"say": "So he hangs four keys at the gate. A truck with no key waits outside, and it costs nothing.",
                 "mark": ["bruce"], "set": {"saws": {"hot": False}}, "notes": [["right", "Semaphore(4): 536 ms, 4 at most", "mint"]]},
                {"say": "In the code, look for the place where your service waits. First choose the model for that wait, then add a limit.",
                 "mark": ["saws"]},
                {"say": "The last roof is on, and now it rains. Where does your service wait?",
                 "mark": ["village"], "set": {"village": {"lit": True}, "truck": {"fill": 0}}},
            ],
        },
    ],
}
