# Spotlight videos

A lesson section can have two versions of its video. The site shows a "Version" choice under the player:

- **Spotlight** (new): flat, symmetric frames in Inter, and one calm highlight on the object that the
  voice names. 45 to 120 seconds. Made with the `explainer-video` skill. The voice is Algieba.
- **Manim** (earlier): the Manim scenes in `videos/*.py`, 2 to 6 minutes, made with `brief/VIDEO.md`.
  These stay as they are.

The model is `videos/spot/conc03-race.html`.

## Files

| File | What it is |
|---|---|
| `videos/spot/<slug>.html` | The deck: one `<section data-say>` for each scene. Same slug as the Manim video. |
| `videos/spot/render.sh <slug> [poster_seconds]` | Frame check, voice clips, render, poster, duration. |
| `web/video/spot/<slug>.mp4`, `.jpg`, `.json`, `.vtt` | The published files. The captions are a WebVTT track (`.vtt`), so the reader can switch them off. `render.sh` needs a `render.mjs` with the `--vtt` option. |
| `content/videos/_spotlight.json` | One entry for each finished video: `slug`, `lesson`, `section`, `title` (the claim). |
| `videos/spot/clips/`, `videos/spot/stills/` | Voice clips and check pictures. Not in git. |

## Steps

1. Load the `explainer-video` skill, and read its three reference files.
2. Read the redone lesson (`content/lessons/<id>.json`), mainly the section of the video. Each number in
   the video comes from that lesson. Do not round a number in a way that changes the claim.
3. Write the storyboard table (scene, claim, form, reason, object in speech for each sentence).
4. Copy the skill's `assets/deck-template.html` to `videos/spot/<slug>.html`. Keep its style block and
   its script. Replace the scenes.
5. Run `videos/spot/render.sh <slug>`. It stops if the frame check prints a problem.
6. Look at `videos/spot/stills/<slug>/sheet.png` (each sentence) and `frames.png` (the MP4).
7. Add the entry to `content/videos/_spotlight.json`. The coordinator builds and deploys.
   When the Manim video of that section has a wrong spoken line, add `"replaces": true`: the page then shows
   only the Spotlight version.

No scene says a week, a day, a lesson number or "the last lesson".
