# 8westit.com redesign: hand-off to a cloud session

Frank asked for 8westit.com's layout to be improved and sign-up made easy. An audit and a design were done and approved by the coordinator. This session finishes the build.

## Where things stand

- Work happens on branch `claude/website-signup-layout` (this session starts on it).
- WP1, WP2 and WP3 are committed and passed their checks.
- WP4 was interrupted by an outage. Its unfinished work is the top commit, `Website WP4 (unfinished)`. Review it against the spec, finish it, and replace that commit with a proper `Website WP4: One header and one footer` commit. Nothing about it has been verified.

## Documents, on branch `claude/website-handoff`

Fetch them with `git fetch origin claude/website-handoff` and read them with `git show origin/claude/website-handoff:<path>`, or check them out in a folder outside the repo. Don't copy them into the site.

- `SPEC.md`: the implementation spec. Read sections 0 to 2 in full (rules, decisions, the shared system), then section 3 for each work package. Sections 4 and 5 say what is out of scope. Line numbers refer to the original main at e48f551 and have shifted, so find edits by content. If the spec is wrong about the code, adapt minimally, keep its intent and record the deviation.
- `AUDIT.md`: the audit behind it (W-numbers; constraints in section 4; owner questions in section 5).
- `wp-notes.md`: results, deviations and hand-offs from WP1 to WP3. Read this before WP4.
- `kit/`: the render and measurement scripts from the old test host, for reference.

## What to do

1. Finish WP4, then WP5 to WP10, in order. One commit per package: `Website WPn: <title>`, with a short body.
2. Before each commit: the generator (`python tools/build-automation.py`, then `--check`), the unit tests (`python -m unittest discover -s tests -p "test_*.py"`), the validator (`node scripts/validate-westalytics-surface.mjs`), and whatever else `.github/workflows/checks.yml` runs. Render and measure the package's pages and look at the screenshots yourself.
3. After WP10, get an independent review of the whole branch from subagents with fresh eyes, one each for: signup and analytics contracts, accessibility and contrast, visual layout at phone and desktop widths, and the generator. Fix what they find.
4. Push, then open a PR against `main`. **Do not delete `deploy/PUBLICATION_HOLD`, and do not deploy.** Publishing is someone else's decision.
5. In the PR description, list what changed, the check results, deviations from the spec, and a "Needs a decision" section with the audit's unanswered owner questions, each with your recommended answer. End the description with `🤖 Generated with [Claude Code](https://claude.com/claude-code)`.

Commits end with `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`.

## Rules that must hold

- Never touch `deploy/PUBLICATION_HOLD`. Keep the signup link contract, the analytics rules (audit 4.3) and the approved wording (audit 4.5) exactly.
- Generated pages change only through `tools/build-automation.py` and `tools/automation/`. The blog changes only through its tool (spec CHECKS 6).
- The budget rule: first-screen signup controls end at least 40px above the open analytics prompt at 390x844 and 1440x900.
- Don't start other sessions and don't ask questions. No one can answer them here: make the conservative choice, record it in the PR, and carry on.

## Rendering in this environment

Docker is installed but not running. Start it with `setsid nohup dockerd > /tmp/dockerd.log 2>&1 < /dev/null &`.

- **Site:** run `httpd:2.4` with `kit/httpd.conf`, serving a copy of the working tree. In that copy only, delete the `# Force HTTPS` rule and the two lines after it from `.htaccess`, or every URL redirects. Every other `.htaccess` rule must apply.
- **Browsers:** Playwright's download hosts are blocked, so use the image `mcr.microsoft.com/playwright:v1.62.0-noble` (or the nearest tag that exists), which already has the browsers, and `npm i playwright@<same version>` in a scratch folder. Run the browser container in the web server's network namespace (`--network container:<name>`). Use `BASE=http://127.0.0.1` with no port: browsers normalise the port away, and a `startsWith(BASE)` route filter then aborts the site's own requests.
- `kit/shoot.cjs` takes viewport-slice screenshots and `kit/measure.cjs` writes `metrics.json`. In that file, `minGap` is the budget rule's distance, and `inter` is true only when an Inter face really loaded (`document.fonts.check()` is true even when no face is declared). Adjust their paths and font handling, since WP3 made Inter self-hosted.
- A command is capped at about 10 minutes, so run anything longer in the background.

## Using subagents

Use cheap models for easy work: Haiku or Sonnet for finding and listing, and Opus for writing code and for the final review. You're on Opus at medium effort. Give the final review's subagents high effort.
