"""The stage of lesson io-02: one story in seven chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/io-02.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       your egg farm, on the morning of the school breakfast.
  The people      Winnie, who carries the eggs, and Bert, who drives the truck. The children of the school wait for pancakes.
  The stake       eggs get lost on the short way from the hen house to the truck, and nobody sees it.
  The search      one tray goes between the two. Where in the tray, and at which moment, does an egg get lost?
  The first fix   a lamp on each hen house, so Winnie does not wait. Then the same lamps and the same truck keep her busy with nothing.
  The turn        four small habits: move the rest to the front, ask for room only when eggs wait, stop when the tray is full, close last.
  The return      the pancakes are on the tables. At the end of your stream, is your buffer empty?

What each object is in code: the hen houses are the channels, the lamps are the selector, the tray is the `ByteBuffer`, the flag is its position,
Bert's truck is the send buffer of the socket, and Winnie is the one thread.
Each number in the text below is a number of the lesson text.

How code is said: `flip` is "flip", `compact` is "compact", `clear` is "clear", `OP_WRITE` is "the write interest", `read` is "read".

The tray is in the middle. Eggs go from the upper left to the lower right. Winnie is at the upper right, and the children are at the lower left.
"""

# "req" is an egg, "ping" is a question, "kill" is a lost egg or useless work, "write" is a note on the list

WINNIE = {"shirt": "pink", "skin": "deep", "hair": "#2a211b", "bun": True, "face": "left"}

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric egg farm. A tray with places for eggs stands in the middle, between three hen houses with lamps and a truck. "
           "A woman carries the eggs, and a group of children waits.",
    "legend": [["eggs", "req"], ["a question", "ping"], ["a loss", "kill"], ["a line on the list", "write"]],
    "view": {"wide": [-350, -206, 700, 424], "phone": [-170, -220, 340, 442]},
    "slots": {
        "left": {"wide": [-196, -186], "phone": [0, -202]},
        "right": {"wide": [196, -186], "phone": [0, -171]},
        "low": {"wide": [0, 196], "phone": [0, 206]},
    },
    "things": {
        "hens": {"kind": "HenHouse", "at": [-13, 0], "phone": [-9, 1], "name": "Hen houses", "opts": {"lit": [1]}},
        "tray": {"kind": "EggTray", "at": [0, 0], "phone": [0, 0], "name": "Tray"},
        "truck": {"kind": "LoadTruck", "at": [13, 0], "phone": [8, 0], "name": "Bert's truck", "opts": {"load": "egg", "fill": 1}},
        "winnie": {"kind": "Visitor", "at": [0, 13], "phone": [-1, 9], "name": "Winnie", "tag": "over", "opts": WINNIE},
        "school": {"kind": "Crowd", "at": [0, -13], "phone": [1, -9], "name": "School children", "opts": {"people": 5, "from": 2, "face": "right"}},
    },
    "links": {
        "ht": ["hens", "tray"], "tt": ["tray", "truck"], "wt": ["winnie", "tray", {"variant": "dashed"}],
        "ts": ["tray", "school", {"variant": "dashed"}],
    },
    "steps": [
        {   # chapter 1, part 1: position and limit
            "part": 0,
            "title": "A red flag marks the place, and nobody moves it for you",
            "chips": ["`flip()`, then `compact()`", "Two numbers are the mode", "Lost bytes, with no error"],
            "show": ["hens", "tray", "truck", "winnie", "school"],
            "beats": [
                {"say": "This morning, the school children get pancakes. Winnie carries the eggs from the hen house to Bert's truck, on one tray.",
                 "mark": ["winnie"], "set": {"tray": {"to": 5, "mark": 5}}, "move": [["ht", "req", 3200]]},
                {"say": "A red flag marks the next empty place. Before Bert takes eggs, she moves the flag back to the first egg.",
                 "mark": ["tray"], "set": {"tray": {"to": 5, "mark": 0}}},
                {"say": "Bert takes two. She pushes the other three to the front, or new eggs land on top of them.",
                 "mark": ["tray"], "set": {"tray": {"from": 0, "to": 3, "mark": 3}}, "move": [["tt", "req", 300]],
                 "notes": [["left", "compact(): l, l, o stay", "mint"], ["right", "clear(): l, l, o are gone", "danger"]]},
                {"say": "In the code, the tray is a `ByteBuffer`. The first move is `flip`, and the second one is `compact`.",
                 "voice": "In the code, the tray is a byte buffer. The first move is flip, and the second one is compact.",
                 "mark": ["tray"]},
                {"say": "But why did Bert take only two?", "mark": ["truck"]},
            ],
        },
        {   # chapter 2, part 2: partial reads and writes
            "part": 1,
            "title": "Bert takes the eggs that fit, and not the eggs that you have",
            "chips": ["`int n = ch.write(buf)`", "Only the bytes that fit", "One read is not one message"],
            "show": ["hens", "tray", "truck", "winnie", "school"],
            "set": {"tray": {"to": 13, "mark": 0}, "truck": {"fill": 3}},
            "beats": [
                {"say": "Because his truck has room for two. He never says no: he takes the eggs that fit, and he gives you the number.",
                 "mark": ["truck"], "set": {"truck": {"fill": 4}, "tray": {"to": 11}}, "move": [["tt", "req", 1200]]},
                {"say": "The hen house is the same. Winnie finds one egg, or a full nest, or nothing.",
                 "mark": ["hens"], "move": [["ht", "req", 2600]]},
                {"say": "In the code, the truck is the send buffer of the kernel. A write that does not wait can send a part, or zero bytes.",
                 "mark": ["truck"], "notes": [["left", "to send: 1,048,576 bytes", "plain"], ["right", "the kernel took 131,072", "danger"]]},
                {"say": "So keep the rest on the tray, and look for the end of each message yourself.",
                 "mark": ["tray"]},
                {"say": "And what does Winnie do when nothing is there?", "mark": ["winnie"]},
            ],
        },
        {   # chapter 3, part 3: the selector and the stale key
            "part": 2,
            "title": "A lamp says which house is ready, and the list keeps old lines",
            "chips": ["`it.remove()`", "The selector only adds keys", "An old key, handled again"],
            "callout": ["next", "Rule", "Remove each key that you handle. The selector does not do it."],
            "show": ["hens", "tray", "truck", "winnie", "school"],
            "set": {"hens": {"lit": []}, "truck": {"fill": 1}},
            "beats": [
                {"say": "She does not stand and wait. Each hen house gets a lamp, and the lamp goes on when eggs are ready.",
                 "mark": ["hens"], "set": {"hens": {"lit": [0, 2]}}},
                {"say": "Each light goes on a list. Winnie reads the list, and she walks to the houses on it.",
                 "mark": ["winnie"], "move": [["wt", "write", 800], ["ht", "req", 3600]]},
                {"say": "But nobody crosses a line out. So she goes back to the same empty house, again and again.",
                 "mark": ["hens"], "set": {"hens": {"lit": [0, 2], "eggs": False}}, "move": [["ht", "kill", 1800], ["ht", "kill", 3000], ["ht", "kill", 4200]],
                 "notes": [["left", "1 message, handled 7 times", "danger"]]},
                {"say": "In the code, the lamps are a selector, and the list has the selected keys. You remove each key that you handle.",
                 "mark": ["winnie"], "notes": [["right", "with remove: 1 time", "mint"]]},
                {"say": "Now she has time. She uses it badly.", "mark": ["winnie"]},
            ],
        },
        {   # chapter 4, part 4: OP_WRITE spins
            "part": 3,
            "title": "Do you have room? Yes. Do you have room? Yes. All day long",
            "chips": ["`OP_WRITE`, always on", "`select()` never waits", "One busy core, no traffic"],
            "show": ["hens", "tray", "truck", "winnie", "school"],
            "set": {"hens": {"lit": []}, "truck": {"fill": 0}},
            "beats": [
                {"say": "She asks Bert: do you have room? He says yes, because the truck is empty, so she asks again.",
                 "mark": ["truck"], "move": [["tt", "ping", 300], ["tt", "ping", 1800], ["tt", "ping", 3300], ["tt", "ping", 4800]]},
                {"say": "No egg is on the tray. But Winnie runs the full morning, and she is red in the face.",
                 "mark": ["tray", "winnie"], "notes": [["left", "300 ms: 867,090 questions, no data", "danger"]]},
                {"say": "In the code, this is the write interest on an idle socket. The socket is almost always ready, so the loop never sleeps.",
                 "mark": ["truck"]},
                {"say": "So ask for room only when eggs wait on the tray. If not, look at the lamps, and rest.",
                 "mark": ["winnie"], "notes": [["right", "read interest only: 0 wakeups", "mint"]]},
                {"say": "And this morning, eggs do wait.", "mark": ["hens"], "set": {"hens": {"lit": [0, 1, 2]}}},
            ],
        },
        {   # chapter 5, part 5: compact after each write
            "part": 4,
            "title": "The rest goes to the front, and no egg disappears",
            "chips": ["`read, flip, write, compact`", "The rest stays in the buffer", "`clear()` drops the rest"],
            "show": ["hens", "tray", "truck", "winnie", "school"],
            "set": {"hens": {"lit": [0, 1, 2]}, "tray": {"to": 12, "mark": 12}},
            "beats": [
                {"say": "Now all the hens are busy. Winnie fills the tray, Bert takes some eggs, and some stay.",
                 "mark": ["tray"], "set": {"tray": {"from": 5, "to": 12, "mark": 5}, "truck": {"fill": 2}}, "move": [["ht", "req", 800], ["tt", "req", 3000]]},
                {"say": "One day, a tired helper turned the flag back to zero after each visit. The tray looked clean.",
                 "mark": ["tray"], "set": {"tray": {"from": 0, "to": 0, "mark": 0}}},
                {"say": "The eggs that Bert did not take were gone, and nobody heard them fall.",
                 "mark": ["truck"], "move": [["tt", "kill", 900]], "notes": [["left", "clear(): 81,060 of 4,194,304 came", "danger"]]},
                {"say": "In the code, call `compact` after each write, and ask for the write interest only while bytes wait.",
                 "voice": "In the code, call compact after each write, and ask for the write interest only while bytes wait.",
                 "mark": ["tray"], "set": {"tray": {"from": 0, "to": 7, "mark": 7}}, "notes": [["right", "compact(): all 4,194,304 came", "mint"]]},
                {"say": "But the tray fills faster than the truck.", "mark": ["tray"], "set": {"tray": {"from": 0, "to": 14, "mark": 14}}},
            ],
        },
        {   # chapter 6, part 6: backpressure
            "part": 5,
            "title": "The tray is full, so Winnie leaves the eggs in the nest",
            "chips": ["`OP_READ` off, buffer full", "The sender gets slower", "A full buffer that still reads"],
            "show": ["hens", "tray", "truck", "winnie", "school"],
            "set": {"hens": {"lit": [0, 1, 2]}, "tray": {"to": 16, "mark": 16}, "truck": {"fill": 4}},
            "beats": [
                {"say": "Sixteen eggs lie on sixteen places. The lamps are on, but she has no hand free.",
                 "mark": ["tray"]},
                {"say": "So she does not look at the lamps now. The eggs stay in the nests, where they are safe, and the nests fill.",
                 "mark": ["hens"], "links": {"ht": "off"}},
                {"say": "In the code, take the read interest away when the buffer is full. The bytes then wait in the kernel, and at last the sender waits.",
                 "mark": ["hens"], "notes": [["left", "reads off after 497 of 1,011 passes", "plain"]]},
                {"say": "This is backpressure. A slow truck makes a slow farm, and your memory stays small.",
                 "mark": ["truck"], "notes": [["right", "each byte came back", "mint"]]},
                {"say": "Then the last hen house closes its door.", "mark": ["hens"], "set": {"hens": {"lit": []}}},
            ],
        },
        {   # chapter 7, part 7: the half-close, and the return
            "part": 6,
            "title": "No more eggs come, and the last tray is still full",
            "chips": ["`if (eof && !pending)`", "Send the rest, then close", "The last bytes are lost"],
            "show": ["hens", "tray", "truck", "winnie", "school"],
            "set": {"hens": {"lit": []}, "tray": {"to": 12, "mark": 12}, "truck": {"fill": 3}},
            "beats": [
                {"say": "No more eggs come today. Bert hears that, and he starts the engine.",
                 "mark": ["truck"]},
                {"say": "Stop! The tray is still full, and those are the eggs for the last table of children.",
                 "mark": ["tray", "school"], "move": [["ts", "kill", 1800]], "notes": [["left", "close at once: the last 8,192 are lost", "danger"]]},
                {"say": "In the code, a read gives minus one at the end of the stream. The other side sends no more, but it still reads.",
                 "mark": ["hens"]},
                {"say": "So write until the buffer is empty, and only then close.",
                 "mark": ["truck"], "set": {"tray": {"to": 0, "mark": 0}, "truck": {"fill": 4}}, "move": [["tt", "req", 400], ["tt", "req", 1500]]},
                {"say": "Each child gets a pancake, and one boy gets two. When your stream ends, is your buffer empty?",
                 "mark": ["school"], "notes": [["right", "close when empty: 0 lost", "mint"]]},
            ],
        },
    ],
}
