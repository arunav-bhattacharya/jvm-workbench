"""The stage of lesson io-03: one story in seven chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/io-03.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       your doll hospital, in the week before a birthday.
  The people      Mabel, the doll doctor, Kirk, the second doctor, and Tilly, a girl who waits for her doll.
  The stake       Tilly's birthday is tomorrow, and her doll needs only one small arm. The doll is still on the bench in the evening.
  The search      the doctors are good, and the stations are good. So what stops all the dolls of one doctor?
  The first fix   helpers who do all of it. The dolls move again, and the numbers in the book are wrong.
  The turn        the wait goes to the helpers, and only the doctor writes in the book.
  The return      Tilly gets her doll on her birthday. Which handler of your pipeline waits?

What each object is in code: a doll is a message, its place on the bench is a channel, a doctor is an event loop, the long table is the pipeline,
the telephone call is a blocking call, the helpers are a pool, and the book is the state of a handler.
Each number in the text below is a number of the lesson text.

How code is said: `ctx` is "the context", `EmbeddedChannel` is "embedded channel", `StringEncoder` is "the encoder".

The long table is in the middle. The dolls wait at the upper left, and Tilly waits at the lower right. Mabel is at the upper right.
"""

# "req" is a doll on its way in, "back" is a doll on its way out, "ping" is a question, "kill" is a thing that goes wrong, "write" is a line in the book

MABEL = {"shirt": "green", "skin": "light", "hair": "#8a8f99", "bun": True, "glasses": True, "face": "left"}
KIRK = {"shirt": "green", "skin": "deep", "hair": "#2a211b", "face": "right"}
TILLY = {"shirt": "yellow", "skin": "light", "hair": "#a5632f", "bun": True, "face": "left"}

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric doll hospital. A long table with four stations stands in the middle. Hurt dolls sit on a bench, a doctor stands at the "
           "back, and a girl waits at the front.",
    "legend": [["a doll, in", "req"], ["a doll, out", "back"], ["a question", "ping"], ["a line in the book", "write"], ["it goes wrong", "kill"]],
    "view": {"wide": [-350, -206, 700, 424], "phone": [-170, -220, 340, 442]},
    "slots": {
        "left": {"wide": [-196, -186], "phone": [0, -202]},
        "right": {"wide": [196, -186], "phone": [0, -171]},
        "low": {"wide": [0, 196], "phone": [0, 206]},
    },
    "things": {
        "dolls": {"kind": "DollShelf", "at": [-13, 0], "phone": [-9, 1], "name": "Dolls", "opts": {"n": 4}},
        "table": {"kind": "StationRow", "at": [0, 0], "phone": [0, 0], "name": "Stations"},
        "mabel": {"kind": "Visitor", "at": [0, 13], "phone": [-1, 9], "name": "Mabel", "tag": "over", "opts": MABEL},
        "tilly": {"kind": "Person", "at": [14, 0], "phone": [9, 0], "name": "Tilly", "opts": TILLY},
        "kirk": {"kind": "Person", "at": [0, -13], "phone": [1, -9], "name": "Kirk", "opts": KIRK},
        "phone": {"kind": "Telephone", "at": [0, -13], "phone": [1, -9], "name": "Button shop", "opts": {"state": "up"}},
        "helpers": {"kind": "Crowd", "at": [0, -13], "phone": [1, -9], "name": "Helpers", "opts": {"people": 4, "face": "right"}},
        "book": {"kind": "Ledger", "at": [13, 0], "phone": [8, 0], "name": "Book"},
    },
    "links": {
        "dt": ["dolls", "table"], "tt": ["table", "tilly"], "mt": ["mabel", "table", {"variant": "dashed"}],
        "kt": ["kirk", "table", {"variant": "dashed"}], "pt": ["phone", "table", {"variant": "dashed"}],
        "ht": ["helpers", "table"], "tb": ["table", "book"],
    },
    "steps": [
        {   # chapter 1, part 1: an event loop owns its channels
            "part": 0,
            "title": "Each doll keeps one doctor, from the first minute to the last",
            "chips": ["`MultiThreadIoEventLoopGroup`", "A channel stays on its loop", "You expect a second thread"],
            "show": ["dolls", "table", "mabel", "kirk", "tilly"],
            "beats": [
                {"say": "Tilly's birthday is tomorrow. Her doll lost an arm, and your doll hospital must help today.",
                 "mark": ["tilly"], "move": [["tt", "req", 500, "back"]]},
                {"say": "You have two doctors: Mabel and Kirk. The first doll goes to Mabel, the second one to Kirk, the third one to Mabel again.",
                 "mark": ["mabel", "kirk"], "move": [["mt", "ping", 2400], ["kt", "ping", 3900], ["mt", "ping", 5400]]},
                {"say": "Each doll keeps its doctor. So the two never work on the same doll, and they never have to agree.",
                 "mark": ["dolls"]},
                {"say": "In the code, a doctor is an event loop: one thread. A doll on the bench is a channel, and it stays on its loop.",
                 "mark": ["mabel"], "notes": [["left", "12 cores: 24 loops", "plain"]]},
                {"say": "Tilly's doll is with Mabel.", "mark": ["mabel"]},
            ],
        },
        {   # chapter 2, part 2: the pipeline
            "part": 1,
            "title": "In past the box and the letter, and out past the paper",
            "chips": ["`pipeline().addLast(...)`", "In to the tail, out to the head", "A wrong order of handlers"],
            "show": ["dolls", "table", "mabel", "tilly"],
            "set": {"dolls": {"parts": True}},
            "beats": [
                {"say": "Some dolls come in pieces: the head in one parcel, the dress in the next one. The first station waits until a doll is complete.",
                 "mark": ["dolls"], "move": [["dt", "req", 800], ["dt", "req", 2300], ["dt", "req", 3800]],
                 "notes": [["left", "hel + lo: one line, hello", "plain"]]},
                {"say": "The second station reads the letter, and the last one repairs. On the way out, the doll goes past the paper.",
                 "mark": ["table"], "set": {"dolls": {"parts": False, "n": 3}, "table": {"at": 3}}},
                {"say": "In the code, this is the pipeline. A read goes from the head to the tail, and a write goes back.",
                 "mark": ["table"], "set": {"table": {"at": 2, "doll": "good"}}},
                {"say": "One thing is strange. Mabel walks with each doll past all the stations, because one thread runs all the handlers.",
                 "mark": ["mabel"]},
            ],
        },
        {   # chapter 3, part 3: ctx.write starts at the current handler
            "part": 2,
            "title": "The paper stands behind Mabel, and the doll leaves with no paper",
            "chips": ["`ctx.writeAndFlush(reply)`", "It starts at this handler", "It skips the later handlers"],
            "show": ["dolls", "table", "mabel", "tilly"],
            "set": {"dolls": {"n": 3}, "table": {"late": True, "at": 2, "doll": "good"}},
            "beats": [
                {"say": "One morning, the paper stands after the repair station. Mabel finishes a doll, and she sends it to the door.",
                 "mark": ["table"], "move": [["tt", "kill", 4200]]},
                {"say": "It goes out from the place where she stands. The paper is behind her, so the doll arrives with no paper, and the door refuses it.",
                 "mark": ["mabel"], "notes": [["left", "a String at the head: the write failed", "danger"]]},
                {"say": "In the code, a write from the context starts at your handler. A write from the channel starts at the tail, and it passes each one.",
                 "mark": ["table"], "notes": [["right", "from the channel: the client read HELLO", "mint"]]},
                {"say": "So put the paper between the repair and the door. Can you test that with no customer?",
                 "mark": ["table"], "set": {"table": {"late": False, "at": 3}}},
            ],
        },
        {   # chapter 4, part 4: EmbeddedChannel and the frame limit
            "part": 3,
            "title": "A practice doll is easy, and one box has no end",
            "chips": ["`LineBasedFrameDecoder(64)`", "Over the limit: thrown away", "A line with no end"],
            "show": ["dolls", "table", "mabel", "tilly"],
            "set": {"dolls": {"n": 1}, "table": {"at": 0}},
            "beats": [
                {"say": "You can. Mabel puts a practice doll on the table and looks at what comes out, with no door and no customer.",
                 "mark": ["table"], "set": {"table": {"at": 3, "doll": "good"}}},
                {"say": "In the code, this is an embedded channel: a pipeline with no socket. Use it for each test.",
                 "mark": ["table"]},
                {"say": "Then a strange doll comes. Its box has no end, and the first station waits for the last piece.",
                 "mark": ["dolls"], "set": {"dolls": {"box": True}, "table": {"at": None}}, "move": [["dt", "kill", 2600]],
                 "notes": [["left", "limit 2,000,000: 1,000,000 bytes held", "danger"]]},
                {"say": "Without a limit, one such box fills the room. With a limit, the station throws it away, and it keeps nothing.",
                 "mark": ["dolls"], "notes": [["right", "limit 64: 0 bytes held", "mint"]]},
                {"say": "Good. Then the telephone rings.", "mark": ["mabel"]},
            ],
        },
        {   # chapter 5, part 5: a handler that waits
            "part": 4,
            "title": "Mabel holds the telephone, and all her dolls wait",
            "chips": ["`Thread.sleep(...)` in a handler", "The loop stands still", "Each channel of it waits"],
            "callout": ["next", "Rule", "Never wait in a handler. Each channel of its loop waits with it."],
            "show": ["dolls", "table", "mabel", "phone", "tilly"],
            "set": {"dolls": {"n": 4}, "table": {"at": 3}},
            "beats": [
                {"say": "Mabel needs a blue button for a bear. The button shop says: one moment, please.",
                 "mark": ["phone"], "move": [["pt", "ping", 700, "back"]]},
                {"say": "She stands there with the telephone in her hand. Tilly's doll needs one small arm, and nobody touches it.",
                 "mark": ["dolls"], "move": [["tt", "ping", 3400, "back"]]},
                {"say": "In the code, one handler waits, and its thread serves many channels. They all stop.",
                 "mark": ["mabel"], "notes": [["left", "FAST needs no work: 985 ms", "danger"]]},
                {"say": "You can measure it. Give the loop an empty task, and look how long the task waits.",
                 "mark": ["table"], "notes": [["right", "wait of the empty task: 984 ms", "danger"]]},
                {"say": "It is evening, and Tilly goes home with no doll. So you call helpers.",
                 "mark": ["tilly"]},
            ],
        },
        {   # chapter 6, part 6: a pool, and the state on the loop. The first fix, then the turn
            "part": 5,
            "title": "Helpers hold the telephone, and only Mabel writes in the book",
            "chips": ["`ctx.executor()`", "Wait in a pool, count on loop", "State changed on pool threads"],
            "show": ["dolls", "table", "mabel", "helpers", "book"],
            "set": {"dolls": {"n": 4}},
            "beats": [
                {"say": "Four helpers make the calls now, and Mabel's hands are free. The dolls move again.",
                 "mark": ["helpers"], "move": [["dt", "req", 2200], ["ht", "ping", 3300]],
                 "notes": [["left", "FAST, with a pool: 1 ms", "mint"]]},
                {"say": "But each helper also counts the dolls in the book. Two write at the same moment, and one line disappears.",
                 "mark": ["book"], "move": [["tb", "write", 1200], ["tb", "kill", 3600]],
                 "notes": [["right", "100,000 requests: 650 not counted", "danger"]]},
                {"say": "So a helper waits, and then he tells Mabel. Only she writes.",
                 "mark": ["mabel", "book"], "move": [["ht", "ping", 500], ["tb", "write", 2300]],
                 "notes": [["right", "count on the loop: 0 lost", "mint"]]},
                {"say": "In the code, the slow call runs on a pool, and the state changes on the event loop. The order of the replies is not kept.",
                 "mark": ["helpers"]},
            ],
        },
        {   # chapter 7, part 7: Netty 4.2, and the return
            "part": 6,
            "title": "New names on the stations, the same rules, and one happy girl",
            "chips": ["`NioIoHandler.newFactory()`", "New names, the old rules", "Netty 4.1 next to Netty 4.2"],
            "show": ["dolls", "table", "mabel", "helpers", "tilly"],
            "set": {"dolls": {"n": 2, "good": True}, "table": {"signs": True}},
            "beats": [
                {"say": "In the night, somebody painted new signs. The old name of the doctors' room is gone, and one cupboard has a different key.",
                 "mark": ["table"], "notes": [["left", "NioEventLoopGroup: deprecated", "sand"]]},
                {"say": "In the code, this is Netty 4.2. The group takes a factory, and the channel class must agree with it.",
                 "voice": "In the code, this is Netty four point two. The group takes a factory, and the channel class must agree with it.",
                 "mark": ["table"], "notes": [["right", "kqueue with an NIO class: it fails", "danger"]]},
                {"say": "The rules did not change. One doctor for each doll, and nobody waits at the table.",
                 "mark": ["mabel"]},
                {"say": "Next morning, the doll has two arms and a ribbon. Tilly holds it very carefully.",
                 "mark": ["tilly"], "move": [["tt", "back", 700]]},
                {"say": "In your pipeline, which handler holds a telephone?", "mark": ["dolls"]},
            ],
        },
    ],
}
