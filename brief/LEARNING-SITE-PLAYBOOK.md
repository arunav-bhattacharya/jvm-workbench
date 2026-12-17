# Playbook: redesign a learning site

This file tells a Claude session how to redo a learning site: the text of the lessons, the pages, the figures, a
step-by-step isometric scene with a voice, and the videos. It comes from one real project, the redo of JVM Workbench
(159 lessons, Java and Kotlin). That project is the example here, not the subject.

Two sites show the target. Open them before you plan.

| Site | Look at it for |
|---|---|
| AI Engineer, from zero: https://ai-engineer-from-zero.ai-arunav.workers.dev/lessons/w00/ | The model of the page: groups, TOC, sidebar, the stage at the top, the Style menu, the video playlist page |
| JVM Workbench: https://jvm-workbench.ai-arunav.workers.dev/#conc-03 | The pilot of the stage with a voice, and lessons redone with this playbook |

Paths that start with `brief/`, `site/` or `web/` are in the repository `jvm-workbench`
(https://github.com/arunav-bhattacharya/jvm-workbench, branch `redo/format-2` until it is merged). On the Mac of the
owner it is `~/workspace/claude-code/jvm-workbench`.

## 1. How to use this file

Attach this file to a new session, or put it in the repository, and send this prompt:

```text
Redesign my learning site with the attached playbook.

Site:        <live address>
Repository:  <local path or address>
Subject:     <what the course teaches, and to whom>
Pilot:       <lesson id, or "choose one">
Keep:        <videos, links, features that must stay>
Deploy:      <command and address, or "ask me">

Read the full playbook first. Look at my site and at the two model sites. Then give me a short plan: the steps, the
skill for each step, and an estimate of the time. Do one pilot lesson completely, deploy it, send me the link, and
wait for my go-ahead. After that, redo the rest with parallel subagents.
```

If a skill that this file names is not in the session, say which one is missing, and use the rules in this file.

## 2. What the owner wants

**[O]** is a request or a decision of the owner. **[W]** is a working rule that we added; change it if you have a good
reason. When an older playbook (`~/.claude/playbooks/`) does not agree with this file, this file wins.

### Content

- [O] Redo each lesson with the skill `lesson-writer`. Do not only edit the old text.
- [O] Redo the text first. The other work follows it.
- [O] From the skill of the owner: measure each number first; no key and no cost in a lab; text for a reader with ADHD
  (the action first, numbered steps, one next action); one figure with a reason for each concept; no calendar words.
- [W] A fact that you cannot run stays only with a source that you read now, and the page says "Not measured. Source: ...".
- [W] Keep the lesson id, the title and each subject. List what you removed, and why.

### Page

- [O] The Origin design system is the baseline for all pages and all diagrams.
- [O] No switch to the old look. Put the old font in the Style menu as one more choice.
- [O] The summary after the title is smaller than the regular text, on each page.
- [O] Group each page: Lesson diagram; Lesson and practice; Recap and references. The TOC shows the same groups.
- [O] The text of the TOC and of the sidebar is a bit smaller, as on the model site.
- [O] Thin scroll bars. On the sidebar and on the TOC they are hidden when the reader does not scroll.
- [O] The next and previous buttons follow the accent colour.

### Style menu

- [O] The reader can change the style, as on the model site: theme, accent, paper, fonts, sizes, weights, code theme.

### Figures and isometric scenes

- [O] Choose the best kind of diagram for each text with `references/choose-a-figure.md` of `origin-design-system`. Do it
  for each new figure, and check the figures that exist. Section 6 has the method.
- [O] The course has isometric 3D diagrams, not only flat ones.
- [O] The objects have a meaning, and they match real life: a cook at a stove, a rail of orders, a door with a sign.
- [W] The stage at the top of the page is the isometric view of each lesson. In the parts, a figure is isometric only when
  the things of the text have a place. An analogy is not a reason. A part with no relations has no figure.

### Stage: the lesson in steps

- [O] An isometric diagram is the first thing on the page. It gives the full lesson in steps, as on the model site.
- [O] Each lesson diagram tells one story, and the story carries the full idea of the page. The order of the ideas is
  from `venkat-voice`, the sentences obey `asd-ste100`, and the drawing is isometric in the style of Origin.
- [O] While the voice speaks, the sentence that it says has the accent colour as its fill.
- [O] Roll it out to the other lessons (approved after the pilot).
- [O] Draw each stage first, with no audio, and publish it silent. The voice is a separate job that comes after
  all the drawings.
- [O] Each isometric object comes from the shared store `~/workspace/claude-code/iso-objects` (skill `iso-objects`).
  Draw a new object only when none fits, and give it back to the store.
- [W] Add the stage after the text of the lesson is final. A later change of the text breaks finished audio.

### Voice

- [O] The stage has an audio narration: the style of `venkat-voice`, in sentences that obey `asd-ste100`.
- [O] From the skills of the owner: the voice is the clone Algieba, and no other voice.
- [W] No sound before the reader asks for it. The choice is remembered.

### Video

- [O] Make each lesson video a story video, and no other form (`video.md`). The owner approved the pilot (conc-01,
  7 min 47 s) and asked that the skill name no other way.
- [O] The story video continues the lesson diagram, with the same place, people and objects, and it plays alone.
- [O] It explains the whole concept of the page, with no time cap: 4 minutes is not a limit.
- [O] Real-life objects in isometric scenes explain the concept, in very easy plain English.
- [O] Along with the story and the concept, the video talks about the actual thing: the real API, the real mechanism,
  and the real code and output of the lesson, in a code panel.
- [O] The narration obeys `asd-ste100`. The story is simple, and each name is common and easy to say.
- [O] Keep the existing videos as their own version with their own name ("Manim" and "Spotlight" here). The story video
  is the new version. The reader can choose the version.
- [O] Make one sample video, deploy it with its lesson, and send the link. Make the rest only after the go-ahead.
- [O] Add a page with a video playlist that plays the videos in order, as on the model site.

### Way of work

- [O] Give a plan first: how, which skill for which purpose, and an estimate of the time.
- [O] Use parallel subagents. The owner chose the model Opus 5.5, at medium effort, for them. Use a
  separate subagent for the object library, for the stage, for page changes and for the playlist.
- [O] Pilot first, for each new kind of work. Then the rest.
- [O] Put each lasting decision back into the skill that owns it (for example into `lesson-writer`).
- [O] Chat replies are short: skill `caveman`. Lesson text, code, commits and documents stay normal prose.
- [O] Default branch `main`. Concise and clear answers.
- [O] After each release, list what is completed and what is pending.
- [W] The coordinator does all git work, all builds and all deploys. A writer does none of these.

### Approvals

| Wait for the owner | Do it without a new question |
|---|---|
| The plan; the pilot lesson; the first new video; the first stage with a voice; a roll-out to all lessons | The next batch of work that the owner approved |
| Merge to `main`; delete content or old videos; a new host; a new cost; public or private | Commit, push and deploy checked batches on the work branch, when the owner approved this |
| A voice, a font or a service that needs a key, a licence or money | Fixes of your own errors |

The report of a subagent is not an approval of the owner.

## 3. Which skill for which work

| Work | Skill | It decides |
|---|---|---|
| Write or redo a lesson | `lesson-writer` | The method, the parts, the record, the labs, the checks |
| The shape for the reader | `i-have-adhd:i-have-adhd` | Action first, lists of 5 or fewer, one next action. Only the owner can start it; `lesson-writer` repeats its rules |
| The sentences | `asd-ste100:asd-ste100` | Words, 20 or 25 words in a sentence, active voice, one name for one thing |
| A last read | `human-voice-writing:human-voice-writing` | Text that sounds like a machine |
| Pages and figures | `origin-design-system:origin-design-system` | Colours, type, layout, blocks, the diagram kit, the Style menu |
| The kind of each figure | `origin-design-system`, file `references/choose-a-figure.md` | If a text needs a figure, and which of the seven kinds |
| The narration of a stage | `venkat-voice:venkat-voice` | The order and the choice of the ideas |
| The audio | `my-clone-voices` | The voice and how to make the files |
| A video | this skill, `video.md` (the story video) | The only form of a video. `asd-ste100` gives the words, `venkat-voice` the order of the ideas, `my-clone-voices` the voice. Only the renderer comes from the explainer-video package |
| The deploy | `wrangler`, `workers-best-practices` | Cloudflare commands and rules |
| Chat with the owner | `caveman:caveman` | The style of replies, never of files |

Who wins when two do not agree:

1. The last message of the owner wins over each file and each skill.
2. Facts: a run or a source wins over each text rule.
3. Look: Origin wins over `web-design-system.md` and over other design skills.
4. Lesson text: `lesson-writer` gives the structure. `asd-ste100` gives the sentence.
5. Narration: `venkat-voice` gives the order of the ideas. `asd-ste100` gives the words.
6. Old contractions, "we will see", jokes and long openings of a book voice do not go into the lesson text.

## 4. The process

1. **Look.** Pull the newest code. Read the README, the build, the content format, the checks and the deploy. Open the
   site at 1280 and 390 px. List the pages, the blocks, the fonts, the videos and what is weak.
2. **Plan.** Give the steps, the skill for each step, the order and an estimate. *Owner approves.*
3. **Branch.** Work on one branch, for example `redo/format-2`. Keep changes of the owner that are not committed.
4. **Pilot lesson.** Redo one lesson completely: measure, text, figures, labs, checks. Add Origin and the Style menu.
   Deploy it and send the link. *Owner approves.*
5. **Write the guide for writers.** One file in the repository has the format, the look, the checks and the report
   (model: `brief/LESSON2.md`). Update it each time the owner decides something. Writers read it first.
6. **Writers in parallel.** Three or four lesson writers, three or four lessons each, from one track. One writer owns
   its lessons and its lab folders, and nothing else.
7. **Pilots of the other parts.** Do each in its own subagent: the object library, the stage, the voice, the new video.
   Ship one, and wait. *Owner approves each one, then the roll-out.*
8. **Check each report** (section 7). Send weak work back to the same writer with the exact defect.
   Audit figures that exist from before in the same way: an agent reads the text, chooses the kind with the method of
   section 6, and only then looks at the drawing. The verdict for each part is keep, redraw or remove.
9. **Commit** only the files of that batch. Then build from the commit, not from the working folder: other writers have
   half-written files there.
10. **Deploy and verify live.** Fetch the changed files from the live address. Open one page in a browser.
11. **Report** in short form: what is live, with links; what you checked; what you did not check; what still runs.
12. **Repeat** 6 to 11. Add the stage to a lesson when its text is final. Merge to `main` when the owner asks.

## 5. The page

Where a number is missing, measure the model site and use its number.

### Order of a lesson page

| Group | Blocks, in order |
|---|---|
| Head | Breadcrumb, title, summary (smaller than the body text), minutes |
| **Lesson diagram** | The stage. A lesson with no stage does not show this group |
| **Lesson and practice** | Before you start; the guess; the parts (text, figure, code, try box, video, "Next action"); comparison; worked example; lab; from memory; quiz; explain it back |
| **Recap and references** | Remember (the recap); key terms; review cards; go deeper and sources; where we go next |
| Foot | Previous and next |

The owner named the groups, and JVM Workbench has them live in this order. The stage shows no heading of its own. The
head of a group is a name in small capitals, with what is in it at the right ("6 parts · 1 video · 1 lab").

### Frame of the page

- Sidebar on the left, content in the middle, TOC on the right. The reader can close the sidebar and the TOC.
- The TOC shows the groups, and the items of each group below it. The current item is marked on scroll.
- TOC and sidebar text: 12 px, and never smaller. It grows with the text size setting.
- Scroll bars are 5 px with no track. On the sidebar and the TOC they show only on scroll, and they cause no shift of the
  layout. Do not set `scrollbar-width` in Chrome: it switches the thin style off, and the thick bar comes back.
- One text column of 700 px, also for code, figures and captions: one right edge. 900 px when the TOC is closed.
- Body text 18 px, never under 17 px. The summary under the title 16 px (15 px on a phone). No text under 12 px.
- No borders and no shadows around figures, code and notes. Use tone and space.

### Colour, font, theme

- One accent. It marks the one thing to look at. Each control follows the accent that the reader chose: next, previous,
  play, progress, links of the TOC. Next has the accent as its fill, and previous has its pale wash. Use the token, never a fixed colour. Test each accent, light and dark.
- One hue has one role: sky is your code, mint is a worker or the good path, peach is input, lilac is stored data,
  butter is cache and memory, stone is ground.
- Diagram text is Inter. Code is a mono font. The text fonts are choices in the Style menu.
- A font with no web licence (SF Pro, Anthropic Sans) is only a local choice. Do not host its files.
- Light is the default. Each page and each figure works in dark.

### Phone

- Test at 390 px. Nothing scrolls sideways. The sidebar is a drawer.
- Each figure has its own phone drawing (340 units). Do not shrink the wide drawing. Link words go into a legend.

### Videos: the story video

There is one way to make a lesson video: the **story video**. Do not make a video in any other form: no short
claim-per-scene video, no Manim video, no flat explainer. The owner approved this form with the pilot of JVM Workbench
(conc-01, "Threads from zero") and asked that the skill name no other way.

The words of the owner: "The video can be a continuation of the lesson diagram but they can be played independently.
It should wholly explain a concept, and don't limit yourself to 4 minutes. The diagrams should clearly explain the
underlying concept in the entire page with real-life objects and very easy to understand plain English, with
ASD-STE100 for the narration. The stories should be simple, and names common and easy to say."

#### What a story video is

- [O] **It continues the lesson diagram.** The same place, the same people and the same objects as the stage of the
  lesson, drawn with the same engine (`site/stage/`, `JWStage.video`). It goes deeper: more steps, more beats.
- [O] **It plays alone.** The first step sets the place, the people and the stake again. No "as you saw", no "in the
  diagram above", no lesson number, no week, no "the last lesson".
- [O] **It explains the whole concept of the page.** Each part of the lesson has one step or more, in the order of the
  parts. Test: watch only the video. Can you say what the concept is, why it matters, what goes wrong, what fixes it,
  what it costs, and how it looks in the code?
- [O] **No time cap.** As long as the concept needs; most lessons need 4 to 9 minutes (about 600 to 1,300 spoken words,
  10 to 18 steps). Do not pad, and do not cut an idea to save time.
- [O] **Real-life objects, isometric.** Each technical thing is an object from daily life (a cabinet for the heap, a
  notepad for the stack, an adding machine for a core). Take each object from the shared store `iso-objects` or from the
  object libraries of the engine. The video says the mapping one time: "In the code, a helper is a thread."
- [O] **Plain English in ASD-STE100.** Sentences of 20 words or fewer (25 at most), active voice, simple present or simple
  past, no would, could, might or should, no -ing forms, no idioms, one word for one thing. Each technical word is
  explained one time, in one short sentence, the first time the video says it.
- [O] **The real thing, too.** Along with the story and the concept, the video talks about the actual thing: the real
  API, what the JVM, the compiler or the operating system really does, and the real code and output of the lesson. About
  half of the steps show a code panel (at most 8 lines of 44 characters), and the beat marks the lines that it names.
- [O] **A simple story with common names.** At most three named people, with short names that a voice says well: Anna,
  Ben, Sam, Tom, Lily, Max, Nina, Omar, Mia, Leo, Emma, Jack. Keep the names of the lesson diagram when they are easy.

#### The story

Write the plan first, in the `"plan"` key of the story file: the place, the people, the stake, the steps of the idea
(one or more for each part), the first fix that fails, the turn, the cost or the limit, the return ("In your code, look
for ..."). Then:

- Show the problem before its name. Name the concept after the picture made it clear.
- Ask the viewer to guess before a result ("Now make a guess: how long do thirty-two helpers need?"), then show it.
- Each number comes from the lesson text, from a measured run. The story is made up; the facts are not.
- After the story beats of a step, one or two beats name the real thing. Code shows in the code panel of the step
  (`"code": {"title", "lines"}`, beats mark lines with `"line": [0]`), never as a long listing.
- Step titles are claims of 9 words or fewer. Notes have 5 words or fewer.

#### The voice

- Algieba, and no other voice. One clip for each sentence.
- Numbers in words in the spoken text ("three hundred twenty-four milliseconds"). Digits stay on the notes and chips.
- Spell code for the voice in `voice` when a name reads badly: `count++` is "count plus plus".
- The captions are a WebVTT track (`.vtt`), never drawn in the picture, so the reader can switch them off.

#### The files and the steps

The engine has the tools (`assets/engine/`):

| File | Use |
|---|---|
| `brief/STORY.md` | The guide for writers: the rules above, with the shape of the story file |
| `content/story/<id>.json` | The story: the shape of a lesson stage (`stage-format.md`) plus `slug`, `lesson`, `section`, `title`, `chapter`, `plan` |
| `brief/gen/<id>_story.py` | The generator that writes the story file (example: `conc01_story.py`) |
| `site/storydeck.py` | Story file to the video deck `videos/story/<id>.html`. It stops on a digit in the voice, a sentence over 25 words, or a beat of more than two sentences |
| `site/stage/player.js` | `JWStage.video(el, data)` draws one beat in a 1280 × 720 frame |
| `videos/story/render.sh` | Stills, the voice, the MP4 at 1920 × 1080, the `.vtt`, the poster and the `.json` into `web/video/story/` |

1. Write the plan and the story file. Start from the stage of the lesson: copy its `things`, `links`, `slots`, `labels`
   and `view`, then add what the deeper steps need.
2. `python3 site/storydeck.py <id>`, then the stills:
   `NODE_PATH=~/.cache/explainer-video/node_modules node ~/.cache/explainer-video/video/render.mjs videos/story/<id>.html --stills`.
   Look at each still: no label cut or covered, the marked thing is the thing the beat names, nothing in the bottom
   118 px (the place of the captions).
3. `videos/story/render.sh <id>` (the coordinator runs it; about 16 minutes for an 8-minute video on the test Mac).
   Look at `videos/story/stills/<id>/frames.png`.
4. The renderer is the one of the explainer-video package in `~/.cache/explainer-video` (needs Node, Google Chrome,
   ffmpeg and the `--vtt` option). Only the renderer comes from there: the form of the video comes from this file.

#### The rules of the site

- [O] Make one pilot story video, send it, and make the rest only after the go-ahead.
- [O] Older videos of a site stay as their own version with their own name ("Manim", "Spotlight" on JVM Workbench). The
  story video is the new version, and the reader can choose. Delete an old version only when the owner says so.
- [O] The playlist page plays the videos in order: see `page.md`, "Video playlist page".
- No video loads before the reader plays it. Media answer byte ranges with 206.
- For each lesson that you write again, compare the spoken lines of each old video with the new text. List each line
  that is now wrong: the owner decides if the old version goes.

### Video playlist page

- One page lists each lesson video in course order, in its tracks. One player plays them one after the other.
- It shows the current video, the lesson of each video with a link, the durations, and which videos are done.
- The next video starts when one ends. The place is remembered.
- A link to the page is in the header, and each video has its own address (`#videos/<video>`).
- No video loads before the reader plays. A video counts as watched when 90% of it played; a jump does not count.
- JVM Workbench has this page live: https://jvm-workbench.ai-arunav.workers.dev/#videos

## 6. Figure, scene, stage and voice

### Figures: choose the kind from the text

Do this for each part, before you draw. Do not start with a kind in mind.

1. **Does the text need a figure?** It does when it has relations: things that talk, parts of a whole, an order, a
   difference, numbers to compare. One fact is a sentence. Four or more items with the same properties are a table.
2. **Write the claim** in one sentence. It is the title. No claim, no figure.
3. **Mark the text:** the things, the actions, the numbers.
4. **Ask these questions in this order. The first "yes" gives the kind.**

| # | Question | Kind |
|---|---|---|
| 1 | Must the reader compare three or more numbers? | Chart |
| 2 | Is it one piece of text or data and its parts? | Anatomy |
| 3 | Is it the same thing in two versions? | Compare, two equal panels |
| 4 | Do two to four parties talk in turns, and does the order matter? | Sequence |
| 5 | Does one thing go through stages, or change state? | Flow |
| 6 | Do the things have a place? | System, isometric |
| 7 | Is it about how terms relate? | Map; a table is often better |

5. **Check the limits:** 7 objects, 3 people, 5 steps, 4 parties, 4 words in a label, 1 accent. Over a limit, split it.
6. **Write the choice down:** the claim, the kind, the reason. If a part has no figure, write that reason too.

Our audit of 549 parts found three habits. Check for them first:

- **A chart with two bars** that repeats its title. It shows the result and not the cause. Draw the cause: a compare when
  the difference is a path or a shape, a sequence when it is an order.
- **An isometric scene from the analogy** in a part, when the text is a sequence, a flow or a compare. Two clerks that take turns on
  one value are a sequence.
- **A grid of words in cards.** It is a table. Test: take the words away. If nothing is left to see, write a real table.

### Figures: draw them

- A figure answers one question of the text. Its title is the claim: "Each clerk reads 41 and writes 42, so one sale is
  gone", not "Lost update".
- One accent in a figure. The drawing is symmetric about its centre line. No line runs over an object or a label.
- Labels have 15% spare room, because the reader can make them larger.

### Isometric scenes with real-life objects

- Draw one in a part only for the kind "System". The objects come from the analogy. A plain block is the last choice.
- A tag names the thing and its meaning: "Rail for 2 orders: work queue".
- Put a tall object (door, board, rail, cabinet) at the back, on the centre line. Put people and low objects in front of
  it as a mirror pair. Then each link reaches the tall object from the front.
- Each link ends 8 to 14 px from its object, at both ends. No link ends on empty floor.
- On a phone, each link shows 36 units or more outside its number mark. If there is no room, leave the link out.
- The accent is on a thing of the scene. Each word in a note names a thing that the scene shows.
- Three people at most.

### The stage

- It is the first thing under the head. One scene for the full lesson, one step for each part.
- **It is one story, not a list of summaries.** Test: read only the captions, from the first to the last. A person who did
  not read the page can say what went wrong, why, what fixed it, and where the fix stops.
- Write these seven lines before you draw:
  1. The place: where is the learner, and what does the learner want? ("Your shop, on its busiest day.")
  2. The people: one or two people with short names, the same to the end. ("Anna and Ben.")
  3. The stake: what goes wrong that a person cares about? ("The total of the evening is too low.")
  4. The search: what do you watch to find the cause? ("One sale, from near.")
  5. The first fix: it looks correct, and it fails. ("One pen, for one visit.")
  6. The turn: what do you change, and why does it work? ("The pen stays for the full sale.")
  7. The return: the first scene again, then the code of the learner. ("Who holds the pen in your code?")
- One chapter for each part, in the order of the parts. A chapter starts where the one before it ended, changes one thing
  in the scene, connects the picture to the code one time, and ends with a sentence that opens the next chapter.
- The story is made up, and the facts are not. Each result is in the lesson text.
- Each step has a title that is a claim, three short answers to three fixed questions (the third one is the risk), and a
  link to its part.
- Things stay in their places. A step shows, marks and moves them. That which moves is that which the part teaches.
- Controls: previous, play or pause, next, replay, slower, faster, voice, step dots, and the keys.
- Each number of the stage is in the text of the lesson. The stage adds no new fact.
- The scene is data in the lesson record. The player is one file for the full site.

### The narration

Order of the ideas, from the book voice:

1. Start from the scene that the learner sees, with the stake.
2. Let the plain way fail: the result that we expect, then the result that we get.
3. Give the picture first and the technical name after it.
4. Keep one story for the full stage: the same place, people and things.
5. Say the rule one time, after the step earned it. Say the limit of the fix.
6. End a step with a bridge that the story gives: "So the next morning, you buy one pen." Not "Next, we look at".
7. End the last step in the first scene, and then in the code of the learner.

Sentences: 20 words or fewer, active, one idea, no contraction. A step has 65 to 90 words, 28 to 40 seconds.

Write two texts. The caption has digits and code (`count++`, 1,604,271). The voice text has words ("count plus plus",
"about one point six million"). Vary the openers and the bridges between lessons.

### The audio

- A separate job, after all the stages are live. Until then each stage is silent, with no voice button.
- Algieba, made on the Mac of the owner with Qwen3-TTS on MLX. No service, no key. Another computer needs a set-up first.
- One MP3 for each step, made in one take. One channel, 24 kHz, 48 kbit/s, -16 LUFS. About 1 MB for a lesson.
- A file with the time of each sentence. The sentence that the voice says now has the full accent as its fill (`--accent`,
  with `--on-accent` for the text). The thing that it names has the same accent in the drawing. Test each accent.
- Check each file with two speech-to-text models. A difference counts when the two agree. Then a person listens.
- One voice run at a time. `site/stagevoice.py` has a lock for this.
- The server must answer a byte-range request with `206`. Safari usually does not play audio without it. Cloudflare
  static assets send the full file, so a small Worker runs first for the media folders.
- The address of the audio has a hash of the content, so the browser can keep the file for a year (`immutable`).

### Tools that you can copy

| File in `jvm-workbench` | What it does |
|---|---|
| `brief/LESSON2.md` | The guide for lesson writers and stage writers |
| `brief/gen/conc03.py`, `brief/gen/conc03_stage.py` | The pilot: a lesson and its stage as data |
| `brief/gen/fig2.py` | Flat figures as SVG, wide and phone: bars, sequence, flow, compare |
| `site/kit/origin.js`, `characters.js`, `things.js` | The isometric kit, the people, 27 real-life objects |
| `brief/gen/iso/pat-05.js`, `io-05.js` | Two scenes with a good layout |
| `site/isofig.cjs`, `site/figshot.cjs` | Draw the scenes; draw and check each figure, light and dark |
| `site/stage/` | The stage: `player.js`, `stage.css`, `bundle.js`, `library.js`, each `things-*.js` file |
| `site/stageshot.cjs`, `site/stagevoice.py` | Draw and check each step; make and check the audio |
| `site/origin-style.js`, `site/style.css` | The Style menu and the Origin tokens |
| `site/validate.py`, `site/lessoncheck.py` | Check the record, the text and the stage |
| `site/worker.js`, `wrangler.jsonc`, `web/_headers` | Byte ranges, the Cloudflare set-up, the cache rules |
| `brief/STORY.md`, `site/storydeck.py`, `videos/story/render.sh`, `brief/gen/conc01_story.py` | The story video: the guide, the deck maker with its text check, the renderer, an example story |

The browser tools need Google Chrome and `playwright-core`.

## 7. Briefs and checks

### Brief for a lesson writer

```text
You are a lesson writer in <repository path>, branch <branch>. Redo these lessons: <ids>. One lesson completely, then
the next. Models: <finished lesson, its generator, its note>.

Read first: <guide for writers>; the skill lesson-writer with its references; the old lessons, their labs, their videos.

Rules:
- Each number, output and error in the text comes from a run that you made on this computer. Run a timing three times.
  Name the computer. An old claim is not a source.
- A fact that you cannot run stays only with a source that you read now, and the text says so. Do not drop a subject of
  the title. Drop only a claim with no run and no source, and list it.
- Run each command of the text one time as the text gives it.
- Keep the ids, the titles and the part of each video. List each spoken line that is now wrong.
- Choose the figure of each part with references/choose-a-figure.md of the skill origin-design-system: the text decides if
  it needs a figure, and the first "yes" of the seven questions gives the kind. Isometric only when the things have a
  place. The title is the claim. Write the claim, the kind and the reason of each part in the note. Look at each picture, wide and phone, light and dark.
- Do not change tests or solutions, unless one is wrong. Then say so.
- Do not write a stage.

Do not: use git; run the site build; edit <site folder>, <output folder>, the guide, shared kits, or files of other
lessons. Scratch files go in <scratch folder>.

Done when: <validator> gives 0 errors, <figure check> gives 0 problems, <tests> pass, and the note is in <notes folder>.

Report in under 250 words: minutes, parts, the kind of each figure with its reason, changed facts, lines with a source and no run, lab changes and test
results, wrong video lines, missing objects, and what you did not test.
```

### Brief for a stage writer

```text
Add the stage, with no audio, to these lessons: <ids>, in <repository path>. The text of these lessons is final.
Pilot: <lesson id, stage file>.

Read first: the stage section of <guide for writers>; the pilot; the skills venkat-voice and
asd-ste100; the object library.

For each lesson:
1. Copy the record. Write the stage file and take it into the generator. Only the key "stage" of the record changes.
2. The scene is the analogy of this lesson. One scene, one step for each part. Each number is in the lesson text.
   Write the seven lines of the story first, in the docstring of the stage file. Then write the chapters.
3. Write the caption and the voice text. Vary the openers, the questions and the bridges.
4. Make no audio. The voice is a separate job, after all the stages are live. Plan each beat for the time that
   it takes to read it.
5. Read only the captions as one text. It is one story, and the last chapter goes back to the first scene.
6. Checks: <validator> 0 errors; <stage check> 0 problems and you looked at each sheet.

Look for each object in the shared store first (skill iso-objects). New objects go in <your own things file>,
with small edits. Read the file again before each edit: another agent can use it.
Do not: use git; run the site build; change the text, the figures or the labs; touch other lessons.

Report in under 300 words: the seven lines of each story, the step titles, the length of each step, the size, the new objects, each check
result, the full narration of your weakest step, and what you did not test.
```

### Brief for a story video writer

```text
Write the story video of these lessons: <ids>, in <repository path>. The text and the stage of each lesson are final.
Pilot: <lesson id>, <story generator>, <story file>, its video <path of the mp4>.

Read first: references/video.md of the skill learning-site (the only form of a video); <story guide, brief/STORY.md>;
the pilot generator; the lesson record with its stage; the skills asd-ste100 and venkat-voice; the object library.

For each lesson:
1. Write the plan in the docstring of brief/gen/<id>_story.py: the place, the people, the stake, the steps of the idea
   (one or more for each part of the lesson, in order), the first fix that fails, the turn, the cost or the limit, and
   the return ("In your code, look for ...").
2. Start from the stage: the same place, people and objects. Add the objects that the deeper steps need, as real-life
   things. The video must play alone: the first step sets the place, the people and the stake again.
3. Write the beats in ASD-STE100: one or two sentences, 20 words or fewer, numbers as words, common easy names. Each
   number is in the lesson text. No time cap: the whole concept, without padding.
   Also talk about the real thing: after the story beats of each part, name the real API, the real mechanism and the
   real output. About half of the steps get a code panel ("code" on the step, "line" on the beat; see brief/STORY.md).
4. python3 site/storydeck.py <id> prints OK. Make the stills, and look at each one: no label cut or covered, the marked
   thing is the thing that the beat names.
5. Read only the spoken text, from the first line to the last. A person who did not read the page can explain the concept.

Make no audio and no MP4: the coordinator renders. Look for each object in the shared store first (skill iso-objects).
Do not: use git; run the site build; change the lesson, its stage, the figures or the labs; touch other lessons.

Report in under 300 words: the plan of each story, the step count against the part count, the spoken words, the new
objects, the storydeck result, the stills you looked at, the full narration of your weakest step, and what you did not test.
```

### What the coordinator checks on each report

1. Run the validator and the figure check again. Do not trust the report.
2. Draw the scenes again and compare them with the record.
3. For each figure, read the text first and choose the kind. Is it the kind that the writer drew? Then look at each scene: links that end on empty floor, a tag with no object, a word for a thing that is not drawn.
4. Run each command of the lessons and the tests. If a test fails under load, run it again alone, and report both.
5. Compare the title with the content. A subject of the title that is gone is a defect.
6. Make sure that only the files of the writer changed, and that no test or solution changed in silence.
7. For a stage: read the captions as one text. Is it one story with a stake and a return? Read each sentence against the
   lesson text. On the built page: no sound before a click; play, pause, next
   and leaving the page stop or move the voice; 0 console errors; 0 requests to another host.
8. Build from the commit. Check one page at 1280 and 390 px, light and dark.
9. For a story video: run storydeck.py and the stills again, render, and look at frames.png. Watch the start, one middle
   step and the end, and read the `.vtt` against the lesson numbers.
10. After the deploy: fetch the live files. Ask for bytes 0 to 1 of an audio file, and expect `206`.

## 8. Mistakes that we made

| Mistake | Rule |
|---|---|
| We planned the new look for after the text, and the owner had to ask for it | Put the design system and the Style menu in the pilot |
| We then put one isometric scene in each lesson by rule, and most of them hid an order or a difference | Let the text choose the kind. No quota for a kind |
| The first stages were six summaries in a row, with a good picture. The owner asked for a story | Write the seven lines of the story first. Read the captions as one text |
| The spoken sentence had only the pale wash of the accent, and the owner did not see it | Use the full accent, and look at the page while the voice speaks |
| Many charts had two bars and repeated their title | Fewer than three numbers are a sentence. Draw the cause |
| We showed no isometric scenes until the owner asked | List the parts of the model site, and say in the plan when each one comes |
| A writer dropped the main subject of a lesson, because the Mac could not run it | Keep the subject, read a source, label it |
| Scenes passed the tool, but links ended on empty floor | A tool does not see this. Look at each picture |
| The check page had no style for the phone legend, so a correct figure looked broken | Give the check page the same CSS as the real page |
| Audio worked in Chrome, and the server had no byte ranges | Test `206` on the live site for each new media folder |
| A live file gave 404 some seconds after the deploy | Wait 30 seconds and ask again before you look for an error |
| A build script hid an error in a pipe | Use `set -eo pipefail`. Stop on each failed step |
| After a restart, `python3` was another version with no `markdown` module | Write the needed Python into the build script |
| The scratch folder was empty after a restart | Keep long-lived tools in the repository |
| A shell variable with many file names failed in zsh | Write the paths, or use brace lists |
| `git push` refused the commits because of a private email setting | Use the no-reply address of the GitHub account |
| Timing tests failed with many agents on one computer | Fewer writers, one voice run at a time, and repeat alone |
| Old videos say numbers that are now wrong | List the wrong lines for each lesson, and tell the owner |

## 9. Acceptance

### A lesson page

- [ ] The first sentence of each part gives the action or the answer. Each part ends with one next action.
- [ ] Each number has a run or a source, and the page says which.
- [ ] For each figure you can say the claim, the kind and the reason. A part with no figure has a reason too.
- [ ] The groups are on the page and in the TOC, in the order of the owner. No group is empty.
- [ ] The summary is smaller than the body text. TOC and sidebar text is smaller than the body text.
- [ ] Each button follows the accent, with each accent, in light and dark.
- [ ] Scroll bars of the sidebar and the TOC are hidden at rest.
- [ ] 1280 and 390 px, light and dark: nothing is cut, nothing scrolls sideways, one right edge, 0 console errors.
- [ ] Labels at 115% and weight 600 still fit.
- [ ] If there is a stage: one step for each part, each part link is correct, the voice is off at the start, and the
      caption follows the voice. A person listened to it.
- [ ] The stage is one story for the full page: a stake at the start, a first fix that fails, a return to the first scene.
- [ ] The sentence that the voice says now has the accent as its fill, with each accent, in light and dark.
- [ ] Each command of the page runs. The tests pass.

### The site

- [ ] All lessons have the same format, or the report says which ones do not.
- [ ] Old links and lesson ids work. The progress of a reader is still there.
- [ ] Search, the sidebar, the TOC, the Style menu and the playlist page work, also with the keyboard.
- [ ] The Style menu keeps its choices after a reload. No page flashes in the wrong theme.
- [ ] Each new video is a story video. Older videos are there as their own versions, with names.
- [ ] Media answer byte ranges. The site needs no other host to work, except for a font that the reader chooses.
- [ ] No key, no password and no private data is in the repository or on a page.
- [ ] The guide for writers and the skills have the last decisions of the owner.
- [ ] The report names what nobody tested: for example Safari, Firefox, a screen reader, the estimated minutes.
