"""The stage of lesson io-06: one story in five chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/io-06.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       your dental practice, with one chair at the front and treatment rooms at the back.
  The people      Vernon, the dentist at the front, Heidi, who writes the cards, and Rex, who has a bad tooth.
  The stake       Rex has a train at noon, and the room behind him is full.
  The search      who decides where a patient goes? Nobody looks into the mouth. They read only the card.
  The first fix   Heidi writes "quick" on the card, because Rex is in a hurry. Vernon drills, and all the others wait.
  The turn        the card must tell the truth: this one needs a drill, so it goes to the back.
  The return      Rex gets his train. Which card in your code says quick, and is not?

What each object is in code: the chair at the front is the IO thread, the card is the signature of an endpoint, its word is the return type, its stamp is
an annotation, the rooms are the worker threads, and the guest dentists are virtual threads.
Each number in the text below is a number of the lesson text.

How code is said: `Uni` is "Uni", `@Blocking` is "blocking", `@RunOnVirtualThread` is "run on virtual thread", IO is "I O".

The chair is in the middle. The card is at the upper left, Vernon at the upper right, the rooms at the lower right, Heidi and the waiting people at the lower left.
"""

# "req" is a patient, "back" is a finished patient, "write" is a card, "ping" is a look, "kill" is a thing that goes wrong

VERNON = {"shirt": "green", "skin": "light", "hair": "#8a8f99", "glasses": True, "face": "left"}
HEIDI = {"shirt": "pink", "skin": "mid", "hair": "#2a211b", "bun": True, "face": "right"}

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric dental practice. A patient with a bad tooth sits in a chair in the middle. A large card stands at the left, a dentist "
           "stands behind the chair, and small treatment rooms are at the right.",
    "legend": [["a patient", "req"], ["finished", "back"], ["a card", "write"], ["a look", "ping"], ["it goes wrong", "kill"]],
    "view": {"wide": [-350, -206, 700, 424], "phone": [-170, -220, 340, 442]},
    "slots": {
        "left": {"wide": [-196, -186], "phone": [0, -202]},
        "right": {"wide": [196, -186], "phone": [0, -171]},
        "low": {"wide": [0, 196], "phone": [0, 206]},
    },
    "things": {
        "card": {"kind": "RuleCard", "at": [-14, 0], "phone": [-10, 1], "name": "Card", "opts": {"word": "quick"}},
        "chair": {"kind": "DentChair", "at": [0, 0], "phone": [0, 0], "name": "Front chair", "opts": {"light": True}},
        "vernon": {"kind": "Visitor", "at": [0, 13], "phone": [-1, 9], "name": "Vernon", "tag": "over", "opts": VERNON},
        "rooms": {"kind": "BackRooms", "at": [13, 0], "phone": [8, 0], "name": "Rooms", "opts": {"busy": 1}},
        "heidi": {"kind": "Person", "at": [0, -13], "phone": [1, -9], "name": "Heidi", "opts": HEIDI},
        "wait": {"kind": "Crowd", "at": [0, -13], "phone": [1, -9], "name": "Waiting room", "opts": {"people": 4, "face": "right"}},
    },
    "links": {
        "cc": ["card", "chair"], "cr": ["chair", "rooms"], "vc": ["vernon", "chair", {"variant": "dashed"}],
        "hc": ["heidi", "chair", {"variant": "dashed"}], "wc": ["wait", "chair"],
    },
    "steps": [
        {   # chapter 1, part 1: the return type selects the thread
            "part": 0,
            "title": "Nobody looks into the mouth: the card decides who goes where",
            "chips": ["`Uni<Price>` or `Price`", "The return type selects", "Nobody reads the body"],
            "show": ["card", "chair", "vernon", "rooms", "heidi"],
            "beats": [
                {"say": "Rex has a bad tooth, and a train at noon. Who treats him?",
                 "mark": ["chair"]},
                {"say": "Vernon has the one chair at the front, only for a quick look. The long work goes to the rooms at the back.",
                 "mark": ["vernon", "rooms"], "move": [["cr", "req", 3800]]},
                {"say": "Heidi decides, and she opens no mouth. She reads the card: quick, or no word at all.",
                 "mark": ["card", "heidi"]},
                {"say": "In the code, the card is the return type of your endpoint. A `Uni` stays on the IO thread, and a plain value goes to a worker.",
                 "voice": "In the code, the card is the return type of your endpoint. A Uni stays on the I O thread, and a plain value goes to a worker.",
                 "mark": ["card"], "notes": [["left", "Uni<Price>: the IO thread", "mint"], ["right", "Price: a worker thread", "plain"]]},
                {"say": "What if the card is too short for the truth?", "mark": ["heidi"]},
            ],
        },
        {   # chapter 2, part 2: an annotation wins
            "part": 1,
            "title": "A red stamp on the card wins over the word",
            "chips": ["`@Blocking`", "The first rule that fits wins", "Two guides do not agree"],
            "show": ["card", "chair", "vernon", "rooms", "heidi"],
            "set": {"card": {"stamp": True}},
            "beats": [
                {"say": "For that, Heidi has a red stamp. The card can say quick, but with the stamp, the patient goes to the back.",
                 "mark": ["card"], "move": [["cc", "write", 1200], ["cr", "req", 4200]]},
                {"say": "She looks for a stamp first. With no stamp, she reads the word.",
                 "mark": ["heidi"], "move": [["hc", "ping", 700]]},
                {"say": "In the code, the stamp is an annotation, for example blocking. It wins over the return type.",
                 "mark": ["card"], "notes": [["left", "@Blocking Uni: a worker thread", "mint"]]},
                {"say": "The other way is also possible: a plain value with a stamp for the front.",
                 "mark": ["vernon"], "notes": [["right", "@NonBlocking Price: the IO thread", "plain"]]},
                {"say": "So a wrong card has a cure. But today Heidi wants to be nice, and Rex is in a hurry.",
                 "mark": ["heidi", "chair"]},
            ],
        },
        {   # chapter 3, part 3: the wrong label. The first fix fails, then the turn
            "part": 2,
            "title": "A card says quick, the tooth needs a drill, and all people wait",
            "chips": ["`Uni.createFrom().item(find())`", "find() runs before item()", "The label is wrong"],
            "callout": ["next", "Rule", "Uni is a promise that the method does not wait. If it waits, add the stamp."],
            "show": ["card", "chair", "vernon", "rooms", "wait"],
            "set": {"rooms": {"busy": 0}},
            "beats": [
                {"say": "She writes quick on his card. So Rex sits down at the front, and Vernon takes the drill.",
                 "mark": ["card", "vernon"], "move": [["cc", "req", 1200]]},
                {"say": "It takes long. The waiting room fills, and a man who only lost his glove cannot ask for it.",
                 "mark": ["wait"], "move": [["wc", "kill", 3000]], "notes": [["left", "Uni: 1,226 ms, and the small task waits", "danger"]]},
                {"say": "In the code, the method returns a `Uni`, but its body blocks. The type changes the label, and it does not move the work.",
                 "voice": "In the code, the method returns a Uni, but its body blocks. The type changes the label, and it does not move the work.",
                 "mark": ["card"]},
                {"say": "Heidi takes the red stamp, and four rooms open. The same work, with a true card, and the chair at the front is free.",
                 "mark": ["rooms"], "set": {"card": {"stamp": True}, "rooms": {"busy": 4}, "chair": {"empty": True}, "wait": {"people": 1}},
                 "move": [["cr", "req", 1800]], "notes": [["right", "@Blocking Uni: 310 ms", "mint"]]},
            ],
        },
        {   # chapter 4, part 4: the checker of Quarkus
            "part": 3,
            "title": "Heidi looks every two seconds, and a short drill is invisible",
            "chips": ["`warning-exception-time`", "One check each 2 s", "A clean log proves nothing"],
            "show": ["card", "chair", "vernon", "rooms", "heidi"],
            "set": {"chair": {"empty": False}, "rooms": {"busy": 2}},
            "beats": [
                {"say": "Who finds the next wrong card? Heidi puts her head through the door from time to time.",
                 "mark": ["heidi"], "move": [["hc", "ping", 2400]]},
                {"say": "If she hears the drill for too long, she writes it down, with the name of the patient.",
                 "mark": ["heidi"], "move": [["hc", "ping", 600]], "notes": [["left", "limit 2,000 ms: warning at 3,411 ms", "danger"]]},
                {"say": "But a shorter drill can start after one look and stop before the next one. Then her page is clean.",
                 "mark": ["vernon"], "notes": [["right", "a task of 3 s: no warning", "danger"]]},
                {"say": "In the code, the blocked-thread checker of Quarkus looks only every two seconds. So a clean log proves nothing.",
                 "mark": ["chair"]},
                {"say": "Test the cards themselves. And what can you do when all the rooms are full?",
                 "mark": ["card", "rooms"], "set": {"rooms": {"busy": 4}}},
            ],
        },
        {   # chapter 5, part 5: virtual threads, and the return
            "part": 4,
            "title": "Guest dentists for everybody, but only one x-ray machine",
            "chips": ["`@RunOnVirtualThread`", "A new thread for each call", "No limit is left"],
            "show": ["card", "chair", "vernon", "rooms", "wait"],
            "set": {"card": {"word": "guest", "tone": "blue", "stamp": False}, "chair": {"empty": True}, "rooms": {"busy": 4}, "wait": {"people": 4}},
            "beats": [
                {"say": "On some days, two hundred people come. With a fixed number of rooms, they sit and wait.",
                 "mark": ["wait"], "notes": [["left", "200 calls on 20 workers: 1,085 ms", "danger"]]},
                {"say": "So guest dentists come, one for each patient, and nobody waits any more.",
                 "mark": ["rooms"], "set": {"rooms": {"light": True}, "wait": {"people": 1}}, "notes": [["right", "200 virtual threads: 114 ms", "mint"]]},
                {"say": "In the code, this is the annotation run on virtual thread. But then all of them run to the one x-ray machine.",
                 "mark": ["card", "rooms"], "move": [["cr", "kill", 4300]]},
                {"say": "The rooms were also a limit, and now the limit is gone. So count the x-ray keys: a semaphore.",
                 "mark": ["rooms"], "notes": [["right", "with Semaphore(20): 1,067 ms", "sand"]]},
                {"say": "It is noon, and Rex smiles on his train. Which card in your code says quick, and is not?",
                 "mark": ["card"], "set": {"card": {"word": "quick", "tone": "green"}}},
            ],
        },
    ],
}
