import React from 'react';
import {AbsoluteFill, Img, OffthreadVideo, staticFile, useCurrentFrame, interpolate, Easing, Audio} from 'remotion';
import {loadFont as serif} from '@remotion/google-fonts/InstrumentSerif';
import {loadFont as sans} from '@remotion/google-fonts/InterTight';
import {GROUPS} from './captions';

const SERIF = serif('normal', {weights: ['400'], subsets: ['latin']}).fontFamily;
serif('italic', {weights: ['400'], subsets: ['latin']});
const SANS = sans('normal', {weights: ['500', '600', '800'], subsets: ['latin']}).fontFamily;

export const DUR = 78.6;
const END = 74.55; // end card start
const C = {paper: '#EEEAE2', ink: '#16181A', orange: '#E8571F', green: '#0B1F17', cream: '#F3EDE2'};
const eOut = Easing.bezier(0.16, 1, 0.3, 1);
const eIO = Easing.bezier(0.65, 0, 0.35, 1);
const iv = (t: number, a: number, b: number, x: number, y: number, e = eOut) =>
  interpolate(t, [a, b], [x, y], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: e});

// ---------- cutaway photos ----------
type Shot = {src: string; s: number; e: number; from: [number, number, number]; to: [number, number, number]; num?: string; title?: string};
// from/to = [scale, x%, y%] Ken Burns
const SHOTS: Shot[] = [
  {src: 'A1_skyline_construction.png', s: 0, e: 2.05, from: [1.18, 0, 2], to: [1.06, 0, 0]},
  {src: 'A2_green_belt.png', s: 21.45, e: 23.5, from: [1.04, 2, 0], to: [1.12, -1, 0], num: '01', title: 'Green belt'},
  {src: 'A3_approach_road.png', s: 23.5, e: 26.05, from: [1.14, 0, 2], to: [1.05, 0, -1], num: '01', title: 'Approach & revenue roads'},
  {src: 'A4_residential_tower.png', s: 36.2, e: 38.35, from: [1.04, 0, 3], to: [1.14, 0, -2], num: '02', title: 'Stood the test of time'},
  {src: 'A5_basement_parking.png', s: 38.35, e: 45.0, from: [1.16, 0, -3], to: [1.04, 0, 1], num: '02', title: 'The basement tells the story'},
  {src: 'A6_landscaped_courtyard.png', s: 48.8, e: 51.45, from: [1.04, 2, 0], to: [1.13, -2, 0], num: '03', title: 'Common areas, still kept'},
  {src: 'A7_sewage_treatment_plant.png', s: 53.4, e: 56.15, from: [1.05, 0, 0], to: [1.14, 0, 1], num: '04', title: 'The invisible infrastructure'},
  {src: 'A8_waste_segregation.png', s: 56.15, e: 57.2, from: [1.12, 0, 0], to: [1.06, 0, 0], num: '04', title: 'The invisible infrastructure'},
  {src: 'A9_pump_room.png', s: 57.2, e: 60.85, from: [1.04, 0, 0], to: [1.12, 0, -1], num: '04', title: 'The invisible infrastructure'},
  {src: 'A10_luxury_brochure.png', s: 64.7, e: 67.35, from: [1.02, 0, 0], to: [1.12, 1, 1]},
];
const FADE = 0.22;

const Photo: React.FC<{sh: Shot; t: number; prev?: Shot; next?: Shot}> = ({sh, t, prev, next}) => {
  if (t < sh.s - 0.01 || t > sh.e + FADE) return null;
  const chainedIn = prev && Math.abs(prev.e - sh.s) < 0.02;
  const chainedOut = next && Math.abs(next.s - sh.e) < 0.02;
  const p = iv(t, sh.s, sh.e + (chainedOut ? FADE : 0), 0, 1, Easing.linear);
  const sc = sh.from[0] + (sh.to[0] - sh.from[0]) * p;
  const x = sh.from[1] + (sh.to[1] - sh.from[1]) * p;
  const y = sh.from[2] + (sh.to[2] - sh.from[2]) * p;
  const inO = sh.s === 0 ? 1 : iv(t, sh.s, sh.s + FADE, 0, 1);
  const outO = chainedOut ? 1 : iv(t, sh.e, sh.e + FADE, 1, 0);
  const blur = sh.s === 0 ? 0 : chainedIn ? iv(t, sh.s, sh.s + FADE, 10, 0) : iv(t, sh.s, sh.s + FADE, 18, 0) + iv(t, sh.e, sh.e + FADE, 0, 18);
  const grade = sh.src.startsWith('A10') ? `saturate(${iv(t, 66.1, 66.5, 1, 0.15)}) contrast(1.04)` : 'contrast(1.03) saturate(0.95)';
  return (
    <AbsoluteFill style={{opacity: inO * outO, overflow: 'hidden', background: '#000'}}>
      <Img src={staticFile(sh.src)} style={{width: '100%', height: '100%', objectFit: 'cover', transform: `scale(${sc}) translate(${x}%, ${y}%)`, filter: `blur(${blur}px) ${grade}`}} />
      <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(0,0,0,.42) 0%, rgba(0,0,0,0) 26%, rgba(0,0,0,0) 58%, rgba(0,0,0,.55) 100%)'}} />
    </AbsoluteFill>
  );
};

// Sign title: number + short title, top-left, persists across chained photos of the same sign
const SIGN_SPANS = [
  {n: '01', s: 21.45, e: 26.05, titles: [[21.45, 'Green belt'], [23.5, 'Approach & revenue roads']]},
  {n: '02', s: 36.2, e: 45.0, titles: [[36.2, 'Stood the test of time'], [38.35, 'The basement']]},
  {n: '03', s: 48.8, e: 51.45, titles: [[48.8, 'Landscaping & common areas']]},
  {n: '04', s: 53.4, e: 60.85, titles: [[53.4, 'Invisible infrastructure']]},
] as const;
const SignTitle: React.FC<{t: number}> = ({t}) => {
  const sp = SIGN_SPANS.find((s) => t >= s.s && t <= s.e + FADE);
  if (!sp) return null;
  const o = Math.min(iv(t, sp.s + 0.1, sp.s + 0.45, 0, 1), iv(t, sp.e - 0.05, sp.e + 0.15, 1, 0));
  const cur = [...sp.titles].reverse().find((x) => t >= x[0])!;
  const to = iv(t, cur[0] + 0.05, cur[0] + 0.4, 0, 1);
  const ty = iv(t, cur[0] + 0.05, cur[0] + 0.5, 18, 0);
  return (
    <AbsoluteFill style={{opacity: o}}>
      <div style={{position: 'absolute', left: 72, top: 230, color: C.cream}}>
        <div style={{fontFamily: SERIF, fontSize: 170, lineHeight: 0.9, letterSpacing: -4, textShadow: '0 4px 30px rgba(0,0,0,.35)', transform: `translateY(${iv(t, sp.s + 0.1, sp.s + 0.6, 30, 0)}px)`}}>
          <span style={{fontStyle: 'italic', fontSize: 70, marginRight: 8, verticalAlign: 'top', position: 'relative', top: 18}}>No.</span>{sp.n}
        </div>
        <div style={{width: iv(t, sp.s + 0.3, sp.s + 0.9, 0, 120), height: 4, background: C.orange, margin: '22px 0 20px'}} />
        <div style={{fontFamily: SANS, fontWeight: 600, fontSize: 46, opacity: to, transform: `translateY(${ty}px)`, textShadow: '0 2px 18px rgba(0,0,0,.5)', maxWidth: 760}}>{cur[1]}</div>
      </div>
    </AbsoluteFill>
  );
};

// ---------- A-roll camera (punch-ins) ----------
const PUNCH: [number, number][] = [[9.1, 1.14], [20.0, 1.12], [35.3, 1.12], [46.3, 1.12], [51.5, 1.12], [61.3, 1.0], [67.4, 1.0], [71.75, 1.13]];
const camScale = (t: number) => {
  let base = 1.0, from = 0;
  for (const [pt, s] of PUNCH) if (t >= pt) { base = s; from = pt; }
  // snap in over 0.12s then slow drift
  const prevS = PUNCH.filter(([pt]) => pt < from).slice(-1)[0]?.[1] ?? 1;
  const snap = iv(t, from, from + 0.14, prevS, base);
  const drift = (t - from) * 0.006;
  return snap + drift;
};

// ---------- captions ----------
const Captions: React.FC<{t: number}> = ({t}) => {
  const gr = GROUPS.find((x) => t >= x.s && t < x.e);
  if (!gr || t >= END) return null;
  const onPhoto = SHOTS.some((s) => t >= s.s && t <= s.e);
  return (
    <div style={{position: 'absolute', left: 60, right: 60, top: onPhoto ? 1330 : 1300, textAlign: 'center', fontFamily: SANS, lineHeight: 1.12}}>
      {gr.w.map(([w, on, k], i) => {
        const o = iv(t, on - 0.04, on + 0.1, 0, 1);
        const y = iv(t, on - 0.04, on + 0.16, 10, 0);
        return (
          <span key={i} style={{display: 'inline-block', margin: '0 9px', opacity: o, transform: `translateY(${y}px)`, filter: `blur(${(1 - o) * 4}px)`, fontWeight: k ? 800 : 600, fontSize: k ? 70 : 54, color: k ? '#FFFFFF' : 'rgba(255,255,255,.92)', textShadow: '0 0 3px rgba(0,0,0,.55), 0 3px 10px rgba(0,0,0,.45), 0 8px 30px rgba(0,0,0,.45)', letterSpacing: k ? -1 : 0}}>
            {k && /^(green|belt|approach|roads|revenue|basement|seepage|ventilation|maintenance|landscaping|sewage|waste|water|not|brochures\.)/i.test(w) ? <span style={{boxShadow: `inset 0 -14px 0 ${C.orange}`}}>{w}</span> : w}
          </span>
        );
      })}
    </div>
  );
};

// ---------- hook number ----------
const Hook: React.FC<{t: number}> = ({t}) => {
  if (t > 2.3) return null;
  const n = Math.round(iv(t, 0.15, 2.0, 0, 250, Easing.bezier(0.2, 0.7, 0.3, 1)));
  const o = iv(t, 2.0, 2.25, 1, 0);
  return (
    <AbsoluteFill style={{opacity: o, justifyContent: 'center', alignItems: 'center'}}>
      <div style={{fontFamily: SERIF, color: C.cream, fontSize: 330, letterSpacing: -10, lineHeight: 1, textShadow: '0 10px 60px rgba(0,0,0,.45)', fontVariantNumeric: 'tabular-nums', transform: `scale(${iv(t, 0, 2, 0.94, 1)})`}}>
        {n}<span style={{color: C.orange}}>+</span>
      </div>
      <div style={{fontFamily: SANS, fontWeight: 600, color: C.cream, fontSize: 44, opacity: iv(t, 0.5, 0.9, 0, 1), textShadow: '0 2px 18px rgba(0,0,0,.6)'}}>projects under construction</div>
    </AbsoluteFill>
  );
};

// ---------- "stand out." hero word ----------
const StandOut: React.FC<{t: number}> = ({t}) => {
  if (t < 73.8 || t >= END) return null;
  const w = ['stand', 'out.'];
  return (
    <div style={{position: 'absolute', top: 1235, width: '100%', textAlign: 'center', fontFamily: SERIF, fontStyle: 'italic', fontSize: 190, color: C.cream, letterSpacing: -4, textShadow: '0 6px 40px rgba(0,0,0,.5)'}}>
      {w.map((x, i) => {
        const on = i === 0 ? 73.86 : 74.2;
        const o = iv(t, on, on + 0.25, 0, 1);
        return <span key={i} style={{display: 'inline-block', margin: '0 14px', opacity: o, filter: `blur(${(1 - o) * 12}px)`, transform: `translateY(${(1 - o) * 20}px)`, color: i === 1 ? C.orange : C.cream}}>{x}</span>;
      })}
    </div>
  );
};

// ---------- end card ----------
const EndCard: React.FC<{t: number}> = ({t}) => {
  if (t < END) return null;
  const a = (d: number) => iv(t, END + d, END + d + 0.6, 0, 1);
  return (
    <AbsoluteFill style={{opacity: iv(t, END, END + 0.3, 0, 1), background: `radial-gradient(120% 80% at 50% 30%, #163a2b 0%, ${C.green} 60%, #06120d 100%)`, alignItems: 'center'}}>
      <Img src={staticFile('logo_cream.png')} style={{marginTop: 250, width: 260, opacity: a(0.1), transform: `translateY(${(1 - a(0.1)) * 20}px)`}} />
      <div style={{marginTop: 70, width: 900, borderRadius: 22, overflow: 'hidden', boxShadow: '0 40px 90px rgba(0,0,0,.5)', border: '3px solid rgba(216,180,106,.85)', opacity: a(0.35), transform: `translateY(${(1 - a(0.35)) * 40}px) scale(${0.96 + a(0.35) * 0.04})`}}>
        <Img src={staticFile('poster.png')} style={{width: '100%', display: 'block'}} />
      </div>
      <div style={{marginTop: 80, padding: '26px 56px', borderRadius: 999, background: C.cream, color: C.green, fontFamily: SANS, fontWeight: 800, fontSize: 62, letterSpacing: 1, opacity: a(0.7), transform: `translateY(${(1 - a(0.7)) * 24}px)`, fontVariantNumeric: 'tabular-nums'}}>
        +91 70110 56517
      </div>
      <div style={{marginTop: 34, fontFamily: SANS, fontWeight: 500, fontSize: 36, color: 'rgba(243,237,226,.8)', opacity: a(0.9)}}>108 Arjun Marg, DLF-1, Gurugram</div>
    </AbsoluteFill>
  );
};

export const Main: React.FC = () => {
  const f = useCurrentFrame();
  const t = f / 30;
  return (
    <AbsoluteFill style={{background: '#000'}}>
      <AbsoluteFill style={{transform: `scale(${camScale(t)})`, transformOrigin: '50% 34%'}}>
        <OffthreadVideo src={staticFile('base.mp4')} muted />
      </AbsoluteFill>
      {SHOTS.map((sh, i) => <Photo key={i} sh={sh} t={t} prev={SHOTS[i - 1]} next={SHOTS[i + 1]} />)}
      <Hook t={t} />
      <SignTitle t={t} />
      <Captions t={t} />
      <StandOut t={t} />
      <EndCard t={t} />
      {t < END && <Img src={staticFile('logo_circle.png')} style={{position: 'absolute', right: 40, top: 70, width: 118, opacity: 0.75}} />}
    </AbsoluteFill>
  );
};
