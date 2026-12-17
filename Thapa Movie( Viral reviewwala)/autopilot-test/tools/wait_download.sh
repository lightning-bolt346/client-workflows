#!/bin/zsh
# Drive-via-Chrome download helper. Costs no tokens; the fetch agent calls it.
#
#   wait_download.sh pre  <dest_dir> <exact name>         BEFORE clicking Download:
#        SKIP  = already downloaded (in dest or finished in ~/Downloads) -> do NOT click
#        BUSY  = another Chrome download is still running -> wait, run again
#        GO    = safe to click Download for this file
#   wait_download.sh wait <dest_dir> <exact name> [MB]    AFTER clicking:
#        OK | WAITING (run again) | STALLED (no progress 5 min) | SIZE_MISMATCH | NOT_STARTED
#
# Chrome names partial files "Unconfirmed 123.crdownload", so ANY .crdownload counts as "a download is running".
# Finished files are matched exactly: "<name>" or Chrome's duplicate "<base> (N).<ext>".
HERE="${0:A:h}"   # resolve before any function: inside a zsh function $0 is the function name
mode="$1"; dest="$2"; name="$3"; want="${4:-0}"; dl="$HOME/Downloads"
base="${name%.*}"; ext="${name##*.}"; mkdir -p "$dest"; state="$dest/.wait_${base//[^A-Za-z0-9]/_}"
running() { ls "$dl" 2>/dev/null | grep -iE '\.crdownload$' | head -1; }
finished() { ls -t "$dl" 2>/dev/null | grep -E "^$(print -r -- "$base" | sed 's/[][\.^$*+?(){}|]/\\&/g')( \([0-9]+\))?\.$ext\$" | head -1; }
size_ok() { [[ $(echo "$want > 1" | bc) == 1 ]] || return 0; python3 -c "s=$1;w=$want;exit(0 if any(abs(s/u-w)/w<=0.05 for u in (1e6,1048576)) else 1)"; }
take() {  # move the finished file in, trash Chrome's extra copies, start background compression
  local f="$1" sz; sz=$(stat -f %z "$dl/$f")
  size_ok "$sz" || { rm -f -- "$dl/$f"; echo "SIZE_MISMATCH $name: $((sz/1000000)) MB vs Drive $want MB (bad copy deleted)"; exit 4; }
  mv "$dl/$f" "$dest/$name"; rm -f "$state"
  while f2=$(finished) && [[ -n "$f2" ]]; do rm -f -- "$dl/$f2"; done
  [[ "$name" =~ "\.(mp4|mov|mkv|m4v)$" ]] && ( /usr/bin/lockf -k "$dest/.pre_lock" node "$HERE/pre_encode.mjs" "${dest:A}/$name" >> "$dest/.pre_log" 2>&1 & )
  echo "OK $name $((sz/1000000)) MB (compressing in background)"; exit 0
}

if [[ -e "$dest/$name" ]]; then
  while f2=$(finished) && [[ -n "$f2" ]]; do rm -f -- "$dl/$f2"; done   # duplicate of a file we already have
  echo "SKIP $name already downloaded"; exit 0
fi

if [[ "$mode" == pre ]]; then
  f=$(finished); [[ -n "$f" ]] && take "$f"
  [[ -n "$(running)" ]] && { sleep 60; echo "BUSY another download is still running; run pre again"; exit 6; }
  echo "GO"; exit 0
fi

for i in {1..17}; do                     # ~8.5 min per call (agent tool limit is 10 min)
  part=$(running)
  if [[ -n "$part" ]]; then
    sz=$(stat -f %z "$dl/$part"); last=$(cat "$state" 2>/dev/null)
    if [[ "${last%% *}" == "$sz" ]] && (( $(date +%s) - ${last##* } > 300 )); then rm -f "$state"; echo "STALLED $name at $((sz/1000000)) MB"; exit 3; fi
    [[ "${last%% *}" != "$sz" ]] && echo "$sz $(date +%s)" > "$state"
    sleep 30; continue
  fi
  f=$(finished)
  if [[ -n "$f" ]]; then s1=$(stat -f %z "$dl/$f"); sleep 5; [[ "$s1" == "$(stat -f %z "$dl/$f")" ]] && take "$f"; continue; fi
  # nothing started within 90 s of the click: almost always Drive's "Download anyway" box is still open
  (( i >= 3 )) && { echo "NOT_STARTED $name: no download began in 90 s. Run pre again, then run drive_click.js again (it handles the 'Download anyway' box)."; exit 5; }
  sleep 30
done
[[ -n "$(running)" ]] && { echo "WAITING $name (still downloading; run wait again)"; exit 2; }
echo "NOT_STARTED $name (no download seen in 8 min; run pre, then click Download again)"; exit 5
