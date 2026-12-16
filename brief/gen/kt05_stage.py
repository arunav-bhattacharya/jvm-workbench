"""The stage of lesson kt-05: one story in six chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/kt-05.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       your balloon field at sunrise, with guests who want to fly before the wind comes.
  The people      Wanda, the pilot, and Lester, who checks the gas bottles.
  The stake       Wanda must not fly with an empty bottle, and the sun is already up.
  The search      Lester looked at the bottle. Why does Wanda open it again? Because nobody told her.
  The first fix   a stamp on the bottle. One tired morning, Lester stamps a bottle that he did not look at.
  The turn        the stamp gets the same words as the check. And the logbook of the shift goes along with each bottle.
  The return      the balloon flies, also from the second field. Which of your functions checks a value, and tells nobody?

What each object is in code: a bottle is a value that can be null, Lester is the function with the check, the stamp is the contract, Wanda is the
compiler, the logbook is a context parameter, and the second field is a different thread.
Each number in the text below is a number of the lesson text.

How code is said: `callsInPlace` is "calls in place", `ThreadLocal` is "a thread local".

The bottle is in the middle. Lester is at the upper left, Wanda at the lower right, the balloon or a logbook at the upper right.
"""

# "req" is a bottle on its way, "mine" is a line for the logbook, "kill" is a bottle that nobody checked, "ping" is a look

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric field with a hot-air balloon. A gas bottle with a gauge stands in the middle. A man checks the bottle, "
           "a pilot waits for it, and guests stand in front. Later, a logbook lies on a small table.",
    "legend": [["a bottle on its way", "req"], ["a look", "ping"], ["a line for the logbook", "mine"], ["a bottle with no check", "kill"]],
    "view": {"wide": [-350, -246, 700, 464], "phone": [-170, -240, 340, 462]},
    "slots": {
        "left": {"wide": [-196, -226], "phone": [0, -222]},
        "right": {"wide": [196, -226], "phone": [0, -193]},
    },
    "things": {
        "lester": {"kind": "Person", "at": [-13, 0], "phone": [-8, 0], "name": "Lester", "opts": {"shirt": "orange", "skin": "light", "hair": "#8d8d93", "glasses": True, "face": "right"}},
        "gas": {"kind": "GasBottle", "at": [0, 0], "phone": [0, 0], "name": "Gas bottle"},
        "guests": {"kind": "Crowd", "at": [0, -13], "phone": [1, -9], "name": "Guests", "opts": {"people": 4, "from": 2}},
        "balloon": {"kind": "Balloon", "at": [0, 13], "phone": [0, 8], "name": "Balloon"},
        "wanda": {"kind": "Person", "at": [13, 0], "phone": [9, 0], "name": "Wanda", "opts": {"shirt": "blue", "skin": "deep", "hair": "#2a211b", "bun": True, "face": "left"}},
        "log": {"kind": "LogBook", "at": [0, 0], "phone": [0, 0], "name": "Logbook", "opts": {"label": "early"}},
        "front": {"kind": "LogBook", "at": [0, 0], "phone": [0, 0], "name": "Front book", "opts": {"label": "front"}},
        "back": {"kind": "LogBook", "at": [0, 13], "phone": [0, 8], "name": "Back book", "tag": "over", "opts": {"label": "back", "color": "#e0762f", "lines": 0}},
        "field": {"kind": "Balloon", "at": [0, 13], "phone": [0, 8], "name": "Second field", "opts": {"color": "#4f8fd0"}},
    },
    "links": {
        "lg": ["lester", "gas"],
        "gw": ["gas", "wanda"],
        "ll": ["lester", "log"],
        "lw": ["wanda", "log"],
        "lf": ["lester", "front"],
        "fb": ["log", "field"],
    },
    "steps": [
        {   # chapter 1, part 1: a contract
            "part": 0,
            "title": "Lester looked at the bottle, and Wanda does not know it",
            "chips": ["`contract { returns() implies }`", "The promise is on the outside", "A check that nobody sees"],
            "show": ["lester", "gas", "guests", "balloon", "wanda"],
            "set": {"gas": {"dark": True}},
            "beats": [
                {"say": "At sunrise, the guests on your balloon field want to fly before the wind comes. But is gas in the bottle?",
                 "mark": ["guests"]},
                {"say": "Lester looks, and closes the cap. Wanda, the pilot, gets a closed bottle, and opens it again.",
                 "mark": ["lester"], "move": [["lg", "ping", 500], ["gw", "req", 3200]], "notes": [["left", "String? after a plain check: an error", "danger"]]},
                {"say": "So Lester gets a stamp. Wanda reads it on the outside, and goes on.",
                 "mark": ["gas"], "set": {"gas": {"dark": False, "stamp": True}}, "move": [["gw", "req", 2600]]},
                {"say": "In the code, Wanda is the compiler, and it does not read the body of your function. The stamp is a contract: not null.",
                 "mark": ["gas", "wanda"], "notes": [["right", "paper = A4, with no !!", "mint"]]},
                {"say": "Can a stamp also promise what you do, and how many times?", "mark": ["lester"]},
            ],
        },
        {   # chapter 2, part 2: callsInPlace
            "part": 1,
            "title": "Light the fire one time, and not zero or two times",
            "chips": ["`callsInPlace`, `EXACTLY_ONCE`", "The block runs one time, here", "A val with no value"],
            "show": ["lester", "gas", "guests", "balloon", "wanda"],
            "set": {"gas": {"stamp": True}},
            "beats": [
                {"say": "It can. Wanda must light the fire, and the order card says: one time, now, in this place.",
                 "mark": ["wanda"], "set": {"balloon": {"fire": True}}},
                {"say": "Zero times, and the balloon stays on the grass. Two times, and the guests smell it.",
                 "mark": ["balloon"], "set": {"balloon": {"fire": False, "flat": True}}, "notes": [["left", "no contract: 'val' cannot be reassigned", "danger"]]},
                {"say": "In the code, you give a value to a `val` in a block. The compiler permits it only if the block runs exactly one time.",
                 "voice": "In the code, you give a value to a val in a block. The compiler permits it only if the block runs exactly one time.",
                 "mark": ["gas"]},
                {"say": "The contract `callsInPlace` says so, and then `sheets` has its value after the block.",
                 "voice": "The contract calls in place says so, and then the val has its value after the block.",
                 "mark": ["balloon"], "set": {"balloon": {"fire": True, "flat": False}}, "notes": [["right", "EXACTLY_ONCE: sheets = 500", "mint"]]},
                {"say": "All of this is good, as long as Lester is awake.", "mark": ["lester"]},
            ],
        },
        {   # chapter 3, part 3: nobody checks the contract
            "part": 2,
            "title": "Lester stamps a bottle, and he did not look",
            "chips": ["`returns(true) implies …`", "The compiler trusts the promise", "A cast that fails far away"],
            "callout": ["warn", "Rule", "The compiler never compares a contract with the body. Write the same condition in the two, in the same words."],
            "show": ["lester", "gas", "guests", "balloon", "wanda"],
            "set": {"gas": {"full": False}},
            "beats": [
                {"say": "One morning, he had no coffee. He stamps all the bottles, and he looks at none.",
                 "mark": ["lester"], "set": {"gas": {"stamp": True}}},
                {"say": "Wanda reads the stamp, and takes the bottle. Over the trees, the fire goes out.",
                 "mark": ["wanda"], "move": [["gw", "kill", 600]], "set": {"balloon": {"fly": True}}, "notes": [["left", "ClassCastException, in the caller", "danger"]]},
                {"say": "She comes down in a field of cabbages, and she is not hurt. But the mistake was on your field, and not there.",
                 "mark": ["balloon"], "set": {"balloon": {"fly": False, "flat": True}}},
                {"say": "In the code, nobody compares the contract with the body. The compiler writes a cast, and the cast fails in a different place.",
                 "mark": ["gas"], "notes": [["right", "the bytecode has a checkcast to Printed", "plain"]]},
                {"say": "From then on, you want each check in a book.", "mark": ["lester"]},
            ],
        },
        {   # chapter 4, part 4: context parameters
            "part": 3,
            "title": "The logbook of the shift goes along, and nobody asks for it",
            "chips": ["`context(logbook: Logbook)`", "The compiler passes the value", "A call with no logbook"],
            "show": ["lester", "log", "guests", "balloon", "wanda"],
            "set": {"log": {"lines": 1}},
            "beats": [
                {"say": "At first, Lester gives the book to Wanda, and Wanda gives it to the next one. Each one carries it, also with no line to write.",
                 "mark": ["log"], "move": [["ll", "req", 1200], ["lw", "req", 3200, "back"]]},
                {"say": "So the book gets one place for the shift. Who needs it takes it from there.",
                 "mark": ["log"], "set": {"log": {"lines": 3}}, "move": [["ll", "mine", 1800], ["lw", "mine", 3000]]},
                {"say": "In the code, this is a context parameter. You write it in front of the function, and the compiler passes it at each call.",
                 "mark": ["log"], "notes": [["right", "on the JVM: ordinary first parameters", "plain"]]},
                {"say": "Without a book, the work does not start: the build stops.", "mark": ["lester"], "notes": [["left", "No context argument for 'logbook'", "danger"]]},
                {"say": "And what if two books lie on the field?", "mark": ["wanda"]},
            ],
        },
        {   # chapter 5, part 5: the search goes by type
            "part": 4,
            "title": "Two books on one table, and the build stops",
            "chips": ["`context(front, back) { }`", "The search goes by type", "Two values of one type"],
            "show": ["lester", "front", "guests", "back", "wanda"],
            "set": {"front": {"lines": 1}},
            "beats": [
                {"say": "Then Lester takes the nearest one. He writes in the book on his own table.",
                 "mark": ["front"], "set": {"front": {"lines": 2}}, "move": [["lf", "mine", 2400]], "notes": [["left", "two levels: the nearest one gets the line", "mint"]]},
                {"say": "But with two books on the same table, he stops and asks you. He is right.",
                 "mark": ["lester"], "notes": [["right", "one level: Multiple potential context", "danger"]]},
                {"say": "In the code, the compiler looks for a type, and never for a name. Two of one type at one level are an error.",
                 "mark": ["front", "back"]},
                {"say": "So do not use a plain `String` there, because any text fits. Make a small class, such as `Shift`.",
                 "voice": "So do not use a plain string there, because any text fits. Make a small class, such as shift.", "mark": ["front"]},
                {"say": "The shift is also the thing that gets lost on the way.", "mark": ["wanda"]},
            ],
        },
        {   # chapter 6, part 6: the second field, and the return
            "part": 5,
            "title": "On the second field, nobody knows the shift",
            "chips": ["`context(shift: Shift)`", "It goes with the call", "A ThreadLocal on a new thread"],
            "show": ["lester", "log", "guests", "field", "wanda"],
            "set": {"log": {"lines": 2}},
            "beats": [
                {"say": "You open a second field behind the trees. The name of the shift is on a board at the gate, and nobody sees it there.",
                 "mark": ["field"], "move": [["fb", "kill", 4200]], "notes": [["left", "ThreadLocal, new thread: [null]", "danger"]]},
                {"say": "In the code, the board is a `ThreadLocal`, and the second field is a new thread. The value is null there.",
                 "voice": "In the code, the board is a thread local, and the second field is a new thread. The value is null there.", "mark": ["field"]},
                {"say": "So the shift goes with the logbook now, to each field.", "mark": ["log"], "move": [["fb", "req", 700]],
                 "notes": [["right", "context: [early] on each thread", "mint"]]},
                {"say": "Then the sun comes up again. The stamp is true, and Wanda and the guests fly over the cabbages.",
                 "mark": ["field"], "set": {"field": {"fly": True}}},
                {"say": "In your code, which function checks a value, and tells nobody?", "mark": ["lester"]},
            ],
        },
    ],
}
