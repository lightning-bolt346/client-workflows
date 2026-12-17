# timeline.json (05_edit/timeline.json)

All paths are relative to the project folder. Times are seconds. `at` is the **output timeline** time; `anchor` pins an item to a **source** time (e.g. a word in the raw transcript), so the item follows the edit if earlier cuts change.

```json
{
  "fps": "30000/1001",            // match the camera (29.97 -> "30000/1001", 25 -> "25")
  "master": [3840, 2160],         // final size; design canvas is always 1920x1080
  "loudness": -14,                // integrated LUFS target (TP is limited to about -1.5 dBTP)
  "crf": 16,
  "also_1080": true,
  "grade": "eq=contrast=1.04:saturation=1.03",   // optional global A-roll grade (ffmpeg filters)
  "theme": {                      // per-video art direction (see gfx/src/theme.ts)
    "colors": {"primary": "#E8202A", "secondary": "#FFD23F", "text": "#FFFFFF", "plate": "rgba(10,10,12,0.82)", "bg": "#0B0B0D", "stroke": "#0B0B0D"},
    "fonts": {"display": {"family": "Anton", "file": "fonts/Anton-Regular.ttf"}, "body": {"family": "Oswald", "file": "fonts/Oswald-Variable.ttf", "weight": "200 700"}},
    "motion": "snap", "radius": 6, "stroke": 10, "shadow": true, "grain": 0.06
  },
  "sources": {"cam": "01_raw/cam.mp4", "tr1": "03_assets/trailers/daayra.mp4"},

  "aroll": [                                       // defines the timeline, in order
    {"src": "cam", "in": 12.40, "out": 18.95, "zoom": 1.0},
    {"src": "cam", "in": 18.95, "out": 22.10, "zoom": 1.12, "cx": 0.5, "cy": 0.38},   // punch-in, same take: no audio fade
    {"src": "cam", "in": 40.20, "out": 47.00, "push": [1.0, 1.06], "cy": 0.38},      // slow eased push
    {"gap": 0.9}                                   // silent black (put a full-screen gfx over it, e.g. RankCard)
  ],

  "broll": [                                       // full-screen video over the A-roll, voice continues
    {"at": 4.0, "dur": 2.6, "src": "tr1", "in": 33.12, "zoom": 1.08, "cx": 0.5, "cy": 0.5},
    {"anchor": {"src": "cam", "t": 44.10}, "dur": 2.0, "src": "tr1", "in": 51.0, "crop": "1920:800:0:140", "zoom": 1.06,
     "speed": 1.0, "grade": "eq=saturation=0.9", "audio_db": null}   // audio_db: number to hear the trailer itself (rare)
  ],

  "gfx": [                                         // Remotion components rendered with alpha
    {"at": 1.2, "dur": 2.6, "component": "Label", "props": {"text": "Saif Ali Khan", "variant": "outline", "position": "bottom"}},
    {"anchor": {"src": "cam", "t": 15.3}, "dur": 4.0, "component": "PosterFlank", "props": {"images": [{"src": "posters/daayra.jpg", "side": "right"}], "label": "Daayra"}},
    {"at": 22.0, "dur": 0.9, "component": "RankCard", "props": {"number": "01", "title": "Daayra", "kicker": "Number one", "chips": ["Thriller"]}},
    {"at": 30.0, "dur": 3.0, "component": "Fact", "props": {"value": "8.1/10", "caption": "IMDb"}, "theme": {"motion": "smooth"}}
  ],

  "music": [
    {"src": "04_audio/music/bed1.wav", "at": 0, "in": 0, "dur": 95.0, "gain_db": -18, "fade_in": 0.3, "fade_out": 1.2, "duck": true},
    {"src": "04_audio/music/sting.wav", "at": 22.0, "dur": 2.0, "gain_db": -10, "duck": false}
  ],
  "sfx": [
    {"src": "04_audio/sfx/whoosh_soft.wav", "at": 21.75, "gain_db": -9, "dur": 1.5},
    {"src": "04_audio/sfx/low_hit.wav", "at": 22.0, "gain_db": -6}
  ],
  "voice": {"gain_db": 0, "chain": "highpass=f=80,afftdn=nr=8:nf=-42,..."},   // optional override
  "duck": {"threshold": 0.03, "ratio": 4, "attack": 40, "release": 450}
}
```

## Components (gfx/src/components)
| Component | Props | Use |
|---|---|---|
| Label | text, position (bottom/top/center/lower-left/lower-right), variant (outline/plate/underline), size, color (theme key or CSS), italic | names, keywords (reference style: bold yellow outline + underline swipe) |
| Fact | value, caption, position | numbers: box office, ratings, dates |
| LowerThird | name, role, side | cast / crew |
| Caption | words [{text, start, end, key}] (seconds from overlay start), position, size | keyword captions on face sections |
| PosterFlank | images [{src, side}], height, tilt, label | posters/photos beside the face (reference style) |
| StillPush | src, from, to, focusX, focusY, fit (cover/poster) | full-screen still with Ken Burns; poster mode adds a blurred fill |
| Subscribe | logo, name, handle | top-right subscribe pop |
| RankCard | number, title, kicker, chips, bgImage | list entries (full-screen) |
| TitleCard | title, subtitle, chips, full, bgImage, accentWord | hook title (overlay or full) |
| Countdown | items, active | 08→01 strip |
| Split | left, right, leftSub, rightSub | "official version vs the questions" |
| EndScreen | headline, logo, bgImage, showZones | last 15 to 20 s |

Per-video custom component: `gfx/src/custom/<slug>/X.tsx`, register in `custom/index.ts`, use `"component": "X"`. Images used by gfx must be inside `03_assets/gfx_public/` (paths relative to it).

## Notes
- Consecutive A-roll items from the same take (out == next in) get no audio fade, so punch-ins are seamless. Real splices get a 15 ms fade-in / 30 ms fade-out.
- `lf map <project> --src cam --t 44.1` gives the timeline time of a source moment.
- Caches: pieces, gfx and chunks are keyed by content hash. Editing one item re-renders only what changed.
