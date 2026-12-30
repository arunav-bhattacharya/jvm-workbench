# Deploy to Cloudflare

The site is a static Cloudflare Worker: `wrangler.jsonc` tells Cloudflare to serve the `web/` folder. There is no sign-in. `web/` is committed, so Cloudflare needs no build step.

One small Worker script, `site/worker.js`, runs first for `/video/*` and `/vvoice/*` only. Cloudflare's static assets always send the whole file, even when a browser asks for one part of it (a `Range` request), and video players need those partial answers to seek. The script answers them with `206 Partial Content`. Every other file is served by the assets directly.

The live site is https://jvm-workbench.ai-arunav.workers.dev.

## How a change goes live

Run one script on your computer, from the repo root:

```bash
tools/ship.sh "Build: <what changed>" conc-03
```

Commit your changes in `content/` and `site/` first, because the script builds from the last commit. It checks all lessons, builds `web/`, commits and pushes it, sends the site to Cloudflare with `npx wrangler deploy`, and reads the lesson back from the live site.

**A push alone puts nothing live.** Two other ways exist, and both are off:

| Way | State | Why |
|---|---|---|
| The builds of Cloudflare itself (Workers Builds) | Off since 30 December 2026: **jvm-workbench → Settings → Builds → Disable builds** | They use the free build minutes of the full account (3,000 for each month), and the script does the same work. With no minutes left, Cloudflare skips the build, and GitHub shows a red check |
| The `deploy` job of the `ci` workflow on GitHub | Its deploy step is skipped, also when the job is green | The repository secrets `CLOUDFLARE_API_TOKEN` and `CLOUDFLARE_ACCOUNT_ID` are not set. If you set both, each push to `main` goes live after the checks |

Use only one automatic way at a time. Do not turn on the Cloudflare builds and the GitHub deploy together.

## Deploy without the script

You need Node.js 18 or newer. This sends the `web/` folder as it is, with no build and no check. It also makes the Worker again if somebody deleted it: the name comes from `wrangler.jsonc`.

```bash
git clone https://github.com/arunav-bhattacharya/jvm-workbench.git
cd jvm-workbench
npx wrangler login
npx wrangler deploy
```

## Check that it works

1. Open the URL. The home page shows "JVM Workbench", the plate of week dots and "Today".
2. Open a finished lesson from the sidebar. It should load in about a second. Lessons are fetched from `web/lessons/<id>.json`, so if one stays on "Loading", the `web/lessons` folder was not uploaded.
3. Switch the theme and the Java / Kotlin / Both switch, then reload. Both choices stick.

## Progress and devices

Progress is saved in each browser. To move it to another device, open **Plan and progress**, click **Copy my progress**, then paste it on the other device and click **Import pasted progress**. Importing merges, so nothing is lost on either side. A new domain starts with empty storage too, so copy your progress over the same way if you add a custom domain.

## Optional: your own domain

If the domain is on Cloudflare: open the Worker, then **Settings**, **Domains & Routes**, **Add**, **Custom domain**, and enter something like `jvm.yourdomain.com`.
