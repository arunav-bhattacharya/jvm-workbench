#!/usr/bin/env python3
"""The story video of ksp-06, "Rounds, generated code and deferral": writes content/story/ksp-06.json
(rules: brief/STORY.md).

The plan:
- The place: your riding stable, on the evening before the horse show.
- The people: Megan, who writes the horse passports (the receipt processor), Elmer, who makes the name plates (the
  card processor), and you. The horses: Luna (Lamp), her foal (Van) and Rex (Trailer).
- The stake: a horse with no passport or no plate cannot go to the show, and nobody tells you which one is missing.
- The steps of the idea: a round is one walk, and what one processor writes, all read in the next round (two
  sequence diagrams of the real log); an empty round is the last one, then finish(); deferral returns a class that is
  not valid yet; a class that waits comes back to each processor, so write each file one time; KSP 2.3.14 does not
  report what still waits, so do it in finish(); after the last round, nobody reads a new file, and after an error
  KSP calls onError() (the six parts of the lesson, in order).
- The first fix that fails: change the order of the two processors (the card for LampReceipt still comes in round
  2); write the receipt of the foal at once (an exception about an error type).
- The turn: validate, return the classes that wait, keep a set of names, and report the last list in finish().
- The real thing: MovingDay, the log lines of kspL06Kotlin in two sequence diagrams, the round counter, Van and the
  exception, partition with validate, FileAlreadyExistsException and the set carded, Trailer and finish(), and the
  table of LastRoundDemo.
- The cost or the limit: a chain costs one round for each link; each round costs a new Resolver; a file from finish()
  gets no card; after an error or an exception, finish() does not run.
- The return: the show, and each horse has a plate. In your code, look for the classes that still wait at the end,
  and for the file that your processor writes last.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from flat import seq  # noqa: E402

SPOKEN = [("KSP", "K S P"), ("finish()", "finish"), ("onError()", "on error"), ("process()", "process")]


def B(say, voice=None, **kw):
    """A beat. The voice spells KSP as K S P, and says finish() as finish."""
    b = {"say": say}
    v = voice or say
    for a, z in SPOKEN:
        v = v.replace("`" + a + "`", z).replace(a, z)
    if v != say:
        b["voice"] = v
    b.update(kw)
    return b


K, R, C = "KSP", "receipts (Megan)", "cards (Elmer)"

EARLY = seq([K, R, C], [
    {"from": K, "to": R, "label": "round 1: process()"},
    {"from": R, "to": K, "label": "wrote LampReceipt, set aside Van", "kind": "reply"},
    {"from": K, "to": C, "label": "round 1: process()"},
    {"from": C, "to": K, "label": "cards for [Box]", "kind": "reply"},
    {"from": K, "to": R, "label": "round 2: process()"},
    {"from": R, "to": K, "label": "wrote VanReceipt", "kind": "reply"},
    {"from": K, "to": C, "label": "round 2: process()"},
    {"from": C, "to": K, "label": "cards for [LampReceipt]", "kind": "reply"},
], label="A sequence diagram of rounds 1 and 2 of kspL06Kotlin: the receipt processor writes LampReceipt in round 1, "
         "and the card processor finds it in round 2.")

LATE = seq([K, R, C], [
    {"from": K, "to": R, "label": "round 3: process()"},
    {"from": K, "to": C, "label": "round 3: process()"},
    {"from": C, "to": K, "label": "cards for [VanReceipt]", "kind": "reply"},
    {"from": K, "to": R, "label": "round 4: process()"},
    {"from": K, "to": C, "label": "round 4: process()"},
    {"from": C, "to": K, "label": "cards for [ ]", "kind": "reply"},
    {"from": K, "to": R, "label": "finish()"},
    {"from": K, "to": C, "label": "finish()"},
], label="A sequence diagram of rounds 3 and 4 of kspL06Kotlin: round 3 writes the card for VanReceipt, round 4 writes "
         "nothing, and then KSP calls finish() on each processor.")

ALL = ["elmer", "megan", "you", "stable", "list"]
WAIT = {"stable": {"names": ["Luna", "foal"], "marks": ["ok", "wait"]},
        "list": {"title": "wait", "rows": ["foal"], "name": "Waiting list", "color": "#a9c9ea"}}
REX = {"stable": {"names": ["Luna", "Rex"], "marks": ["ok", "wait"], "foal": False},
       "list": {"title": "wait", "rows": ["Rex"], "name": "Waiting list", "color": "#a9c9ea"}}

STORY = {
    "slug": "ksp-06", "lesson": "ksp-06", "section": 0,
    "title": "Walks through the stable: how KSP runs processors in rounds, and defers a class",
    "chapter": "Step",
    "plan": [l.strip("- ") for l in __doc__.split("The plan:")[1].strip().splitlines() if l.startswith("- ")],
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric riding stable. A woman writes passports at a table in the middle, and a man makes name plates "
           "at the left side. A stable with a horse and a foal is at the right, and a list hangs on a stand.",
    "legend": [["a passport", "req"], ["a name plate", "mine"], ["a look", "ping"], ["made twice", "kill"]],
    "view": {"wide": [-350, -206, 700, 444], "phone": [-170, -220, 340, 470]},
    "slots": {
        "left": {"wide": [-196, -186], "phone": [0, -202]},
        "right": {"wide": [196, -186], "phone": [0, -171]},
    },
    "things": {
        "elmer": {"kind": "WorkTable", "at": [-13, 0], "phone": [-8, 0], "name": "Elmer",
                  "opts": {"shirt": "green", "skin": "light", "hair": "#8d8d93", "item": "labels"}},
        "megan": {"kind": "WorkTable", "at": [0, 0], "phone": [0, 0], "name": "Megan",
                  "opts": {"shirt": "purple", "skin": "deep", "hair": "#2a211b", "bun": True, "item": "papers"}},
        "you": {"kind": "Person", "at": [0, -13], "phone": [0, -9], "name": "You",
                "opts": {"shirt": "blue", "skin": "mid", "hair": "#3b2a20", "face": "right"}},
        "stable": {"kind": "HorseStall", "at": [13, 0], "phone": [9, -1], "name": "The stable", "opts": {"foal": True}},
        "list": {"kind": "NoteCard", "at": [0, 13], "phone": [-1, 10], "name": "Walks", "tag": "over",
                 "opts": {"title": "walk 1", "rows": ["", "", ""], "blank": True}},
    },
    "links": {
        "me": ["megan", "elmer"], "ym": ["you", "megan"], "ms": ["megan", "stable"], "ml": ["megan", "list"],
    },
    "steps": [
        # ---- part 0: what a round writes, the next round reads
        {"part": 0, "title": "Each horse needs a passport and a plate",
         "chips": ["Two processors", "A receipt, then a card", "The show is tomorrow"],
         "show": ALL,
         "beats": [
             B("Tomorrow is the horse show. Each horse in your stable needs a passport and a name plate on its door.",
               mark=["stable"]),
             B("Megan writes the passports. Elmer makes the name plates, and he copies each plate from a passport.",
               mark=["megan", "elmer"], move=[["me", "req", 300]]),
             B("A horse with no passport or no plate cannot go to the show.",
               mark=["stable"], notes=[["right", "no plate: no show", "danger"]]),
             B("Megan and Elmer walk through the stable together. Each new paper goes on a pile, and nobody reads the pile during the walk.",
               mark=["list"], move=[["ml", "req", 300]]),
             B("In the code, Megan and Elmer are two annotation processors in one build. Megan writes receipts, and Elmer writes cards.",
               mark=["megan", "elmer"], notes=[["left", "two processors, one build", "sand"]]),
         ]},
        {"part": 0, "title": "A receipt gets a card from the second processor",
         "chips": ["`@Moving` and `@Inventory`", "`LampReceipt`, then its card", "Two generated files"],
         "show": ALL,
         "code": {"title": "MovingDay.kt", "lines": [
             "@Moving", "data class Lamp(val name: String,", "  val bulbs: Int, val shade: String?)", "",
             "val lampReceipt = Lamp(\"desk lamp\", 1, null)", "    .receipt(signedBy = \"Ana\")",
             "println(lampReceipt.inventoryCard())"]},
         "beats": [
             B("The receipt processor finds each class with the annotation `Moving`, and writes a receipt for it. `Lamp` gets `LampReceipt`.",
               mark=["megan"], line=[0, 1, 2]),
             B("The receipt has the same properties, and one more: the name of the person who signed it.",
               mark=["megan"], line=[4, 5]),
             B("Each receipt has the annotation `Inventory`. So the card processor writes a card for it.",
               mark=["elmer"], line=[6]),
             B("In the story, Luna is the lamp. Megan writes her passport, and Elmer must make her plate.",
               mark=["stable"], set={"stable": {"names": ["Luna", ""]}}),
             B("The card processor comes second in each walk. Make a guess: does it see the new receipt in the first walk?",
               mark=["elmer"]),
         ]},
        {"part": 0, "title": "Elmer finds the passport on the next walk",
         "chips": ["A round is one pass", "Written now, read in the next round", "The order does not help"],
         "show": ALL,
         "flat": {"svg": EARLY},
         "beats": [
             B("No. Elmer looks only at papers that were there when the walk started.",
               hi=["p:cards (Elmer)"], n=0),
             B("In the code, a walk is a round. KSP calls `process()` on each processor, one after the other.",
               hi=["m0", "m2"], n=3),
             B("In round one, the receipt processor writes `LampReceipt`. The card processor finds only `Box`, from your own source.",
               hi=["m1", "m3"], n=4),
             B("In round two, the card processor finds `LampReceipt`, and writes its card.",
               hi=["m6", "m7"], n=8),
             B("So a file that one processor writes in a round is visible in the next round, for each processor.",
               hi=["m1", "m7"], n=8),
             B("We also changed the order of the two processors. The card for `LampReceipt` came in round two again.",
               hi=["m7"], n=8),
             B("So do not use the order of the processors to solve a problem between them. The Java compiler has rounds with the same rule.",
               hi=["p:receipts (Megan)", "p:cards (Elmer)"], n=8),
         ]},
        # ---- part 1: an empty round is the last one
        {"part": 1, "title": "The walk that finds nothing is the last",
         "chips": ["`finish()` after the last round", "Three classes, four rounds", "An empty round stops KSP"],
         "show": ALL,
         "flat": {"svg": LATE},
         "beats": [
             B("How many walks do they need? Nobody knows it before, and after each walk with a new paper, they walk again.",
               hi=["p:KSP"], n=0),
             B("In round three, the card processor writes the card for `VanReceipt`. That is a new file, so KSP starts round four.",
               hi=["m1", "m2"], n=3),
             B("In round four, nobody writes a file. KSP starts a new round only if the last round wrote a file.",
               hi=["m3", "m4", "m5"], n=6),
             B("So the last round is always an empty one. The build has three annotated classes, and it needs four rounds.",
               hi=["m5"], n=6),
             B("After the last round, KSP calls `finish()` on each processor.",
               hi=["m6", "m7"], n=8),
             B("The new file need not be Kotlin. In a demo, a text file also started a new round.",
               hi=["m2"], n=8),
         ]},
        {"part": 1, "title": "Megan counts the walks in her head",
         "chips": ["`private var round = 0`", "One object for the full build", "A new Resolver in each round"],
         "show": ALL, "set": {"stable": {"names": ["Luna", ""], "marks": ["ok", ""]}, "list": {"title": "walk 4", "rows": ["nothing"]}},
         "code": {"title": "ReceiptProcessor.kt", "lines": [
             "private var round = 0", "", "fun processReceipts(", "    resolver: Resolver): List<KSAnnotated> {",
             "  round++", "  // ...", "  logger.warn(\"[receipts] round $round\")", "}"]},
         "beats": [
             B("Megan is the same person on each walk, so she counts the walks in her head. But each walk has a new list.",
               mark=["megan"], notes=[["left", "the same Megan, a new list", "plain"]]),
             B("In the code, KSP makes one object of your processor for the full build. So a field keeps its value from round to round.",
               mark=["megan"], line=[0, 4]),
             B("Keep your own values in fields, and do not keep the `Resolver`. Each round brings a new one.",
               mark=["list"], line=[2, 3], notes=[["right", "a new Resolver each round", "danger"]]),
             B("Not all symbols are good in a later round. So keep a name, and ask the new `Resolver`.",
               mark=["megan"], line=[3]),
             B("The log uses a warning, because Gradle shows warnings with no extra flag.",
               mark=["megan"], line=[6]),
         ]},
        # ---- part 2: deferral
        {"part": 2, "title": "The foal needs the passport of its mother",
         "chips": ["`lastLoad: LampReceipt`", "An error type in round 1", "An exception with no check"],
         "show": ALL, "set": {"stable": {"names": ["Luna", "foal"]}},
         "code": {"title": "MoveMate.kt, and the eager run", "lines": [
             "@Moving", "data class Van(val plate: String,", "    val lastLoad: LampReceipt)", "",
             "java.lang.IllegalArgumentException:", "  Error type '<ERROR TYPE: LampReceipt>'", "  is not resolvable in the current",
             "  round of processing."]},
         "beats": [
             B("The passport of a foal needs the number of its mother. But in the first walk, Luna has no passport yet.",
               mark=["stable"], move=[["ms", "ping", 300]]),
             B("In the code, the foal is the class `Van`. Its property has the type `LampReceipt`, and the same build writes that type.",
               mark=["stable"], line=[1, 2]),
             B("In round one, there is no `LampReceipt`. KSP gives an error type in its place: a type that it cannot find.",
               mark=["megan"], line=[2]),
             B("Make a guess: what occurs to a processor that writes the receipt of `Van` at once?",
               mark=["megan"]),
             B("It stops with an exception. The error type is not resolvable in the current round.",
               mark=["megan"], line=[4, 5, 6, 7], move=[["ms", "kill", 300]], notes=[["left", "IllegalArgumentException", "danger"]]),
         ]},
        {"part": 2, "title": "Megan puts the foal on her waiting list",
         "chips": ["`validate()`, then `return later`", "The class comes back next round", "One round for each link"],
         "show": ALL, "set": WAIT,
         "code": {"title": "ReceiptProcessor.kt", "lines": [
             "val (ready, later) = symbols.partition {", "  it.validate(apiFeatures = apiFeatures)", "}",
             "// ... write a receipt for each in ready", "waiting = later", "return later"]},
         "beats": [
             B("Megan does not guess a number. She writes the foal on her waiting list, and goes on.",
               mark=["list"], move=[["ml", "ping", 300]], notes=[["left", "round 1: set aside [Van]", "plain"]]),
             B("In the code, `validate()` gives false for a class with an error type in its declaration. So split the classes first.",
               mark=["megan"], line=[0, 1, 2]),
             B("The list that you return is the list of the classes that wait. This is deferral.",
               mark=["list"], line=[4, 5], notes=[["right", "the waiting list is deferral", "sand"]]),
             B("In round two, KSP gives the classes of the new files, and the classes that waited. Now `Van` is valid.",
               mark=["stable"], set={"stable": {"marks": ["ok", "ok"]}, "list": {"rows": [""]}}, move=[["ms", "req", 300]],
               notes=[["right", "round 2: wrote [VanReceipt]", "mint"]]),
             B("The Java compiler does not give a class back. The Java processor keeps the name in a field, and looks it up in the next round.",
               mark=["megan"]),
             B("A chain costs one round for each link. A truck that needs the receipt of `Van` waits for two rounds.",
               mark=["list"], notes=[["left", "a chain: a round for each link", "plain"]]),
         ]},
        # ---- part 3: the waiting classes come back to each processor
        {"part": 3, "title": "The foal comes back to Elmer too",
         "chips": ["`Van` has two annotations", "One list for each processor", "A file written twice"],
         "show": ALL, "set": WAIT,
         "code": {"title": "KSP log with no check, cut down", "lines": [
             "[receipts] round 1: wrote [LampReceipt],", "  set aside [Van]", "[cards] round 1: cards for [Box, Van]",
             "[receipts] round 2: wrote [VanReceipt]", "e: [ksp] kotlin.io.", "  FileAlreadyExistsException:",
             "  .../VanInventoryCard.kt"]},
         "beats": [
             B("Now give `Van` two annotations: `Moving` and `Inventory`. The foal needs a passport and a plate.",
               mark=["stable"]),
             B("The card processor needs only names, so it writes the card of `Van` in round one.",
               mark=["elmer"], line=[2], move=[["me", "mine", 300]]),
             B("One list hangs on the wall. So on the next walk, the foal comes back to Elmer too.",
               mark=["list"], move=[["me", "ping", 300]], notes=[["left", "one list for all", "plain"]]),
             B("Elmer is a careful man, so he makes a second plate. Two plates do not fit on one door, and all work stops.",
               mark=["elmer"], move=[["me", "kill", 300]], set={"stable": {"marks": ["ok", "bad"]}}),
             B("In the code, KSP has one list of the classes that wait. In round two, it offers `Van` for each annotation that `Van` has.",
               mark=["list"], line=[3]),
             B("The card processor writes the same file again, and KSP stops with a file that already exists.",
               mark=["elmer"], line=[4, 5, 6], notes=[["right", "FileAlreadyExistsException", "danger"]]),
         ]},
        {"part": 3, "title": "A set of names stops the second plate",
         "chips": ["`if (!carded.add(name)) continue`", "Write each file one time", "Green tests, a red build"],
         "show": ALL, "set": WAIT,
         "code": {"title": "InventoryProcessor.kt and .java", "lines": [
             "private val carded = mutableSetOf<String>()", "if (!carded.add(cls.qualifiedName!!",
             "        .asString())) continue", "", "// Java:", "if (!carded.add(type.getQualifiedName()",
             "        .toString())) continue"]},
         "beats": [
             B("So Elmer keeps a list of the plates that he made. He makes each plate one time.",
               mark=["elmer"], set={"stable": {"marks": ["ok", "ok"]}}),
             B("In the code, the check is a set of names. The call `add` gives false for a name that is already in the set.",
               mark=["elmer"], line=[0, 1, 2]),
             B("With the check, round two writes only the card for `LampReceipt`, and the build is good.",
               mark=["stable"], line=[1, 2], notes=[["right", "round 2: [LampReceipt] only", "mint"]]),
             B("This error is hard to find. Your processor is correct alone, and its tests are green.",
               mark=["elmer"]),
             B("It fails only in a build with a second processor that defers a class. So put the check in each processor that writes one file for each class.",
               mark=["megan", "elmer"], notes=[["left", "a check in each processor", "plain"]]),
             B("In the Java compiler, you get a class two times only if you look it up yourself.",
               mark=["elmer"], line=[4, 5, 6]),
         ]},
        # ---- part 4: report what still waits, in finish()
        {"part": 4, "title": "Rex waits, and nobody says it",
         "chips": ["`Trailer` needs `PianoReceipt`", "Nobody writes that receipt", "A green build with no file"],
         "show": ALL, "set": REX,
         "code": {"title": "Trailer.kt, and the KSP log", "lines": [
             "data class Piano(val keys: Int)", "@Moving", "data class Trailer(val plate: String,",
             "    val load: PianoReceipt)", "", "[receipts] round 4: wrote [],", "  set aside [Trailer]",
             "BUILD SUCCESSFUL in 2s"]},
         "beats": [
             B("Rex waits for a paper from a different stable, and nobody writes that paper.",
               mark=["stable"], notes=[["left", "Rex waits for a paper", "plain"]]),
             B("In the code, `Trailer` needs `PianoReceipt`. `Piano` has no annotation `Moving`, so nobody writes its receipt.",
               mark=["stable"], line=[0, 1, 2, 3]),
             B("The documentation says that KSP logs an error for a processor with classes that still wait. Make a guess: does it?",
               mark=["megan"]),
             B("No. The log shows the trailer on the waiting list after round four, and the build is successful.",
               mark=["list"], line=[5, 6, 7], notes=[["right", "BUILD SUCCESSFUL, no file", "danger"]]),
             B("The last walk ends, and you think that all is good. Then the Kotlin compiler fails with an unresolved reference.",
               mark=["you"]),
             B("It names the type, and not the cause. If nobody uses the missing file, you see nothing at all.",
               mark=["you"]),
         ]},
        {"part": 4, "title": "Megan reads her list before she locks up",
         "chips": ["`override fun finish()`", "`logger.error` for each class", "The error at the correct line"],
         "show": ALL, "set": REX,
         "code": {"title": "ReceiptProcessor.kt, and the error", "lines": [
             "override fun finish() {", "  for (symbol in waiting) {", "    logger.error(\"... was never written\",",
             "      symbol)", "  }", "}", "e: [ksp] .../Trailer.kt:8: TrailerReceipt",
             "  was never written: ... PianoReceipt"]},
         "beats": [
             B("So Megan reads her waiting list to you before she locks the door: one name, and the reason.",
               mark=["list"], move=[["ym", "mine", 300, "back"]]),
             B("In the code, keep the last list in a field. In `finish()`, log an error for each class that is still on it.",
               mark=["megan"], line=[0, 1, 2, 3]),
             B("Give the class as the second argument. Then the error points at the line of the class.",
               mark=["megan"], line=[3, 6]),
             B("With this check, the same build stops at line eight of the trailer file, and names the missing receipt.",
               mark=["stable"], line=[6, 7], notes=[["right", "TrailerReceipt was never written", "mint"]]),
             B("The Java compiler has one more round at the end, and `processingOver()` is true in it. The Java processor checks there.",
               voice="The Java compiler has one more round at the end, and processing over is true in it. The Java processor checks there.",
               mark=["megan"]),
         ]},
        # ---- part 5: after the last round, nobody reads your file
        {"part": 5, "title": "A passport from the kitchen table gets no plate",
         "chips": ["A file from `finish()`", "No round after it", "`Late` has no card"],
         "show": ALL, "set": {"stable": {"names": ["Luna", ""], "marks": ["ok", ""], "foal": False},
                              "list": {"title": "the end", "rows": ["no walk"], "name": "Walks"}},
         "code": {"title": "Output of LastRoundDemo, cut down", "lines": [
             "=== FILE_IN_FINISH: OK", "w: [ksp] process() round 1", "w: [ksp] finish()", "Late is compiled: true,",
             "Late has a card: false"]},
         "beats": [
             B("At home, Megan writes one more passport at her kitchen table. It is good, and the horse has no plate.",
               mark=["stable"], move=[["ms", "req", 300]]),
             B("Elmer is in bed, and no walk comes after the last one.",
               mark=["elmer"], notes=[["left", "no walk after the last", "danger"]]),
             B("`LastRoundDemo` writes the file `Late` in `finish()`. `Late` has the annotation `Inventory`.",
               voice="Last round demo writes the file Late in finish. Late has the annotation Inventory.",
               mark=["megan"], line=[0, 1, 2]),
             B("The compiler compiles it, but no processor reads it. So it has no card, and KSP says nothing about it.",
               mark=["megan"], line=[3, 4], notes=[["right", "Late has a card: false", "danger"]]),
             B("The Java compiler does the same, and it gives a warning about a file from the last round.",
               mark=["elmer"]),
             B("So use `finish()` for a report, and not to write code that needs a processor.",
               mark=["list"]),
         ]},
        {"part": 5, "title": "After an error, finish() does not run",
         "chips": ["`onError()`", "Five ends of one build", "An exception calls nothing"],
         "show": ALL,
         "flat": {"code": {"title": "LastRoundDemo: five runs on the test Mac", "lines": [
             "in round 1, the processor   then KSP calls      result",
             "does nothing                finish()            good",
             "writes a text file          round 2, finish()   good",
             "does nothing, and writes    nothing             good, but",
             "  Late.kt in finish()                           no card",
             "calls logger.error          onError()           fails",
             "throws an exception         nothing             KSP stops",
             "",
             "override fun onError() = log.warn(\"onError()\")"]}},
         "beats": [
             B("One processor ends the build in five ways. Each line of the table is a run on the test Mac.",
               line=[0]),
             B("A text file in round one starts a second round, and then KSP calls `finish()`.",
               line=[2]),
             B("After an error in the log, KSP calls `onError()` in place of `finish()`.",
               line=[5, 8]),
             B("So the report about the waiting classes does not come when there is a different error. Correct the first error, and build again.",
               line=[5]),
             B("After an exception, KSP called nothing. The documentation says that it calls `onError()`, but our run with KSP two point three point fourteen did not.",
               line=[6]),
             B("So do not put important work, such as the close of a file, only in these two functions.",
               line=[6, 8]),
         ]},
        {"part": 5, "title": "Each horse goes to the show with a plate",
         "chips": ["Validate, return, report", "Each round has a cost", "Who reads your last file?"],
         "show": ALL, "set": {"stable": {"names": ["Luna", "foal"], "marks": ["ok", "ok"]}, "list": {"title": "walk 4", "rows": ["nothing"]}},
         "beats": [
             B("Each round costs a new `Resolver` and a new check of the waiting classes.",
               mark=["list"]),
             B("The longest chain sets the number of rounds. If you can write two things in one round, do so.",
               mark=["megan"], notes=[["left", "fewer links, fewer rounds", "plain"]]),
             B("The next morning, Luna and her foal walk into the show, each with a passport and a plate.",
               mark=["stable"], move=[["ms", "req", 300], ["me", "mine", 1200]]),
             B("In your code, look for each class that still waits at the end, and report it in `finish()`.",
               mark=["list"], notes=[["right", "what still waits?", "sand"]]),
             B("And ask: who reads the file that your processor writes last?",
               mark=["you"], notes=[["left", "who reads your last file?", "sand"]]),
         ]},
    ],
}

out = ROOT / "content/story/ksp-06.json"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
print("wrote", out.relative_to(ROOT))
