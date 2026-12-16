"""The stage of lesson flow-03: one story in six chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/flow-03.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       your pharmacy in the winter, with a counter at the front and a quiet room at the back.
  The people      Colin, who reads the notes of the doctors; Brenda, who writes in the medicine book; Derek, a second reader.
  The stake       the patients wait in a long line, and only Brenda may write in the book. Two pens in it are a wrong medicine.
  The search      the reading is slow, so Colin must go ahead. What lets him go, when each bottle is a walk to Brenda?
  The first fix   a wall at the end of the line. It moves the slow work, and it also moves the book to the back room.
  The turn        the wall goes directly below the last thing that must move, and bottles go through it, not people.
  The return      the line is gone, the book is correct, and you can lock the door. In your code, what is above each `flowOn`?

What each object is in code: Colin is the upstream, Brenda is the collector on `main`, the wall with its hatch is `flowOn`, the shelf is the
channel with 64 places, the book is data that is not thread-safe, the two readers are two `launch` in `channelFlow`.
Each number in the text below is a number of the lesson text.

How code is said: `flowOn` is "flow on", `channelFlow` is "channel flow", `produceIn` is "produce in", `launch` is "launch", 65 is "sixty-five".

The wall is in the middle. All that is behind it (upper right) is on `io`, and all that is before it (lower left) is on `main`.
"""

# "req" is a bottle on its way to Brenda, "kill" is a call or a line that must not be, "ping" is a wait

COLIN = {"shirt": "blue", "skin": "light", "hair": "#c9822a", "glasses": True, "face": "left"}
BRENDA = {"sign": "Counter", "shirt": "pink", "skin": "deep", "hair": "#2a211b", "bun": True, "face": "right", "mat": {"top": "#cfe6da", "side": "#8fb8a2"}}
DEREK = {"shirt": "orange", "skin": "mid", "hair": "#2a211b", "face": "left", "papers": 2}

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric pharmacy. A wall with a hatch stands in the middle. A man reads papers behind the wall. A woman works at a counter "
           "in front of it, and a line of patients waits.",
    "legend": [["a bottle", "req"], ["a wait", "ping"], ["a wrong way", "kill"]],
    "view": {"wide": [-350, -206, 700, 412], "phone": [-170, -220, 340, 420]},
    "slots": {
        "left": {"wide": [-196, -186], "phone": [0, -202]},
        "right": {"wide": [196, -186], "phone": [0, -171]},
"right": {"wide": [196, -186], "phone": [0, -171]},
    },
    "things": {
        "colin": {"kind": "NoteReader", "at": [0, 13], "phone": [0, 9], "name": "Colin", "opts": COLIN},
        "wall": {"kind": "WallHatch", "at": [0, 0], "phone": [0, 0], "opts": {"sign": "64", "items": 0}},
        "brenda": {"kind": "ServiceDesk", "at": [0, -13], "phone": [0, -8], "name": "Brenda", "opts": BRENDA},
        "line": {"kind": "Crowd", "at": [-13, -1], "phone": [-11, 3], "name": "Patients", "opts": {"people": 5, "face": "right"}},
        "book": {"kind": "Ledger", "at": [9, -9], "phone": [8, -8], "name": "Medicine book", "opts": {"rows": 6}},
        "back": {"kind": "Ledger", "at": [-8, 8], "phone": [-8, 8], "name": "Medicine book", "tag": "over", "opts": {"rows": 6}},
        "scales": {"kind": "Scales", "at": [13, 0], "phone": [8, 0], "name": "Scales"},
        "derek": {"kind": "NoteReader", "at": [13, 0], "phone": [9, 0], "name": "Derek", "opts": DEREK},
    },
    "links": {
        "cw": ["colin", "wall"],
        "wb": ["wall", "brenda"],
        "cb": ["colin", "brenda"],
        "dw": ["derek", "wall"],
    },
    "steps": [
        {   # chapter 1, part 1: flowOn, the reader goes ahead
            "part": 0,
            "title": "Colin reads in the back room, and he goes ahead of Brenda",
            "chips": ["`flowOn(io)`", "Three reads, then the first store", "A collector on a wrong thread"],
            "show": ["colin", "wall", "brenda", "line", "book"],
            "beats": [
                {"say": "It is winter, and the line in your pharmacy is long. Colin reads the notes of the doctors, and nobody writes worse.",
                 "mark": ["line"]},
                {"say": "Brenda gives out the bottles, and she writes each one in the medicine book. Only she may write there.",
                 "mark": ["book"], "move": [["wb", "req", 600]]},
                {"say": "Yesterday, Colin stood next to her, and he waited after each bottle. Today he works in the back room.",
                 "mark": ["colin"]},
                {"say": "He reads three notes before Brenda writes the first line. In the code, `flowOn` did this.",
                 "voice": "He reads three notes before Brenda writes the first line. In the code, flow on did this.",
                 "mark": ["colin"], "set": {"wall": {"items": 3}}, "move": [["cw", "req", 300], ["cw", "req", 1500], ["cw", "req", 2700]],
                 "notes": [["left", "read, read, read, and then stored", "mint"]]},
                {"say": "But each `emit` was a walk to Brenda. Who walks now?",
                 "voice": "But each emit was a walk to Brenda. Who walks now?", "mark": ["wall"]},
            ],
        },
        {   # chapter 2, part 2: a coroutine and a channel with 64 places
            "part": 1,
            "title": "Bottles go through the wall, and people do not",
            "chips": ["`produce(io, capacity = 64)`", "A second coroutine, a channel", "A full shelf stops the reader"],
            "show": ["colin", "wall", "brenda", "line", "book"],
            "set": {"wall": {"items": 3}},
            "beats": [
                {"say": "Nobody walks. A hatch is in the wall, with a shelf of 64 places.",
                 "voice": "Nobody walks. A hatch is in the wall, with a shelf of sixty-four places.",
                 "mark": ["wall"]},
                {"say": "Colin puts a bottle on the shelf, and he goes back to his notes. Brenda takes it from her side.",
                 "mark": ["colin", "brenda"], "move": [["cw", "req", 400], ["wb", "req", 4000]]},
                {"say": "In the code, Colin has a coroutine of his own, and the shelf is a channel. `emit` is now a `send`.",
                 "voice": "In the code, Colin has a coroutine of his own, and the shelf is a channel. Emit is now a send.",
                 "mark": ["wall"]},
                {"say": "Then the telephone of Brenda rings, and she stands still. Colin fills the shelf, and then he waits too.",
                 "mark": ["colin"], "set": {"wall": {"items": 6}}, "move": [["cw", "req", 3200], ["cw", "ping", 5000, "back"]],
                 "notes": [["left", "64 on the shelf + 1 in her hand = 65", "plain"]]},
                {"say": "So the wall saves time, and it protects the book. You want more of it.", "mark": ["book"]},
            ],
        },
        {   # chapter 3, part 3: two flowOn calls, and flowOn at the wrong place. The first fix that fails
            "part": 2,
            "title": "The wall in a wrong place puts the book in the back room",
            "chips": ["`flowOn(io)` at the end", "It moves each step above it", "The store runs on `io`"],
            "callout": ["next", "Rule", "Put `flowOn` directly below the last line that must move."],
            "show": ["colin", "wall", "brenda", "line", "scales"],
            "set": {"wall": {"items": 2}},
            "beats": [
                {"say": "You move the wall to the end of the line, to help Brenda more. It looks safe.",
                 "mark": ["wall"]},
                {"say": "Now all the work is behind it: the notes, the scales, and also the book.",
                 "mark": ["back", "scales"], "add": ["back"]},
                {"say": "Colin writes in it. That is the one thing that must not occur here.",
                 "mark": ["colin"],
                 "notes": [["left", "flowOn at the end: store on io-thread", "danger"]]},
                {"say": "In the code, `flowOn` moves each step above it, up to the `flowOn` before it. It moves nothing below it.",
                 "voice": "In the code, flow on moves each step above it, up to the flow on before it. It moves nothing below it.",
                 "mark": ["wall"]},
                {"say": "So the wall goes directly below the scales, and the book comes back. Does each order give a new wall?",
                 "mark": ["book"], "remove": ["back"], "add": ["book"],
                 "notes": [["right", "flowOn below parse: store on main", "mint"]]},
            ],
        },
        {   # chapter 4, part 4: no channel, one channel, two channels
            "part": 3,
            "title": "A wall comes only between two rooms",
            "chips": ["`flowOn(io).flowOn(cpu)`", "One dispatcher, no channel", "A wrong guess about the buffer"],
            "show": ["colin", "wall", "brenda", "line", "scales", "book"],
            "set": {"wall": {"items": 2}},
            "beats": [
                {"say": "On Monday, Brenda and Colin work in one room. You order a wall, and the builder makes none.",
                 "mark": ["brenda", "colin"], "remove": ["wall"], "move": [["cb", "req", 2600]],
                 "notes": [["left", "the same dispatcher: 0 go ahead", "plain"]]},
                {"say": "In the code, the dispatcher is the same, so `flowOn` builds no channel. Nobody goes ahead.",
                 "voice": "In the code, the dispatcher is the same, so flow on builds no channel. Nobody goes ahead.",
                 "mark": ["colin"]},
                {"say": "On Tuesday, you order two walls, one directly after the other. You get one wall, and the first order selects the room.",
                 "mark": ["wall"], "add": ["wall"], "notes": [["left", "two calls in sequence: 65", "plain"]]},
                {"say": "With the scales between the two orders, you get two walls and two shelves. Then 130 bottles go ahead.",
                 "voice": "With the scales between the two orders, you get two walls and two shelves. Then one hundred and thirty bottles go ahead.",
                 "mark": ["scales"], "notes": [["right", "a map between two calls: 130", "sand"]]},
                {"say": "And on Wednesday, one reader is too few.", "mark": ["line"], "set": {"line": {"people": 6}}},
            ],
        },
        {   # chapter 5, part 5: channelFlow
            "part": 4,
            "title": "Two readers use one shelf, and Brenda still works alone",
            "chips": ["`channelFlow { send(it) }`", "Many senders, one collector", "`emit` from a `launch` fails"],
            "show": ["colin", "wall", "brenda", "line", "derek", "book"],
            "set": {"line": {"people": 6}},
            "beats": [
                {"say": "So Derek comes to help. He and Colin call their bottles to Brenda through the hatch, at the same time.",
                 "mark": ["derek"], "move": [["cw", "kill", 2600], ["dw", "kill", 2600], ["wb", "kill", 4000]]},
                {"say": "She has one hand for the book. So the shop stops at the first call.",
                 "mark": ["brenda"], "notes": [["left", "flow with launch: the first emit fails", "danger"]]},
                {"say": "Now each reader puts his bottles on the shelf, and nobody calls. Brenda takes one at a time.",
                 "mark": ["wall"], "set": {"wall": {"items": 5}}, "move": [["cw", "req", 300], ["dw", "req", 1200], ["wb", "req", 4000]]},
                {"say": "In the code, this is `channelFlow`. Each reader is a `launch`, and each bottle is a `send`.",
                 "voice": "In the code, this is channel flow. Each reader is a launch, and each bottle is a send.",
                 "mark": ["colin", "derek"], "notes": [["right", "each collect line: on main", "mint"]]},
                {"say": "The shelf closes when the two are done. But who tells a reader to start?", "mark": ["derek"]},
            ],
        },
        {   # chapter 6, part 6: produceIn, and the return
            "part": 5,
            "title": "Colin starts before Brenda comes, and the door stays open",
            "chips": ["`produceIn(scope)`", "It runs with no receiver", "A scope that does not end"],
            "show": ["colin", "wall", "brenda", "line", "book"],
            "set": {"wall": {"sign": "1", "items": 0}, "brenda": {"clerk": False, "name": "Counter"}, "line": {"people": 2}},
            "beats": [
                {"say": "One morning, nobody does. Colin starts on his own, and the counter is empty.",
                 "mark": ["colin"], "set": {"wall": {"items": 1}}, "move": [["cw", "req", 2400]]},
                {"say": "In the code, this is `produceIn`: a channel in your scope. It is hot, so it needs no receiver.",
                 "voice": "In the code, this is produce in: a channel in your scope. It is hot, so it needs no receiver.",
                 "mark": ["wall"]},
                {"say": "Brenda takes one bottle that day, and she goes home. You want to lock the door, but Colin waits for a free place.",
                 "mark": ["colin"], "move": [["wb", "req", 600], ["cw", "ping", 4600]],
                 "notes": [["left", "no cancel: no end in 300 ms", "danger"]]},
                {"say": "So tell him to stop: that is `cancel`. Or take each bottle to the end.",
                 "voice": "So tell him to stop: that is cancel. Or take each bottle to the end.",
                 "mark": ["colin"], "set": {"wall": {"shut": True}}, "notes": [["right", "with cancel(): the scope ended", "mint"]]},
                {"say": "The line is gone, and the book is correct. In your code, what is above each `flowOn`?",
                 "voice": "The line is gone, and the book is correct. In your code, what is above each flow on?",
                 "mark": ["book"], "remove": ["line"]},
            ],
        },
    ],
}
