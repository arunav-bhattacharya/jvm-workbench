#!/usr/bin/env python3
"""The timeline that tools/score.py needs, for one story video: content/story/<slug>.json + web/video/story/<slug>.vtt.
usage: score_timeline.py SLUG OUT.json

Each step of the story is one scene. The caption cues give the times of the spoken lines; a cue belongs to the step whose
spoken text holds it, in order. The mood of a scene comes from its place in the story and the words of its title:
the first step asks the question, the second has the pain, a fix gets its name, the last two give the limit and the moral.
score.py came from ai-engineer-from-zero (redo/pipeline/score.py); it synthesizes everything, so there is no licence to track."""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
slug, out = sys.argv[1], sys.argv[2]
story = json.loads((ROOT / f"content/story/{slug}.json").read_text())
vtt = (ROOT / f"web/video/story/{slug}.vtt").read_text()


def secs(t):
    h, m, s = t.split(":") if t.count(":") == 2 else ("0",) + tuple(t.split(":"))
    return int(h) * 3600 + int(m) * 60 + float(s)


cues = []
for blk in vtt.split("\n\n"):
    m = re.search(r"([\d:.]+)\s+-->\s+([\d:.]+)[^\n]*\n(.+)", blk, re.S)
    if m:
        cues.append({"start": secs(m.group(1)), "end": secs(m.group(2)), "text": " ".join(m.group(3).split())})
norm = lambda s: re.sub(r"[^a-z0-9]+", " ", s.lower()).strip()
steps = story["steps"]
said = [norm(" ".join(b.get("say", "") for b in st["beats"])) for st in steps]

# walk the cues in order: a cue stays with the current step while that step's text holds it
owner, k = [], 0
for c in cues:
    t = norm(c["text"])
    j = k
    while j < len(steps) and t not in said[j]:
        j += 1
    if j < len(steps):
        k = j
    owner.append(k)

n = len(steps)
def mood(i, title):
    w = title.lower()
    if i == 0: return "QUESTION"
    if i == 1: return "FAMILIAR + PAIN"
    if i == n - 1: return "MORAL + RECAP"
    if i == n - 2: return "GUARDRAIL"
    if re.search(r"\b(fix|fixes|fixed|rule|answer|safe|one step|correct)\b", w): return "NAME"
    if re.search(r"\b(lose|loses|lost|wrong|fails?|still|stuck|too low|breaks?|slow|deadlock|race)\b", w): return "PAIN"
    return ["ANALOGY", "MAP", "SHOW"][i % 3]

dur = max(c["end"] for c in cues) + 2.0
scenes = []
for i, st in enumerate(steps):
    mine = [c for c, o in zip(cues, owner) if o == i]
    if not mine:
        continue
    scenes.append({"id": f"s{i}", "beat": mood(i, st["title"]), "start": mine[0]["start"] - 0.4, "end": 0, "lines": mine})
scenes[0]["start"] = 0.0
for a, b in zip(scenes, scenes[1:]):
    a["end"] = b["start"]
scenes[-1]["end"] = dur
Path(out).write_text(json.dumps({"slug": slug, "title": story["title"], "duration": dur, "scenes": scenes}))
print(slug, len(cues), "cues", len(scenes), "scenes", round(dur), "s")
