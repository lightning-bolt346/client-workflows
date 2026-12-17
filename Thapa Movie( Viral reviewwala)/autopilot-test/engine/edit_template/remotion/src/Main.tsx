// Full edit: every visual is driven by public/cues.json (made by 05_edit/make_cues.py, word-anchored).
// Layers, bottom -> top: face plate (house zoom rhythm) -> desk panel / full-screen cue -> side cards (outer thirds only) -> leaks -> grain.
// Face zone (never covered by side cards): x 640-1180, y 160-760. Side cards live at x<600 or x>1240.
import {SubscribeBar, EndCard as HouseEnd} from './house/components/House';
import {defaultTheme} from './house/theme';
import React from 'react';
import {AbsoluteFill, OffthreadVideo, Img, Sequence, staticFile, useCurrentFrame, Easing, random} from 'remotion';
import {Hook, ANTON, MONT, SERIF, C, eOut, eIn, iv, lin, win, GRADE_FOOT, GRADE_FACE, Grain, Vignette, KWord, Glitch, Tag} from './Hook';
import data from '../public/cues.json';

type Cue = {k: string; s: number; e: number; [x: string]: any};
const CUES = (data as any).cues as Cue[];
export const MAIN_DUR = (data as any).dur as number;
const FULL = new Set(['shot', 'split', 'counter', 'posters', 'xtimeline', 'branch', 'incursion', 'worlds', 'phoenix5', 'teamvs', 'chapter', 'bigword', 'neq', 'bridge', 'quote', 'still', 'rails', 'duo', 'hookA', 'endcard', 'logo', 'black']);
const fulls = CUES.filter((c) => FULL.has(c.k) && !c.overlay && !c.desk).sort((a, b) => a.s - b.s);
const F = 30;
const fr = (x: number) => Math.round(x * F);

// ---------- media helpers ----------
const Clip: React.FC<{src: string; s: number; e: number; t: number; kb?: number[]; pos?: string; hold?: number; grade?: string; style?: React.CSSProperties}> = ({src, s, e, t, kb = [1.04, 1.12], pos = '50% 42%', hold, grade, style}) => {
  const sc = lin(t, s, e, kb[0], kb[1]);
  const filt = grade === 'bw' ? 'grayscale(1) contrast(1.15) brightness(0.95)' : GRADE_FOOT;
  const vidLen = hold ?? e - s;
  const fz = t - s >= vidLen - 1 / F; // hold on last frame when the trailer shot is shorter than the line
  return (
    <AbsoluteFill style={{overflow: 'hidden', ...style}}>
      <Sequence from={fr(s)} durationInFrames={Math.max(1, fr(e - s))} layout="none">
        <OffthreadVideo src={staticFile(src)} muted endAt={fz ? undefined : undefined}
          style={{width: '100%', height: '100%', objectFit: 'cover', objectPosition: pos, transform: `scale(${sc})`, filter: filt}} />
      </Sequence>
    </AbsoluteFill>
  );
};
const Pic: React.FC<{src?: string | null; t: number; s: number; e: number; kb?: number[]; pos?: string; fit?: 'cover' | 'contain'; style?: React.CSSProperties; grade?: boolean}> = ({src, t, s, e, kb = [1.03, 1.12], pos = '50% 30%', fit = 'cover', style, grade = true}) => {
  if (!src) return <div style={{position: 'absolute', inset: 0, background: `radial-gradient(circle at 50% 40%, #23262b, ${C.plate})`, ...style}} />;
  return <Img src={staticFile(src)} style={{position: 'absolute', inset: 0, width: '100%', height: '100%', objectFit: fit, objectPosition: pos, transform: `scale(${lin(t, s, e, kb[0], kb[1])})`, filter: grade ? 'contrast(1.06) saturate(0.85)' : undefined, ...style}} />;
};
const inOut = (t: number, s: number, e: number, a = 0.35, b = 0.22) => iv(t, s, s + a, 0, 1) * iv(t, e - b, e - 0.02, 1, 0, eIn);
const Label: React.FC<{children: React.ReactNode; size?: number; color?: string; ls?: number; style?: React.CSSProperties}> = ({children, size = 22, color = C.gold, ls = 7, style}) => (
  <div style={{fontFamily: MONT, fontWeight: 700, fontSize: size, letterSpacing: ls, color, textTransform: 'uppercase', ...style}}>{children}</div>
);
const Big: React.FC<{children: React.ReactNode; size?: number; color?: string; style?: React.CSSProperties}> = ({children, size = 96, color = C.white, style}) => (
  <div style={{fontFamily: ANTON, fontSize: size, color, textTransform: 'uppercase', lineHeight: 1, letterSpacing: 1, ...style}}>{children}</div>
);
const rise = (p: number) => ({opacity: p, transform: `translateY(${(1 - p) * 26}px)`, filter: `blur(${(1 - p) * 8}px)`});
const Plate: React.FC<{children?: React.ReactNode; tint?: string}> = ({children, tint}) => (
  <AbsoluteFill style={{background: `radial-gradient(ellipse 90% 80% at 40% 40%, ${tint ?? '#17191d'} 0%, ${C.ink} 75%)`}}>
    <AbsoluteFill style={{backgroundImage: 'linear-gradient(rgba(255,255,255,.025) 1px, transparent 1px), linear-gradient(90deg, rgba(255,255,255,.025) 1px, transparent 1px)', backgroundSize: '60px 60px'}} />
    {children}
  </AbsoluteFill>
);

// ---------- face plate with the house zoom rhythm ----------
const spans = (() => {
  const out: [number, number][] = []; let a = 0;
  for (const c of fulls) { if (c.s > a + 0.05) out.push([a, c.s]); a = Math.max(a, c.e); }
  out.push([a, MAIN_DUR]); return out;
})();
const faceZoom = (t: number) => {
  const i = spans.findIndex(([a, b]) => t >= a && t < b);
  let z = 1;
  if (i >= 0) {
    const [a, b] = spans[i];
    if (i % 2 === 0) z = 1 + iv(t, a + 4, a + 6, 0, 0.2, Easing.inOut(Easing.cubic)) - iv(t, a + 16, a + 18, 0, 0.2, Easing.inOut(Easing.cubic)) * (b - a > 20 ? 1 : 0);
    else z = 1.16 + lin(t, a, b, 0, 0.05); // jump-in on alternate returns
  }
  for (const c of CUES) {
    if (c.k === 'punch' && win(t, c.s, c.e)) z *= 1 + iv(t, c.s, c.s + 0.12, 0, 0.22) - iv(t, c.e - 0.3, c.e, 0, 0.22);
    if (c.k === 'slowpush' && win(t, c.s, c.e)) z *= lin(t, c.s, c.e, 1, 1.12);
  }
  return z;
};
const FacePlate: React.FC<{t: number; dx?: number; z?: number}> = ({t, dx = 0, z}) => (
  <AbsoluteFill style={{overflow: 'hidden', background: '#000'}}>
    <OffthreadVideo src={staticFile('face_full.mp4')} muted style={{width: '100%', height: '100%', objectFit: 'cover', transform: `translateX(${dx}px) scale(${z ?? faceZoom(t)})`, transformOrigin: '46% 32%', filter: GRADE_FACE}} />
  </AbsoluteFill>
);

// ---------- DESK layout: graphic left (0-1180), face right panel ----------
const DESK_W = 1180;
const Desk: React.FC<{t: number; c: Cue; children: React.ReactNode}> = ({t, c, children}) => {
  const open = iv(t, c.s, c.s + 0.45, 0, 1) * iv(t, c.e - 0.3, c.e, 1, 0, eIn);
  const w = DESK_W * open;
  return (
    <AbsoluteFill>
      {/* face slides right into its panel */}
      <div style={{position: 'absolute', left: w, top: 0, right: 0, bottom: 0, overflow: 'hidden'}}>
        <div style={{position: 'absolute', left: -w + 670 * open, top: 0, width: 1920, height: 1080}}><FacePlate t={t} z={1.08} /></div>
      </div>
      <div style={{position: 'absolute', left: 0, top: 0, bottom: 0, width: w, overflow: 'hidden'}}>
        <div style={{position: 'absolute', left: 0, top: 0, width: DESK_W, height: 1080}}><Plate>{children}</Plate></div>
      </div>
      <div style={{position: 'absolute', left: w - 2, top: 0, bottom: 0, width: 4, background: C.gold, opacity: open, boxShadow: `0 0 24px ${C.gold}88`}} />
    </AbsoluteFill>
  );
};

// ================= full-screen / desk components =================
const shk = (t: number, c: Cue) => { if (!c.shake) return 'none'; const k = Math.max(0, 1 - (t - c.s) / 0.8) * 26; return `translate(${Math.sin(t * 71) * k}px, ${Math.cos(t * 53) * k}px) scale(1.04)`; };
const ShotC: React.FC<{t: number; c: Cue}> = ({t, c}) => (
  <AbsoluteFill style={{transform: shk(t, c)}}>
    <Clip src={c.src} s={c.s} e={c.e} t={t} kb={c.kb} pos={c.pos} hold={c.hold} grade={c.grade} />
    <AbsoluteFill style={{background: 'linear-gradient(0deg, rgba(0,0,0,.6) 0%, rgba(0,0,0,0) 38%)'}} />
    <Vignette k={0.5} />
    {c.tag && <Tag t={t} s={c.s} e={c.e} top={c.top ?? ''} main={c.tag} />}
    {c.tick && <div style={{position: 'absolute', right: 96, top: 90, ...rise(iv(t, c.s + 0.1, c.s + 0.4, 0, 1))}}><Big size={64} color={C.gold}>{`00:${String(Math.floor((t - c.s) * 7) % 60).padStart(2, '0')}`}</Big></div>}
  </AbsoluteFill>
);

const Still: React.FC<{t: number; c: Cue}> = ({t, c}) => {
  // low-res comic art: framed panel over a blurred, enlarged copy (never upscaled to full frame)
  const p = iv(t, c.s, c.s + 0.5, 0, 1);
  const glow = c.glow ? 0.5 + 0.5 * Math.sin(t * 5) : 0;
  return (
    <AbsoluteFill style={{background: C.ink}}>
      {c.src && <Img src={staticFile(c.src)} style={{position: 'absolute', inset: -60, width: 2040, height: 1200, objectFit: 'cover', filter: 'blur(38px) brightness(.45) saturate(.9)'}} />}
      {c.src && <div style={{position: 'absolute', left: 1240, top: 150, width: 520, height: 780, overflow: 'hidden', border: `3px solid ${C.gold}`, boxShadow: `0 30px 80px rgba(0,0,0,.7), 0 0 ${40 + glow * 60}px ${c.glow ? '#ff7a2c' : 'transparent'}`,
        transform: `translateY(${(1 - p) * 60}px) rotate(${(1 - p) * 3}deg)`, opacity: p}}>
        <Pic src={c.src} t={t} s={c.s} e={c.e} kb={c.kb ?? [1.0, 1.08]} pos={c.pos ?? '50% 30%'} />
      </div>}
      {!c.src && <div style={{position: 'absolute', right: -40, top: 120, fontFamily: ANTON, fontSize: 900, lineHeight: 1, color: 'transparent', WebkitTextStroke: `2px ${c.glow ? '#FF8A3D' : C.gold}`, opacity: 0.18 * p}}>{c.glow ? '✦' : 'X'}</div>}
      <div style={{position: 'absolute', left: 120, top: c.src ? 380 : 340, width: c.src ? 1000 : 1600}}>
        <div style={rise(iv(t, c.s + 0.1, c.s + 0.45, 0, 1))}><Label>{c.top}</Label></div>
        <div style={{...rise(iv(t, c.s + 0.2, c.s + 0.6, 0, 1)), marginTop: 14}}><Big size={c.src ? (c.tag.length > 18 ? 92 : 120) : 170} color={c.src ? C.white : (c.glow ? '#FF8A3D' : C.white)}>{c.tag}</Big></div>
        <div style={{height: 4, width: 260 * iv(t, c.s + 0.3, c.s + 0.8, 0, 1), background: C.gold, marginTop: 26}} />
      </div>
      <Vignette k={0.5} />
    </AbsoluteFill>
  );
};

const Chapter: React.FC<{t: number; c: Cue}> = ({t, c}) => {
  const p = iv(t, c.s, c.s + 0.5, 0, 1);
  const turn = c.page ? iv(t, c.s, c.s + 0.5, -90, 0) : 0;
  return (
    <AbsoluteFill style={{background: C.ink, perspective: 1600}}>
      <AbsoluteFill style={{transform: `rotateY(${turn}deg)`, transformOrigin: '0% 50%', justifyContent: 'center', paddingLeft: 160}}>
        <div style={{display: 'flex', alignItems: 'flex-end', gap: 40}}>
          <div style={{fontFamily: ANTON, fontSize: 300, color: 'transparent', WebkitTextStroke: `2px ${C.gold}`, lineHeight: 0.8, opacity: p, transform: `translateX(${(1 - p) * -60}px)`}}>{c.n}</div>
          <div>
            <div style={{...rise(iv(t, c.s + 0.1, c.s + 0.5, 0, 1))}}><Label>Chapter {c.n}</Label></div>
            <div style={{marginTop: 10}}>{String(c.title).split(' ').map((w: string, i: number) => <KWord key={i} t={t} at={c.s + 0.15 + i * 0.09} size={130}>{w}</KWord>)}</div>
            <div style={{fontFamily: SERIF, fontStyle: 'italic', fontSize: 46, color: C.white, opacity: 0.85 * iv(t, c.s + 0.5, c.s + 0.9, 0, 1), marginTop: 18}}>{c.tagline}</div>
          </div>
        </div>
      </AbsoluteFill>
      <Vignette k={0.6} />
    </AbsoluteFill>
  );
};

const BigWord: React.FC<{t: number; c: Cue}> = ({t, c}) => {
  const p = iv(t, c.s, c.s + 0.3, 0, 1);
  return (
    <AbsoluteFill style={{background: c.overlay ? 'rgba(0,0,0,.45)' : C.ink, justifyContent: 'center', alignItems: 'center'}}>
      <div style={{transform: `scale(${lin(t, c.s, c.e, 1.06, 1)})`, textAlign: 'center'}}>
        {String(c.text).split(' ').map((w: string, i: number) => <KWord key={i} t={t} at={c.s + i * 0.1} size={240} color={i === 0 && c.text.includes(' ') ? C.white : C.gold}>{w}</KWord>)}
        <div style={{...rise(iv(t, c.s + 0.3, c.s + 0.6, 0, 1)), marginTop: 20}}><Label size={30} color={C.white} ls={12}>{c.sub}</Label></div>
      </div>
      <Vignette k={0.6} />
    </AbsoluteFill>
  );
};

const Duo: React.FC<{t: number; c: Cue}> = ({t, c}) => {
  const side = (d: any, x: number, accent: string, align: 'left' | 'right') => (
    <div style={{position: 'absolute', left: x, top: 140, width: 820}}>
      <div style={{...rise(iv(t, c.s + 0.1, c.s + 0.4, 0, 1)), textAlign: align}}><Label color={accent}>{d.label}</Label></div>
      <div style={{display: 'flex', gap: 22, marginTop: 26, justifyContent: align === 'left' ? 'flex-start' : 'flex-end'}}>
        {d.items.map(([img, name, at]: any, i: number) => {
          const p = iv(t, at - 0.1, at + 0.3, 0, 1);
          return (
            <div key={i} style={{width: 250, opacity: p, transform: `translateY(${(1 - p) * 40}px)`}}>
              <div style={{position: 'relative', width: 250, height: 340, overflow: 'hidden', border: `2px solid ${accent}`}}><Pic src={img} t={t} s={at} e={c.e} kb={[1.12, 1.02]} pos="50% 20%" /></div>
              <div style={{marginTop: 12, fontFamily: ANTON, fontSize: 40, color: C.white, textAlign: 'center'}}>{name}</div>
            </div>
          );
        })}
      </div>
    </div>
  );
  return (
    <Plate>
      <div style={{position: 'absolute', top: 70, width: '100%', textAlign: 'center', ...rise(iv(t, c.s, c.s + 0.35, 0, 1))}}><Big size={64}>{c.title}</Big></div>
      {side(c.left, 120, C.gold, 'left')}
      <div style={{position: 'absolute', left: 958, top: 230, width: 4, height: 520 * iv(t, c.s + 0.2, c.s + 0.8, 0, 1), background: C.gold}} />
      {side(c.right, 980, '#7FA8D9', 'right')}
      <Vignette k={0.45} />
    </Plate>
  );
};

const Counter: React.FC<{t: number; c: Cue}> = ({t, c}) => {
  const v = lin(t, c.s + 0.3, c.land, 0, c.value);
  const st = iv(t, c.stampAt, c.stampAt + 0.15, 0, 1);
  return (
    <div style={{position: 'absolute', inset: 0, padding: '170px 90px'}}>
      <div style={{display: 'flex', gap: 40, alignItems: 'center', ...rise(iv(t, c.s + 0.1, c.s + 0.5, 0, 1))}}>
        {c.logos.map((l: string, i: number) => l && <Img key={i} src={staticFile(l)} style={{height: 70, filter: 'brightness(0) invert(1)', opacity: 0.9}} />)}
      </div>
      <div style={{marginTop: 50, ...rise(iv(t, c.s + 0.2, c.s + 0.5, 0, 1))}}><Label>{c.top}</Label></div>
      <div style={{display: 'flex', alignItems: 'baseline', gap: 24, marginTop: 10}}>
        <Big size={250} color={C.gold}>${v.toFixed(c.decimals)}</Big>
        <Big size={90}>{c.unit}</Big>
      </div>
      <div style={{fontFamily: SERIF, fontStyle: 'italic', fontSize: 48, color: C.white, opacity: iv(t, c.land, c.land + 0.4, 0, 1)}}>{c.sub}</div>
      <div style={{marginTop: 30, opacity: iv(t, c.land + 0.3, c.land + 0.7, 0, 0.8)}}><Label size={18} color={C.white} ls={5}>{c.note}</Label></div>
      <div style={{position: 'absolute', right: 80, top: 520, border: `6px solid ${C.red}`, padding: '8px 30px', transform: `rotate(-12deg) scale(${2.2 - 1.2 * st})`, opacity: st}}><Big size={90} color={C.red}>{c.stamp}</Big></div>
    </div>
  );
};

const Rails: React.FC<{t: number; c: Cue}> = ({t, c}) => {
  const p = iv(t, c.s + 0.2, c.hit, 0, 1, Easing.inOut(Easing.cubic));
  const boom = iv(t, c.hit, c.hit + 0.5, 0, 1);
  const rail = (y: number, label: string, col: string, dir: number) => (
    <div style={{position: 'absolute', left: 80, top: y, width: 1020}}>
      <Big size={64} color={col}>{label}</Big>
      <div style={{position: 'relative', height: 10, marginTop: 16, background: 'rgba(255,255,255,.12)'}}>
        <div style={{position: 'absolute', left: 0, height: 10, boxShadow: `0 0 20px ${col}`, width: `${100 * iv(t, c.s, c.s + 1.2, 0, 1)}%`, background: col}} />
      </div>
    </div>
  );
  return (
    <>
      {rail(380 - 120 * (1 - p) + 0, c.a, C.gold, 1)}
      {rail(560 + 120 * (1 - p) - 60 * p, c.b, '#7FA8D9', -1)}
      <div style={{position: 'absolute', left: 590 - 300 * boom, top: 470 - 300 * boom, width: 600 * boom, height: 600 * boom, borderRadius: '50%', border: `4px solid ${C.gold}`, opacity: 1 - boom}} />
      <div style={{position: 'absolute', left: 80, top: 760, ...rise(boom)}}><Big size={110} color={C.gold}>TAKKAR</Big></div>
    </>
  );
};

const Posters: React.FC<{t: number; c: Cue}> = ({t, c}) => {
  const n = c.items.length; const w = Math.min(250, (1020 - (n - 1) * 24) / n);
  return (
    <div style={{position: 'absolute', inset: 0, padding: '120px 80px'}}>
      <div style={rise(iv(t, c.s, c.s + 0.4, 0, 1))}><Big size={72}>{c.title}</Big></div>
      <div style={{height: 3, width: 300 * iv(t, c.s + 0.1, c.s + 0.6, 0, 1), background: C.gold, margin: '20px 0 50px'}} />
      <div style={{display: 'flex', gap: 24}}>
        {c.items.map(([img, name, at]: any, i: number) => {
          const p = iv(t, at - 0.12, at + 0.3, 0, 1);
          return (
            <div key={i} style={{width: w, opacity: p, transform: `translateY(${(1 - p) * 50}px) scale(${0.94 + 0.06 * p})`}}>
              <div style={{position: 'relative', width: w, height: w * 1.5, overflow: 'hidden', boxShadow: '0 20px 50px rgba(0,0,0,.6)', border: `2px solid ${img ? 'rgba(255,255,255,.15)' : C.gold}`}}>
                {img ? <Pic src={img} t={t} s={at} e={c.e} kb={[1.0, 1.05]} pos="50% 20%" grade={false} /> :
                  <AbsoluteFill style={{background: C.plate, justifyContent: 'center', alignItems: 'center'}}><Big size={w * 0.22} color={C.gold} style={{textAlign: 'center'}}>{name}</Big></AbsoluteFill>}
              </div>
              <div style={{marginTop: 14}}><Label size={16} color={C.white} ls={3}>{name}</Label></div>
            </div>
          );
        })}
      </div>
    </div>
  );
};

const XTimeline: React.FC<{t: number; c: Cue}> = ({t, c}) => {
  const draw = iv(t, c.s + 0.2, c.rewind, 0, 1);
  const rw = iv(t, c.rewind, c.rewind + 1.2, 0, 1, Easing.inOut(Easing.cubic));
  const br = iv(t, c.branch, c.branch + 1.0, 0, 1);
  const x0 = 80, x1 = 1100, y = 520, px = x1 - (x1 - 380) * rw;
  return (
    <>
      <div style={{position: 'absolute', left: 80, top: 120, ...rise(iv(t, c.s, c.s + 0.4, 0, 1))}}><Label>Days of Future Past · 2014</Label><Big size={80} style={{marginTop: 10}}>X-MEN TIMELINE</Big></div>
      <svg width={DESK_W} height={1080} style={{position: 'absolute', left: 0, top: 0}}>
        <line x1={x0} y1={y} x2={x0 + (x1 - x0) * draw} y2={y} stroke={C.white} strokeWidth={5} opacity={1 - 0.6 * br} />
        <path d={`M 380 ${y} C 560 ${y} 600 ${y + 220} ${380 + 720 * br} ${y + 220}`} stroke={C.gold} strokeWidth={6} fill="none" strokeDasharray={1200} strokeDashoffset={1200 * (1 - br)} />
        {['2000', '2006', '1973', '2023'].map((yr, i) => (
          <g key={yr} opacity={iv(t, c.s + 0.3 + i * 0.3, c.s + 0.6 + i * 0.3, 0, 1)}>
            <circle cx={[200, 560, 380, 900][i]} cy={y} r={10} fill={i === 2 ? C.gold : C.white} />
            <text x={[200, 560, 380, 900][i]} y={y - 30} fill={C.white} fontFamily={MONT} fontWeight={700} fontSize={28} textAnchor="middle">{yr}</text>
          </g>
        ))}
        {rw > 0 && <polygon points={`${px},${y - 40} ${px - 34},${y - 64} ${px - 34},${y - 16}`} fill={C.gold} />}
      </svg>
      <div style={{position: 'absolute', left: 120, top: 620, opacity: rw * (1 - br)}}><Label color={C.gold}>⟲ Wolverine goes back to 1973</Label></div>
      <div style={{position: 'absolute', left: 560, top: 790, ...rise(br)}}><Big size={70} color={C.gold}>ALTERNATE TIMELINE</Big></div>
    </>
  );
};

const Branch: React.FC<{t: number; c: Cue}> = ({t, c}) => {
  const d = iv(t, c.s, c.splitAt, 0, 1); const b = iv(t, c.splitAt, c.splitAt + 1.4, 0, 1);
  const y = 540;
  return (
    <>
      <div style={{position: 'absolute', left: 80, top: 120, ...rise(iv(t, c.s, c.s + 0.4, 0, 1))}}><Label>Avengers: Endgame · 2019</Label><Big size={80} style={{marginTop: 10}}>BRANCHING TIMELINE</Big></div>
      <svg width={DESK_W} height={1080} style={{position: 'absolute', left: 0, top: 0}}>
        <line x1={80} y1={y} x2={80 + 1000 * d} y2={y} stroke={C.gold} strokeWidth={6} />
        {[-1, 1].map((s, i) => <path key={i} d={`M 420 ${y} C 600 ${y} 640 ${y + s * 190} ${420 + 680 * b} ${y + s * 190}`} stroke={C.white} strokeWidth={4} fill="none" strokeDasharray={1000} strokeDashoffset={1000 * (1 - b)} opacity={0.85} />)}
      </svg>
      <div style={{position: 'absolute', left: 80, top: y - 60}}><Label color={C.gold}>{c.labels[0]}</Label></div>
      {[-1, 1].map((s, i) => <div key={i} style={{position: 'absolute', left: 860, top: y + s * 190 + (s < 0 ? -56 : 18), opacity: b}}><Label color={C.white}>{c.labels[i + 1]}</Label></div>)}
      <div style={{position: 'absolute', left: 80, top: 860, ...rise(iv(t, c.lokiAt, c.lokiAt + 0.4, 0, 1))}}><Big size={64} color={C.gold}>→ LOKI · TVA</Big></div>
    </>
  );
};

const Bridge: React.FC<{t: number; c: Cue}> = ({t, c}) => {
  const p = iv(t, c.s + 0.2, c.at, 0, 1, Easing.inOut(Easing.cubic));
  return (
    <>
      <div style={{position: 'absolute', left: 60, top: 360, width: 340, height: 340, borderRadius: '50%', border: `4px solid ${C.gold}`, display: 'flex', alignItems: 'center', justifyContent: 'center', textAlign: 'center', ...rise(iv(t, c.s, c.s + 0.4, 0, 1))}}><Label size={22} color={C.gold} ls={4}>{c.a}</Label></div>
      <div style={{position: 'absolute', right: 60, top: 360, width: 340, height: 340, borderRadius: '50%', border: '4px solid #7FA8D9', display: 'flex', alignItems: 'center', justifyContent: 'center', ...rise(iv(t, c.s + 0.15, c.s + 0.55, 0, 1))}}><Big size={90} color="#7FA8D9">{c.b}</Big></div>
      <div style={{position: 'absolute', left: 400, top: 526, width: 380 * p, height: 8, background: `linear-gradient(90deg, ${C.gold}, #C23B32, #7FA8D9)`}} />
      <div style={{position: 'absolute', left: 300, width: 580, top: 760, textAlign: 'center', ...rise(iv(t, c.at - 0.6, c.at, 0, 1))}}><Label color={C.white}>The Bridge</Label><Big size={58} color="#E0463C" style={{marginTop: 10}}>{c.mid}</Big></div>
    </>
  );
};

const Neq: React.FC<{t: number; c: Cue}> = ({t, c}) => {
  const p = iv(t, c.s + 0.6, c.s + 1.0, 0, 1);
  return (
    <AbsoluteFill style={{justifyContent: 'center', alignItems: 'center', flexDirection: 'column', gap: 30}}>
      <div style={rise(iv(t, c.s, c.s + 0.35, 0, 1))}><Big size={74}>{c.left}</Big></div>
      <div style={{fontFamily: ANTON, fontSize: 200, color: C.red, transform: `scale(${2 - p})`, opacity: p, lineHeight: 0.9}}>{c.sym}</div>
      <div style={rise(iv(t, c.s + 0.25, c.s + 0.6, 0, 1))}><Big size={74} color={C.gold}>{c.right}</Big></div>
      <div style={{opacity: iv(t, c.s + 1.4, c.s + 1.8, 0, 0.8)}}><Label color={C.white} size={20}>Automatic shift nahi hota</Label></div>
    </AbsoluteFill>
  );
};

const Incursion: React.FC<{t: number; c: Cue}> = ({t, c}) => {
  const m = iv(t, c.s + 0.3, c.hit, 0, 1, Easing.inOut(Easing.cubic));
  const boom = iv(t, c.boom, c.boom + 0.6, 0, 1);
  const sh = win(t, c.hit, c.hit + 0.3) ? (random(`in${Math.floor(t * 30)}`) - 0.5) * 16 : 0;
  const globe = (x: number, col: string, label: string) => (
    <div style={{position: 'absolute', left: x, top: 330, width: 360, height: 360, borderRadius: '50%', background: `radial-gradient(circle at 35% 35%, ${col}, #05070a 70%)`, boxShadow: `0 0 80px ${col}66`, opacity: 1 - boom * 0.9}}>
      <div style={{position: 'absolute', top: 400, width: 360, textAlign: 'center'}}><Label color={C.white} size={18} ls={4}>{label}</Label></div>
    </div>
  );
  return (
    <div style={{position: 'absolute', inset: 0, transform: `translateX(${sh}px)`}}>
      <div style={{position: 'absolute', left: 80, top: 110, ...rise(iv(t, c.s, c.s + 0.4, 0, 1))}}><Label>Multiverse of Madness · 2022</Label><Big size={80} style={{marginTop: 10}}>INCURSION</Big></div>
      {globe(60 + 160 * m, '#3E6FB0', c.a)}
      {globe(760 - 160 * m, C.gold, c.b)}
      <div style={{position: 'absolute', left: 590 - 500 * boom, top: 510 - 500 * boom, width: 1000 * boom, height: 1000 * boom, borderRadius: '50%', background: 'radial-gradient(circle, #fff 0%, #ffb36b 25%, rgba(158,43,37,.6) 50%, transparent 70%)', opacity: 1 - iv(t, c.boom + 0.3, c.boom + 1.0, 0, 1)}} />
      <div style={{position: 'absolute', left: 80, top: 880, ...rise(boom)}}><Big size={80} color={C.red}>DONO REALITIES KHATAM</Big></div>
    </div>
  );
};

const Quote: React.FC<{t: number; c: Cue}> = ({t, c}) => {
  const words = String(c.text).split(' ');
  const span = (c.e - c.s - 1.5) / words.length;
  const hi = (c.hi as string[]).join(' ').split(' ');
  return (
    <div style={{position: 'absolute', left: 90, top: 200, width: 1000}}>
      <div style={{fontFamily: SERIF, fontSize: 200, color: C.gold, lineHeight: 0.5, opacity: iv(t, c.s, c.s + 0.3, 0, 1)}}>“</div>
      <div style={{marginTop: 30, lineHeight: 1.15}}>
        {words.map((w, i) => {
          const at = c.s + 0.3 + i * span;
          const p = iv(t, at, at + 0.25, 0, 1);
          const h = hi.includes(w);
          return <span key={i} style={{fontFamily: SERIF, fontStyle: 'italic', fontWeight: 700, fontSize: 78, color: h ? C.gold : C.white, opacity: 0.25 + 0.75 * p, marginRight: 18, display: 'inline-block', filter: `blur(${(1 - p) * 4}px)`}}>{w}</span>;
        })}
      </div>
      <div style={{marginTop: 40, opacity: iv(t, c.e - 1.6, c.e - 1.2, 0, 1)}}><Label>— {c.by} SYNOPSIS</Label></div>
    </div>
  );
};

const Worlds: React.FC<{t: number; c: Cue}> = ({t, c}) => (
  <div style={{position: 'absolute', inset: 0, padding: '110px 70px'}}>
    <div style={rise(iv(t, c.s, c.s + 0.4, 0, 1))}><Label>Avengers: Doomsday · Theory</Label><Big size={70} style={{marginTop: 10}}>TEEN ALAG DUNIYA</Big></div>
    <div style={{display: 'flex', gap: 24, marginTop: 50}}>
      {c.items.map(([name, src, at]: any, i: number) => {
        const p = iv(t, at - 0.1, at + 0.35, 0, 1);
        return (
          <div key={i} style={{width: 330, opacity: p, transform: `translateY(${(1 - p) * 50}px)`}}>
            <div style={{position: 'relative', width: 330, height: 460, overflow: 'hidden', border: `2px solid ${[C.gold, '#7FA8D9', '#5BA3C9'][i]}`}}>
              <Sequence from={fr(at - 0.1)} layout="none"><OffthreadVideo src={staticFile(src)} muted style={{position: 'absolute', width: '100%', height: '100%', objectFit: 'cover', filter: GRADE_FOOT}} /></Sequence>
            </div>
            <div style={{marginTop: 16}}><Big size={40}>{name}</Big></div>
            <Label size={15} color={C.white} ls={3}>Apni jagah · apni reality</Label>
          </div>
        );
      })}
    </div>
  </div>
);

const Split: React.FC<{t: number; c: Cue}> = ({t, c}) => {
  // desk version: two tall panels inside the left area; merge = they slam together
  const open = iv(t, c.s, c.s + 0.5, 0, 1);
  const m = c.merge ? iv(t, c.merge - 0.1, c.merge + 0.35, 0, 1, eIn) : 0;
  const at = Math.min(c.wordAt ?? c.s + 1.5, c.e - 2.5);
  const media = (src: string, s: number) => src?.startsWith('b/')
    ? <Sequence from={fr(s)} layout="none"><OffthreadVideo src={staticFile(src)} muted style={{position: 'absolute', width: '100%', height: '100%', objectFit: 'cover', filter: GRADE_FOOT}} /></Sequence>
    : <Pic src={src} t={t} s={c.s} e={c.e} pos="50% 20%" />;
  const panel = (src: string, name: string, word: string | undefined, x: number, col: string, dir: number) => (
    <div style={{position: 'absolute', left: x + dir * -300 * m, top: 120, width: 500, height: 780, overflow: 'hidden', border: `3px solid ${col}`, opacity: open, transform: `translateY(${(1 - open) * 40}px)`}}>
      {media(src, c.s)}
      <AbsoluteFill style={{background: 'linear-gradient(0deg, rgba(0,0,0,.85), rgba(0,0,0,0) 45%)'}} />
      <div style={{position: 'absolute', left: 30, bottom: 30}}><Label color={col}>{name}</Label>{word && <div style={rise(iv(t, at, at + 0.35, 0, 1))}><Big size={110} style={{marginTop: 8}}>{word}</Big></div>}</div>
    </div>
  );
  return (
    <>
      {panel(c.left, c.lname, c.lword, 60, C.gold, -1)}
      {panel(c.right, c.rname, c.rword, 620, '#7FA8D9', 1)}
      {c.merge && <div style={{position: 'absolute', left: 0, top: 0, width: DESK_W, height: 1080, background: '#fff', opacity: iv(t, c.merge + 0.3, c.merge + 0.38, 0, 0.9) * iv(t, c.merge + 0.4, c.merge + 0.8, 1, 0)}} />}
      {c.merge && <div style={{position: 'absolute', left: 0, width: DESK_W, top: 460, textAlign: 'center', ...rise(iv(t, c.merge + 0.4, c.merge + 0.8, 0, 1))}}><Big size={150} color={C.gold}>COLLIDE</Big></div>}
    </>
  );
};

const Vs: React.FC<{t: number; c: Cue}> = ({t, c}) => (
  <>
    {[[c.limg, c.lname, c.lword, c.lat, 60, C.gold], [c.rimg, c.rname, c.rword, c.rat, 620, C.red]].map(([img, name, word, at, x, col]: any, i) => (
      <div key={i} style={{position: 'absolute', left: x, top: 120, width: 500, height: 780, overflow: 'hidden', border: `3px solid ${col}`, ...rise(iv(t, c.s + i * 0.2, c.s + 0.4 + i * 0.2, 0, 1))}}>
        {img && <Img src={staticFile(img)} style={{position: 'absolute', inset: -40, width: 580, height: 860, objectFit: 'cover', filter: 'blur(14px) brightness(.5)'}} />}
        {img && <Img src={staticFile(img)} style={{position: 'absolute', left: 90, top: 70, width: 320, height: 440, objectFit: 'contain'}} />}
        <div style={{position: 'absolute', left: 30, bottom: 40}}><Big size={70}>{name}</Big><div style={rise(iv(t, at - 0.3, at + 0.1, 0, 1))}><Big size={90} color={col} style={{marginTop: 6}}>{word}</Big></div></div>
      </div>
    ))}
    <div style={{position: 'absolute', left: 540, top: 470, width: 100, textAlign: 'center', opacity: iv(t, c.s + 0.4, c.s + 0.7, 0, 1)}}><Big size={90} color={C.gold}>VS</Big></div>
  </>
);

const Phoenix5: React.FC<{t: number; c: Cue}> = ({t, c}) => (
  <div style={{position: 'absolute', inset: 0, padding: '110px 60px'}}>
    <div style={rise(iv(t, c.s, c.s + 0.4, 0, 1))}><Label color="#FF8A3D">AvX · 2012</Label></div>
    <div style={{display: 'flex', gap: 16, marginTop: 40}}>
      {c.names.map(([n, img, at]: any, i: number) => {
        const p = iv(t, at - 0.1, at + 0.25, 0, 1);
        return (
          <div key={i} style={{width: 196, opacity: p, transform: `translateY(${(1 - p) * 60}px)`}}>
            <div style={{position: 'relative', width: 196, height: 300, overflow: 'hidden', border: '2px solid #FF8A3D', boxShadow: `0 0 ${30 * p}px #FF6A1A88`}}>
              {img && <Img src={staticFile(img)} style={{position: 'absolute', inset: -20, width: 236, height: 340, objectFit: 'cover', filter: 'blur(10px) brightness(.5)'}} />}
              {img && <Img src={staticFile(img)} style={{position: 'absolute', inset: 0, width: 196, height: 300, objectFit: 'contain'}} />}
            </div>
            <div style={{marginTop: 12}}><Big size={34}>{n}</Big></div>
          </div>
        );
      })}
    </div>
    <div style={{marginTop: 60, ...rise(iv(t, c.title - 0.1, c.title + 0.3, 0, 1))}}><Big size={130} color="#FF8A3D" style={{textShadow: '0 0 40px #FF6A1A'}}>THE PHOENIX FIVE</Big></div>
  </div>
);

const TeamVs: React.FC<{t: number; c: Cue}> = ({t, c}) => (
  <>
    <div style={{position: 'absolute', left: 60, top: 90, ...rise(iv(t, c.s, c.s + 0.4, 0, 1))}}><Label>{c.sub}</Label></div>
    {[[c.l, 60, '#7FA8D9', 'AVENGERS'], [c.r, 640, C.gold, 'X-MEN']].map(([img, x, col, name]: any, i) => (
      <div key={i} style={{position: 'absolute', left: x, top: 170, width: 480, ...rise(iv(t, c.s + 0.1 + i * 0.15, c.s + 0.5 + i * 0.15, 0, 1))}}>
        <div style={{position: 'relative', width: 480, height: 620, overflow: 'hidden', border: `3px solid ${col}`}}><Pic src={img} t={t} s={c.s} e={c.e} kb={[1.02, 1.08]} pos="50% 20%" grade={false} /></div>
        <Big size={64} color={col} style={{marginTop: 16, textAlign: 'center'}}>{name}</Big>
      </div>
    ))}
    <div style={{position: 'absolute', left: 520, top: 420, width: 140, textAlign: 'center', opacity: iv(t, c.s + 0.5, c.s + 0.8, 0, 1)}}><Big size={110} color={C.white}>?</Big></div>
  </>
);

const Logo: React.FC<{t: number; c: Cue}> = ({t, c}) => (
  <AbsoluteFill style={{background: C.ink, justifyContent: 'center', alignItems: 'center'}}>
    <div style={{textAlign: 'center', transform: `scale(${lin(t, c.s, c.e, 1.04, 1)})`}}>
      <KWord t={t} at={c.s + 0.05} size={150}>VIRAL</KWord><KWord t={t} at={c.s + 0.18} size={150} color={C.gold}>REVIEWWALA</KWord>
      <div style={{height: 4, width: 600 * iv(t, c.s + 0.3, c.s + 1.0, 0, 1), background: C.gold, margin: '24px auto 0'}} />
    </div>
    <Vignette k={0.6} />
  </AbsoluteFill>
);

const HSeq: React.FC<{c: Cue; children: React.ReactNode}> = ({c, children}) => <Sequence from={Math.round(c.s * 30)} durationInFrames={Math.max(1, Math.round((c.e - c.s) * 30))} layout="absolute-fill">{children}</Sequence>;
const EndCard: React.FC<{t: number; c: Cue}> = ({c}) => (
  <HSeq c={c}><HouseEnd theme={defaultTheme} durationInFrames={Math.round((c.e - c.s) * 30)} logo="brand_logo.png" name="Viral Reviewwala" handle="@Viralreviewwala"
    question={c.q} posters={c.posters} titles={['Supernova', 'The New Empire', 'SpaceGodzilla']} /></HSeq>
);

// ================= side cards (outer thirds only, never on the face) =================
const SideCard: React.FC<{t: number; c: Cue; children: React.ReactNode; right?: boolean; top?: number; w?: number}> = ({t, c, children, right, top = 300, w = 470}) => {
  const p = iv(t, c.s, c.s + 0.4, 0, 1) * iv(t, c.e - 0.25, c.e - 0.03, 1, 0, eIn);
  return (
    <div style={{position: 'absolute', [right ? 'right' : 'left']: 80, top, width: w, opacity: p, transform: `translateX(${(1 - p) * (right ? 60 : -60)}px)`, filter: `blur(${(1 - p) * 6}px)`}}>
      <div style={{background: 'rgba(11,12,14,.82)', backdropFilter: 'blur(14px)', border: '1px solid rgba(255,255,255,.1)', borderLeft: right ? undefined : `4px solid ${C.gold}`, borderRight: right ? `4px solid ${C.gold}` : undefined, padding: 26}}>{children}</div>
    </div>
  );
};
const Scrim: React.FC<{t: number; c: Cue; right?: boolean}> = ({t, c, right}) => (
  <AbsoluteFill style={{background: `linear-gradient(${right ? 270 : 90}deg, rgba(0,0,0,.55) 0%, rgba(0,0,0,.2) 30%, rgba(0,0,0,0) 40%)`, opacity: inOut(t, c.s, c.e)}} />
);
const Side: React.FC<{t: number; c: Cue}> = ({t, c}) => {
  switch (c.k) {
    case 'cast': return <><Scrim t={t} c={c} /><SideCard t={t} c={c} top={250} w={420}>
      <div style={{position: 'relative', width: 368, height: 440, overflow: 'hidden'}}><Pic src={c.img} t={t} s={c.s} e={c.e} kb={[1.08, 1.0]} pos="50% 20%" grade={false} /></div>
      <Big size={54} style={{marginTop: 18}}>{c.name}</Big><Label size={16} ls={4} style={{marginTop: 8}}>{c.role}</Label></SideCard></>;
    case 'poster_side': return <><Scrim t={t} c={c} /><SideCard t={t} c={c} top={170} w={420}>
      <div style={{position: 'relative', width: 368, height: 552, overflow: 'hidden'}}><Pic src={c.img} t={t} s={c.s} e={c.e} kb={[1.0, 1.06]} pos="50% 20%" grade={false} /></div>
      <Big size={46} style={{marginTop: 16}}>{c.title}</Big><Label size={16} ls={4} style={{marginTop: 6}}>{c.year}</Label></SideCard></>;
    case 'chip': return <><Scrim t={t} c={c} /><SideCard t={t} c={c} top={380}><Big size={110} color={C.gold}>{c.big}</Big><Label color={C.white} size={20} style={{marginTop: 10}}>{c.small}</Label></SideCard></>;
    case 'question': return <><Scrim t={t} c={c} /><SideCard t={t} c={c} top={150 + (c.n - 1) * 230} w={520}>
      <div style={{display: 'flex', gap: 20, alignItems: 'center'}}>
        <Big size={80} color={C.gold}>{`Q${c.n}`}</Big>
        <div style={{fontFamily: MONT, fontWeight: 700, fontSize: 30, color: C.white, lineHeight: 1.2}}>{c.text}</div>
      </div></SideCard></>;
    case 'theory': return <><Scrim t={t} c={c} /><div style={{position: 'absolute', left: 90, top: 90, opacity: inOut(t, c.s, c.e), background: C.gold, padding: '12px 30px 8px', boxShadow: '0 12px 40px rgba(0,0,0,.6)', transform: `rotate(-3deg) scale(${iv(t, c.s, c.s + 0.2, 1.6, 1)})`}}><Big size={64} color={C.ink}>THEORY</Big><Label size={14} color={C.ink} ls={4}>Confirmed nahi hai</Label></div></>;
    case 'stamp_side': { const st = iv(t, c.s, c.s + 0.15, 0, 1); return <div style={{position: 'absolute', left: 110, top: 420, opacity: st * iv(t, c.e - 0.2, c.e, 1, 0), border: `7px solid ${C.doom}`, padding: '10px 34px', transform: `rotate(-10deg) scale(${2.2 - 1.2 * st})`}}><Big size={110} color={C.doom}>{c.text}</Big></div>; }
    case 'comment': return <SideCard t={t} c={c} top={720} w={500}><Label color={C.white} size={22}>💬 Comment mein theory batao</Label></SideCard>;
    case 'subscribe': return <Subscribe t={t} c={c} />;
    default: return null;
  }
};
const Subscribe: React.FC<{t: number; c: Cue}> = ({c}) => (
  <HSeq c={c}><SubscribeBar theme={defaultTheme} durationInFrames={Math.round((c.e - c.s) * 30)} logo="brand_logo.png" name="Viral Reviewwala" handle="@Viralreviewwala" /></HSeq>
);
const Leak: React.FC<{t: number; c: Cue}> = ({t, c}) => {
  const p = Math.sin(Math.PI * iv(t, c.s, c.e, 0, 1, Easing.linear));
  return <AbsoluteFill style={{mixBlendMode: 'screen', opacity: p * 0.85, background: `radial-gradient(ellipse 60% 90% at ${lin(t, c.s, c.e, -10, 110)}% 40%, rgba(255,170,90,.95), rgba(217,120,60,.4) 40%, transparent 70%)`}} />;
};

// ================= main =================
const FULL_COMP: Record<string, React.FC<{t: number; c: Cue}>> = {shot: ShotC, still: Still, chapter: Chapter, bigword: BigWord, logo: Logo, endcard: EndCard, duo: Duo};
const DESK_COMP: Record<string, React.FC<{t: number; c: Cue}>> = {counter: Counter, rails: Rails, posters: Posters, xtimeline: XTimeline, branch: Branch, bridge: Bridge, neq: Neq, incursion: Incursion, quote: Quote, worlds: Worlds, split: Split, vs: Vs, phoenix5: Phoenix5, teamvs: TeamVs};

export const Main: React.FC = () => {
  const f = useCurrentFrame();
  const t = f / F;
  const active = CUES.filter((c) => win(t, c.s, c.e));
  const hook = active.find((c) => c.k === 'hookA');
  const desk = active.find((c) => c.desk && DESK_COMP[c.k]);
  const full = active.filter((c) => FULL_COMP[c.k]);
  const black = active.find((c) => c.k === 'black');
  return (
    <AbsoluteFill style={{background: '#000'}}>
      {!hook && !desk && <FacePlate t={t} />}
      {hook && <Sequence from={0} durationInFrames={fr(hook.e)}><Hook variant="doom" silent noFace={false} /></Sequence>}
      {desk && (desk.k === 'duo' ? null : <Desk t={t} c={desk}>{React.createElement(DESK_COMP[desk.k], {t, c: desk})}</Desk>)}
      {full.map((c, i) => {
        const p = c.overlay ? 1 : iv(t, c.s, c.s + 0.08, 0, 1);
        return <AbsoluteFill key={i} style={{opacity: p}}>{React.createElement(FULL_COMP[c.k], {t, c})}</AbsoluteFill>;
      })}
      {black && <AbsoluteFill style={{background: '#000'}} />}
      {active.filter((c) => !FULL.has(c.k) || false).map((c, i) => <Side key={i} t={t} c={c} />)}
      {active.filter((c) => c.k === 'leak').map((c, i) => <Leak key={i} t={t} c={c} />)}
      <Grain o={0.04} />
    </AbsoluteFill>
  );
};
