"""The stage of lesson cap2-01, one story in seven chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/cap2-01.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       your money exchange at an airport, where people change money before their plane leaves.
  The people      Wally, the clerk, and Mimi, whose plane leaves soon.
  The stake       only the bank knows the price of the money, and the bank is slow. Mimi can miss her plane.
  The search      how can one clerk serve all of them, when each answer takes so long?
  The first fix   Wally holds the telephone until the bank answers. The second traveller waits for the first one.
  The turn        he puts the telephone down, and the bank calls back. Each slip has a number, so each answer finds its traveller.
  The return      Mimi has her money, and the exchange closes in a fixed order. Where does your code wait on the loop?

What each object is in code: Wally is the event loop, a slip with a number is a request with its id, the bank is the courier that knows
a price, the board is the set `inFlight`, the hatch is auto-read, and the tray is the `FlowControlHandler`.
Each number in the text below is a number of the lesson text.

How code is said: `join()` is "join", `inFlight` is "in flight", `FlowControlHandler` is "flow control handler".

Wally is in the middle, between Mimi and the bank. The board or the tray is at the upper right, and the hatch or the door is at the lower left.
"""

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric money exchange at an airport. A clerk stands behind a counter between a traveller and a bank desk with a telephone. A hatch for paper slips is in the wall.",
    "legend": [["a slip", "req"], ["an answer", "back"], ["a problem", "kill"]],
    "view": {"wide": [-350, -206, 700, 424], "phone": [-170, -220, 340, 442]},
    "slots": {"left": {"wide": [-196, -186], "phone": [0, -202]}, "right": {"wide": [196, -186], "phone": [0, -171]}, "low": {"wide": [0, 196], "phone": [0, 206]}},
    "things": {
        "mimi": {"kind": "Visitor", "at": [-13, 0], "phone": [-9, 1], "name": "Mimi", "tag": "over", "opts": {"shirt": "pink", "skin": "light", "hair": "#c98a2e", "face": "right"}},
        "wal": {"kind": "ServiceDesk", "at": [0, 0], "phone": [0, 0], "name": "Wally", "opts": {"sign": "money", "clerk": True}},
        "bank": {"kind": "CallDesk", "at": [13, 0], "phone": [9, -1], "name": "Bank", "opts": {"shirt": "blue", "skin": "mid", "hair": "#2a211b"}},
        "board": {"kind": "WallBoard", "at": [0, 13], "phone": [-1, 9], "name": "Open slips", "tag": "over", "opts": {"rows": ["", "", ""]}},
        "hatch": {"kind": "WallHatch", "at": [0, -13], "phone": [1, -9], "name": "Hatch", "tag": "over", "opts": {"paper": True, "items": 3}},
        "tray": {"kind": "LetterTray", "at": [0, 13], "phone": [-1, 9], "name": "Tray", "tag": "over", "opts": {"letters": 3}},
        "door": {"kind": "ShopDoor", "at": [0, -13], "phone": [1, -9], "name": "Door", "opts": {"closed": False}},
    },
    "links": {
        "mw": ["mimi", "wal"],
        "wb": ["wal", "bank"],
        "wo": ["wal", "board"],
        "hw": ["hatch", "wal"],
        "tw": ["tray", "wal", {"variant": "dashed"}],
        "dw": ["door", "wal", {"variant": "dashed"}],
    },
    "steps": [
        {   # chapter 1, part 1
            "part": 0,
            "title": "Mimi gets a number, so the answers can come in any order",
            "chips": ["`7 LISBON`, `7 OK LISBON ...`", "The id connects the two lines", "A fast answer for the wrong line"],
            "show": ["mimi", "wal", "bank", "board"],
            "beats": [
                {"say": "You have a money exchange at an airport. Mimi's plane leaves soon, and she must change her money first.",
                 "mark": ["mimi"], "move": [["mw", "req", 3600]]},
                {"say": "Wally, the clerk, does not know the price. Only the bank knows it, and the bank needs time.",
                 "mark": ["wal"], "move": [["wb", "req", 2600]]},
                {"say": "So he writes a number on each slip. The bank answers slip 8 first, and then slip 7.",
                 "voice": "So he writes a number on each slip. The bank answers slip eight first, and then slip seven.",
                 "mark": ["board"], "set": {"board": {"rows": ["7", "8", ""]}}, "move": [["wb", "back", 2400, "back"], ["wb", "back", 4000, "back"]]},
                {"say": "The number is on the answer too, so nobody gets the wrong money. In the code, it is the request id.",
                 "mark": ["mimi"], "move": [["mw", "back", 600, "back"]], "notes": [["left", "out: 8, and then 7", "mint"]]},
                {"say": "And how do the slips come in?",
                 "mark": ["wal"]},
            ],
        },
        {   # chapter 2, part 2
            "part": 1,
            "title": "A hatch cuts the paper strip, and a strip with no end stays out",
            "chips": ["`new LineBasedFrameDecoder(64)`", "TCP brings bytes with no marks", "A line that never ends"],
            "show": ["mimi", "wal", "bank", "hatch"],
            "beats": [
                {"say": "The travellers write on one long paper strip. It comes through a hatch, piece by piece.",
                 "mark": ["hatch"], "move": [["hw", "req", 2600]]},
                {"say": "So a knife is in the hatch. It waits for the end of a line, cuts, and gives Wally one full slip.",
                 "mark": ["hatch"], "move": [["hw", "req", 3500]], "notes": [["left", "half a line: no request", "plain"]]},
                {"say": "A joker sends a strip with no end. After 64 letters, the hatch stops him, and he must go.",
                 "voice": "A joker sends a strip with no end. After sixty-four letters, the hatch stops him, and he must go.",
                 "mark": ["hatch"], "set": {"hatch": {"shut": True}}, "move": [["hw", "kill", 1900]], "notes": [["right", "100 bytes: line too long", "danger"]]},
                {"say": "In the code, the hatch is the frame decoder. It is the first handler, and its limit is 64 bytes.",
                 "voice": "In the code, the hatch is the frame decoder. It is the first handler, and its limit is sixty-four bytes.",
                 "mark": ["hatch"], "set": {"hatch": {"shut": False}}},
                {"say": "Now Wally has the slips, and he calls the bank.",
                 "mark": ["bank"]},
            ],
        },
        {   # chapter 3, part 3
            "part": 2,
            "title": "Wally holds the telephone, and nine travellers wait for nothing",
            "chips": ["`source.quote(...).join()`", "The loop waits for one answer", "A test with one client"],
            "callout": ["next", "Rule", "The event loop never waits."],
            "show": ["mimi", "wal", "bank", "board"],
            "beats": [
                {"say": "On his first day, Wally calls the bank, and he keeps the telephone at his ear until the price comes.",
                 "mark": ["wal"], "move": [["wb", "req", 1500], ["wb", "back", 4800, "back"]]},
                {"say": "Ten travellers stand there, and the bank has only one question. Mimi looks at the clock.",
                 "mark": ["mimi"], "notes": [["left", "join: 10 replies in 1,112 ms", "danger"]]},
                {"say": "So he asks, puts the telephone down, and takes the next slip. All ten questions are at the bank together.",
                 "mark": ["bank"], "move": [["wb", "req", 600], ["wb", "req", 1300], ["wb", "req", 2000]], "notes": [["right", "a callback: 10 replies in 112 ms", "mint"]]},
                {"say": "In the code, Wally is the event loop. He must never call `join()`, and he must never wait.",
                 "voice": "In the code, Wally is the event loop. He must never call join, and he must never wait.",
                 "mark": ["wal"]},
                {"say": "And who takes the telephone when the bank calls back?",
                 "mark": ["bank"]},
            ],
        },
        {   # chapter 4, part 4
            "part": 3,
            "title": "Only Wally writes on the board, so it needs no lock",
            "chips": ["`whenCompleteAsync(..., loop)`", "The loop owns the state", "Two threads, one `HashSet`"],
            "show": ["mimi", "wal", "bank", "board"],
            "set": {"board": {"rows": ["7", "8", ""]}},
            "beats": [
                {"say": "On the board are the open slips. When a price comes, somebody must wipe its number off.",
                 "mark": ["board"], "set": {"board": {"rows": ["7", "8", "9"]}}},
                {"say": "If the man from the bank does that, two people write at the same time. Some numbers stay on the board.",
                 "mark": ["board"], "move": [["wb", "kill", 700, "back"], ["wo", "kill", 1900]], "notes": [["left", "200,000 answers: 10,622 stay", "danger"]]},
                {"say": "No run printed an error, but the board gets full of dead slips.",
                 "mark": ["board"]},
                {"say": "So the bank only leaves a message, and Wally wipes the number off. In the code, the callback runs on the loop.",
                 "mark": ["wal"], "set": {"board": {"rows": ["", "", ""]}}, "move": [["wb", "back", 500, "back"], ["wo", "req", 2500]], "notes": [["right", "callback on the loop: 0 stay", "mint"]]},
                {"say": "Then a group comes in with a thousand wishes.",
                 "mark": ["mimi"]},
            ],
        },
        {   # chapter 5, part 5
            "part": 4,
            "title": "The hatch closes when 16 slips are open",
            "chips": ["`setAutoRead(read)`", "TCP makes the client wait", "A client that reads no reply"],
            "show": ["mimi", "wal", "bank", "board", "hatch"],
            "beats": [
                {"say": "Their leader puts in slip after slip, and he does not take one answer. Wally's counter disappears under paper.",
                 "mark": ["hatch"], "set": {"hatch": {"items": 6}}, "move": [["hw", "req", 800], ["hw", "req", 1700], ["hw", "req", 2600]]},
                {"say": "So you make a rule. At 16 open slips, or when the answers pile up, Wally closes the hatch.",
                 "voice": "So you make a rule. At sixteen open slips, or when the answers pile up, Wally closes the hatch.",
                 "mark": ["wal"], "set": {"hatch": {"shut": True}}, "notes": [["left", "fewer than 16: read", "mint"]]},
                {"say": "The leader must hold his paper himself. He can send more when he takes his answers.",
                 "mark": ["mimi"], "move": [["mw", "back", 2600, "back"]]},
                {"say": "In the code, auto-read is that hatch. When it is off, the loop reads nothing, and the client waits.",
                 "mark": ["hatch"], "notes": [["right", "backpressure: the client waits", "mint"]]},
                {"say": "But one long strip was inside the hatch already.",
                 "mark": ["hatch"]},
            ],
        },
        {   # chapter 6, part 6
            "part": 5,
            "title": "A tray holds the slips that were already inside",
            "chips": ["`new FlowControlHandler()`", "One read brings many lines", "A closed hatch, and more slips"],
            "show": ["mimi", "wal", "bank", "tray", "hatch"],
            "set": {"hatch": {"shut": True, "items": 0}},
            "beats": [
                {"say": "The knife cuts that strip into thousands of slips, and they fall on Wally's counter. The closed hatch does not help.",
                 "mark": ["wal"], "move": [["hw", "kill", 1200], ["hw", "kill", 2200], ["hw", "kill", 3200]], "notes": [["left", "only the rule: peak 660 KB", "danger"]]},
                {"say": "So you put a tray between the hatch and Wally. The slips wait there, and he gets one when he is ready.",
                 "mark": ["tray"], "move": [["tw", "req", 4200]], "notes": [["right", "with the tray: peak 67,584 bytes", "mint"]]},
                {"say": "In the code, the tray is a `FlowControlHandler`. It stands after the decoders and before your handler.",
                 "voice": "In the code, the tray is a flow control handler. It stands after the decoders and before your handler.",
                 "mark": ["tray"]},
                {"say": "With it, the limit of 16 is true. Wally has his counter back, and Mimi gets her money.",
                 "voice": "With it, the limit of sixteen is true. Wally has his counter back, and Mimi gets her money.",
                 "mark": ["mimi"], "move": [["mw", "back", 2900, "back"]]},
                {"say": "It is evening now, and the exchange must close.",
                 "mark": ["wal"]},
            ],
        },
        {   # chapter 7, part 7
            "part": 6,
            "title": "You close the door first, and the light goes off last",
            "chips": ["`connections.close()`", "Door, then people, then loops", "A client with no one at the desk"],
            "show": ["mimi", "wal", "bank", "door", "board"],
            "beats": [
                {"say": "First you lock the door, so nobody new comes in.",
                 "mark": ["door"], "set": {"door": {"closed": True}}},
                {"say": "Then you send each traveller home with a goodbye. Only after that, Wally goes home.",
                 "mark": ["wal"], "move": [["mw", "back", 1300, "back"]], "notes": [["left", "door, connections, loops", "mint"]]},
                {"say": "If he goes first, a traveller can stand there and wait for a clerk who is not there.",
                 "mark": ["mimi"], "notes": [["right", "no second step: 6 of 10 runs fail", "danger"]]},
                {"say": "In the code, Wally is a loop thread, and the travellers are open connections. If one of them leaves early, cancel her open slips.",
                 "mark": ["board"]},
                {"say": "Mimi's plane is in the air, and she has her money. In your code, where does a loop wait for an answer?",
                 "mark": ["bank"]},
            ],
        },
    ],
}
