"""The stage of lesson io-04: one story in seven chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/io-04.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       your moving company, on the day when a family gets a new flat on the fifth floor.
  The people      Hector, who leads the move, and Irma, who wants to sleep in her own bed tonight.
  The stake       boxes get lost between two houses, and the bed is in one of them.
  The search      how many boxes belong together, who has each crate now, and where do they all wait?
  The first fix   a card with a number on the first box. Then a helper reads the old card.
  The turn        the last person who uses a crate gives it back, and a full hall stops the truck.
  The return      nobody locks the door before the last box is upstairs, and Irma sleeps in her bed. Where do you call close in your code?

What each object is in code: the boxes are bytes, the card is the length field, a crate is a `ByteBuf`, its tag is the reference count, the hall is
the outbound buffer of the channel, the house with the slow lift is the client, and the truck is the side that sends.
Each number in the text below is a number of the lesson text.

How code is said: `release` is "release", `isWritable` is "is writable", `PARANOID` is "paranoid", `ByteBuf` is "byte buf".

The crate is in the middle. The truck is at the upper left, the new house is at the upper right, and the people are at the front.
"""

# "req" is a box, "back" is a crate that goes back, "ping" is a question, "kill" is a box that gets lost

HECTOR = {"shirt": "blue", "skin": "mid", "hair": "#2a211b", "face": "left"}
IRMA = {"shirt": "pink", "skin": "light", "hair": "#d9a441", "bun": True, "face": "right"}

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric scene of a move. An open crate stands in the middle, between a truck with boxes and a house with five floors and a "
           "small lift. A man and a woman stand in front.",
    "legend": [["a box", "req"], ["an empty crate", "back"], ["a question", "ping"], ["a box gets lost", "kill"]],
    "view": {"wide": [-350, -206, 700, 424], "phone": [-170, -220, 340, 442]},
    "slots": {
        "left": {"wide": [-196, -186], "phone": [0, -202]},
        "right": {"wide": [196, -186], "phone": [0, -171]},
        "low": {"wide": [0, 196], "phone": [0, 206]},
    },
    "things": {
        "truck": {"kind": "LoadTruck", "at": [-13, 0], "phone": [-9, 1], "name": "Truck", "opts": {"load": "box", "fill": 4}},
        "crate": {"kind": "BigBox", "at": [0, 0], "phone": [0, 0], "name": "Crate", "opts": {"tag": "7"}},
        "flat": {"kind": "TowerFlat", "at": [0, 13], "phone": [-1, 9], "name": "New flat", "tag": "over"},
        "hector": {"kind": "Person", "at": [14, 0], "phone": [9, 0], "name": "Hector", "opts": HECTOR},
        "irma": {"kind": "Person", "at": [0, -13], "phone": [1, -9], "name": "Irma", "opts": IRMA},
        "stack": {"kind": "CrateStack", "at": [0, -13], "phone": [1, -9], "name": "Crates", "opts": {"n": 8}},
        "hall": {"kind": "BoxHall", "at": [1, -13], "phone": [2, -9], "name": "Hall", "opts": {"boxes": 3}},
        "irma7": {"kind": "Person", "at": [14, 0], "phone": [9, 0], "name": "Irma", "opts": dict(IRMA, face="left")},
    },
    "links": {
        "tc": ["truck", "crate"], "cf": ["crate", "flat"], "hc": ["hector", "crate", {"variant": "dashed"}],
        "cs": ["crate", "stack"], "ch": ["crate", "hall"],
    },
    "steps": [
        {   # chapter 1, part 1: a frame decoder
            "part": 0,
            "title": "The first box has a card: seven boxes belong together",
            "chips": ["`LengthFieldBased...Decoder`", "It waits for the complete frame", "A length that is too large"],
            "show": ["truck", "crate", "flat", "hector", "irma"],
            "set": {"crate": {"tag": "?"}},
            "beats": [
                {"say": "Irma moves to a flat on the fifth floor. Tonight, she wants to sleep in her own bed.",
                 "mark": ["irma"]},
                {"say": "The boxes come in many trips, and one trip can end in the middle of a room. Hector cannot see where the kitchen stops.",
                 "mark": ["truck"], "move": [["tc", "req", 900], ["tc", "req", 2400], ["tc", "req", 3900]]},
                {"say": "So the first box of each room has a card with a number. Hector waits for all of them.",
                 "mark": ["crate", "hector"], "set": {"crate": {"tag": "7"}}},
                {"say": "In the code, the card is the length field, and Hector is a frame decoder. It also has a maximum.",
                 "mark": ["hector"], "notes": [["left", "24 bytes in 4 pieces: 2 complete letters", "mint"], ["right", "length 5000: refused, the limit is 1024", "danger"]]},
                {"say": "Then a helper counts in his own way.", "mark": ["crate"]},
            ],
        },
        {   # chapter 2, part 2: read at the reader index. The first fix fails
            "part": 1,
            "title": "The helper reads the old card, and two boxes stay behind",
            "chips": ["`in.getInt(in.readerIndex())`", "Read where you are now", "Index 0 has an old length"],
            "show": ["truck", "crate", "flat", "hector", "irma"],
            "beats": [
                {"say": "The kitchen has seven boxes, and it goes up. The bedroom has nine.",
                 "mark": ["crate"], "move": [["cf", "req", 1200]]},
                {"say": "But the helper always looks at the same corner, and the old card is still there. He reads seven.",
                 "mark": ["crate"], "notes": [["left", "index 0: the old length 7", "danger"]]},
                {"say": "So he takes seven boxes of the bedroom. Two stay in the street, and nobody complains.",
                 "mark": ["truck"], "move": [["tc", "kill", 1800]], "notes": [["right", "parcel-1 arrived as parcel", "danger"]]},
                {"say": "In the code, read the length at the reader index, and not at index zero. The buffer can still hold used bytes.",
                 "mark": ["hector"], "set": {"crate": {"tag": "9"}}},
                {"say": "It worked when each room came in one trip. So test a decoder with cuts in each place.",
                 "mark": ["truck"], "notes": [["right", "the reader index: the correct 9", "mint"]]},
                ],
        },
        {   # chapter 3, part 3: indexes and the reference count
            "part": 2,
            "title": "The crates are borrowed, and a tag counts who still needs one",
            "chips": ["`retain()` and `release()`", "At 0, the memory goes back", "One release is missing"],
            "show": ["truck", "crate", "flat", "hector", "stack"],
            "set": {"crate": {"tag": "1"}},
            "beats": [
                {"say": "The boxes are safe. But the crates are not yours: you borrow them, and the stack gets smaller.",
                 "mark": ["stack"], "set": {"stack": {"n": 4}}},
                {"say": "So each crate has a tag with a number: how many people still need it. With a second person, it is two.",
                 "mark": ["crate"], "set": {"crate": {"tag": "2"}}},
                {"say": "Each one who is finished takes one away. At zero, the crate goes back to the stack at once.",
                 "mark": ["crate", "stack"], "set": {"crate": {"tag": "0", "goods": False}, "stack": {"n": 5}}, "move": [["cs", "back", 3300]],
                 "notes": [["left", "release(): refCnt 2, 1, 0", "mint"]]},
                {"say": "In the code, the crate is a `ByteBuf`. Netty uses its memory again, so it does not wait for the garbage collector.",
                 "voice": "In the code, the crate is a byte buf. Netty uses its memory again, so it does not wait for the garbage collector.",
                 "mark": ["stack"]},
                {"say": "But who takes the last one away?", "mark": ["hector"]},
            ],
        },
        {   # chapter 4, part 4: the last user releases
            "part": 3,
            "title": "The last person who uses the crate gives it back",
            "chips": ["`SimpleChannelInboundHandler`", "The last user releases", "Two people give it back"],
            "callout": ["next", "Rule", "Pass a buffer on, or release it. Do exactly one of the two."],
            "show": ["truck", "crate", "flat", "hector", "stack"],
            "set": {"crate": {"tag": "1"}, "stack": {"n": 5}},
            "beats": [
                {"say": "The rule is short. If you give the crate to the next person, you are finished with it.",
                 "mark": ["hector"], "move": [["hc", "req", 1900]]},
                {"say": "If you take the last cup out, you are the last one, and you carry the crate back.",
                 "mark": ["crate"], "set": {"crate": {"tag": "0", "goods": False}}, "move": [["cs", "back", 2300]],
                 "notes": [["left", "passed on: the count stays 1", "plain"]]},
                {"say": "A careful man did the two things: he gave the crate to Hector, and he also took it away. Hector's hands were empty.",
                 "mark": ["hector"], "notes": [["right", "a released buffer: an exception", "danger"]]},
                {"say": "In the code, that mistake is loud. The other one is silent: nobody gives it back.",
                 "mark": ["stack"], "set": {"stack": {"n": 3}}},
                {"say": "And this morning, the stack is too small.", "mark": ["stack"], "set": {"stack": {"n": 1}}},
            ],
        },
        {   # chapter 5, part 5: leak detection
            "part": 4,
            "title": "Each crate gets a list of its users, and the last name counts",
            "chips": ["`Level.PARANOID` in each test", "The report names the last user", "No error, only less memory"],
            "show": ["truck", "crate", "flat", "hector", "stack"],
            "set": {"stack": {"n": 1}, "crate": {"tag": "1"}},
            "beats": [
                {"say": "Where are they? All people say: not with me.", "mark": ["stack"], "move": [["hc", "ping", 900]]},
                {"say": "So Hector glues a paper under each crate, and each user writes a name on it.",
                 "mark": ["crate"]},
                {"say": "In the evening, the waste truck finds a crate in the street. The last name on the paper is the person you look for.",
                 "mark": ["truck"], "move": [["tc", "ping", 2200, "back"]], "notes": [["left", "10 buffers leaked: 1 report", "danger"]]},
                {"say": "In the code, this is leak detection. At the level paranoid, Netty follows each buffer, and it reports one that the garbage collector finds.",
                 "mark": ["crate"], "notes": [["right", "the usual level: a sample, interval 128", "plain"]]},
                {"say": "The crates come back. Now the lift is too slow.",
                 "mark": ["flat"], "set": {"stack": {"n": 9}, "flat": {"lift": 2, "box": True}}},
            ],
        },
        {   # chapter 6, part 6: backpressure with isWritable
            "part": 5,
            "title": "The lift is slow, the hall fills, and the truck must stop",
            "chips": ["`setAutoRead(false)`", "A full queue stops the reads", "A queue with no limit"],
            "show": ["truck", "crate", "flat", "hector", "hall"],
            "set": {"flat": {"lift": 1, "box": True}, "crate": {"tag": "", "label": 0}},
            "beats": [
                {"say": "The lift takes one box at a time. The truck brings ten, and the others wait in the hall.",
                 "mark": ["flat"], "set": {"hall": {"boxes": 8}, "flat": {"lift": 3}}, "move": [["tc", "req", 2400], ["ch", "req", 3600]]},
                {"say": "The hall never says no. Soon, the neighbours climb over your boxes.",
                 "mark": ["hall"], "set": {"hall": {"boxes": 16, "full": True}}, "notes": [["left", "no check: 7,815,632 bytes wait", "danger"]]},
                {"say": "In the code, the hall is the outbound buffer. A write never waits, and Netty only tells you: not writable.",
                 "mark": ["hall"]},
                {"say": "You must act. Hector makes a line on the floor, and when the boxes pass it, the truck stops.",
                 "mark": ["truck", "hector"], "set": {"truck": {"shut": True}, "hall": {"boxes": 4, "full": False}}, "links": {"tc": "off"},
                 "notes": [["right", "a check after each read: 111,324", "mint"]]},
                {"say": "Below the line, it comes again. Then one box is left: the bed.", "mark": ["hall"], "set": {"truck": {"shut": False, "fill": 0}, "hall": {"boxes": 1}}, "links": {"tc": "solid"}},
            ],
        },
        {   # chapter 7, part 7: close in a listener, and the return
            "part": 6,
            "title": "Do not lock the door while the bed is still in the hall",
            "chips": ["`ChannelFutureListener.CLOSE`", "Close after the last byte", "Close after the flush"],
            "show": ["truck", "crate", "flat", "irma7", "hall"],
            "set": {"truck": {"fill": 0}, "crate": {"tag": "", "label": 0, "goods": False}, "hall": {"boxes": 1}},
            "beats": [
                {"say": "A tired man calls: last box! And he locks the house.", "mark": ["flat"], "move": [["cf", "kill", 1700]]},
                {"say": "He gave the order, and he did not look. The bed is still in the hall, and Irma stands in an empty room.",
                 "mark": ["hall", "irma7"], "notes": [["left", "close at once: 327,212 of 4,194,304 bytes", "danger"]]},
                {"say": "In the code, a flush only starts the write. Close in a listener, which runs when all the bytes are sent.",
                 "mark": ["hall"], "notes": [["right", "close in a listener: all 4,194,304", "mint"]]},
                {"say": "So wait until somebody upstairs calls: it is here. Then lock the door.",
                 "mark": ["flat"], "set": {"hall": {"boxes": 0}, "flat": {"lift": 5, "box": True, "home": True}}},
                {"say": "The light goes out, and Irma sleeps in her own bed. In your code, what comes directly before each close?",
                 "mark": ["irma7"], "set": {"flat": {"home": False}}},
            ],
        },
    ],
}
