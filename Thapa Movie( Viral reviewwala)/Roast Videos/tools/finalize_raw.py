#!/usr/bin/env python3
"""Verify the pre-encoded copy of an inbox raw, then swap it in and delete the original.

Same gates as the Autopilot compress stage (autopilot-test/lib/stages.mjs):
  duration within 0.15 s, frame count within 1, audio present, SSIM >= 0.985 on 3 x 5 s windows (worst window counts).
Only after ALL pass: the compressed file becomes 01_raw/NN.mp4 and the raw original in 00_inbox is deleted.
If the encode fails any gate (or saves < 5 %), the ORIGINAL is moved to 01_raw/NN.mp4 untouched.

Usage: finalize_raw.py <inbox_dir> <raw_dir> <name.mp4> <NN>
Run with `python3 -I`. Inputs are untrusted downloads: only ffprobe/ffmpeg read them.
"""
import json, os, re, subprocess, sys

inbox, raw_dir, name, key = sys.argv[1:5]
src = os.path.join(inbox, name)
pre = os.path.join(inbox, ".pre", name + ".mp4")
dst = os.path.join(raw_dir, f"{key}.mp4")
report = os.path.join(raw_dir, "compress_report.jsonl")


def probe(p):
    j = json.loads(subprocess.check_output(
        ["ffprobe", "-v", "error", "-count_packets", "-show_streams", "-show_format", "-of", "json", p]))
    v = next((s for s in j["streams"] if s["codec_type"] == "video"), {})
    a = [s for s in j["streams"] if s["codec_type"] == "audio"]
    return dict(duration=float(j["format"].get("duration", 0)), frames=int(v.get("nb_read_packets", 0) or 0),
                audio=bool(a), codec=v.get("codec_name"), w=v.get("width"), h=v.get("height"),
                size=os.path.getsize(p), br=float(j["format"].get("bit_rate", 0) or 0))


def ssim_min(a, b, dur):
    worst = 1.0
    for f in (0.15, 0.5, 0.85):
        t = max(0, dur * f - 2.5)
        r = subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-ss", f"{t:.2f}", "-t", "5", "-i", a, "-ss", f"{t:.2f}", "-t", "5", "-i", b,
                            "-lavfi", "[0:v]scale=1920:-2:flags=bicubic,format=yuv420p[x];[1:v]scale=1920:-2:flags=bicubic,format=yuv420p[y];[x][y]ssim",
                            "-f", "null", "-"], capture_output=True, text=True)
        m = re.search(r"All:([0-9.]+)", r.stderr)
        worst = min(worst, float(m.group(1)) if m else 0.0)
    return worst


def done(entry):
    with open(report, "a") as fh:
        fh.write(json.dumps(entry) + "\n")
    print(json.dumps(entry))


if not os.path.exists(src):
    sys.exit(f"missing source {src}")
if os.path.exists(dst):
    sys.exit(f"{dst} already exists; refusing to overwrite")
a = probe(src)
if not a["duration"]:
    sys.exit(f"{name} is not a readable video")
ok_marker = pre + ".ok"
if not os.path.exists(ok_marker) or not os.path.exists(pre):
    # the pre-encoder skipped it (already compact) or has not finished: keep the original untouched
    state = "no-pre-encode(original kept)"
    os.rename(src, dst)
    done(dict(key=key, src=name, mode="copy", note=state, mb=round(a["size"] / 1e6), res=f'{a["w"]}x{a["h"]}', dur=round(a["duration"], 2)))
    sys.exit(0)
b = probe(pre)
fails = []
if abs(a["duration"] - b["duration"]) > 0.15:
    fails.append(f'duration {b["duration"]:.2f} vs {a["duration"]:.2f}')
if a["frames"] and b["frames"] and abs(a["frames"] - b["frames"]) > 1:
    fails.append(f'frames {b["frames"]} vs {a["frames"]}')
if a["audio"] and not b["audio"]:
    fails.append("audio missing")
ssim = 0.0
if not fails:
    ssim = ssim_min(src, pre, a["duration"])
    if ssim < 0.985:
        fails.append(f"SSIM {ssim:.4f} < 0.985")
if not fails and b["size"] >= a["size"] * 0.95:
    fails.append("saving < 5 %")
if fails:
    os.rename(src, dst)
    os.remove(pre)
    os.remove(ok_marker)
    done(dict(key=key, src=name, mode="kept-original", why=fails, mb=round(a["size"] / 1e6)))
    sys.exit(0)
os.rename(pre, dst)          # same filesystem: atomic
os.remove(ok_marker)
os.remove(src)               # only after every gate passed
done(dict(key=key, src=name, mode="hevc", ssim=round(ssim, 4), frames=b["frames"], dur=round(a["duration"], 2),
          res=f'{a["w"]}x{a["h"]}', src_mb=round(a["size"] / 1e6), out_mb=round(b["size"] / 1e6),
          src_mbps=round(a["br"] / 1e6, 1), out_mbps=round(b["br"] / 1e6, 1)))
