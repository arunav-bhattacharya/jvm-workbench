"""The stage of lesson cls-03: one story in six chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/cls-03.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       the musical of your school, on its last rehearsal, with one light desk and one cue book.
  The people      Shirley, who has the light desk, and Roland, the director, who must leave before the show.
  The stake       the smallest singer stands in the dark for her only song. Tonight her family sits in the first row.
  The search      why does the light come late, and only the first time?
  The first fix   Shirley writes a new slip for each light. Soon the desk is full of slips, and she finds nothing.
  The turn        the book asks the director one time, and the answer stays on the page. So the first time must be the rehearsal.
  The return      Roland is gone, the singer stands in the light. Which line of your code asks at its first run, and who waits for it?

What each object is in code: Shirley is a thread, the cue book is the class file, a line "ask the director" is an invokedynamic,
Roland is the bootstrap method, the note in ink is the call site, and a slip is the object of a lambda.
Each number in the text below is a number of the lesson text.

Shirley is in the middle, between the singer and Roland. The cue book is at the upper right, and the thing of the chapter is in front.
"""

# "req" is a question to the director, "back" is an answer, "write" is a light, "msg" is a new slip, "kill" is a light that is too late

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric school stage. A woman sits behind a light desk with sliders. A small girl in a star dress stands on a round stage with one lamp. A man, and an open book on a stand, are behind.",
    "legend": [["a question", "req"], ["an answer", "back"], ["a light", "write"], ["a new slip", "msg"]],
    "view": {"wide": [-350, -206, 700, 424], "phone": [-170, -220, 340, 442]},
    "slots": {
        "left": {"wide": [-190, -186], "phone": [0, -202]},
        "right": {"wide": [190, -186], "phone": [0, -171]},
        "low": {"wide": [0, 196], "phone": [0, 206]},
    },
    "things": {
        "singer": {"kind": "SoloStage", "at": [-13, 0], "phone": [-8, 0], "name": "Smallest singer", "tag": "over"},
        "shirley": {"kind": "LightDesk", "at": [0, 0], "phone": [0, 0], "name": "Shirley", "opts": {"shirt": "blue", "skin": "light", "hair": "#8d8790", "glasses": True, "face": "left"}},
        "roland": {"kind": "Person", "at": [13, 0], "phone": [8, 0], "name": "Roland", "opts": {"shirt": "purple", "skin": "deep", "hair": "#2a211b", "face": "left"}},
        "book": {"kind": "LogStand", "at": [0, 13], "phone": [0, 8], "name": "Cue book", "tag": "over", "opts": {"lines": 4}},
        "card": {"kind": "StepCard", "at": [0, -13], "phone": [0, -8], "name": "Light card"},
        "slips": {"kind": "SlipPin", "at": [0, -13], "phone": [0, -8], "name": "Used slips", "opts": {"slips": [" ", " ", " "]}},
        "poster": {"kind": "OrderPaper", "at": [0, -13], "phone": [0, -8], "name": "Text with gaps", "opts": {"lines": 3}},
        "cast": {"kind": "NameList", "at": [0, -13], "phone": [0, -8], "name": "Cast list", "opts": {"lines": 5}},
        "tools": {"kind": "Form", "at": [0, -13], "phone": [0, -8], "name": "Six questions", "opts": {"rows": [{}, {}, {}, {}]}},
    },
    "links": {
        "ss": ["shirley", "singer"],
        "bs": ["book", "shirley"],
        "sr": ["shirley", "roland"],
        "cs": ["card", "shirley"],
        "ps": ["slips", "shirley"],
        "ts": ["poster", "shirley"],
        "as": ["cast", "shirley"],
        "fs": ["tools", "shirley"],
    },
    "steps": [
        {   # chapter 1, part 1: invokedynamic asks for its target one time. The stake
            "part": 0,
            "title": "The light comes late, because the book says only: ask Roland",
            "chips": ["`s -> s + extra`", "The first run asks for a target", "Each later run goes direct"],
            "show": ["singer", "shirley", "roland", "book"],
            "beats": [
                {"say": "It is the last rehearsal of your school musical. The smallest singer begins her only song, and she stands in the dark.",
                 "mark": ["singer"]},
                {"say": "Most lines in Shirley's cue book are complete. But this line says only: ask the director.",
                 "mark": ["book"], "move": [["bs", "req", 900]]},
                {"say": "So she runs to Roland, he decides, and she writes his answer in ink on the page.",
                 "mark": ["roland"], "move": [["sr", "req", 700], ["sr", "back", 2600, "back"], ["ss", "write", 4200]],
                 "notes": [["left", "first run: 772.917 microseconds", "sand"]]},
                {"say": "The second time, she reads the ink, and the light is there at once.",
                 "mark": ["singer"], "set": {"singer": {"light": True}, "shirley": {"on": 1}}, "move": [["ss", "write", 900]],
                 "notes": [["right", "second run: 1.167 microseconds", "mint"]]},
                {"say": "In the code, that line is an invokedynamic, and Roland is its bootstrap method.",
                 "voice": "In the code, that line is an invoke dynamic, and Roland is its bootstrap method.",
                 "mark": ["book"]},
            ],
        },
        {   # chapter 2, part 2: a lambda becomes a private method and one instruction
            "part": 1,
            "title": "The steps were in the book all the time, on the last page",
            "chips": ["`lambda$delay$0(int, int)`", "The body is a private method", "The class comes at the first run"],
            "show": ["singer", "shirley", "roland", "book", "card"],
            "beats": [
                {"say": "But where does Roland get his answer from?",
                 "mark": ["roland"]},
                {"say": "The steps for this light are on a card at the end of the book. The line only tells him which card.",
                 "mark": ["card"], "move": [["cs", "req", 1800]]},
                {"say": "He takes the card, and builds a small switch from it. The switch is on no list of the school.",
                 "mark": ["roland"], "move": [["sr", "back", 1500, "back"]],
                 "notes": [["left", "Class.forName: ClassNotFoundException", "sand"]]},
                {"say": "In the code, the card is a private method with the body of your lambda. The switch is a hidden class.",
                 "mark": ["card"],
                 "notes": [["right", "IndyTour$$Lambda: made at the first run", "plain"]]},
                {"say": "Roland must leave before the show, so the ink is good. But then comes the song with the thunder.",
                 "mark": ["shirley"]},
            ],
        },
        {   # chapter 3, part 3: a captured value costs one object for each run of the line
            "part": 2,
            "title": "A light with its own number costs a new slip each time",
            "chips": ["`s -> s + 5` or `s -> s + extra`", "No captured value, one object", "A captured value, a new object"],
            "show": ["singer", "shirley", "roland", "book", "slips"],
            "beats": [
                {"say": "In this song, the delay is different each time. So Shirley writes a new slip for each light.",
                 "mark": ["shirley"], "set": {"shirley": {"slips": 2}}, "move": [["ss", "write", 1800]]},
                {"say": "After one song, the desk is full. She does not find her pen.",
                 "mark": ["shirley"], "set": {"shirley": {"slips": 5}}},
                {"say": "In the code, the slip is an object with the captured value. A lambda that captures nothing needs only one, for ever.",
                 "mark": ["slips"], "move": [["ps", "msg", 900, "back"], ["ps", "msg", 2300, "back"]],
                 "notes": [["left", "captures one int: 16 bytes for each run", "sand"], ["right", "captures nothing: 0 bytes", "mint"]]},
                {"say": "One slip holds the full costume box, because it reads a field. That is a captured this.",
                 "mark": ["slips"]},
                {"say": "A slip is cheap, and she throws the old ones away. The next light needs a text.",
                 "mark": ["shirley"], "set": {"shirley": {"slips": 0}}},
            ],
        },
        {   # chapter 4, part 4: string concatenation is a recipe with slots
            "part": 3,
            "title": "The text for the wall has gaps, and Roland fills them one time",
            "chips": ["`name + \" at \" + seconds + \" s\"`", "One `+` line, one instruction", "`+` in a loop copies all again"],
            "show": ["singer", "shirley", "roland", "book", "poster"],
            "beats": [
                {"say": "On the wall, the audience reads each song and its time. The text has two gaps.",
                 "mark": ["poster"]},
                {"say": "Roland chooses how to fill them, one time. A new director can find a faster way, and the book stays the same.",
                 "mark": ["roland"], "move": [["sr", "req", 700], ["sr", "back", 2400, "back"]]},
                {"say": "In the code, the text with gaps is the recipe of a string with plus. Do not build it by hand.",
                 "mark": ["poster"],
                 "notes": [["left", "recipe: \\u0001 at \\u0001 s", "sand"]]},
                {"say": "But not the long list of thanks, one name in each turn. There, she copies the full list again each time.",
                 "mark": ["shirley"],
                 "notes": [["right", "a loop with +: the full text again", "danger"]]},
                {"say": "After the thanks comes the cast.",
                 "mark": ["poster"]},
            ],
        },
        {   # chapter 5, part 5: records and type switches use invokedynamic
            "part": 4,
            "title": "The cast list asks Roland too, and the guest list does not",
            "chips": ["`record Cue(String name, ...)`", "A record asks the JDK", "A data class has its own code"],
            "show": ["singer", "shirley", "roland", "book", "cast"],
            "beats": [
                {"say": "The programme needs one line for each person. Your page says: here are the fields, ask Roland.",
                 "mark": ["cast"], "move": [["as", "req", 1200], ["sr", "req", 2600]]},
                {"say": "The guest band brings its own page, and each line is complete.",
                 "mark": ["book"]},
                {"say": "Both look the same, but a different person wrote the words.",
                 "mark": ["cast"],
                 "notes": [["left", "Cue[name=thunder, seconds=90]", "plain"], ["right", "KCue(name=thunder, seconds=90)", "plain"]]},
                {"say": "In the code, a Java record asks the JDK that runs it. A Kotlin data class has the full method in its own file.",
                 "voice": "In the code, a Java record asks the J D K that runs it. A Kotlin data class has the full method in its own file.",
                 "mark": ["cast"]},
                {"say": "Now all the ink is there. Then, at six, one new line comes in, and Roland sits in the train.",
                 "mark": ["roland"]},
            ],
        },
        {   # chapter 6, part 6: call a bootstrap method with your own code. The return
            "part": 5,
            "title": "Shirley asks the six questions herself, and writes the ink",
            "chips": ["`LambdaMetafactory.metafactory`", "Six arguments, one call site", "Only for names known at run time"],
            "callout": ["next", "Rule", "A line asks one time. Let it ask before the first user waits."],
            "show": ["singer", "shirley", "book", "tools"],
            "beats": [
                {"say": "She thinks about what he always asks. It is never magic, only the same six questions.",
                 "mark": ["tools"]},
                {"say": "So she answers them herself, and writes the ink.",
                 "mark": ["shirley"], "set": {"tools": {"rows": [{"mark": "ok"}, {"mark": "ok"}, {"mark": "ok"}, {"mark": "ok"}]}}, "move": [["fs", "req", 600], ["bs", "back", 2200, "back"]],
                 "notes": [["left", "metafactory(...): a ConstantCallSite", "sand"]]},
                {"say": "In the code, the bootstrap method is a normal static method, and you can call it. Do it only when a framework needs it.",
                 "mark": ["tools"]},
                {"say": "The show begins. The smallest singer stands in the light from her first word, and her father cries.",
                 "mark": ["singer"], "set": {"singer": {"light": True}, "shirley": {"on": 5}}, "move": [["ss", "write", 600]]},
                {"say": "Which line of your code asks at its first run, and who waits for it?",
                 "mark": ["book"]},
            ],
        },
    ],
}
