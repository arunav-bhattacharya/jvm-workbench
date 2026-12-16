"""The stage of lesson jmm-04: one story in six chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/jmm04.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       your small airfield, with one office and one red plane.
  The people      Cora, who writes the flight folder in the office, and Glen, the pilot. You lead the airfield.
  The stake       the folder says how much fuel the plane needs, and Glen takes off with a folder that has an empty page.
  The search      Cora wrote all four pages before she gave the folder away. So who lost the fuel page?
  The first fix   you test the hatch for a day, it is always correct, and you do nothing. Then pages glued in by the printer: they are
                  complete, but Glen does not see that the folder came.
  The turn        two questions, two tools: the glue makes the folder complete, and the seal on the hatch brings it to Glen.
  The return      the next flight: Cora ends her work, then she seals the hatch, and Glen reads four pages. Which constructor in your code
                  gives out `this`?

What each object is in code: the folder is a `RateCard`, its pages are the fields, Cora is the loader thread, Glen is the request thread,
the hatch is the field `current`, the seal is `volatile`, and the glued pages are `final` fields.
Each number in the text below is a number of the lesson text.

How code is said: `volatile` is "volatile", `final` is "final", `this` is "this", C1 is "C one", C2 is "C two".

The hatch is in the middle, between Cora and Glen. The folder at the upper right is the folder as Glen sees it.
"""

# "write" is a folder that goes to Glen, "ping" is a look at the hatch, "kill" is a page that does not arrive

CORA = {"shirt": "purple", "skin": "mid", "hair": "#2a211b", "bun": True, "face": "right", "sign": "Office"}
GLEN = {"shirt": "blue", "skin": "light", "hair": "#a5632f", "face": "left", "cap": "#39414b"}

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric airfield. An office clerk and a pilot stand at the two sides of a hatch in a wall. A folder with four pages and a "
           "small red plane stand near the pilot.",
    "legend": [["a folder", "write"], ["a look at the hatch", "ping"], ["a lost page", "kill"]],
    "view": {"wide": [-350, -200, 700, 414], "phone": [-170, -214, 340, 424]},
    "slots": {
        "left": {"wide": [-196, -180], "phone": [0, -196]},
        "right": {"wide": [196, -180], "phone": [0, -165]},
        "low": {"wide": [0, 190], "phone": [0, 192]},
    },
    "things": {
        "cora": {"kind": "ServiceDesk", "at": [-13, 0], "phone": [-8, 0], "name": "Cora", "opts": CORA},
        "hatch": {"kind": "PassBox", "at": [0, 0], "phone": [0, 0], "name": "Hatch"},
        "glen": {"kind": "Visitor", "at": [13, 0], "phone": [8, 0], "name": "Glen", "opts": GLEN},
        "folder": {"kind": "FlightFolder", "at": [0, 13], "phone": [0, 8], "name": "What Glen sees", "tag": "over"},
        "plane": {"kind": "Plane", "at": [0, -12], "phone": [3, -10], "name": "Red plane"},
    },
    "links": {
        "ch": ["cora", "hatch"],
        "gh": ["hatch", "glen"],
        "hf": ["hatch", "folder", {"variant": "dashed"}],
    },
    "steps": [
        {   # chapter 1, part 1: a half-built object
            "part": 0,
            "title": "Glen has the folder, and the fuel page is empty",
            "chips": ["`registry.current = card;`", "The reference arrives first", "A field is still `null` or 0"],
            "show": ["cora", "hatch", "glen", "folder", "plane"],
            "set": {"folder": {"none": True}},
            "beats": [
                {"say": "It is early on your airfield. Cora writes a folder of four pages for the red plane, and one page is the fuel.",
                 "mark": ["cora"]},
                {"say": "She puts it into the hatch, and Glen, the pilot, takes it. You expect four full pages.",
                 "mark": ["hatch"], "set": {"hatch": {"folder": "in"}}, "move": [["ch", "write", 500], ["gh", "write", 3000]]},
                {"say": "But the fuel page is empty. Cora wrote it, and the folder came through before the ink.",
                 "mark": ["folder"], "set": {"folder": {"none": False, "pages": 3}, "hatch": {"folder": "none"}}, "move": [["hf", "kill", 900]],
                 "notes": [["low", "half-built: 7 of about 31 million", "danger"]]},
                {"say": "In the code, the folder is an object, the pages are its fields, and the hatch is a plain field.",
                 "mark": ["hatch"]},
                {"say": "Glen sees it just before he starts. So you test the hatch.", "mark": ["glen"]},
            ],
        },
        {   # chapter 2, part 2: a clean test proves nothing
            "part": 1,
            "title": "All day, each folder is complete, and the fault is still there",
            "chips": ["`-XX:TieredStopAtLevel=1`", "The same race, another count", "A clean test proves nothing"],
            "show": ["cora", "hatch", "glen", "folder", "plane"],
            "beats": [
                {"say": "You stand next to the hatch for a full day. Folder after folder comes through, and each one is complete.",
                 "mark": ["folder"], "move": [["ch", "write", 300], ["hf", "write", 1400], ["ch", "write", 2600], ["hf", "write", 3700]],
                 "notes": [["left", "only the C2 compiler: 0 in 15 rounds", "mint"]]},
                {"say": "So you almost believe that Glen made a mistake. Then a faster clerk comes for one morning.",
                 "mark": ["cora"], "set": {"cora": {"shirt": "yellow", "skin": "light", "hair": "#8a8f99", "bun": False, "name": "Fast clerk"}}},
                {"say": "Now page after page is empty, in the same office, with the same hatch.",
                 "mark": ["folder"], "set": {"folder": {"pages": 2}}, "move": [["hf", "kill", 600], ["hf", "kill", 1900]],
                 "notes": [["right", "only the C1 compiler: 1,183 in one round", "danger"]]},
                {"say": "In the code, each clerk is a compiler. They change how frequently the fault shows, and not if it exists.",
                 "mark": ["cora", "folder"]},
                {"say": "The hatch itself is wrong. So you change the hatch, and not the clerk.", "mark": ["hatch"]},
            ],
        },
        {   # chapter 3, part 3: four safe ways
            "part": 2,
            "title": "A seal on the hatch brings all that is behind it",
            "chips": ["`volatile RateCard current`", "The write carries the fields", "A change after the write"],
            "show": ["cora", "hatch", "glen", "folder", "plane"],
            "set": {"folder": {"none": True}},
            "beats": [
                {"say": "You put a red seal and a lamp on the hatch. Cora closes the seal only after the last page.",
                 "mark": ["hatch"], "set": {"hatch": {"seal": True, "folder": "in"}}, "move": [["ch", "write", 2400]]},
                {"say": "Who opens the seal finds each page that was there when she closed it. In the code, the seal is `volatile`.",
                 "voice": "Who opens the seal finds each page that was there when she closed it. In the code, the seal is volatile.",
                 "mark": ["folder"], "set": {"folder": {"none": False}, "hatch": {"folder": "none"}}, "move": [["hf", "write", 900]],
                 "notes": [["low", "volatile reference: 0 half-built", "mint"]]},
                {"say": "Java has three more safe ways: a static initializer, a `final` field, and a lock or a concurrent collection.",
                 "voice": "Java has three more safe ways: a static initializer, a final field, and a lock or a concurrent collection.",
                 "mark": ["hatch"]},
                {"say": "But the seal covers only the pages that were there. If Cora adds a line later, Glen does not see it.",
                 "mark": ["cora"],
                 "notes": [["left", "a later change needs its own link", "danger"]]},
                {"say": "Can the folder protect itself?", "mark": ["folder"]},
            ],
        },
        {   # chapter 4, part 4: final fields
            "part": 3,
            "title": "Glued pages arrive together, also through the old hatch",
            "chips": ["`final`, and `Map.copyOf(fees)`", "Complete after the constructor", "The caller still has the map"],
            "show": ["cora", "hatch", "glen", "folder", "plane"],
            "set": {"folder": {"none": True}},
            "beats": [
                {"say": "A printer can glue the four pages into the cover. Nobody can take one out or change it.",
                 "mark": ["cora"]},
                {"say": "You send it through the old hatch, with no seal. Glen opens it, and each page is there.",
                 "mark": ["folder"], "set": {"folder": {"none": False, "glue": True}}, "move": [["ch", "write", 400], ["hf", "write", 1800]],
                 "notes": [["low", "final fields: 0 half-built", "mint"]]},
                {"say": "In the code, a glued page is a `final` field. A Java record and a Kotlin `val` give you one.",
                 "voice": "In the code, a glued page is a final field. A Java record and a Kotlin val give you one.",
                 "mark": ["folder"]},
                {"say": "One trap: the route page only points to a map on the wall. So you glue in a copy.",
                 "mark": ["cora"],
                 "notes": [["left", "Map.copyOf(fees): nobody can change it", "sand"]]},
                {"say": "Glue is cheaper than a seal. So you remove the seal.", "mark": ["hatch"]},
            ],
        },
        {   # chapter 5, part 5: final fields do not deliver the reference. The fix that fails
            "part": 4,
            "title": "A perfect folder lies in the hatch, and Glen still waits",
            "chips": ["A record behind a `volatile`", "Complete, and it arrives", "Complete, and nobody sees it"],
            "callout": ["next", "Rule", "Use final fields for the object, and a volatile field for the reference."],
            "show": ["cora", "hatch", "glen", "folder", "plane"],
            "set": {"folder": {"none": True}},
            "beats": [
                {"say": "The next morning, Cora puts a glued folder into the hatch. Glen stands there, and he still waits.",
                 "mark": ["glen"], "set": {"hatch": {"folder": "in"}}, "move": [["ch", "write", 600], ["gh", "ping", 4200, "back"]],
                 "notes": [["low", "still waiting 3 s later? true", "danger"]]},
                {"say": "The folder is perfect, and it is of no use. The hatch has no lamp, so nothing tells him that it came.",
                 "mark": ["hatch"]},
                {"say": "You answered only one of two questions. Is it complete, and does it arrive?",
                 "mark": ["hatch", "glen"],
                 "notes": [["left", "final fields: complete", "mint"], ["right", "a plain reference: perhaps never", "danger"]]},
                {"say": "So the seal comes back, and the glue stays. Glen gets the folder, and each page is in it.",
                 "mark": ["folder"], "set": {"hatch": {"seal": True, "folder": "none"}, "folder": {"none": False, "glue": True}}, "move": [["hf", "write", 1200]],
                 "notes": [["right", "a volatile reference: it arrives", "mint"], ["low", "the reader got the object", "mint"]]},
                {"say": "Now only Cora can break it, and on a busy day, she does.", "mark": ["cora"]},
            ],
        },
        {   # chapter 6, part 6: this escapes, and the return
            "part": 5,
            "title": "Cora hands out the folder while she still writes",
            "chips": ["`beat.start();` and `this`", "The constructor gives out `this`", "Also a final field is `null`"],
            "show": ["cora", "hatch", "glen", "folder", "plane"],
            "set": {"hatch": {"seal": True}, "folder": {"none": True}},
            "beats": [
                {"say": "Glen is in a hurry, so Cora gives him the folder at once, and she still writes.",
                 "mark": ["cora"], "move": [["ch", "write", 1600], ["hf", "write", 2900]]},
                {"say": "He opens it, and it is empty. No glue and no seal can help: the work was not done.",
                 "mark": ["folder"], "set": {"folder": {"none": False, "pages": 0}},
                 "notes": [["low", "heartbeat thread sends to: null", "danger"]]},
                {"say": "In the code, a constructor gave out `this`, because it started a thread before its last line.",
                 "voice": "In the code, a constructor gave out this, because it started a thread before its last line.",
                 "mark": ["cora"]},
                {"say": "So a new rule: first end the folder, and then give it away. Glen reads four pages, and the red plane takes off.",
                 "mark": ["plane"], "set": {"folder": {"pages": 4, "glue": True}, "plane": {"fly": True}}, "move": [["ch", "write", 400], ["hf", "write", 1700]],
                 "notes": [["low", "a factory method: build, then start", "mint"]]},
                {"say": "In your code, which constructor starts a thread, or registers a listener?", "mark": ["cora"]},
            ],
        },
    ],
}
