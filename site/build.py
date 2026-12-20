#!/usr/bin/env python3
"""Compile content/ into the site.

  python3 site/build.py            -> web/index.html (+ web/art) for Cloudflare
                                      and build/preview.html (one self-contained file)
  python3 site/build.py --look     -> only the look: the style, script and fonts in web/ are
                                      rebuilt, and the lessons already published there stay as
                                      they are (use it while content/ holds unpublished rewrites)

Needs: pip install markdown pygments
"""
import base64, html, json, pathlib, re, sys, urllib.parse

import markdown
from pygments import highlight
from pygments.formatters import HtmlFormatter
from pygments.lexers import get_lexer_by_name

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "site"))
import validate  # noqa: E402  (only lessons that pass the brief are published)
SITE = ROOT / "site"
WEB = ROOT / "web"
REPO = "https://github.com/arunav-bhattacharya/jvm-workbench"
FMT = HtmlFormatter(nowrap=True)
ALIAS = {"sh": "bash", "shell": "bash", "console": "bash", "kt": "kotlin", "kts": "kotlin", "txt": "text", "": "text"}


def hl(lang, src):
    lang = ALIAS.get((lang or "").lower(), (lang or "text").lower())
    try:
        lex = get_lexer_by_name(lang)
    except Exception:
        lex = get_lexer_by_name("text")
    return highlight((src or "").rstrip("\n"), lex, FMT)


LANG_NAME = {"java": "Java", "kotlin": "Kotlin"}
FENCE = r"```([\w+-]*)([ \t]+solo)?[ \t]*\n(.*?)```"


def pair_item(lang, inner):
    return f'<div class="pi" data-lang="{lang}"><span class="lg">{LANG_NAME[lang]}</span>{inner}</div>'


def pair(items, side=False):
    """Java and Kotlin versions of one sample; the reader's Java/Kotlin/Both switch picks what shows."""
    tabs = "".join(f'<button data-act="lang" data-lang="{k}">{v}</button>' for k, v in (("java", "Java"), ("kotlin", "Kotlin"), ("both", "Both")))
    return f'<div class="pair{" cols2" if side else ""}"><div class="pairbar" role="group" aria-label="Code language">{tabs}</div>{"".join(items)}</div>'


def md(text):
    """Block Markdown with highlighted fenced code. A ```java fence directly followed by a
    ```kotlin fence (either order) becomes one Java/Kotlin pair."""
    if not text:
        return ""
    blocks = []

    def pre(lang, code):
        return f'<pre class="code" data-lang="{html.escape(lang or "text")}"><code>{hl(lang, code)}</code></pre>'

    def stash_pair(m):
        a, b = (m.group(1), m.group(3)), (m.group(4), m.group(6))
        items = sorted([a, b], key=lambda x: x[0] != "java")  # Java first
        blocks.append(pair([pair_item(l, pre(l, c)) for l, c in items]))
        return f"\n\nCODEBLOCK{len(blocks) - 1}X\n\n"

    def stash(m):
        blocks.append(pre(m.group(1), m.group(3)))
        return f"\n\nCODEBLOCK{len(blocks) - 1}X\n\n"

    text = re.sub(r"```(java|kotlin)()[ \t]*\n(.*?)```\s*```(?!\1)(java|kotlin)()[ \t]*\n(.*?)```", stash_pair, text, flags=re.S)
    text = re.sub(FENCE, stash, text, flags=re.S)
    out = markdown.markdown(text, extensions=["tables", "sane_lists"], output_format="html")
    out = re.sub(r"<p>CODEBLOCK(\d+)X</p>", lambda m: blocks[int(m.group(1))], out)
    # external links open in a new tab
    out = re.sub(r'<a href="(https?://[^"]+)"', r'<a href="\1" target="_blank" rel="noopener"', out)
    out = out.replace("<table>", '<div class="tablewrap"><table>').replace("</table>", "</table></div>")
    # format 2 lessons end each part with one next action; the page sets it apart
    out = re.sub(r"<p>Next action: (.)", lambda m: f'<p class="nextact"><span class="label">Next action</span>{m.group(1).upper()}', out)
    return out


def inline(text):
    h = md(text or "").strip()
    m = re.fullmatch(r"<p>(.*)</p>", h, flags=re.S)
    return m.group(1) if m and "<p>" not in m.group(1) else h


def sheet_ids(html):
    """Each topic (h2) of a cheat sheet gets an id, so the sheet page has contents and a search result lands on it."""
    seen = set()
    def one(m):
        base = "cs-" + (re.sub(r"[^a-z0-9]+", "-", re.sub(r"<[^>]+>", "", m.group(1)).lower()).strip("-")[:48] or "topic")
        k, n = base, 2
        while k in seen: k, n = f"{base}-{n}", n + 1
        seen.add(k)
        return f'<h2 id="{k}">{m.group(1)}</h2>'
    return re.sub(r"<h2>(.*?)</h2>", one, html)


def mcq(q, lid=None):
    return {"q": inline(q["q"]), "options": [inline(o) for o in q["options"]], "answer": q["answer"],
            "why": inline(q.get("why", "")), "from": q.get("from")}


def code(c):
    if not c or not c.get("src"):
        return None
    out = {"lang": c.get("lang", "text"), "title": c.get("title", ""), "html": hl(c.get("lang"), c["src"]),
           "run": c.get("run", ""), "file": c.get("file", "")}
    if c.get("alt"):
        out["alt"] = code(c["alt"])
    return out


def lesson(L, n, track):
    secs = []
    for s in L.get("sections", []):
        t = s.get("try")
        secs.append({
            "h": inline(s["h"]), "html": md(s.get("body", "")),
            "figure": {"svg": s["figure"]["svg"], "caption": inline(s["figure"].get("caption", "")),
                       **({"title": inline(s["figure"]["title"]), "lead": inline(s["figure"].get("lead", "")),
                           "phone": s["figure"].get("phone", ""),
                           **({"legend": [{**x, "text": inline(x["text"])} for x in s["figure"]["legend"]]} if s["figure"].get("legend") else {})}
                          if s["figure"].get("title") else {})} if s.get("figure") else None,
            # a UML class diagram of the roles of a pattern (brief/gen/flat.py), before the figure of the part
            "uml": {"title": inline(s["uml"]["title"]), "lead": inline(s["uml"].get("lead", "")), "svg": s["uml"]["svg"],
                    "phone": s["uml"].get("phone", ""), "caption": inline(s["uml"].get("caption", ""))} if s.get("uml") else None,
            "sim": s.get("sim"),
            "try": {"title": inline(t.get("title", "")), "minutes": t.get("minutes", 3),
                    "steps": [inline(x) for x in t.get("steps", [])], "code": code(t.get("code")),
                    "expect": md(t.get("expect", ""))} if t else None,
            "refs": [{"title": inline(r["title"]), "url": r["url"], "kind": r.get("kind", "read")} for r in s.get("refs", [])],
            # optional sidebar: the question a reader is likely to ask at this point, answered in a few lines
            "aside": {"title": inline(s["aside"].get("title", "")), "html": md(s["aside"].get("body", ""))} if s.get("aside") else None,
        })
    cmp_ = L.get("compare")
    lab = L.get("lab") or {}
    return {
        "id": L["id"], "track": track["id"], "n": n, "title": L["title"], "ready": True,
        **({"format": 2, "before": [{"id": b["id"], "title": validate.TITLES.get(b["id"], ""), "idea": inline(b["idea"])}
                                    for b in L.get("before", [])]} if L.get("format") == 2 else {}),
        "minutes": L.get("minutes", 35), "goal": inline(L.get("goal", "")),
        "warmup": mcq(L["warmup"]) if L.get("warmup") else None,
        # optional book-style framing: a story that opens the lesson, and a bridge to the next one
        "opening": md(L.get("opening", "")), "closing": md(L.get("closing", "")),
        "sections": secs,
        "analogy": md(L.get("analogy", "")), "world": md(L.get("in_your_world", "")), "mistake": md(L.get("mistake", "")),
        "compare": {"title": inline(cmp_.get("title", "")),
                    "java": {"title": cmp_["java"].get("title", "Java"), "html": hl("java", cmp_["java"]["src"])},
                    "kotlin": {"title": cmp_["kotlin"].get("title", "Kotlin"), "html": hl("kotlin", cmp_["kotlin"]["src"])},
                    "note": md(cmp_.get("note", ""))} if cmp_ else None,
        "worked": {"title": inline(L["worked"].get("title", "")),
                   "steps": [{"say": md(s.get("say", "")), "code": hl(s.get("lang"), s["code"]) if s.get("code") else "",
                              "lang": s.get("lang", ""),
                              "alt": {"lang": s.get("alt_lang", ""), "html": hl(s.get("alt_lang"), s["alt_code"])} if s.get("alt_code") else None}
                             for s in L["worked"].get("steps", [])]} if L.get("worked") else None,
        "lab": {"title": inline(lab.get("title", "")), "minutes": lab.get("minutes", 12), "files": lab.get("files", []),
                "run": lab.get("run", ""), "steps": [inline(x) for x in lab.get("steps", [])],
                "hints": [inline(x) for x in lab.get("hints", [])], "done": inline(lab.get("done_when", ""))} if lab else None,
        "drill": {"title": inline(L["drill"].get("title", "")), "minutes": L["drill"].get("minutes", 5),
                  "prompt": md(L["drill"].get("prompt", "")),
                  "answer": code(L["drill"]["answer"])} if L.get("drill") else None,
        "recap": [inline(x) for x in L.get("recap", [])],
        "quiz": [mcq(q) for q in L.get("quiz", [])],
        "terms": [{"term": inline(t["term"]), "plain": inline(t["plain"])} for t in L.get("terms", [])],
        "explain": {"prompt": inline(L["explain_back"]["prompt"]), "answer": md(L["explain_back"]["answer"])} if L.get("explain_back") else None,
        "deeper": {"minutes": L["deeper"].get("minutes", 10), "html": md(L["deeper"].get("body", ""))} if L.get("deeper") else None,
        "sources": [{"title": inline(s["title"]), "url": s["url"]} for s in L.get("sources", [])],
        # the stage: the lesson in steps, at the top of the page (brief/LESSON2.md). The player reads the record as it is.
        **stage_of(L),
        **listen_of(L),
    }


def stage_of(L):
    """The stage of a lesson, as the player reads it. A stage with audio (content/stage/<id>/voice.json and one MP3 for
    each step, made by site/stagevoice.py) gets stage.voice: the address and the times of each step. main() copies the
    MP3 files to web/stage/<id>/. The text for the voice ("voice" of a beat) is not for the page."""
    S = L.get("stage")
    if not S:
        return {}
    vf = ROOT / "content/stage" / L["id"] / "voice.json"
    if vf.exists():
        import hashlib
        A = json.loads(vf.read_text())["steps"]
        fits = len(A) == len(S["steps"]) and all((vf.parent / a["file"]).exists() and len(a["beats"]) == len(st["beats"]) for a, st in zip(A, S["steps"]))
        if fits:
            S = dict(S, voice={"v": hashlib.sha1("".join(a["sha"] for a in A).encode()).hexdigest()[:8],
                               "steps": [{"src": f"stage/{L['id']}/{a['file']}", "dur": a["dur"],
                                          "beats": [{"t": b["t"], "d": b["d"], "s": b["s"]} for b in a["beats"]]} for a in A]})
        else:
            print(f"stage of {L['id']}: the audio does not fit the steps, so the page gets no voice (run site/stagevoice.py)", file=sys.stderr)
    S = dict(S, steps=[dict(st, beats=[{k: v for k, v in b.items() if k != "voice"} for b in st["beats"]]) for st in S["steps"]])
    return {"stage": S}


def listen_of(L):
    """Listen to this lesson: content/listen/<id>.audio.json and <id>.mp3, made by site/listenvoice.py from content/listen/<id>.json.
    A track made from an older script is left out, so the page never plays a text that is not the text of the script."""
    import hashlib
    d = ROOT / "content/listen"; mf, sf = d / f"{L['id']}.audio.json", d / f"{L['id']}.json"
    if not (mf.exists() and sf.exists() and (d / f"{L['id']}.mp3").exists()):
        return {}
    M, S = json.loads(mf.read_text()), json.loads(sf.read_text())
    if M.get("text") != hashlib.sha1(json.dumps(S["chapters"]).encode()).hexdigest()[:10]:
        print(f"listen of {L['id']}: the audio was made from an older script, so the page gets none (run site/listenvoice.py)", file=sys.stderr)
        return {}
    return {"listen": {"src": f"audio/{L['id']}.mp3?v={M['sha']}", "dur": M["dur"], "chapters": M["chapters"]}}


def copy_listen_audio():
    """content/listen/<id>.mp3 -> web/audio/<id>.mp3. An MP3 in web/audio/ with no source is a lesson with no track now."""
    import shutil
    src = ROOT / "content/listen"
    have = {f.name for f in src.glob("*.mp3")} if src.exists() else set()
    (WEB / "audio").mkdir(exist_ok=True)
    for f in (WEB / "audio").glob("*.mp3"):
        if f.name not in have:
            f.unlink()
    for n in sorted(have):
        shutil.copyfile(src / n, WEB / "audio" / n)


def copy_stage_audio():
    """The voice of each stage: content/stage/<id>/<step>.mp3 -> web/stage/<id>/<step>.mp3."""
    import shutil
    shutil.rmtree(WEB / "stage", ignore_errors=True)
    for vf in sorted((ROOT / "content/stage").glob("*/voice.json")):
        d = WEB / "stage" / vf.parent.name
        d.mkdir(parents=True, exist_ok=True)
        for a in json.loads(vf.read_text())["steps"]:
            if (vf.parent / a["file"]).exists():
                shutil.copyfile(vf.parent / a["file"], d / a["file"])


def compile_course():
    C = json.loads((ROOT / "content/course.json").read_text())
    out = {"title": C["title"], "tagline": C["tagline"], "repo": REPO, "about": C.get("about", []), "tracks": [], "lessons": {}, "order": []}
    vids = {}
    live_p = ROOT / "content/videos/_live.json"   # the coordinator lists the videos that are checked and may go live
    live = set(json.loads(live_p.read_text())["live"]) if live_p.exists() else None
    for v in [v for vp in sorted((ROOT / "content/videos").glob("[!_]*.json")) for v in json.loads(vp.read_text())["videos"]]:
        if live is not None and v["slug"] not in live:
            continue
        meta = ROOT / "web/video" / f"{v['slug']}.json"
        if (ROOT / "web/video" / f"{v['slug']}.mp4").exists() and meta.exists():
            vids.setdefault(v["lesson"], {})[v["section"]] = {
                "slug": v["slug"], "src": f"video/{v['slug']}.mp4", "poster": f"video/{v['slug']}.jpg", "vtt": f"video/{v['slug']}.vtt",
                "secs": json.loads(meta.read_text())["secs"], "title": inline(v["title"]),
                "voices": {k: f"vvoice/{k}/{v['slug']}.m4a" for k in ("us-f", "in-m")
                           if (ROOT / "web/vvoice" / k / f"{v['slug']}.m4a").exists()}}
        else:
            print(f"video {v['slug']} is listed but not rendered yet", file=sys.stderr)
    # The second version of a video, in the Spotlight style (flat frames, one calm highlight on the object
    # that the voice names). Its files are in web/video/spot/. The Manim version stays next to it.
    spot_p = ROOT / "content/videos/_spotlight.json"
    for v in (json.loads(spot_p.read_text())["videos"] if spot_p.exists() else []):
        meta = ROOT / "web/video/spot" / f"{v['slug']}.json"
        if not ((ROOT / "web/video/spot" / f"{v['slug']}.mp4").exists() and meta.exists()):
            print(f"spotlight video {v['slug']} is listed but not rendered yet", file=sys.stderr)
            continue
        sp = {"src": f"video/spot/{v['slug']}.mp4", "poster": f"video/spot/{v['slug']}.jpg",
              "secs": json.loads(meta.read_text())["secs"], "title": inline(v["title"])}
        # the captions are a WebVTT track, so the player can switch them off (older renders have them in the picture)
        if (ROOT / "web/video/spot" / f"{v['slug']}.vtt").exists():
            sp["vtt"] = f"video/spot/{v['slug']}.vtt"
        cur = vids.setdefault(v["lesson"], {}).get(v["section"])
        # The Manim version stays as the backup ("replaces" only puts Spotlight first): the reader picks
        # Iso 3D or Manim in the Style menu, under Audio and video
        if cur:
            cur["spot"] = sp
            if v.get("replaces"):
                cur["manim_old"] = True
        else:
            vids[v["lesson"]][v["section"]] = dict(sp, slug=v["slug"], voices={}, only="spot")
    # The concept video (brief/STORY.md, brief/CONCEPT-VIDEOS.md): a story video for each concept lesson of
    # content/concept.json. It is its own block on the lesson page and its own sub-section of the playlist page; the
    # short videos of the lesson stay as they are. Its story is content/story/<id>.json, its files are in web/video/story/.
    concept_ids = set(json.loads((ROOT / "content/concept.json").read_text())["concept"])
    concepts = {}
    for sp_ in sorted((ROOT / "content/story").glob("*.json")):
        v = json.loads(sp_.read_text())
        meta = ROOT / "web/video/story" / f"{v['slug']}.json"
        if v["lesson"] not in concept_ids:
            continue
        if not ((ROOT / "web/video/story" / f"{v['slug']}.mp4").exists() and meta.exists()):
            print(f"concept video {v['slug']} is written but not rendered yet", file=sys.stderr)
            continue
        st = {"src": f"video/story/{v['slug']}.mp4", "poster": f"video/story/{v['slug']}.jpg", "slug": "concept-" + v["slug"],
              "secs": json.loads(meta.read_text())["secs"], "title": inline(v["title"]), "voices": {}, "only": "story", "concept": True}
        if (ROOT / "web/video/story" / f"{v['slug']}.vtt").exists():
            st["vtt"] = f"video/story/{v['slug']}.vtt"
        if (ROOT / "web/video/story/score" / f"{v['slug']}.mp3").exists():   # the background score, a track of its own
            st["score"] = f"video/story/score/{v['slug']}.mp3"
        concepts[v["lesson"]] = st
    for t in C["tracks"]:
        tp = ROOT / "content/tracks" / f"{t['id']}.json"
        T = json.loads(tp.read_text()) if tp.exists() and not validate.check_track(t["id"]).errors else {}
        ids = []
        for i, ref in enumerate(t["lessons"], 1):
            ids.append(ref["id"])
            out["order"].append(ref["id"])
            lp = ROOT / "content/lessons" / f"{ref['id']}.json"
            if lp.exists() and validate.check_lesson(lp).errors:
                print(f"skipping {ref['id']}: it does not pass site/validate.py yet", file=sys.stderr)
            elif lp.exists():
                try:
                    out["lessons"][ref["id"]] = lesson(json.loads(lp.read_text()), i, t)
                    for si, v in vids.get(ref["id"], {}).items():
                        if si < len(out["lessons"][ref["id"]]["sections"]):
                            out["lessons"][ref["id"]]["sections"][si]["video"] = v
                    if ref["id"] in concepts:
                        out["lessons"][ref["id"]]["concept"] = concepts[ref["id"]]
                    out["lessons"][ref["id"]]["vid"] = sum(1 for sec in out["lessons"][ref["id"]]["sections"] if sec.get("video"))
                    continue
                except Exception as e:
                    print(f"warning: {ref['id']} failed to compile: {e}", file=sys.stderr)
            out["lessons"][ref["id"]] = {"id": ref["id"], "track": t["id"], "n": i, "title": ref["title"], "ready": False}
        out["tracks"].append({
            "id": t["id"], "lab": t["lab"], "title": t["title"], "short": t["short"], "lessons": ids,
            "intro": md(T.get("intro", "")), "cheatsheet": sheet_ids(md(T.get("cheatsheet", ""))),
            "recap": [inline(x) for x in T.get("recap", [])], "quiz": [mcq(q) for q in T.get("quiz", [])],
        })
    # the Video playlist page: every video in the order of the sidebar. It is in the page, because a lesson body loads later
    out["concepts"] = [dict(concepts[lid], lid=lid) for lid in out["order"] if lid in concepts and "concept" in out["lessons"][lid]]
    kp = ROOT / "content/key.json"   # the key diagram of the home page: a stage record (brief/LESSON2.md), one step
    if kp.exists():
        out["key"] = json.loads(kp.read_text())
    out["videos"] = [dict(sec["video"], lid=lid) for lid in out["order"] for sec in out["lessons"][lid].get("sections", []) if sec.get("video")]
    secs = C.get("sections") or []
    if secs:
        flat = [tid for sec in secs for tid in sec["tracks"]]
        assert flat == [t["id"] for t in C["tracks"]], "sections must list every track once, in track order"
        out["sections"] = [{"id": s["id"], "title": s["title"], "short": s.get("short", ""), "tracks": s["tracks"]} for s in secs]
    return out


# the faces, served with the site (web) or inlined (preview), all under the SIL Open Font License:
# Inter for text, titles and every label in a figure (the Origin design system), JetBrains Mono for code.
# Literata and IBM Plex Sans were the faces of the textbook style; the reader can pick them in the Style
# menu. A browser loads a face only when a text uses it. Each other face of the menu comes from Google Fonts.
FONTS = [
    ("Inter", "normal", 400, "inter-400.woff2"), ("Inter", "italic", 400, "inter-400i.woff2"),
    ("Inter", "normal", 500, "inter-500.woff2"), ("Inter", "normal", 600, "inter-600.woff2"), ("Inter", "normal", 700, "inter-700.woff2"),
    ("JetBrains Mono", "normal", 400, "jetbrains-mono-400.woff2"), ("JetBrains Mono", "normal", 600, "jetbrains-mono-600.woff2"),
    ("Literata", "normal", 400, "literata-400.woff2"), ("Literata", "italic", 400, "literata-400i.woff2"),
    ("Literata", "normal", 600, "literata-600.woff2"), ("Literata", "italic", 600, "literata-600i.woff2"),
    ("IBM Plex Sans", "normal", 400, "ibm-plex-sans-400.woff2"), ("IBM Plex Sans", "normal", 500, "ibm-plex-sans-500.woff2"),
    ("IBM Plex Sans", "normal", 600, "ibm-plex-sans-600.woff2"),
]
LOCAL_FONTS = sorted({f[0] for f in FONTS})


def font_css(inline):
    out = []
    for fam, style, weight, f in FONTS:
        src = ("data:font/woff2;base64," + base64.b64encode((SITE / "fonts" / f).read_bytes()).decode()) if inline else f"/fonts/{f}"
        out.append(f"@font-face{{font-family:'{fam}';font-style:{style};font-weight:{weight};font-display:swap;src:url({src}) format('woff2')}}")
    return "".join(out)


# the tab icon is the brand mark: a week done, one lesson more, and the saffron dot that is next
ICON = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 16 16"><rect width="16" height="16" rx="3" fill="#ffffff"/>'
        + "".join(f'<circle cx="{3.5 + c * 4.5}" cy="{3.5 + r * 4.5}" r="1.5" fill="{"#17233f" if c == 0 or (c, r) == (1, 0) else "#f5b400" if (c, r) == (1, 1) else "#c5c8d0"}"/>'
                  for c in range(3) for r in range(3)) + "</svg>")


STAGE_JS = ["bundle.js", "library.js", *sorted(f.name for f in (SITE / "stage").glob("things-*.js")), "player.js"]   # site/stage/, in load order


def page(course, mode, data=None):
    """data: the course JSON already serialised for the page (the --look build reuses the published one)."""
    css = (SITE / "style.css").read_text() + (SITE / "stage/stage.css").read_text()
    # the lesson stage: the engine and the object library of ai-engineer-from-zero, the things of this course, the player
    stage_js = "\n".join((SITE / "stage" / f).read_text() for f in STAGE_JS).replace("</script", "<\\/script")
    style_js = (SITE / "origin-style.js").read_text().replace("</", "<\\/")   # the Style menu of Origin; it puts the saved choices on <html> before the first paint
    js = (SITE / "figtint.js").read_text() + (SITE / "app.js").read_text()
    data = data or json.dumps(course, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    fonts = f"<style>{font_css(mode == 'preview')}</style>"
    body = (f'<title>JVM Workbench</title>\n<meta name="claude:viewport-fit-sides" content="cover">\n'
            f'<meta name="description" content="{html.escape(course["tagline"])}">\n{fonts}\n<style>{css}</style>\n'
            # the defaults of this course for the Style menu: Playpen Sans at weight 350 (owner), and the theme of the system until the reader picks one
            f'<script>(function(){{var t;try{{t=JSON.parse(localStorage.getItem("jvmwb-v1")||"{{}}").theme}}catch(e){{}}'
            f'window.OriginLocalFonts={json.dumps(LOCAL_FONTS)};'
            f'window.OriginDefaults={{text:"Playpen Sans",title:"Playpen Sans",diagram:"Playpen Sans",weight:350,dweight:350,theme:t||(window.matchMedia&&matchMedia("(prefers-color-scheme: dark)").matches?"dark":"light")}}}})();</script>\n'
            f'<script>{style_js}</script>\n'
            f'<div id="app"></div>\n'
            f'<script type="application/json" id="course">{data}</script>\n'
            f'<script>{stage_js}</script>\n'
            f'<script>{js}</script>\n')
    if mode == "preview":
        return body
    return ('<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n'
            '<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">\n'
            f'<link rel="icon" href="data:image/svg+xml,{urllib.parse.quote(ICON)}">\n'
            + body.replace("</title>", "</title>", 1).split("\n<div id=\"app\">")[0]
            + '\n</head>\n<body>\n<div id="app"></div>\n'
            + body.split('<div id="app"></div>\n', 1)[1]
            + "</body>\n</html>\n")


CORE = {"id", "track", "n", "title", "ready", "minutes", "goal", "quiz", "terms", "vid", "listen"}


SKIP_KEYS = {"concept", "svg", "phone", "spot", "story", "src", "url", "poster", "vtt", "voices", "sim", "secs", "lang", "answer", "from", "id", "track", "n", "ready", "minutes"}


def plain(x):
    """Every bit of readable text inside a compiled lesson part, without tags, for the search index."""
    import html as H
    out = []
    def walk(v):
        if isinstance(v, str):
            out.append(v)
        elif isinstance(v, dict):
            for k, w in v.items():
                if k not in SKIP_KEYS:
                    walk(w)
        elif isinstance(v, list):
            for w in v:
                walk(w)
    walk(x)
    t = " ".join(out)
    t = re.sub(r"<svg.*?</svg>", " ", t, flags=re.S)
    t = re.sub(r"<button.*?</button>", " ", t, flags=re.S)     # the Java / Kotlin / Both switch
    t = re.sub(r"</?(span|b|i|em|strong|code|a|mark|sub|sup)\b[^>]*>", "", t)   # inline tags: no space, so code reads as written
    t = re.sub(r"<[^>]+>", " ", t)
    return " ".join(H.unescape(t).split())


def search_index(course):
    """One entry per place a reader can land: a lesson section, a lesson block, a track page part.
    r = route, a = anchor id on that page, k = kind, h = heading, x = text."""
    idx = []
    def add(r, a, k, h, x, v=0):
        x = plain(x)
        if x or h:
            idx.append({"r": r, "a": a, "k": k, "h": plain(h), "x": x, **({"v": 1} if v else {})})
    for t in course["tracks"]:
        tr = f"track-{t['id']}"
        add(tr, "", "Track", t["title"], [t["short"], t["intro"], t["recap"]])
        if t["cheatsheet"]:
            # one entry for each topic of the sheet, on the page of the sheet (#sheets/<track>)
            parts = re.split(r'(?=<h2 id=")', t["cheatsheet"])
            add(f"sheets/{t['id']}", "", "Cheat sheet", t["title"] + ": cheat sheet", parts[0])
            for part in parts[1:]:
                m = re.match(r'<h2 id="([^"]+)">(.*?)</h2>', part)
                if m: add(f"sheets/{t['id']}", m.group(1), "Cheat sheet", f"{t['title']} · {m.group(2)}", part[m.end():])
        if t["quiz"]:
            add(tr, "", "Track quiz", t["title"] + ": track quiz", t["quiz"])
        for lid in t["lessons"]:
            L = course["lessons"][lid]
            if not L["ready"]:
                continue
            secs = L["sections"]
            for i, sec in enumerate(secs):
                extra = []
                if i == 0: extra.append(L["analogy"])
                if i == min(1, len(secs) - 1): extra.append(L["world"])
                if i == len(secs) - 1: extra.append(L["mistake"])
                vid = sec.get("video")
                add(lid, f"s{i}", "Lesson", f"{L['title']} · {sec['h']}",
                    [vid["title"] if vid else "", sec["html"], sec.get("try"), sec.get("figure"), sec.get("refs"), extra], v=bool(vid))
            for key, a, k, label in [("compare", "compare", "Java and Kotlin", "Java and Kotlin"), ("worked", "worked", "Worked example", "Worked example"),
                                     ("lab", "lab", "Lab", "Lab"), ("drill", "drill", "Drill", "From memory"), ("quiz", "quiz", "Quiz", "Quiz"),
                                     ("explain", "explain", "Explain it back", "Explain it back"), ("terms", "terms", "Key terms", "Key terms"),
                                     ("deeper", "deeper", "Go deeper", "Go deeper")]:
                part = L.get(key)
                if key == "terms":
                    part = L.get("terms")
                if part:
                    add(lid, a, k, f"{L['title']} · {label}", [part, L.get("goal") if key == "lab" else ""])
    return idx


def split(course):
    """Web build: keep what review, practice and the glossary need in the page, and move each
    lesson's body to web/lessons/<id>.json, fetched when the lesson opens."""
    out = dict(course, lessons={})
    bodies = {}
    for lid, l in course["lessons"].items():
        out["lessons"][lid] = {k: v for k, v in l.items() if k in CORE}
        if l["ready"]:
            bodies[lid] = {k: v for k, v in l.items() if k not in CORE}
            out["lessons"][lid]["remote"] = True
    return out, bodies


def copy_fonts():
    (WEB / "fonts").mkdir(exist_ok=True)
    for old in (WEB / "fonts").glob("*.woff2"):  # drop faces the site no longer uses
        if old.name not in {f for *_, f in FONTS}:
            old.unlink()
    for _, _, _, f in FONTS:
        (WEB / "fonts" / f).write_bytes((SITE / "fonts" / f).read_bytes())


def look_only():
    """Rebuild the style, script and fonts of the published site and leave its lessons alone:
    the course data already in web/index.html goes back in byte for byte."""
    old = (WEB / "index.html").read_text()
    m = re.search(r'<script type="application/json" id="course">(.*?)</script>', old, flags=re.S)
    if not m:
        sys.exit("web/index.html has no course data; run a full build first")
    copy_fonts()
    (WEB / "index.html").write_text(page(json.loads(m.group(1)), "web", data=m.group(1)))
    print(f"look only: web/index.html {round((WEB / 'index.html').stat().st_size / 1024)} KB, published lessons unchanged")


def main():
    if "--look" in sys.argv[1:]:
        return look_only()
    course = compile_course()
    ready = sum(1 for l in course["lessons"].values() if l["ready"])
    WEB.mkdir(exist_ok=True)
    import shutil
    shutil.rmtree(WEB / "art", ignore_errors=True)  # the old cover plate is no longer used
    copy_fonts()
    copy_stage_audio()
    copy_listen_audio()
    core, bodies = split(course)
    les = WEB / "lessons"
    les.mkdir(exist_ok=True)
    for old in les.glob("*.json"):
        if old.stem not in bodies:
            old.unlink()
    for lid, b in bodies.items():
        (les / f"{lid}.json").write_text(json.dumps(b, ensure_ascii=False, separators=(",", ":")))
    (WEB / "index.html").write_text(page(core, "web"))
    (WEB / "search.json").write_text(json.dumps(search_index(course), ensure_ascii=False, separators=(",", ":")))
    (ROOT / "build").mkdir(exist_ok=True)
    (ROOT / "build/preview.html").write_text(page(course, "preview"))
    print(f"{ready}/{len(course['lessons'])} lessons ready; web/index.html {round((WEB / 'index.html').stat().st_size / 1024)} KB")


if __name__ == "__main__":
    main()
