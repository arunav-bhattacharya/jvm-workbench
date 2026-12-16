"""The stage of lesson dop-01: one story in six chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/dop-01.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       your book bus, on the yard of a small school.
  The people      Penny, who sits at the desk, and Sonny, who borrows a book for his sister.
  The stake       the bus comes again in three weeks only. If the form is wrong, his sister gets no book.
  The search      two forms look the same, and they are not. What does a form need, so that you can trust it?
  The first fix   Penny keeps copies of the form by hand, in three places. She forgets one box in each of them.
  The turn        one form in a clear sleeve, a clerk who checks each one, and a copy of the list that no pen can reach.
  The return      his sister gets the book, and the old form stays true. Which class of yours is only a form?

What each object is in code: the form in the sleeve is a record, a box on it is a component, Penny is the compact constructor,
the page with the titles is a list, and the bus is the program that keeps the forms.
Each number in the text below is a number of the lesson text.

The form is in the middle, between Penny and Sonny. The bus is at the upper right, and the thing of the chapter is in front.
"""

# "req" is a form that somebody brings, "write" is a word on the form, "kill" is a form that does not pass, "back" is a book or a good answer

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric school yard with a book bus. A large form in a clear sleeve stands on a small desk. A woman with glasses, a boy and a blue bus full of books are around it.",
    "legend": [["a form comes", "req"], ["a word on the form", "write"], ["a form that does not pass", "kill"], ["a good answer", "back"]],
    "view": {"wide": [-350, -206, 700, 424], "phone": [-170, -220, 340, 442]},
    "slots": {
        "left": {"wide": [-190, -186], "phone": [0, -202]},
        "right": {"wide": [190, -186], "phone": [0, -171]},
        "low": {"wide": [0, 196], "phone": [0, 206]},
    },
    "things": {
        "penny": {"kind": "Visitor", "at": [-13, 0], "phone": [-8, 0], "name": "Penny", "tag": "over", "opts": {"shirt": "purple", "skin": "light", "hair": "#a5632f", "bun": True, "glasses": True, "face": "right"}},
        "form": {"kind": "LoanForm", "at": [0, 0], "phone": [0, 0], "name": "The form", "opts": {"filled": 1}},
        "sonny": {"kind": "Person", "at": [13, 0], "phone": [8, 0], "name": "Sonny", "opts": {"shirt": "yellow", "skin": "deep", "hair": "#2a211b", "face": "left"}},
        "bus": {"kind": "BookBus", "at": [0, 13], "phone": [0, 8], "name": "Book bus", "tag": "over"},
        "old": {"kind": "Form", "at": [0, -13], "phone": [0, -8], "name": "Old copies", "opts": {"rows": [{}, {}, {}]}},
        "stamp": {"kind": "Tool", "at": [0, -13], "phone": [0, -8], "name": "Her case"},
        "bag": {"kind": "Parcel", "at": [0, -13], "phone": [0, -8], "name": "Wet box", "opts": {"empty": True}},
        "crate": {"kind": "BookCart", "at": [0, -13], "phone": [0, -8], "name": "Book cart", "opts": {"books": 3}},
        "log": {"kind": "Ledger", "at": [0, -13], "phone": [0, -8], "name": "Bus diary"},
        "copy": {"kind": "CopyMachine", "at": [0, -13], "phone": [0, -8], "name": "New form"},
    },
    "links": {
        "pf": ["penny", "form"],
        "fs": ["form", "sonny"],
        "bf": ["bus", "form"],
        "of": ["old", "form", {"variant": "dashed"}],
        "tf": ["stamp", "form"],
        "gf": ["bag", "form"],
        "cf": ["crate", "form"],
        "lf": ["log", "form", {"variant": "dashed"}],
        "nf": ["copy", "form"],
    },
    "steps": [
        {   # chapter 1, part 1: a record is its components, javac writes the rest. The stake
            "part": 0,
            "title": "Penny writes the form in three places, and forgets a box",
            "chips": ["`record Shelfmark(...)`", "Write the data one time", "The compiler writes the rest"],
            "show": ["penny", "form", "sonny", "bus", "old"],
            "beats": [
                {"say": "Sonny wants a book for his sister. The bus comes back in three weeks only, so the form must be right.",
                 "mark": ["sonny"], "move": [["fs", "req", 700, "back"]]},
                {"say": "Penny gives him a book from the wrong shelf. Her two forms look the same.",
                 "mark": ["penny"], "move": [["fs", "kill", 900]]},
                {"say": "She keeps copies of the form by hand. When the box for the shelf came, she forgot it there.",
                 "mark": ["old"], "set": {"old": {"rows": [{"mark": "bad"}, {"mark": "bad"}, {"mark": "bad"}]}},
                 "notes": [["left", "shelf 12 equals shelf 40: true", "danger"]]},
                {"say": "In the code, a record lists its data one time. The compiler writes all the rest from this list.",
                 "mark": ["form"], "set": {"form": {"filled": 2}}},
                {"say": "So one form is the only form. But who reads what Sonny writes on it?",
                 "mark": ["form"]},
            ],
        },
        {   # chapter 2, part 2: the compact constructor sees each new object
            "part": 1,
            "title": "No form comes past Penny",
            "chips": ["`Shelfmark { ... }`", "Each new object goes through it", "Refuse it, or repair it"],
            "callout": ["next", "Rule", "Put the check where each object must pass."],
            "show": ["penny", "form", "sonny", "bus", "stamp"],
            "set": {"form": {"filled": 2}},
            "beats": [
                {"say": "First, Penny sits inside the bus. So the children go around her, and put their forms on the pile.",
                 "mark": ["bus"], "move": [["fs", "kill", 700, "back"]]},
                {"say": "Now her chair is at the only door. Each form goes through her hands.",
                 "mark": ["penny"]},
                {"say": "Sonny writes shelf zero, and gets the form back. He writes small letters, and she makes them large.",
                 "mark": ["form"], "set": {"form": {"ok": True}}, "move": [["pf", "kill", 900, "back"], ["pf", "write", 2300]],
                 "notes": [["left", "shelf must be 1 or more: 0", "danger"], ["right", "fic becomes FIC", "mint"]]},
                {"say": "In the code, she is the compact constructor. Each way to make a record goes through it.",
                 "mark": ["penny"]},
                {"say": "Then rain falls on a box in the yard, with a form in it.",
                 "mark": ["sonny"]},
            ],
        },
        {   # chapter 3, part 3: a record checks itself when it comes from bytes
            "part": 2,
            "title": "The form comes out of a wet box, and Penny checks it again",
            "chips": ["`PageRange(int first, int last)`", "Java can read it from bytes", "A record runs its check again"],
            "show": ["penny", "form", "sonny", "bus", "bag"],
            "set": {"form": {"filled": 3}},
            "beats": [
                {"say": "Sonny asks for the pages one to five. In the rain, the two numbers change places.",
                 "mark": ["bag"], "move": [["gf", "req", 900]]},
                {"say": "With the old paper, nobody looks again. It was good one time, so it goes on the pile.",
                 "mark": ["bus"],
                 "notes": [["left", "class: first=5, last=1", "danger"]]},
                {"say": "The new form has to go to Penny, also when it comes out of a box. She gives it back.",
                 "mark": ["penny"], "set": {"form": {"bad": True}}, "move": [["pf", "kill", 900]],
                 "notes": [["right", "record: rejected", "mint"]]},
                {"say": "In the code, the box is a list of bytes. Only a record runs its constructor there.",
                 "mark": ["form"]},
                {"say": "Sonny writes it again. Then he fastens a page with titles behind the form, and keeps the pen.",
                 "mark": ["sonny"]},
            ],
        },
        {   # chapter 4, part 4: a list in a record can still change
            "part": 3,
            "title": "The pen is still in Sonny's hand",
            "chips": ["`Crate(String, List<String>)`", "The field is final", "The list is not, so copy it"],
            "show": ["penny", "form", "sonny", "bus", "crate"],
            "set": {"form": {"filled": 3, "list": True}},
            "beats": [
                {"say": "The sleeve holds the form, but the page hangs behind it. So Sonny adds one more title.",
                 "mark": ["form"], "set": {"form": {"pen": True}}, "move": [["fs", "write", 600, "back"]]},
                {"say": "Now the cart stands in the bus, and the list says that it does not.",
                 "mark": ["crate"],
                 "notes": [["left", "hashCode: 15, and then 5", "danger"], ["right", "sent.contains(crate): false", "danger"]]},
                {"say": "In the code, the record keeps a promise for its fields only. The list belongs to somebody else.",
                 "mark": ["form"]},
                {"say": "So Penny copies the page, and puts her copy into the sleeve. Sonny can write on his own one as long as he likes.",
                 "mark": ["penny"], "set": {"form": {"pen": False, "ok": True}}, "move": [["pf", "write", 900]]},
                {"say": "And then a mother reads her phone number in the diary of the bus.",
                 "mark": ["bus"]},
            ],
        },
        {   # chapter 5, part 5: the log gets the field, and not the accessor
            "part": 4,
            "title": "The black tape is on the wrong copy",
            "chips": ["`toString()`, not `phone()`", "The log reads the field", "So put the mask into the text"],
            "show": ["penny", "form", "sonny", "bus", "log"],
            "set": {"form": {"filled": 3}},
            "beats": [
                {"say": "Penny had a rule: who asks for the number sees only the last part. That works at the desk.",
                 "mark": ["penny"]},
                {"say": "But the diary does not ask at the desk. It copies from the sheet, and the full number is in it.",
                 "mark": ["log"], "move": [["lf", "write", 900, "back"]],
                 "notes": [["left", "phone=01614960123", "danger"]]},
                {"say": "In the code, the text of a record reads the field. It never calls your accessor.",
                 "mark": ["form"]},
                {"say": "So she puts the black tape on the text for the diary. The form itself stays true, and two equal forms stay equal.",
                 "mark": ["form"], "set": {"form": {"mask": True}},
                 "notes": [["right", "phone=XXXX0123", "mint"]]},
                {"say": "Sonny has one more wish: his sister reads slowly.",
                 "mark": ["sonny"]},
            ],
        },
        {   # chapter 6, part 6: to change a record, make a new one. The return
            "part": 5,
            "title": "Penny changes nothing, she writes a new form",
            "chips": ["`loan.withDays(35)`", "The first one stays the same", "The new one gets each check"],
            "show": ["penny", "form", "sonny", "bus", "copy"],
            "set": {"form": {"filled": 3}},
            "beats": [
                {"say": "He wants two weeks more. Do not scratch on the old form, because the bus has it too.",
                 "mark": ["bus"]},
                {"say": "Penny takes a new one. All boxes are the same, and only the days are different.",
                 "mark": ["copy"], "move": [["nf", "write", 700]],
                 "notes": [["left", "first: days=21", "plain"], ["right", "renewed: days=35", "mint"]]},
                {"say": "In the code, such a method is a wither. It calls the constructor, so the checks run again.",
                 "mark": ["form"], "set": {"form": {"ok": True}}},
                {"say": "The bus starts its motor, and Sonny runs home with the book under his jacket.",
                 "mark": ["sonny"], "move": [["fs", "back", 500]]},
                {"say": "Which class of yours is only a form, with a hundred lines around it?",
                 "mark": ["form"]},
            ],
        },
    ],
}
