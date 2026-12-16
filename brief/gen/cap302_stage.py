"""The stage of lesson cap3-02, one story in seven chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/cap3-02.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       the watch tower of your mountain valley, with a loudspeaker, on the day of a storm.
  The people      Bernard, who speaks from the tower, and Flo, who has sheep on the hill.
  The stake       a storm comes, and Flo must bring her sheep down in time.
  The search      whose names are on the lists, and who hears the word storm?
  The first fix   Bernard calls only the people who wrote the exact word storm. Flo wrote bad weather, and she hears nothing.
  The turn        each word also counts for the wider words, and each person on a list gets an own call, with an own problem.
  The return      the sheep are in the barn, and the storm comes. Which handler in your code hears nothing, with no error?

What each object is in code: Bernard is the bus, the news is an event, the paper list has the subscriptions, a person is a handler, and the ticket is
the handle that takes the name off the list.
Each number in the text below is a number of the lesson text.

How code is said: `in` is "in", `try` is "try", `subscribe` is "subscribe", `CopyOnWriteArrayList` is "copy on write array list".

The tower desk is in the middle, the people are at the upper left and Flo is at the lower right. The list is at the upper right, and the village, the guard or the clock is at the lower left.
"""

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric watch tower desk in a valley. A man speaks into a telephone. A long list with names hangs behind him, people stand on one side, and a woman with a dog waits on the other side.",
    "legend": [["news", "req"], ["an answer or a ticket", "back"], ["a problem", "kill"]],
    "view": {"wide": [-350, -206, 700, 424], "phone": [-170, -220, 340, 442]},
    "slots": {"left": {"wide": [-196, -186], "phone": [0, -202]}, "right": {"wide": [196, -186], "phone": [0, -171]}, "low": {"wide": [0, 196], "phone": [0, 206]}},
    "things": {
        "men": {"kind": "Crowd", "at": [-13, 0], "phone": [-9, 1], "name": "The valley", "tag": "over", "opts": {"people": 4}},
        "ber": {"kind": "CallDesk", "at": [0, 0], "phone": [0, 0], "name": "Bernard", "opts": {"talk": True, "shirt": "blue", "skin": "light", "hair": "#8d8d93"}},
        "flo": {"kind": "Visitor", "at": [13, 0], "phone": [9, -1], "name": "Flo", "opts": {"shirt": "orange", "skin": "mid", "hair": "#3b2a20", "bun": True, "face": "left"}},
        "list": {"kind": "NameList", "at": [0, 13], "phone": [-1, 9], "name": "List of names", "tag": "over", "opts": {"lines": 3}},
        "horn": {"kind": "Horn", "at": [0, -13], "phone": [1, -9], "name": "Loudspeaker"},
        "guard": {"kind": "NoteReader", "at": [0, -13], "phone": [1, -9], "name": "Guard at the door", "opts": {"papers": 1, "shirt": "purple", "skin": "deep", "hair": "#2a211b"}},
        "clock": {"kind": "Stopwatch", "at": [0, -13], "phone": [1, -9], "name": "Clock", "opts": {"value": 0.2}},
    },
    "links": {
        "bm": ["ber", "men"],
        "bf": ["ber", "flo"],
        "bl": ["ber", "list"],
        "bh": ["ber", "horn"],
        "gb": ["guard", "ber"],
        "cb": ["clock", "ber", {"variant": "dashed"}],
    },
    "steps": [
        {   # chapter 1, part 1
            "part": 0,
            "title": "The storm also counts as bad weather, so Flo hears it too",
            "chips": ["`for (key in keysOf(type))`", "The class, then the wider types", "A list that nobody reads"],
            "show": ["men", "ber", "flo", "list", "horn"],
            "beats": [
                {"say": "A storm comes over the mountain. Flo has sheep on the hill, and Bernard speaks from your watch tower.",
                 "mark": ["flo"], "move": [["bf", "req", 3700]]},
                {"say": "The people wrote on a list what they want to hear. Some wrote storm, and Flo wrote bad weather.",
                 "mark": ["list"], "move": [["bl", "req", 2100]]},
                {"say": "Bernard looks only for the exact word storm. So Flo hears nothing, and nothing tells him.",
                 "mark": ["flo"], "set": {"horn": {"on": True}}, "move": [["bm", "req", 900], ["bf", "kill", 2500]], "notes": [["left", "exact class only: [load]", "danger"]]},
                {"say": "Now he reads the list for storm, then for bad weather, and then for all news. In the code, he is the bus.",
                 "mark": ["ber"], "move": [["bf", "req", 2300]], "notes": [["right", "with the wider types: all three hear", "mint"]]},
                {"say": "And who can stand on a list with a narrow word?",
                 "mark": ["list"]},
            ],
        },
        {   # chapter 2, part 2
            "part": 1,
            "title": "A helper who takes any news can also take the storm",
            "chips": ["`fun interface Handler<in E>`", "A wide handler, a narrow place", "A narrow handler, a wide place"],
            "show": ["men", "ber", "flo", "list", "horn"],
            "beats": [
                {"say": "One helper in the village can work with any news. Can he write his name under the word storm?",
                 "mark": ["men"], "move": [["bm", "req", 3600, "back"]]},
                {"say": "Yes, because a storm is news too. The other way is bad: a man for snow cannot help with a fire.",
                 "mark": ["men"], "notes": [["left", "a handler of all: it fits", "mint"], ["right", "a narrow one for all: an error", "danger"]]},
                {"say": "The old clerk refused him, because the words were different. So you write one small word on the list.",
                 "mark": ["list"], "move": [["bl", "kill", 1200]]},
                {"say": "In the code, the word is `in`. The type goes only into the handler, so the compiler knows that it is safe.",
                 "voice": "In the code, the word is in. The type goes only into the handler, so the compiler knows that it is safe.",
                 "mark": ["ber"]},
                {"say": "By the evening, the list is very long.",
                 "mark": ["list"], "set": {"list": {"lines": 7}}},
            ],
        },
        {   # chapter 3, part 3
            "part": 2,
            "title": "The walkers went home, and Bernard still calls them",
            "chips": ["`val handle = subscribe(...)`", "Who signs on, signs off", "A list that only grows"],
            "show": ["men", "ber", "flo", "list", "horn"],
            "set": {"list": {"lines": 7}},
            "beats": [
                {"say": "Each walker in the valley signs the list. Then he goes home, and his name stays.",
                 "mark": ["men"], "move": [["bl", "req", 2600]]},
                {"say": "So Bernard calls a thousand dead numbers before he gets to Flo, and the storm is near.",
                 "mark": ["ber"], "move": [["bm", "kill", 900], ["bm", "kill", 1900], ["bm", "kill", 2900]], "notes": [["left", "no screen closed: 1,001 calls", "danger"]]},
                {"say": "Now each walker gets a ticket with his line on it. At the bus stop he gives it back, and his name goes.",
                 "mark": ["list"], "set": {"list": {"lines": 2}}, "move": [["bl", "back", 4300]], "notes": [["right", "each screen closed: 1 call", "mint"]]},
                {"say": "In the code, `subscribe` returns that ticket. The object that signs on keeps it, and closes it.",
                 "voice": "In the code, subscribe returns that ticket. The object that signs on keeps it, and closes it.",
                 "mark": ["men"]},
                {"say": "Bernard starts to call, and one telephone is dead.",
                 "mark": ["ber"]},
            ],
        },
        {   # chapter 4, part 4
            "part": 3,
            "title": "One dead telephone does not stop the other calls",
            "chips": ["`try { h.handle(e) } catch ...`", "One `try` around each call", "An error that nobody reads"],
            "callout": ["next", "Rule", "Put the `try` in the loop, around one call."],
            "show": ["men", "ber", "flo", "list", "horn"],
            "beats": [
                {"say": "The first man on the list does not answer. The old Bernard throws down the telephone and goes home.",
                 "mark": ["men"], "move": [["bm", "kill", 1500]]},
                {"say": "Flo is the next on the list. She sits in the sun, and nobody told her.",
                 "mark": ["flo"], "notes": [["left", "no try: the text does not go out", "danger"]]},
                {"say": "The new Bernard writes the problem into a book, and he calls the next name.",
                 "mark": ["ber"], "move": [["bf", "req", 2900]], "notes": [["right", "a try for each: the text goes out", "mint"]]},
                {"say": "In the code, put the `try` in the loop, around one handler. And write each error down, or you see only silence.",
                 "voice": "In the code, put the try in the loop, around one handler. And write each error down, or you see only silence.",
                 "mark": ["ber"]},
                {"say": "The next man wants to leave the list, in the middle of the call.",
                 "mark": ["men"]},
            ],
        },
        {   # chapter 5, part 5
            "part": 4,
            "title": "Bernard reads from a copy, so a name can go at any time",
            "chips": ["`CopyOnWriteArrayList`", "The loop keeps the old array", "A list that changes under you"],
            "show": ["men", "ber", "flo", "list", "horn"],
            "beats": [
                {"say": "He says: take my name off. Bernard wipes it off, and now he does not know where he was.",
                 "mark": ["list"], "set": {"list": {"lines": 3, "hot": 2}}, "move": [["bl", "kill", 2700]], "notes": [["left", "ArrayList: an exception", "danger"]]},
                {"say": "So each change makes a new sheet. The call goes on with the old one, down to the last name.",
                 "mark": ["ber"], "move": [["bl", "mine", 1500], ["bf", "req", 4200]]},
                {"say": "The man can still get this one call, because he was on the old sheet.",
                 "mark": ["men"], "move": [["bm", "req", 800]]},
                {"say": "In the code, this is a `CopyOnWriteArrayList`. People read it thousands of times, and change it a few times.",
                 "voice": "In the code, this is a copy on write array list. People read it thousands of times, and change it a few times.",
                 "mark": ["list"], "set": {"list": {"hot": 0}}, "notes": [["right", "8 threads publish with no lock", "mint"]]},
                {"say": "Then the same news comes to the tower two times.",
                 "mark": ["ber"]},
            ],
        },
        {   # chapter 6, part 6
            "part": 5,
            "title": "A guard stops the second copy of the news",
            "chips": ["`chain.foldRight(deliver)`", "Each link calls the next one", "The wrong order of two links"],
            "show": ["men", "ber", "flo", "list", "guard"],
            "beats": [
                {"say": "Two walkers bring the same news about the storm. Nobody wants two calls for it.",
                 "mark": ["guard"], "move": [["gb", "req", 2100]]},
                {"say": "So a guard sits at the door of the tower. He knows the news already, and he sends the second walker away.",
                 "mark": ["guard"], "move": [["gb", "kill", 3700, "back"]], "notes": [["left", "the repeat: 0 handlers", "mint"]]},
                {"say": "Another man counts the walkers. If he sits outside, he counts two, and if he sits inside, he counts one.",
                 "mark": ["guard"], "notes": [["right", "log outside: it sees the repeat", "plain"]]},
                {"say": "In the code, these people are the links of a chain around the delivery. The first link is the outer one.",
                 "mark": ["ber"]},
                {"say": "The calls go out, but today they need so much time.",
                 "mark": ["ber"]},
            ],
        },
        {   # chapter 7, part 7
            "part": 6,
            "title": "A clock at each telephone shows who is slow",
            "chips": ["`timed(\"load\", handler)`", "One wrapper for one handler", "One clock for all calls"],
            "show": ["men", "ber", "flo", "list", "clock"],
            "beats": [
                {"say": "One clock at the door tells the time for all calls together. It does not say who is slow.",
                 "mark": ["clock"], "set": {"clock": {"value": 0.8}}, "notes": [["left", "around all: 302 ms", "plain"]]},
                {"say": "So you put a clock at each telephone. One call is short, and one man tells a long story.",
                 "mark": ["men"], "move": [["bm", "slow", 2200]], "notes": [["right", "load 2 ms, texts 300 ms", "mint"]]},
                {"say": "In the code, the clock is a wrapper around one handler. Work for each event goes into the chain.",
                 "mark": ["clock"]},
                {"say": "Flo got her call in time. Her sheep are in the barn, and the rain comes down on the roof.",
                 "mark": ["flo"], "move": [["bf", "req", 700]]},
                {"say": "In your code, who hears nothing, with no error?",
                 "mark": ["list"]},
            ],
        },
    ],
}
