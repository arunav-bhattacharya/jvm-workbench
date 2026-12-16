"""The stage of lesson cls-07: one story in six chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/cls-07.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       your ice show on tour, in the middle of the evening.
  The people      Bonnie, who skates, and Trevor, who has the show book.
  The stake       Bonnie falls each evening in the same number, and nobody knows why. If she falls tonight, the tour ends.
  The search      what goes wrong in her number? Someone must measure it, and the show cannot stop.
  The first fix   Trevor wants to put a new page into the book in the middle of the show. Nobody can find it, and all stands still.
  The turn        he writes over the old text only: one small line at the start of her number, and one at its end.
  The return      the book counts a turn that nobody saw. Bonnie leaves it out, and she lands. What can you measure in your service with no restart?

What each object is in code: the show book holds the classes, Trevor is the agent, Bonnie's number is a method,
Bonnie is an object that already exists, and the guard at the ice is a proxy.
Each number in the text below is a number of the lesson text.

Trevor is in the middle, between the ice and the guard. The show book is at the upper right, and the thing of the chapter is in front.
"""

# "req" is a page before its use, "write" is a new text in the book, "back" is a measured time, "kill" is a change that the book refuses

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric ice show. A woman skates on a small round rink. A man stands at a counter with the sign show. An open book on a stand and a guard are at the sides.",
    "legend": [["a page before its use", "req"], ["a new text", "write"], ["a measured time", "back"], ["a refused change", "kill"]],
    "view": {"wide": [-350, -206, 700, 424], "phone": [-170, -220, 340, 442]},
    "slots": {
        "left": {"wide": [-190, -186], "phone": [0, -202]},
        "right": {"wide": [190, -186], "phone": [0, -171]},
        "low": {"wide": [0, 196], "phone": [0, 206]},
    },
    "things": {
        "ice": {"kind": "IceRink", "at": [-13, 0], "phone": [-8, 0], "name": "Bonnie", "tag": "over"},
        "trevor": {"kind": "ServiceDesk", "at": [0, 0], "phone": [0, 0], "name": "Trevor", "opts": {"sign": "show", "shirt": "purple", "skin": "light", "hair": "#8a4b2a", "glasses": True, "face": "left"}},
        "guard": {"kind": "Person", "at": [13, 0], "phone": [8, 0], "name": "Ice guard", "opts": {"shirt": "blue", "skin": "deep", "hair": "#2a211b", "face": "left"}},
        "book": {"kind": "LogStand", "at": [0, 13], "phone": [0, 8], "name": "Show book", "tag": "over", "opts": {"lines": 5}},
        "pages": {"kind": "LetterTray", "at": [0, -13], "phone": [0, -8], "name": "Next pages"},
        "watch": {"kind": "Stopwatch", "at": [0, -13], "phone": [0, -8], "name": "Time", "opts": {"value": 0.3}},
        "sheet": {"kind": "Form", "at": [0, -13], "phone": [0, -8], "name": "New page", "opts": {"rows": [{}, {}]}},
        "door": {"kind": "FrontDoor", "at": [0, -13], "phone": [0, -8], "name": "Back door"},
        "line": {"kind": "RuleCard", "at": [0, -13], "phone": [0, -8], "name": "Two small lines", "opts": {"word": "now()", "tone": "green", "lines": 2}},
        "tally": {"kind": "Tally", "at": [0, -13], "phone": [0, -8], "name": "Turns", "opts": {"marks": 0}},
    },
    "links": {
        "ti": ["ice", "trevor"],
        "tb": ["trevor", "book"],
        "tg": ["trevor", "guard"],
        "pt": ["pages", "trevor"],
        "wt": ["watch", "trevor"],
        "st": ["sheet", "trevor"],
        "dt": ["door", "trevor"],
        "lt": ["line", "trevor"],
        "yt": ["tally", "trevor"],
    },
    "steps": [
        {   # chapter 1, part 1: an agent sees each class before it loads. The stake
            "part": 0,
            "title": "Trevor sees each page before a skater uses it",
            "chips": ["`-javaagent:agent.jar`", "`premain` runs before `main`", "It can change the bytes of a class"],
            "show": ["ice", "trevor", "guard", "book", "pages"],
            "beats": [
                {"say": "In your ice show, Bonnie falls each evening in the same number. If she falls tonight, the tour ends.",
                 "mark": ["ice"], "set": {"ice": {"fall": True}}},
                {"say": "The show works from one book. Trevor gets each page just before a skater uses it, and he can change it.",
                 "mark": ["trevor"], "move": [["pt", "req", 1500], ["tb", "write", 3200]]},
                {"say": "In the code, Trevor is a Java agent, and a page is a class. He starts before your main method.",
                 "mark": ["trevor"],
                 "notes": [["left", "classes already loaded: 875", "plain"]]},
                {"say": "Some pages were in use before he came. He did not see them.",
                 "mark": ["book"],
                 "notes": [["right", "loading AgentTarget (1376 bytes)", "sand"]]},
                {"say": "And Bonnie's page is one of them. She is on the ice now.",
                 "mark": ["ice"], "set": {"ice": {"fall": False}}},
            ],
        },
        {   # chapter 2, part 2: change a method of a loaded class
            "part": 1,
            "title": "He changes her number, and she does not stop for it",
            "chips": ["`inst.retransformClasses(...)`", "Old objects, new body", "A call in the middle ends the old way"],
            "show": ["ice", "trevor", "guard", "book", "watch"],
            "beats": [
                {"say": "Trevor wants to know how long her number takes. So he puts a new text over the old one.",
                 "mark": ["trevor"], "move": [["tb", "write", 1900]]},
                {"say": "Bonnie is in the middle of it, and she ends it in the old way. The next time, she skates the new text.",
                 "mark": ["ice"], "set": {"ice": {"jump": True}},
                 "notes": [["left", "first call: old body, second call: new body", "plain"]]},
                {"say": "In the code, the object points to its class, and the class has a new body now. Nobody starts again.",
                 "mark": ["book"]},
                {"say": "The first time comes back. It is one number, and it does not explain the fall.",
                 "mark": ["watch"], "move": [["wt", "back", 700]],
                 "notes": [["right", "StageClock.now took 5750 ns", "mint"]]},
                {"say": "He needs more, so he writes a full new page.",
                 "mark": ["trevor"], "set": {"ice": {"jump": False}}},
            ],
        },
        {   # chapter 3, part 3: what the JVM refuses: a new field or a new method
            "part": 2,
            "title": "The book takes a new text, and it refuses a new page",
            "chips": ["`private long calls;` added late", "Only the body can change", "A new field needs a place"],
            "show": ["ice", "trevor", "guard", "book", "sheet"],
            "beats": [
                {"say": "The page has a place for each turn of Bonnie. Trevor pushes it in, and the book does not close any more.",
                 "mark": ["sheet"], "move": [["st", "write", 500], ["tb", "kill", 2200]],
                 "notes": [["left", "new field: redefinition failed", "danger"]]},
                {"say": "Each skater knows her place by the number of the page. One page more, and all stand on the wrong spot.",
                 "mark": ["book"]},
                {"say": "In the code, each object has a fixed place for each field. So a loaded class accepts new bodies only.",
                 "mark": ["book"],
                 "notes": [["right", "new body: accepted", "mint"]]},
                {"say": "He takes the page out, and the show goes on.",
                 "mark": ["trevor"]},
                {"say": "His own notes go into his own notebook. But he hears a voice behind him.",
                 "mark": ["trevor"]},
            ],
        },
        {   # chapter 4, part 4: an agent that comes late gives a warning
            "part": 3,
            "title": "He came through the back door, and one day it is closed",
            "chips": ["`EnableDynamicAgentLoading`", "A late agent gives a warning", "A future JDK refuses it"],
            "show": ["ice", "trevor", "guard", "book", "door"],
            "beats": [
                {"say": "It is the manager of the hall. Trevor was late tonight, and he came in through the back door.",
                 "mark": ["door"], "move": [["dt", "req", 1800]]},
                {"say": "Today she only warns him. One day, she says, this door is closed.",
                 "mark": ["door"],
                 "notes": [["left", "WARNING: ... loaded dynamically", "sand"]]},
                {"say": "In the code, a late agent is a dynamic load. A future JDK refuses it, and nobody knows the version yet.",
                 "voice": "In the code, a late agent is a dynamic load. A future J D K refuses it, and nobody knows the version yet.",
                 "mark": ["trevor"]},
                {"say": "So for your production system, let the agent come through the front door, with the flag at the start.",
                 "mark": ["trevor"],
                 "notes": [["right", "with -javaagent: no warning", "mint"]]},
                {"say": "He promises it. Then he has one good idea, and it needs only two lines.",
                 "mark": ["trevor"]},
            ],
        },
        {   # chapter 5, part 5: advice copies your code into the method
            "part": 4,
            "title": "One line at the start, one at the end, and they are in her text",
            "chips": ["`@Advice.OnMethodEnter`", "The code goes into the method", "No call, only a copy"],
            "callout": ["next", "Rule", "Into a loaded class, write only between the lines that are there."],
            "show": ["ice", "trevor", "guard", "book", "line"],
            "beats": [
                {"say": "Over the first word of each turn he writes: count one. Over the last word he writes: look at the clock.",
                 "mark": ["line"], "move": [["lt", "write", 600], ["tb", "write", 2200]]},
                {"say": "Nobody stands next to Bonnie and counts. The count is in her own text now.",
                 "mark": ["ice"]},
                {"say": "In the code, that is advice from Byte Buddy. It copies your lines into the method, and does not call you.",
                 "mark": ["book"],
                 "notes": [["left", "0: getstatic Counter.calls", "sand"], ["right", "then the old body: aload_1, areturn", "plain"]]},
                {"say": "So the lines can use only things that Bonnie can reach from the ice.",
                 "mark": ["line"]},
                {"say": "The music starts. The guard at the ice counts too, with his fingers.",
                 "mark": ["guard"]},
            ],
        },
        {   # chapter 6, part 6: a proxy or an agent. The return
            "part": 5,
            "title": "The guard counts one turn, and the book counts four",
            "chips": ["`this.play(cue)` in `playAll`", "A proxy sees calls from outside", "An agent sees each call"],
            "show": ["ice", "trevor", "guard", "book", "tally"],
            "beats": [
                {"say": "The guard sees Bonnie go in. He counts one, because he stands at the door.",
                 "mark": ["guard"],
                 "notes": [["left", "JDK proxy: 1 of 4 calls", "danger"]]},
                {"say": "The book counts four. She does three turns more inside, and the last one is in no plan.",
                 "mark": ["tally"], "set": {"tally": {"marks": 4, "total": "4"}}, "move": [["yt", "back", 600]],
                 "notes": [["right", "agent with advice: 4 of 4 calls", "mint"]]},
                {"say": "In the code, a proxy that forwards does not see a call on this. An agent sees each call, but it is slow at first.",
                 "mark": ["trevor"]},
                {"say": "Bonnie leaves the last turn out. She jumps, she lands, and the hall stands up.",
                 "mark": ["ice"], "set": {"ice": {"jump": True}}},
                {"say": "What do you want to measure in your own service, with no restart and no new field?",
                 "mark": ["trevor"]},
            ],
        },
    ],
}
