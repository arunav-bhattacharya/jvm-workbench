"""The stage of lesson cls-04: one story in seven chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/cls-04.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       your film studio, at the gate, on the day of the big scene.
  The people      Dexter, the star, who must learn his text, and Lenny, who stands in for him at the gate.
  The stake       the camera rolls at noon, and each minute somebody wants something from Dexter.
  The search      can one man at the gate take all the questions, and how far does he go?
  The first fix   Lenny passes each question on, with no thought. So the gate does not know him, and letters get lost in envelopes.
  The turn        Lenny learns four rules: answer for yourself, walk the round yourself, repeat only the small thing, and open the envelope.
  The return      at noon, Dexter knows his text. Who stands in front of your own object, and what does it pass on?

What each object is in code: Dexter is the target, Lenny is the proxy, his rule for a question is the handler,
the director behind the camera is the caller, and the notebook is the log.
Each number in the text below is a number of the lesson text.

Lenny is in the middle, between the camera and Dexter. The director is at the upper right, and the thing of the chapter is in front.
"""

# "req" is a request, "back" is an answer, "write" is a note, "heavy" is a letter in an envelope, "kill" is a thing that goes wrong

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric film studio. A man with a gold scarf and dark glasses stands behind the counter of the gate. A second man, who looks the same, is at the side. A film camera and a director are behind.",
    "legend": [["a request", "req"], ["an answer", "back"], ["a letter", "heavy"], ["a thing that goes wrong", "kill"]],
    "view": {"wide": [-350, -206, 700, 424], "phone": [-170, -220, 340, 442]},
    "slots": {
        "left": {"wide": [-190, -186], "phone": [0, -202]},
        "right": {"wide": [190, -186], "phone": [0, -171]},
        "low": {"wide": [0, 196], "phone": [0, 206]},
    },
    "things": {
        "camera": {"kind": "FilmCamera", "at": [-13, 0], "phone": [-8, 0], "name": "Big scene", "tag": "over"},
        "lenny": {"kind": "StarDesk", "at": [0, 0], "phone": [0, 0], "name": "Lenny"},
        "dexter": {"kind": "MovieStar", "at": [13, 0], "phone": [8, 0], "name": "Dexter"},
        "director": {"kind": "Visitor", "at": [0, 13], "phone": [0, 8], "name": "Director", "tag": "over", "opts": {"shirt": "green", "skin": "light", "hair": "#8d8790", "glasses": True, "face": "left"}},
        "log": {"kind": "LogBook", "at": [0, -13], "phone": [0, -8], "name": "Notebook", "opts": {"label": "log"}},
        "cards": {"kind": "TagDrawer", "at": [0, -13], "phone": [0, -8], "name": "Lenny's cards"},
        "list": {"kind": "NameList", "at": [0, -13], "phone": [0, -8], "name": "Guard's list", "opts": {"lines": 5}},
        "mail": {"kind": "LetterTray", "at": [0, -13], "phone": [0, -8], "name": "Letter", "opts": {"letters": 1}},
        "day": {"kind": "Form", "at": [0, -13], "phone": [0, -8], "name": "Plan of the day", "opts": {"rows": [{}, {}]}},
        "taxi": {"kind": "Taxi", "at": [1, -12], "phone": [1, -8], "name": "Taxi", "opts": {"n": 1, "wait": True}},
        "watch": {"kind": "Stopwatch", "at": [0, -13], "phone": [0, -8], "name": "Time", "opts": {"value": 0.08}},
    },
    "links": {
        "cl": ["camera", "lenny", {"variant": "dashed"}],
        "dl": ["director", "lenny"],
        "ld": ["lenny", "dexter"],
        "ol": ["log", "lenny"],
        "kl": ["cards", "lenny"],
        "nl": ["list", "lenny"],
        "ml": ["mail", "lenny", {"variant": "dashed"}],
        "yl": ["day", "lenny"],
        "tl": ["taxi", "lenny"],
        "wl": ["watch", "lenny", {"variant": "dashed"}],
    },
    "steps": [
        {   # chapter 1, part 1: a proxy is a class that you can write by hand. The stake
            "part": 0,
            "title": "A man with the same scarf stands at the gate in place of Dexter",
            "chips": ["`Wardrobe w = ...`", "A proxy in front of an object", "Interfaces only"],
            "show": ["camera", "lenny", "dexter", "director", "log"],
            "beats": [
                {"say": "The big scene of your film is at noon. But Dexter cannot learn his text, because each minute somebody needs an answer.",
                 "mark": ["dexter"], "move": [["dl", "req", 1500], ["ld", "req", 2900]]},
                {"say": "So you put Lenny at the gate, with the same scarf and the same glasses. Nobody sees a difference.",
                 "mark": ["lenny"]},
                {"say": "He writes each request into his notebook, and then he passes it on.",
                 "mark": ["log"], "move": [["dl", "req", 500], ["ol", "write", 1600, "back"], ["ld", "req", 2500]]},
                {"say": "In the code, Lenny is a proxy, and Dexter is the target. The rule for each call is the handler.",
                 "mark": ["lenny", "dexter"],
                 "notes": [["left", "handler: costumes[Hamlet]", "sand"], ["right", "answer: 3", "mint"]]},
                {"say": "It is magic, the director thinks. But Lenny shows her his case.",
                 "mark": ["director"]},
            ],
        },
        {   # chapter 2, part 2: the generated class has one field for each method
            "part": 1,
            "title": "The case has one card for each question, and nothing more",
            "chips": ["`jdk.proxy1.$Proxy0`", "One field for each method", "All calls go to one handler"],
            "show": ["camera", "lenny", "dexter", "director", "cards"],
            "beats": [
                {"say": "It has one card for each question that Dexter knows. Lenny wrote them all this morning.",
                 "mark": ["cards"]},
                {"say": "For each question, he takes the card, puts the details in a bag, and follows one rule.",
                 "mark": ["lenny"], "move": [["dl", "req", 500], ["kl", "write", 1700]]},
                {"say": "In the code, the JDK writes this class for you. Each method packs its arguments and calls your handler.",
                 "voice": "In the code, the J D K writes this class for you. Each method packs its arguments and calls your handler.",
                 "mark": ["lenny"],
                 "notes": [["left", "fields [m0, m1, m2, m3, m4]", "plain"]]},
                {"say": "Two of the cards are for the questions about costumes. The other three are about Lenny himself.",
                 "mark": ["cards"],
                 "notes": [["right", "m0 to m2: hashCode, equals, toString", "plain"]]},
                {"say": "And those three make trouble at lunch.",
                 "mark": ["lenny"]},
            ],
        },
        {   # chapter 3, part 3: equals, hashCode and toString reach the handler too
            "part": 2,
            "title": "The guard asks: are you Lenny? And Dexter answers no",
            "chips": ["`m.invoke(target, args)`", "The target answers for the proxy", "The list never finds the proxy"],
            "callout": ["next", "Rule", "Answer for yourself first, and then pass on the rest."],
            "show": ["camera", "lenny", "dexter", "director", "list"],
            "beats": [
                {"say": "The guard has a list of all people in the studio. He looks at Lenny, and asks: are you the man on my list?",
                 "mark": ["list"], "move": [["nl", "req", 1800]]},
                {"say": "Lenny passes each question on. So Dexter answers, and he says no.",
                 "mark": ["dexter"], "move": [["ld", "req", 500], ["ld", "kill", 1900, "back"], ["nl", "kill", 3400, "back"]],
                 "notes": [["left", "p.equals(p): false", "danger"]]},
                {"say": "So the guard cannot take Lenny off the list. He gets no lunch, and he cannot go home.",
                 "mark": ["list"],
                 "notes": [["right", "listeners.remove(p): false", "danger"]]},
                {"say": "In the code, equals, hash code and to string reach your handler too. Answer them for the proxy.",
                 "mark": ["lenny"]},
                {"say": "Now Lenny says his own name. Then a letter comes from Dexter.",
                 "mark": ["dexter"]},
            ],
        },
        {   # chapter 4, part 4: an exception can get two wrappers
            "part": 3,
            "title": "The bad news sits in two envelopes, and nobody reads it",
            "chips": ["`catch (IOException e)`", "`Method.invoke` wraps the exception", "The proxy can wrap it again"],
            "show": ["camera", "lenny", "dexter", "director", "mail"],
            "beats": [
                {"say": "Dexter writes to the director: my costume did not come. The office adds a grey envelope.",
                 "mark": ["dexter"], "move": [["ld", "heavy", 2200, "back"]]},
                {"say": "Lenny does not know grey envelopes. So he puts it in a second one, and carries it to her.",
                 "mark": ["mail"], "move": [["ml", "heavy", 700], ["dl", "heavy", 2300, "back"]],
                 "notes": [["left", "fetch: UndeclaredThrowableException", "danger"]]},
                {"say": "She looks for a letter, and finds only an envelope. So she does nothing.",
                 "mark": ["director"]},
                {"say": "In the code, the first wrapper comes from the call by reflection. The second comes from the proxy.",
                 "mark": ["mail"]},
                {"say": "Lenny learns to open the grey one, and to hand over the letter. The costume comes, and it is ten.",
                 "mark": ["lenny"],
                 "notes": [["right", "throw e.getCause(): IOException", "mint"]]},
            ],
        },
        {   # chapter 5, part 5: in a default method, the handler decides what this is
            "part": 4,
            "title": "When Dexter does the morning round, the notebook stays empty",
            "chips": ["`default int total(...)`", "The body calls on `this`", "`invokeDefault` keeps the proxy"],
            "show": ["camera", "lenny", "dexter", "director", "day"],
            "beats": [
                {"say": "The morning round is one request with two small ones in it. Who walks it?",
                 "mark": ["day"], "move": [["yl", "req", 1500]]},
                {"say": "When Dexter walks it, he asks himself the two small questions. They never pass the gate.",
                 "mark": ["dexter"], "move": [["ld", "req", 900]],
                 "notes": [["left", "to the target: saw [total]", "sand"]]},
                {"say": "When Lenny walks it, each small question comes to him, and he writes it down.",
                 "mark": ["lenny"], "move": [["yl", "req", 900], ["yl", "req", 2100]],
                 "notes": [["right", "invokeDefault: [total, minutes, minutes]", "mint"]]},
                {"say": "In the code, the round is a default method. Your handler decides who this is.",
                 "mark": ["lenny"]},
                {"say": "Lenny takes the round. At eleven, he has to call a taxi.",
                 "mark": ["day"]},
            ],
        },
        {   # chapter 6, part 6: retry the calls inside a default method, not the method
            "part": 5,
            "title": "He repeats the full order, and two taxis wait at the gate",
            "chips": ["`confirm(hold(guest))`", "A retry of both steps", "The first seat stays held"],
            "show": ["camera", "lenny", "dexter", "director", "taxi"],
            "beats": [
                {"say": "Hold a taxi, then confirm it: two steps, and the line breaks in the second one.",
                 "mark": ["lenny"], "move": [["tl", "req", 700, "back"], ["tl", "kill", 2300, "back"]]},
                {"say": "So Lenny starts again from the beginning. Now there are two taxis, and one of them waits for nobody.",
                 "mark": ["taxi"], "set": {"taxi": {"n": 2}}, "move": [["tl", "req", 500, "back"], ["tl", "req", 1700, "back"]],
                 "notes": [["left", "saw [hold, confirm H1, hold, confirm H3]", "danger"]]},
                {"say": "In the code, the proxy repeated the full default method, and no error told you.",
                 "mark": ["lenny"]},
                {"say": "So he repeats only the small step that failed. One taxi, one guest.",
                 "mark": ["taxi"], "set": {"taxi": {"n": 1}}, "move": [["tl", "req", 700, "back"]],
                 "notes": [["right", "saw [hold, confirm H1, confirm H1]", "mint"]]},
                {"say": "The director looks at the clock. Is Lenny not too slow?",
                 "mark": ["director"]},
            ],
        },
        {   # chapter 7, part 7: the price of a proxy. The return
            "part": 6,
            "title": "Lenny costs almost nothing, and at noon Dexter knows his text",
            "chips": ["`Proxy.newProxyInstance`", "One class for each interface list", "Nanoseconds for each call"],
            "show": ["camera", "lenny", "dexter", "director", "watch"],
            "beats": [
                {"say": "To teach him took one morning. A question at the gate takes a blink.",
                 "mark": ["lenny"],
                 "notes": [["left", "first proxy: 12,400 to 14,500 microseconds", "sand"]]},
                {"say": "In the code, the class costs about a millisecond, one time. A call costs a few nanoseconds.",
                 "mark": ["watch"], "move": [["dl", "req", 500], ["ld", "req", 1300]],
                 "notes": [["right", "one call: about 5 nanoseconds", "mint"]]},
                {"say": "Compare that with the work behind the gate, and not with zero.",
                 "mark": ["dexter"]},
                {"say": "It is noon. The camera rolls, and Dexter says his text with no mistake.",
                 "mark": ["camera"], "set": {"camera": {"on": True}}},
                {"say": "Who stands in front of your own object, and what does it pass on with no thought?",
                 "mark": ["lenny"]},
            ],
        },
    ],
}
