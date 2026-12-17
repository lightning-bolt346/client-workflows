# Viral Reviewwala long-form: agent instructions (Claude Code, Codex, Gemini, OpenCode)

When the user shares a **doc link and/or raw video link** (or drops files into `raw videos/`) for a long-form video, run the full job with the `longform-commentary-edit` skill (`~/.agents/skills/longform-commentary-edit/SKILL.md`) and deliver a ready-to-post edit in one go. The user only answers real questions and reviews.

## Read first (once, in this order)
1. `CLIENT.md`: hard rules (the brief for this video + his reference).
2. `STYLE.md`: the approved house style (zooms, graphics, text cards, date cards, subscribe, subtitles, music/SFX levels, review loop). Default for every video; the brief overrides it only where the brief says so.
3. `LEARNINGS.md`: past mistakes. Do not repeat any of them.
4. `PLAYBOOK.md`: the exact step-by-step run (commands, Adobe voice, render, QA). **Follow it literally.**
5. The skill (workflow + QA gate).

## Run (details: PLAYBOOK.md; run lf via `uv run --no-project -q --with numpy python .../lf.py`)
1. `ls "raw videos" projects export` before downloading anything: the user often drops files in already.
2. `lf new "<this folder>" <slug> --doc <doc url> --raw <raw url or path>` (copies `_TEMPLATE`, which includes the approved `05_edit/make_timeline.py`).
3. `lf ingest` -> `lf paper` -> fill only the PER VIDEO parts of `make_timeline.py` -> `lf trailer` per film -> `lf progress` (open http://127.0.0.1:8765 in the built-in browser) -> `lf build` in a Terminal-panel tab (run_in_terminal; never a background Bash job) -> `lf levels` -> `lf qa` -> own frame review -> `lf clips` artifact -> copy finals to `export/`.
4. Login-walled links (frame.io, private Drive, WeTransfer, Instagram): Claude-in-Chrome (user is signed in) or the built-in browser. Music/SFX: Epidemic Sound connector first; premium SFX already in the reference project's `04_audio/sfx/`.

## Ask the user only for
Footage or photos you cannot get, login walls, facts you cannot verify (say which), and a choice between two valid styles (show options as stills in one artifact). Everything else: decide like a senior editor and say what you decided.

## Done means
`lf qa` PASS + every graphic and cut looked at + music 22-26 dB under the voice in every section (incl. the first 10 s) + every brief item ticked + preview clips published + finals in `export/`. Report what was verified and what was not. After approval, `lf prune` (asks first; moves old render media to the Trash).

## Corrections
Any correction from the user/client -> append to `LEARNINGS.md` the same day; if it is a lasting style preference, also update `STYLE.md`; if it is a pipeline bug, fix `lf.py`/the engine and `ai-log` it.

Folders: `raw videos/` (inbox) · `projects/<date>_<slug>/` (work, from `_TEMPLATE`) · `export/` (final deliverables) · `reference/` (reference analysis, past editor's cut).
Confidentiality: client footage stays in this folder; never upload it to free or unknown-retention AI services. Artifacts with preview clips stay private to the user.

## Shared library (since 2026-12-05)
`_library/` holds reusable SFX, music beds, light-leak sweeps, fonts, brand logo, verified cast photos/posters and the meme/leak scripts (see `_library/README.md`). Start every new video from it (`cp -c`) before downloading anything. Old projects keep only docs/scripts; their media was trashed.
