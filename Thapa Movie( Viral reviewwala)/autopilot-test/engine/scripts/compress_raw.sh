#!/bin/zsh
# Visually-lossless shrink of raw camera files (HEVC 10-bit VideoToolbox, audio copied).
# Replaces an original ONLY after: same frame count, same duration (±0.05 s), SSIM >= 0.99 on a 10 s sample.
# Usage: compress_raw.sh <dir> [expected_count]   (waits for files NN.mp4 to appear)
dir="$1"; want="${2:-0}"; q="${LF_RAW_Q:-62}"
cd "$dir" || exit 1
mkdir -p _compressed_ok
frames() { ffprobe -v error -count_packets -select_streams v:0 -show_entries stream=nb_read_packets -of csv=p=0 "$1"; }
dur() { ffprobe -v error -show_entries format=duration -of csv=p=0 "$1"; }
while true; do
  for f in [0-9][0-9].mp4(N); do
    [[ -e "_compressed_ok/$f" ]] && continue
    t="_tmp_$f"
    ffmpeg -nostdin -v error -y -i "$f" -map 0:v:0 -map 0:a:0 -c:v hevc_videotoolbox -q:v $q -profile:v main10 -pix_fmt p010le \
      -tag:v hvc1 -c:a copy -map_metadata 0 -movflags +faststart "$t" || { echo "FAIL encode $f"; rm -f "$t"; continue; }
    fa=$(frames "$f"); fb=$(frames "$t"); da=$(dur "$f"); db=$(dur "$t")
    ss=$(ffmpeg -nostdin -hide_banner -i "$t" -i "$f" -ss 5 -t 10 -lavfi "[0:v]scale=1920:-2[a];[1:v]scale=1920:-2[b];[a][b]ssim" -f null - 2>&1 | grep -oE "All:[0-9.]+" | cut -d: -f2)
    ok=$(python3 -c "print(int($fa==$fb and abs($da-$db)<0.05 and float('${ss:-0}')>=0.99))")
    if [[ "$ok" == 1 ]]; then
      sa=$(stat -f%z "$f"); sb=$(stat -f%z "$t"); mv -f "$t" "$f"; touch "_compressed_ok/$f"
      echo "OK $f frames=$fa ssim=$ss $((sa/1048576))MB -> $((sb/1048576))MB"
    else
      echo "KEEP ORIGINAL $f (frames $fa/$fb dur $da/$db ssim $ss)"; rm -f "$t"; touch "_compressed_ok/$f"
    fi
  done
  n=$(ls _compressed_ok | wc -l | tr -d ' ')
  [[ "$want" -gt 0 && "$n" -ge "$want" ]] && { echo "ALL DONE ($n)"; break; }
  [[ "$want" -eq 0 ]] && break
  sleep 15
done
