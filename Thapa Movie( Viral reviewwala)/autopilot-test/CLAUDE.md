# Thapa Autopilot (TEST platform)

**New session or new Claude account? Read `HANDOFF.md` first.** It has the context, style, paths, account-switch steps and status.

Isolated test of an unattended editing pipeline for Viral Reviewwala. Design: `DESIGN.md`. It must never change the manual pipeline: everything in `../Long form/`, `~/.agents/skills/` and global config is READ-ONLY from here.

- `app/server.mjs` dashboard (127.0.0.1:4317) · `worker/worker.mjs` job runner · `lib/` shared code · `bin/ap.mjs` agent -> dashboard bridge
- `rules/` merged style + playbook the stage agents follow (snapshot; edit here, not in Long form)
- `engine/` pinned copies of lf.py, make_acut.py, acut_tools.py, the house Remotion components and the latest edit template
- `jobs/<id>/` one folder per video · `state/` config, secrets, heartbeats, tunnel URL, library index · `logs/`
- Services (launchd): com.thapa.autopilot.web / .worker / .tunnel — restart one with `launchctl kickstart -k gui/$(id -u)/<label>`. Uninstall: `bash ops/uninstall.sh`.

## Owner's standing rule for any Claude session here
Whatever the owner asks for is a change to THIS code base, so the platform does it unattended. Do not do the task yourself (no manual downloads, clicks or edits of a job). Hands-on use of Chrome or tools is allowed only as a short test to learn how something behaves; then put it into the platform. Watch live runs, log every issue in TEST_LOG.md with cause and fix, and keep tokens, storage and bandwidth minimal.
