# Autopilot live test log

Test: job `2026-12-09_live-test-1-client-brief_63ab` (client folder "Hanuman Ansh": 13 raws, 7.4 GB, plus a guide doc).
Method: watch the events log, the worker log, the files on disk and Chrome. Every issue is listed with its cause and fix.
Severity: **P0** wastes money, storage or bandwidth, or breaks the run · **P1** slows or confuses · **P2** polish.

## Found and fixed (2026-12-09)
| # | Sev | What happened | Root cause | Fix (status) |
|---|---|---|---|---|
| 1 | P0 | Drive download failed instantly | The new gdown release removed `--remaining-ok` | Replaced, then the user banned CLI downloads. Drive now goes through Chrome (fixed) |
| 2 | P0 | CLI Drive download crawled at 60 KB/s | Google throttles gdown | Downloads now run in the user's Chrome, one by one (fixed) |
| 3 | P0 | Files downloaded twice ("2 (1)", "5 (1)", "6 (1)") | Worker restarts left the old detached agent running, so two agents worked at once | Agent PIDs are tracked, orphans are killed on worker start, a second agent per job is refused, and a worker singleton lock was added (fixed and verified: 1 agent, 1 worker) |
| 4 | P0 | "SIZE_MISMATCH 5.mp4: 3 MB" (a wrong file was matched) | The wait script matched names loosely and picked a random file in Downloads | Exact-name matching, plus Chrome's `(N)` copies (fixed and sandbox-tested) |
| 5 | P0 | Running downloads were invisible to the script | Chrome names partials `Unconfirmed 123.crdownload`, not after the file | Any `.crdownload` now means BUSY (fixed) |
| 6 | P0 | Agent could click Download while another file was still downloading | No pre-check before clicking | `wait_download.sh pre` returns SKIP, BUSY or GO, and the agent clicks only once per file (fixed) |
| 7 | P0 | Background compression silently failed for 6.mp4 | `${0:A:h}` inside a zsh function is the function name, so the wrong path was used | `HERE` is resolved at the top of the script (fixed, 6.mp4 re-queued) |
| 8 | P1 | Duplicate copies filled ~/Downloads | Nothing removed them | Duplicate videos are deleted permanently (user-approved, videos only) (fixed) |
| 9 | P1 | Old leftover files would be flattened into the inbox (`.pre` folder) | flatten() recursed into every subfolder | Dot-folders are skipped (fixed) |
| 10 | P1 | A pre-encode still running when compress starts would mean encoding twice | No coordination | compress waits for the pre-encode to finish (fixed) |
| 11 | P1 | Clip order: "Intro 1" sorted after 13 | Plain natural sort | `clipOrder()`: intro/hook first, then numbers, then outro; if no numbers, Drive order (fixed and tested: Intro 1, 2, 4, 10, 13, outro) |
| 12 | P1 | Retry left the old question on the job | `retry` didn't clear `job.question` | Cleared (fixed) |
| 20 | P0 | Download "stopped" for 8 min after clicking file 7 | Drive's "Unable to scan for viruses" box stayed open; the agent went straight to waiting, and the wait script only gave up after 8 min | The wait script now returns NOT_STARTED after 90 s with the exact fix ("click Download anyway once") (fixed) |
| 21 | P1 | The owner's dashboard messages got no reply while an agent worked | Chat only runs when no agent is busy on the job | A free status reply comes at once ("Still working: Download & sort. Raw videos in: 8 of 13. Last activity N min ago"); the full answer follows when the step is free (fixed) |
| 22 | P1 | Header said "Downloading footage" while the activity feed showed something else, so the owner could not tell what was really happening | The header used a fixed phrase, and real progress was hidden in the technical log | The header now shows an exact line computed from the files on disk: "Raw videos in: 8 of 13 · downloading 7.mp4: 312 MB so far · 5 already compressed" (fixed and verified via the API) |
| 24 | P0 | Agent clicked Download, then skipped "Download anyway" and went to wait, so nothing downloaded | Haiku handled the two-click sequence unreliably | The whole click sequence now runs as one fixed script, `tools/drive_click.js` (select row, Download, "Download anyway"). A manual click is the fallback only if the script can't find the row. Detection after 90 s was confirmed working on file 7 (fixed; the script is checked on the next live click) |
| 25 | P1 | Owner saw no live line ("Downloading footage" only) | The open page was running the OLD dashboard code; it never reloads itself | The dashboard reloads by itself whenever its code changes (`uiVersion`). The owner must refresh once to get this (fixed) |
| 26 | P1 | Click script result was invisible, so a failure couldn't be diagnosed | Only tool errors were logged | Script answers (CLICKED, OK, BUSY…) are logged as `result` events. First live run: `CLICKED 7.mp4`, download started (fixed and verified) |
| 27 | P1 | Chrome fills up with "Claude" tab groups (one per agent run) | Each new agent session gets a new tab group and can't see or close old ones; worker restarts kill agents before they close their tab | Rule "close your tab when done" is in the prompt. Avoid mid-run worker restarts. TODO: the worker sends a cleanup step at the end of intake |
| 28 | P1 | 8.mp4: CLICKED but no download started (7.mp4 worked) | The click script waited only 15 s for the "Download anyway" box; Drive's virus-scan step can take longer | Wait up to 60 s (fixed; it applies to the next agent run, and the current agent retries per the NOT_STARTED rule) |
| 29 | P0 | The voice step cap ($1.20) was below its last measured cost ($1.94), so the step would stop at the cap | My cap was set too low | `config.budgets.voice = 2.5` (fixed; read on every run, no restart needed) |
| 30 | P2 | The guide .docx triggered a background "compress" (harmless: probe fails) | The wait script started pre-encode for any file | Pre-encode only for video extensions (fixed and tested) |
| 31 | P1 | Voice: `acut_tools.py voice` failed, numpy missing | System python has no numpy | PLAYBOOK runs it with `uv run --with numpy --with scipy` (fixed) |
| 32 | P2 | Voice: an extra Adobe download (speech + bg + music mix) wasted bandwidth; sleep/mv loops; temp file in /tmp | Loose instructions | PLAYBOOK: only "separate speech track", moves via wait_download.sh, temp files inside the job (fixed) |
| 33 | P0 | Assets ignored the edit plan ("job had no DIRECTION.md"), worked from the brief only, and left the poster, cast photo and box-office source missing | The assets prompt and PLAYBOOK said "DIRECTION.md" with no path; the agent looked in the job root instead of 05_edit/ | Exact paths in the prompt and PLAYBOOK, plus a mandatory "MISSING" list (fixed; applies after the next worker restart, NOT this run) |
| 34 | P2 | Agents occasionally hit "requires approval" or deny-rule messages for `rm -rf` or odd `cd` paths even in bypass mode | Claude Code's built-in safety checks | Harmless (the agent continues). Keep prompts telling agents to use simple, job-relative paths |

## Open, to fix next (ordered)
| # | Sev | Issue | Plan |
|---|---|---|---|
| 23 | P1 | A chat message pauses the pipeline: the Sonnet chat agent runs before the download continues | One agent per job, and chat goes first | Answer status questions from the free status line; run the chat agent only for instructions, and only between stages |
| 13 | P1 | Each fetch agent opens a new Chrome tab group and never closes it, so tabs pile up | Prompt rule "one tab, close it when done" is written; it applies from the next intake run (needs a worker restart, not done mid-download) |
| 14 | P1 | Cost of killed agent runs is not recorded (only runs that end normally report `total_cost_usd`) | Parse the running usage from stream events, or estimate from tokens on kill |
| 15 | P1 | Headless agent hit "auto mode classifier gave no verdict" on parallel browser calls | Transient; the agent retried by itself. Watch it. If it repeats, tell agents to make one browser call per message |
| 16 | P1 | Agent tried a bare `sleep 60`, which the harness blocks | Prompt says to wait only through the wait script (written; applies on the next run) |
| 17 | P2 | Every worker restart re-runs the Drive inventory (about $0.01 each) | Reuse an existing `.drive_manifest.tsv` if it is under 1 hour old |
| 18 | P2 | Old dry-run job still shows "needs you" on the dashboard | Ask the owner whether to cancel it |
| 19 | P2 | Drive's "editing guide.docx" is in the manifest, but the brief already came from the Google Doc link | Fine: kept as a second brief source in `00_brief` |

## Milestone 14:55
- Download & sort finished: Drive inventory 14 items, **missing: none**, clip order **Intro 1, 2 … 13** (correct). Compress started at once, with 7 of 13 already verified from the background copies.

## Milestone 15:08
- compress: 13/13 verified (SSIM ≥ 0.99), 3.2 GB saved · transcribe OK · A-cut 10:43 (clip 01 dropped as a false start) · Frame.io + auto-approve OK · **Adobe voice WORKED** in normal Chrome: alignment 0 ms, length exact, 43 turns, 0.84 usage.

## RESULT 15:49: first full unattended run COMPLETE
- About 2 h 15 min end to end (13:33 → 15:49), including about 1 h of download trouble fixed live. Final: `07_export/hanuman-ansh_master_1080p.mp4`, 11:09, 1080p30, −14.5 LUFS / −2.5 dBTP, on Frame.io (v1).
- Usage by step (API-equivalent, on the Max plan, not billed): fetch 0.36 · acut 0.57 · voice 0.84 · direction 0.92 · assets 0.68 · **build 4.46** · render 0.03 · uploads 0.05 · learn 0.29 · chat 0.34. **Total about 9.5.**
- Every stage ran with no human help after the download fixes. Weak spot: assets (#33). Heaviest: build (94 turns). Next optimisation target: build turns.

## Measured so far
- **Fetch agent (Haiku low):** $0.034 for the whole inventory plus 4 downloads. Very cheap.
- **Background compression:** 570 MB → 293 MB (−49%), with no wait added (it overlaps the next download).
- **Chrome download speed:** about 2–3 minutes per 500 MB file, versus about 60 KB/s with gdown.

## Not yet tested
compress (reuse path) · transcribe · A-cut on 13 clips · voice in normal Chrome · direction · assets · build · render · Frame.io final · wrapup.
