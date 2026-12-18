# JVM Workbench

A 159-lesson course on how Java and Kotlin really run: concurrency, async servers, generics and design, the JVM itself, and code generation with KSP. One lesson a day, about 35 minutes each, with real code to write and tests that tell you when it works. Live at https://jvm-workbench.ai-arunav.workers.dev.

The course has five parts. Each one ends with a capstone: three sittings that build one working program from everything the part taught.

| Part | Track | Lessons | Lab project |
|---|---|---|---|
| 1. Concurrency on the JVM | Threads and the bugs they cause | 13 | `labs/concurrency` |
| | The Java Memory Model | 6 | `labs/jmm` |
| | Thread pools and executors | 9 | `labs/executors` |
| | Virtual threads | 6 | `labs/vthreads` |
| | Capstone: a payment ledger under load | 3 | `labs/ledger` |
| 2. Async, reactive and servers | Reactive programming | 8 | `labs/reactive` |
| | Kotlin coroutines | 11 | `labs/coroutines` |
| | Kotlin Flow in depth | 8 | `labs/flows` |
| | Servers and event loops: NIO, Netty, Vert.x and Jetty | 8 | `labs/nio` |
| | Capstone: a non-blocking quote service | 3 | `labs/quotes` |
| 3. Types and design | Kotlin generics, properly | 11 | `labs/generics` |
| | Functional programming in Kotlin | 8 | `labs/functional` |
| | Design patterns in Java and Kotlin | 11 | `labs/patterns` |
| | Modern Java data modeling | 4 | `labs/modernjava` |
| | Advanced Kotlin | 6 | `labs/kotlin` |
| | Capstone: a typed event library | 3 | `labs/events` |
| 4. Inside the JVM | Class loading, bytecode and dynamic proxies | 7 | `labs/bytecode` |
| | Memory and garbage collection | 7 | `labs/memory` |
| | JIT, profiling and benchmarking | 8 | `labs/performance` |
| | Startup and footprint | 4 | `labs/startup` |
| | Capstone: a tiny dependency injection container | 3 | `labs/container` |
| 5. Code generation with KSP | Kotlin Symbol Processing (KSP) | 9 | `labs/ksp` |
| | Capstone: dependency injection at compile time | 3 | `labs/injector` |

Every track assumes no knowledge of its topic. Lessons show the program that breaks before they name the fix, and go one level down (what the CPU, the OS, the JVM or the compiler does) so you can predict cases the lesson never showed.

Each lesson has a warm-up question to answer before reading, 3 to 5 short sections that each end in a "Try it", a Java and Kotlin comparison, a worked example, a lab with tests, a write-it-from-memory drill, and a 5-question quiz. One quiz question always comes from an earlier lesson.

The site also has:

- **Videos**: short lesson videos at the top of the sections they explain, and a story video for each of the 123 concept lessons. The Videos page has two playlists, Concept videos and Lesson videos; each keeps your place.
- **Cheat sheets**: a home page that links each track's sheet and each topic in it, and one page for each sheet with its contents on the right.
- A **glossary** and a **search** for when you need the answer, not the lesson.
- A **focus timer**: 20 minutes to learn, 15 to practice.

There is no sign-in. Progress is saved in the browser (`localStorage`); to move it between devices, use "Copy my progress" and "Import" on the Progress page.

## Do the labs

You need JDK 21 or newer (JDK 25 recommended).

```bash
cd labs
./gradlew :concurrency:solutionTest                                   # proves the setup works
./gradlew :concurrency:test --tests 'workbench.concurrency.l03.*'     # lesson conc-03's lab, against your code
./gradlew :concurrency:demo -Pmain=workbench.concurrency.l03.RaceDemo # a Try-it demo
```

Every track module has `src/main` (exercises), `src/test` (the tests), `src/demo` (Try-it programs) and `src/solution` (reference answers with the same class names). `test` runs the tests against your code; `solutionTest` runs the same tests against the answers.

## Build the site

```bash
pip install markdown pygments
python3 site/validate.py --all    # checks every lesson against the writing brief
python3 site/build.py             # writes web/index.html
```

`web/` is committed, so deploying needs no build step.

To change only how the site looks (`site/style.css`, `site/app.js`, the fonts) without publishing lesson rewrites that are still in progress, run `python3 site/build.py --look`. It rebuilds the style, script and fonts in `web/` and leaves the published lessons as they are.

## Ship a change (build, deploy, check live)

Commit the change first: the build reads the commit, not the working tree.

```bash
tools/ship.sh "Build: <what changed>" conc-03 pat-07   # validate, build from HEAD, check conc-03's page, commit web/, push, deploy, read both back from the live site
```

`tools/cleanbuild.sh` is the build step alone. `tools/pagefig.cjs` is the page check (it needs Google Chrome and `playwright-core`).

## Make story videos

A story video is made from `content/story/<id>.json` (the guide is `brief/STORY.md`). One video:

```bash
videos/story/render.sh conc-03     # voice (Algieba), MP4, captions and poster in web/video/story/
```

Many videos, two at a time in the background:

```bash
tools/renderq.sh add conc-03 conc-04
tools/renderq.sh start
tools/renderq.sh status
```

Then commit the new files in `web/video/story/` and run `tools/ship.sh`. Each MP4 must stay under 25 MiB, the Cloudflare limit; `render.sh` encodes again at a lower quality when a file is too big.

## Deploy to Cloudflare

Step-by-step instructions are in [DEPLOY.md](DEPLOY.md). In short, the site is a static Cloudflare Worker (`wrangler.jsonc`, assets only). Either:

- connect this repo in the Cloudflare dashboard (Workers & Pages, Create, Import a repository) with deploy command `npx wrangler deploy`, so every push to `main` deploys (DEPLOY.md explains how to start a build by hand if pushes don't trigger one); or
- add `CLOUDFLARE_API_TOKEN` and `CLOUDFLARE_ACCOUNT_ID` as repository secrets, and the `ci` workflow deploys after the content and lab checks pass; or
- run `npx wrangler deploy` from the repo root.

## What is in this repo

| Folder | What it holds |
|---|---|
| `content/course.json` | Tracks and lesson order |
| `content/lessons/` | One JSON file per lesson |
| `content/tracks/` | Track intro, cheat sheet, recap and track quiz |
| `labs/` | The Gradle project with every exercise, test, demo and solution |
| `site/` | `build.py`, `validate.py`, `app.js`, `style.css` |
| `web/` | The built site that Cloudflare serves, including `web/video/` and the extra narrator tracks in `web/vvoice/` |
| `videos/` | The Manim scene for every video, `render.sh` and `revoice.py` (see `brief/VIDEO.md`) |
| `content/videos/` | Which video sits in which lesson section, and `_live.json`, the videos that are checked and published |
| `brief/` | The writing brief, track outlines and lesson generator scripts |
| `research_notes/`, `reports/` | Fact-checked research behind the lessons |
| `art/` | An earlier cover plate and its design philosophy (no longer used on the site) |

All company names, people and numbers in examples are made up.
