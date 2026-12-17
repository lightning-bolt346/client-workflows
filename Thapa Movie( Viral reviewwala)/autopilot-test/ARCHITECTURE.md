# Thapa Autopilot: architecture and guardrails

## Principles
1. **Code does mechanics, models do judgement.** Downloads waiting, compression, verification, ordering, file checks and uploads are scripts that use no tokens. A model is called only where judgement is needed: Drive clicking, A-cut, voice in Chrome, direction, assets, build, fixes.
2. **The cheapest model that is good enough for each role.** Haiku low does mechanical clicking and reading. Sonnet does craft work. Opus low does direction only. Every run has a hard `--max-budget-usd` cap (`lib/agent.mjs` BUDGET).
3. **One of everything.** There is one worker (`state/worker.lock`), one agent per job (`state/agents/*.pid`, checked before every spawn, orphans killed on start), one Chrome download at a time (`wait_download.sh pre`), and one encode at a time (`lockf`).
4. **Idempotent and resumable.** Every stage skips work already done: the inbox, 01_raw, `.pre` copies and `.done_` markers. A crash or restart resumes; it never redoes or renumbers.
5. **Verify with code, not with trust.**
   - Drive: the inventory manifest is checked file by file against Drive's sizes (±5%).
   - Compression: duration, frame count, audio and SSIM ≥ 0.985 must pass before an original is removed.
   - Every stage has an EXPECT list of output files.
6. **Fail early and cheaply.** A $0 preflight before intake and voice checks that Chrome is open and the disk has space. If not, the job asks the owner by phone instead of failing halfway.
7. **Minimal storage and bandwidth.**
   - Each file is downloaded exactly once, and Chrome's duplicate copies are trashed.
   - Raws are compressed during the download of the next file, and originals are deleted after verification.
   - The library is reused before anything new is downloaded.

## Flow
intake (Drive inventory → download one by one → wait script → background pre-encode) → compress (reuse + verify) → transcribe (parallel) → A-cut → gate (auto-approve option) → voice → direction → assets → build → render → Frame.io → gate → wrapup (lessons).

## Failure handling
Retry ×2, then a debug pass, then a phone question (ntfy). Usage limit: wait and resume. Passwords, CAPTCHAs, purchases and installs always go to the owner.

## Operating checks after any change
`node --check` on changed files → `launchctl kickstart -k …worker` → `pgrep -f "claude -p"` shows ≤ 1 → `tail logs/worker.log`.
