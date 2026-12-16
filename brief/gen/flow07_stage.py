"""The stage of lesson flow-07: one story in five chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/flow-07.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       your small railway station, late in the evening, with one train at the platform.
  The people      Becky, who writes the messages; Ralph, who reads fast; Ernie, who copies each message slowly.
  The stake       Ralph has a new daughter, and this is the last train to her.
  The search      Ralph is fast, and he loses a message. Who decides what he gets?
  The first fix   a rule that drops the new message when the slate is full. You think that only Ernie loses messages. Ralph loses them too.
  The turn        ask two questions: does each change count, or only the value of this moment? And who reads?
  The return      Ralph holds his daughter. In your code, who reads the shared flow, and who hears its failure?

What each object is in code: the slate is a `SharedFlow` with its buffer, Becky is the code that emits (and later the sharing coroutine of `stateIn`),
Ernie and Ralph are subscribers, Ernie's tray is his own buffer, the board with one number is a `StateFlow`.
Each number in the text below is a number of the lesson text.

How code is said: `SharedFlow` is "a shared flow", `StateFlow` is "a state flow", `tryEmit` is "try emit", `stateIn` is "state in", `retry` is "retry".

Becky, the slate (later the board) and Ralph stand on one line. Ernie is at the lower left, and the train is at the upper right.
"""

# "req" is a message on its way, "ping" is a question or a look, "kill" is a message that is lost

BECKY = {"shirt": "purple", "skin": "light", "hair": "#c98b45", "bun": True, "face": "right"}

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric railway station. A woman writes messages on a slate in the middle. A man with a typewriter and a traveller read the slate. "
           "A green train stands behind them.",
    "legend": [["a message", "req"], ["a question or a look", "ping"], ["a lost message", "kill"]],
    "view": {"wide": [-350, -206, 700, 432], "phone": [-170, -220, 340, 448]},
    "slots": {
        "left": {"wide": [-196, -186], "phone": [0, -202]},
        "right": {"wide": [196, -186], "phone": [0, -171]},
        "low": {"wide": [0, 206], "phone": [0, 212]},
    },
    "things": {
        "becky": {"kind": "Visitor", "at": [-13, 0], "phone": [-8, 0], "name": "Becky", "tag": "over", "opts": BECKY},
        "slate": {"kind": "WallBoard", "at": [0, 0], "phone": [0, 0], "name": "Slate", "opts": {"rows": ["", ""]}},
        "board": {"kind": "OrderScreen", "at": [0, 0], "phone": [0, 0], "name": "Board", "opts": {"ticket": "1", "word": "platform"}},
        "ralph": {"kind": "Person", "at": [13, 0], "phone": [8, 0], "name": "Ralph", "opts": {"shirt": "blue", "skin": "mid", "hair": "#2a211b", "face": "left"}},
        "ernie": {"kind": "Typist", "at": [0, -13], "phone": [0, -9], "name": "Ernie", "opts": {"shirt": "orange", "skin": "light", "hair": "#8d8d93", "glasses": True, "face": "right"}},
        "tray": {"kind": "LetterTray", "at": [7, -13], "phone": [7, -11], "name": "Ernie's tray"},
        "train": {"kind": "Train", "at": [0, 13], "phone": [-1, 8], "name": "Last train", "tag": "over"},
    },
    "links": {
        "bs": ["becky", "slate"], "sr": ["slate", "ralph"], "se": ["slate", "ernie"],
        "bb": ["becky", "board"], "br": ["board", "ralph"], "be": ["board", "ernie"],
    },
    "steps": [
        {   # chapter 1, part 1: one slow subscriber. The first fix that fails
            "part": 0,
            "title": "Ernie writes slowly, and Ralph loses the message",
            "chips": ["`MutableSharedFlow(...)`", "One buffer for all readers", "A slow reader and a drop rule"],
            "show": ["becky", "slate", "ralph", "ernie", "train"],
            "beats": [
                {"say": "It is late at your railway station. Ralph has a new daughter, and the last train to her leaves soon.",
                 "mark": ["ralph", "train"]},
                {"say": "Becky writes each message on a slate with two lines. Ralph reads fast, and Ernie copies it slowly.",
                 "mark": ["slate"], "set": {"slate": {"rows": ["message", "message"]}}, "move": [["bs", "req", 600], ["sr", "req", 3200], ["se", "slow", 4600]]},
                {"say": "A line is free when both have read it. If no line is free, she drops the new message.",
                 "mark": ["becky"], "move": [["bs", "kill", 3900]]},
                {"say": "Ernie is slow, and Ralph loses messages too. One of them says: new platform.",
                 "mark": ["ralph"], "set": {"ralph": {"sad": True}}, "notes": [["left", "DROP_LATEST: both get 1, 2, 3 of 6", "danger"]]},
                {"say": "In the code, the slate is a shared flow, with one buffer for all. Give Ernie his own tray.",
                 "mark": ["tray"], "add": ["tray"], "set": {"tray": {"letters": 3}, "ralph": {"sad": False}}, "notes": [["right", "his own buffer: both get all six", "mint"]]},
            ],
        },
        {   # chapter 2, part 2: tryEmit
            "part": 1,
            "title": "Becky cannot wait, and the slate says yes or no",
            "chips": ["`tryEmit(value)`", "The slowest reader counts", "A yes for a lost message"],
            "show": ["becky", "slate", "ralph", "ernie", "train", "tray"],
            "set": {"slate": {"rows": ["message", "message"]}, "tray": {"letters": 3}},
            "beats": [
                {"say": "Ernie has his tray, and now Becky is in a hurry. She cannot wait next to a full slate.",
                 "mark": ["becky"]},
                {"say": "So she asks: is a line free? In the code, that is `tryEmit`, and it says yes or no.",
                 "voice": "So she asks: is a line free? In the code, that is try emit, and it says yes or no.",
                 "mark": ["slate"], "move": [["bs", "ping", 400], ["bs", "ping", 3600, "back"]]},
                {"say": "The answer counts what the slowest reader did not take. A slate with two lines takes two messages, and then it says no.",
                 "mark": ["ernie"], "notes": [["left", "2 places: 2 of 6 are true", "plain"]]},
                {"say": "With the drop rule, it always says yes. That does not mean that Ralph got the message.",
                 "mark": ["ralph"], "move": [["bs", "kill", 1500]], "notes": [["right", "DROP_LATEST: 6 of 6 are true", "danger"]]},
                {"say": "What he needs is a thing that always shows his platform.", "mark": ["ralph"]},
            ],
        },
        {   # chapter 3, part 3: StateFlow
            "part": 2,
            "title": "The board has one number, and Ernie has no line for the change",
            "chips": ["`MutableStateFlow(1)`", "Only the value of this moment", "A change that nobody saw"],
            "callout": ["next", "Rule", "Use a `StateFlow` for the state of a thing, and not for a list of its changes."],
            "show": ["becky", "board", "ralph", "ernie", "train"],
            "beats": [
                {"say": "So you hang up a board with one number: his platform. Each person sees the number of this moment.",
                 "mark": ["board"], "move": [["br", "req", 2800]]},
                {"say": "In the code, that is a state flow. Ralph ties his shoe, and the number changes from one to two, and back.",
                 "mark": ["board"], "set": {"board": {"ticket": "2"}}, "move": [["bb", "req", 2600], ["bb", "req", 5300]]},
                {"say": "He looks up, and he sees a one. For him, nothing changed.",
                 "mark": ["ralph"], "set": {"board": {"ticket": "1"}}, "move": [["br", "ping", 300, "back"]]},
                {"say": "Ernie wants the two in his diary, and it is not there. For each change, he needs the slate.",
                 "mark": ["ernie"], "notes": [["left", "a busy reader gets only the newest value", "danger"]]},
                {"say": "The board also compares: an equal number is no news. But who watches the track for it?",
                 "mark": ["board"], "notes": [["right", "an equal value: no reader gets it", "plain"]]},
            ],
        },
        {   # chapter 4, part 4: stateIn and started
            "part": 3,
            "title": "Becky stops after the last reader, and an old number stays",
            "chips": ["`stateIn(scope, started, null)`", "One worker for all readers", "An old value at a new start"],
            "show": ["becky", "board", "ralph", "ernie", "train"],
            "beats": [
                {"say": "Becky does, in the cold. She starts when the first traveller looks, and she stops after the last one.",
                 "mark": ["becky"], "move": [["br", "ping", 1900, "back"], ["bb", "req", 3500]]},
                {"say": "She waits five more seconds, because a traveller often comes back soon. In the code, this is `stateIn` with a start rule.",
                 "voice": "She waits five more seconds, because a traveller often comes back soon. In the code, this is state in with a start rule.",
                 "mark": ["becky"], "notes": [["left", "WhileSubscribed(5_000)", "plain"]]},
                {"say": "Ralph goes for a coffee, and she stops. He comes back, and the board has an old number.",
                 "mark": ["board"], "set": {"board": {"word": "old"}}, "move": [["br", "req", 3800]]},
                {"say": "He runs to that platform, and it is empty.",
                 "mark": ["ralph"], "set": {"ralph": {"sad": True}}},
                {"say": "So let the old number expire, and show an empty board. What else can go wrong?",
                 "mark": ["board"], "set": {"board": {"ticket": "...", "word": "wait"}, "ralph": {"sad": False}}, "notes": [["right", "replayExpirationMillis = 0", "mint"]]},
            ],
        },
        {   # chapter 5, part 5: three traps, and the return
            "part": 4,
            "title": "A photo, a fall on the ice, and fifty Beckys",
            "chips": ["`retry` above `shareIn`", "Who counts as a reader?", "The failure that nobody hears"],
            "show": ["becky", "board", "ralph", "ernie", "train"],
            "beats": [
                {"say": "Three things. A guard only takes a photo of the board, so he is no reader, and Becky never starts.",
                 "mark": ["board"], "notes": [["left", "a read of .value is not a subscription", "danger"]]},
                {"say": "Then she falls on the ice. The board stands still, and no traveller hears why.",
                 "mark": ["becky"], "set": {"becky": {"sad": True}}, "move": [["bb", "kill", 900]]},
                {"say": "In the code, the sharing coroutine failed. Put a `retry` above the share, and she gets up again.",
                 "voice": "In the code, the sharing coroutine failed. Put a retry above the share, and she gets up again.",
                 "mark": ["becky"], "set": {"becky": {"sad": False}}, "move": [["bb", "req", 4600]], "notes": [["right", "retry above shareIn: new values come", "mint"]]},
                {"say": "If each traveller hires his own Becky, you pay fifty. Share one time, in a field.",
                 "mark": ["becky"]},
                {"say": "Ralph holds his daughter. In your code, who reads the shared flow, and who hears its failure?",
                 "mark": ["ralph"], "set": {"board": {"word": "arrived"}}},
            ],
        },
    ],
}
