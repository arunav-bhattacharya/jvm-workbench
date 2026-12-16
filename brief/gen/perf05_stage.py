"""The stage of lesson perf-05: one story in seven chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/perf-05.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       your restaurant on a river boat, with the kitchen under the deck.
  The people      Doreen, who cooks, and Byron, a guest with a cold soup.
  The stake       at the next pier, Byron leaves, and he tells the full town about your soup.
  The search      Byron says forty minutes, and Doreen says six. Where was the soup in between?
  The first fix   you take the time of the kitchen again. It is one number, and it explains nothing.
  The turn        one book under one clock, for all people. Two lines at the same time show the cause.
  The return      the next soup is hot, and Byron stays. Which two logs of your service have two different clocks?

What each object is in code: the book is a recording of JFR, a line is an event, the food lift is a lock, Doreen is your code,
the market boat is the document store, and the photo of the book is a dump.
Each number in the text below is a number of the lesson text.

The book is in the middle, between Doreen and Byron. The food lift is at the upper right, and the thing of the chapter is in front.
"""

# "write" is a line for the book, "req" is a question, "back" is a soup, "kill" is a thing that waits

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric restaurant on a boat. A large open book lies on a desk under a clock. A cook with a white hat, a guest at a small table and a steel food lift are around it.",
    "legend": [["a line for the book", "write"], ["a question", "req"], ["a soup", "back"], ["a thing that waits", "kill"]],
    "view": {"wide": [-350, -206, 700, 424], "phone": [-170, -220, 340, 442]},
    "slots": {
        "left": {"wide": [-190, -186], "phone": [0, -202]},
        "right": {"wide": [190, -186], "phone": [0, -171]},
        "low": {"wide": [0, 196], "phone": [0, 206]},
    },
    "things": {
        "doreen": {"kind": "HeadCook", "at": [-13, 0], "phone": [-8, 0], "name": "Doreen", "tag": "over", "opts": {"shirt": "purple", "skin": "light", "hair": "#a5632f"}},
        "book": {"kind": "ClockBook", "at": [0, 0], "phone": [0, 0], "name": "One book", "opts": {"lines": 2}},
        "byron": {"kind": "BarGuest", "at": [13, 0], "phone": [8, 0], "name": "Byron", "opts": {"plate": True, "shirt": "#9ccfa8", "skin": "deep", "face": "left"}},
        "lift": {"kind": "FoodLift", "at": [0, 13], "phone": [0, 8], "name": "Food lift", "tag": "over"},
        "soup": {"kind": "SoupBowl", "at": [0, -13], "phone": [0, -8], "name": "Cold soup"},
        "photo": {"kind": "OldCamera", "at": [0, -13], "phone": [0, -8], "name": "Your camera"},
        "ask": {"kind": "Form", "at": [0, -13], "phone": [0, -8], "name": "Your questions", "opts": {"rows": [{}, {}, {}]}},
        "waiter": {"kind": "Waiter", "at": [0, -13], "phone": [0, -8], "name": "First waiter", "opts": {"skin": "mid", "face": "right"}},
        "market": {"kind": "SailBoat", "at": [0, -13], "phone": [0, -8], "name": "Market boat"},
        "bell": {"kind": "Bell", "at": [0, -13], "phone": [0, -8], "name": "Bell"},
        "tally": {"kind": "Tally", "at": [0, -13], "phone": [0, -8], "name": "Soups", "opts": {"marks": 2}},
    },
    "links": {
        "db": ["doreen", "book"],
        "bb": ["book", "byron"],
        "lb": ["lift", "book"],
        "sb": ["soup", "book", {"variant": "dashed"}],
        "pb": ["photo", "book", {"variant": "dashed"}],
        "ab": ["ask", "book"],
        "wb": ["waiter", "book"],
        "mb": ["market", "book"],
        "gb": ["bell", "book"],
        "tb": ["tally", "book"],
    },
    "steps": [
        {   # chapter 1, part 1: one log for all that the JVM does. The stake
            "part": 0,
            "title": "Byron says forty minutes, Doreen says six, and both are right",
            "chips": ["`fetch took 46 ms` in your log", "One timer gives one number", "The JVM can write all in one log"],
            "show": ["doreen", "book", "byron", "lift", "soup"],
            "beats": [
                {"say": "Byron gets a cold soup on your river boat. He waited forty minutes, and at the next pier he leaves.",
                 "mark": ["byron"]},
                {"say": "Doreen made it in six. You take the time again, and it is six.",
                 "mark": ["doreen"]},
                {"say": "So you put one book under one clock. Each person writes a line: who, when, and how long.",
                 "mark": ["book"], "set": {"book": {"lines": 6}}, "move": [["db", "write", 500], ["lb", "write", 1300], ["bb", "write", 2100, "back"]]},
                {"say": "In the code, this is Flight Recorder. The JVM writes its own lines too, for each pause and each wait.",
                 "mark": ["book"],
                 "notes": [["left", "workbench.StoreCall: 1049 lines", "sand"], ["right", "jdk.JavaMonitorEnter: 32 lines", "plain"]]},
                {"say": "The boat does not stop for you. How do you read a book that all people use?",
                 "mark": ["book"]},
            ],
        },
        {   # chapter 2, part 2: a recording in a running JVM
            "part": 1,
            "title": "You take a photo of the book, and the kitchen goes on",
            "chips": ["`jcmd <pid> JFR.dump`", "It starts with no restart", "Old pages go away at a limit"],
            "show": ["doreen", "book", "byron", "lift", "photo"],
            "set": {"book": {"lines": 6}},
            "beats": [
                {"say": "You take a photo of the pages. Nobody puts a spoon down for that.",
                 "mark": ["photo"], "set": {"photo": {"flash": True}}, "move": [["pb", "req", 700]]},
                {"say": "In the code, that is a dump. The service lives on, and you have a file.",
                 "mark": ["photo"],
                 "notes": [["left", "Dumped recording \"reports\", 416.3 kB", "plain"], ["right", "is the service still alive? true", "mint"]]},
                {"say": "The book has a limit. When it is full, the oldest page goes away.",
                 "mark": ["book"], "set": {"book": {"lines": 8}}},
                {"say": "So do not start it after the trouble. Leave it on all the time, because you never know which soup gets cold.",
                 "mark": ["book"]},
                {"say": "Now you have a photo with a thousand lines, and one pier less.",
                 "mark": ["byron"]},
            ],
        },
        {   # chapter 3, part 3: ask the file one question at a time
            "part": 2,
            "title": "You ask the photo one question at a time",
            "chips": ["`jfr view latencies-by-type`", "One view for each question", "First ask: who waits?"],
            "show": ["doreen", "book", "byron", "lift", "ask"],
            "set": {"book": {"lines": 8}},
            "beats": [
                {"say": "You do not read a thousand lines. You ask: did the cleaning stop all people?",
                 "mark": ["ask"], "set": {"ask": {"rows": [{"mark": "bad"}, {}, {}]}}, "move": [["ab", "req", 900]],
                 "notes": [["left", "GC: 5 pauses, 41.9 ms in all", "plain"]]},
                {"say": "It did not, so you ask: was the stove too slow? That is not it, and Doreen smiles.",
                 "mark": ["doreen"], "set": {"ask": {"rows": [{"mark": "bad"}, {"mark": "bad"}, {}]}}},
                {"say": "You ask: what did they wait for? The answer has one name in it.",
                 "mark": ["lift"], "set": {"ask": {"rows": [{"mark": "bad"}, {"mark": "bad"}, {"mark": "ok"}]}}, "move": [["ab", "req", 500], ["lb", "kill", 1900]],
                 "notes": [["right", "Java Monitor Blocked: 32 waits, 603 ms", "danger"]]},
                {"say": "In the code, each question is a view, and the lift is a lock.",
                 "mark": ["lift"]},
                {"say": "But the lift is new. It goes up at once, when it goes.",
                 "mark": ["lift"]},
            ],
        },
        {   # chapter 4, part 4: two events at the same time show the cause
            "part": 3,
            "title": "One waiter sleeps in the lift, and one waits in front of it",
            "chips": ["Two events, one clock", "One waits, the second one sleeps", "The lock itself is not slow"],
            "callout": ["next", "Rule", "Look for two events at the same time."],
            "show": ["doreen", "book", "byron", "lift", "waiter"],
            "set": {"book": {"lines": 8}},
            "beats": [
                {"say": "You look for two lines at the same time. This is what your watch cannot do.",
                 "mark": ["book"], "set": {"book": {"hot": [3, 6]}}},
                {"say": "The first line: a waiter with Byron's soup waits in front of the lift.",
                 "mark": ["waiter"], "move": [["wb", "kill", 700]],
                 "notes": [["left", "report-1 waited 36.5 ms", "danger"]]},
                {"say": "The second line, at the same minute: his colleague sits in the lift, and sleeps.",
                 "mark": ["lift"], "set": {"lift": {"busy": True}},
                 "notes": [["right", "report-2: jdk.ThreadSleep with the lock", "danger"]]},
                {"say": "In the code, a thread sleeps and keeps the lock. A faster processor changes nothing here.",
                 "mark": ["lift"]},
                {"say": "So the rule is: rest first, and then take the lift. But yesterday's fish was late too, and the book has no line for that.",
                 "mark": ["waiter"]},
            ],
        },
        {   # chapter 5, part 5: your own events, in four steps
            "part": 4,
            "title": "The market boat needs a line of its own",
            "chips": ["`... extends Event`", "Begin, end, ask, commit", "Nearly free with no recording"],
            "show": ["doreen", "book", "byron", "lift", "market"],
            "set": {"book": {"lines": 6}},
            "beats": [
                {"say": "The fish comes from a market boat. The book knows your kitchen only, and not the river.",
                 "mark": ["market"]},
                {"say": "So you write the line yourself: at the call the start, at the fish the end.",
                 "mark": ["book"], "set": {"book": {"lines": 7, "hot": [7]}}, "move": [["mb", "write", 600], ["mb", "write", 2200]]},
                {"say": "In the code, this is an event of your own. Fill in the details only when somebody reads.",
                 "mark": ["book"],
                 "notes": [["left", "nobody records: 4.4 ns", "mint"], ["right", "recording on: 1126.9 ns", "sand"]]},
                {"say": "It tells you how long, and not why. For the reason, the market boat needs a book of its own.",
                 "mark": ["market"]},
                {"say": "The boat is near the pier. Can you hear it at once when a soup is late?",
                 "mark": ["byron"]},
            ],
        },
        {   # chapter 6, part 6: events while the program runs
            "part": 5,
            "title": "A bell rings while the kitchen works",
            "chips": ["`RecordingStream`", "Your method gets each slow event", "For a dashboard, not for a request"],
            "show": ["doreen", "book", "byron", "lift", "bell"],
            "set": {"book": {"lines": 8}},
            "beats": [
                {"say": "You hang a bell next to the book. It rings for each line that is too long.",
                 "mark": ["bell"], "set": {"bell": {"ringing": True}}, "move": [["gb", "req", 600, "back"]]},
                {"say": "In the code, that is a recording stream. You name the events, and you give a method for each.",
                 "mark": ["bell"],
                 "notes": [["left", "slow store call: shelf-7, 41 ms", "sand"]]},
                {"say": "The lines come in groups, about one group in each second.",
                 "mark": ["book"]},
                {"say": "So it is good for you, and for a light on the wall. It is too late to save the plate in your hand.",
                 "mark": ["bell"]},
                {"say": "Doreen asks for one more number: how many soups did she make?",
                 "mark": ["doreen"]},
            ],
        },
        {   # chapter 7, part 7: method timing. The return
            "part": 6,
            "title": "Each soup gets a mark, and the next one is hot",
            "chips": ["`report-on-exit=method-timing`", "Each call counts", "No change in your code"],
            "show": ["doreen", "book", "byron", "lift", "tally"],
            "set": {"book": {"lines": 8}, "lift": {"bowl": True}},
            "beats": [
                {"say": "A photo says: at this minute, she stirs. It does not say how many times.",
                 "mark": ["doreen"]},
                {"say": "In the code, JDK 25 can count and time each call of one method. You name it at the start, and change no code.",
                 "voice": "In the code, J D K twenty-five can count and time each call of one method. You name it at the start, and change no code.",
                 "mark": ["tally"], "set": {"tally": {"marks": 10}}, "move": [["tb", "write", 900]],
                 "notes": [["left", "countWords: 2,210,000 calls", "plain"]]},
                {"say": "The waiter rests first now. The lift comes up, and the next soup still has its steam.",
                 "mark": ["lift"], "move": [["lb", "back", 600], ["bb", "back", 2200]]},
                {"say": "The pier comes, and Byron orders a second one. He stays on the boat.",
                 "mark": ["byron"]},
                {"say": "Which two logs of your service have two different clocks?",
                 "mark": ["book"]},
            ],
        },
    ],
}
