# Thapa Autopilot — owner guide (plain English)

## Daily use (phone or laptop)
1. Open the dashboard link. The newest link always arrives in the **ntfy** app, because it changes when the Mac restarts the connection.
2. Tap **New job**. Paste the Drive folder link (raw videos), the brief doc link, and the client's sheet remark in Notes.
3. Turn on **Auto-approve** if you don't want to approve the A-cut along the way. You'll only review the final video.
4. Tap Start. You get a phone alert when it needs you or when the final video is on Frame.io.
5. If you don't like the final video, tap **Request changes** and type what to fix.

## Phone alerts (ntfy)
- Install the free **ntfy** app, tap **+**, and subscribe to the topic in `.env.local` (`NTFY_TOPIC`).
- **Why ntfy and not website notifications:** the website link changes when the Mac reconnects. Browser notifications stop working each time the link changes, but ntfy keeps working and also sends you the new link.

## Travel mode (Mac stays on)
- A keep-awake service is already running, so the Mac doesn't sleep while plugged in.
- **Full travel mode** (also restarts the Mac by itself after a power cut): in Terminal run
  `zsh "$HOME/Work/02_Clients/Thapa Movie( Viral reviewwala)/autopilot-test/ops/travel_on.sh"` and type your Mac password once.
- **Back to normal:** run `ops/travel_off.sh` the same way, or ask Claude: "switch travel mode off".
- Keep the Mac **plugged in**, with the lid open or connected to a display, and on Wi-Fi.

## Adobe voice cleaning
- Runs in your normal Chrome through the Claude extension. Keep Chrome open and signed in to Adobe on the Mac.

## Passwords and links
- Everything is in `.env.local` in this folder, which only you can read.

## If something goes wrong
- The job shows **Needs you** with a plain question. Answer it in the job page, or tap Retry.
- Every step has a dollar limit, so a stuck step stops instead of using up credits.
- Turn everything off: `zsh ops/uninstall.sh`. Your jobs are kept.
