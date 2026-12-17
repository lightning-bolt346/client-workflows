import React from 'react';
import {AbsoluteFill, Img, OffthreadVideo, staticFile, useCurrentFrame, interpolate, Easing} from 'remotion';
import {loadFont as serif} from '@remotion/google-fonts/InstrumentSerif';
import {loadFont as sans} from '@remotion/google-fonts/InterTight';

const SERIF = serif('normal', {weights: ['400'], subsets: ['latin']}).fontFamily;
serif('italic', {weights: ['400'], subsets: ['latin']});
const SANS = sans('normal', {weights: ['500', '600', '700', '800'], subsets: ['latin']}).fontFamily;

export const DUR2 = 72.0;
const END = 67.15;
const C = {cream: '#F3EDE2', paper: '#EFE9DD', ink: '#121513', green: '#0B1F17', gold: '#C9A45C', goldHi: '#E4C887', mute: '#8E8A80'};
const eOut = Easing.bezier(0.16, 1, 0.3, 1);
const eIn = Easing.bezier(0.7, 0, 0.84, 0);
const iv = (t: number, a: number, b: number, x: number, y: number, e = eOut) =>
  interpolate(t, [a, b], [x, y], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: e});
const lin = (t: number, a: number, b: number, x: number, y: number) => iv(t, a, b, x, y, Easing.linear);

// ---------------- A-roll ----------------
// segment starts in the tight cut (from build/v2/cut.json)
const SEG = [0, 6.408, 9.037, 17.339, 23.166, 28.089, 30.562, 33.623, 36.825, 42.217, 45.85, 46.95, 58.199, 63.786];
const PUNCH = [8.42, 41.28, 55.16, 64.06]; // key-word snap push
const ARoll: React.FC<{t: number}> = ({t}) => {
  let i = 0;
  for (let k = 0; k < SEG.length; k++) if (t >= SEG[k]) i = k;
  const base = i % 2 === 0 ? 1.0 : 1.085; // alternate framing hides every jump cut
  const drift = (t - SEG[i]) * 0.006;
  let punch = 0;
  for (const p of PUNCH) punch += iv(t, p - 0.04, p + 0.16, 0, 0.045) * iv(t, p + 1.6, p + 2.2, 1, 0, Easing.inOut(Easing.quad));
  const sOut = iv(t, 65.9, 67.1, 0, 1); // dim behind the "stand out" line
  return (
    <AbsoluteFill style={{background: '#000'}}>
      <OffthreadVideo src={staticFile('base2.mp4')} muted style={{width: '100%', height: '100%', objectFit: 'cover', transform: `scale(${base + drift + punch})`, transformOrigin: '50% 34%', filter: `blur(${sOut * 6}px) brightness(${1 - sOut * 0.45})`}} />
      <AbsoluteFill style={{background: 'radial-gradient(ellipse 80% 70% at 50% 42%, rgba(0,0,0,0) 55%, rgba(0,0,0,.38) 100%)'}} />
      <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(0,0,0,0) 58%, rgba(0,0,0,.42) 100%)'}} />
    </AbsoluteFill>
  );
};

// ---------------- inserts ----------------
type Kind = 'hook' | 'photo' | 'obvious' | 'sign' | 'boundary' | 'recap';
type Ins = {k: Kind; s: number; e: number; src?: string; n?: number; title?: string; kb?: [number, number, number, number]; bw?: number};
// kb = [scaleFrom, scaleTo, yFrom%, yTo%]
const INS: Ins[] = [
  {k: 'hook', s: 0, e: 4.5, src: 'A1_skyline_construction.png'},
  {k: 'obvious', s: 9.1, e: 14.4},
  {k: 'sign', s: 17.22, e: 18.2, n: 1, title: 'Green belt & outer roads'},
  {k: 'photo', s: 18.2, e: 20.4, src: 'A2_green_belt.png', kb: [1.04, 1.13, 1, -1]},
  {k: 'photo', s: 20.4, e: 22.92, src: 'A3_approach_road.png', kb: [1.15, 1.05, 2, -1]},
  {k: 'boundary', s: 28.0, e: 30.66},
  {k: 'sign', s: 30.66, e: 31.4, n: 2, title: 'Stood the test of time'},
  {k: 'photo', s: 31.4, e: 33.52, src: 'A4_residential_tower.png', kb: [1.03, 1.12, 3, -2]},
  {k: 'photo', s: 33.52, e: 40.74, src: 'A5_basement_parking.png', kb: [1.16, 1.03, -3, 1]},
  {k: 'sign', s: 42.24, e: 43.08, n: 3, title: 'Landscaping & common areas'},
  {k: 'photo', s: 43.08, e: 45.98, src: 'A6_landscaped_courtyard.png', kb: [1.04, 1.13, 0, 0]},
  {k: 'sign', s: 45.98, e: 46.8, n: 4, title: 'Invisible infrastructure'},
  {k: 'photo', s: 46.8, e: 49.68, src: 'A7_sewage_treatment_plant.png', kb: [1.05, 1.13, 0, 1]},
  {k: 'photo', s: 49.68, e: 50.7, src: 'A8_waste_segregation.png', kb: [1.13, 1.06, 0, 0]},
  {k: 'photo', s: 50.7, e: 53.02, src: 'A9_pump_room.png', kb: [1.04, 1.12, 0, -1]},
  {k: 'photo', s: 57.68, e: 59.96, src: 'A10_luxury_brochure.png', kb: [1.02, 1.12, 1, 1], bw: 58.8},
  {k: 'recap', s: 59.96, e: 63.44},
];
export const SIGN_STARTS = INS.filter((x) => x.k === 'sign').map((x) => x.s);
const TR = 0.2; // blur dissolve (A-roll <-> insert)
const WH = 0.16; // whip (insert -> insert)

const edges = (x: Ins) => {
  const prev = INS.find((y) => Math.abs(y.e - x.s) < 0.02);
  const next = INS.find((y) => Math.abs(y.s - x.e) < 0.02);
  return {chainIn: !!prev, chainOut: !!next};
};

// photo with Ken Burns + scale-through whip / blur dissolve
const Photo: React.FC<{x: Ins; t: number; children?: React.ReactNode}> = ({x, t, children}) => {
  const {chainIn, chainOut} = edges(x);
  const p = lin(t, x.s, x.e, 0, 1);
  const kb = x.kb ?? [1.03, 1.1, 0, 0];
  let sc = kb[0] + (kb[1] - kb[0]) * p;
  const y = kb[2] + (kb[3] - kb[2]) * p;
  let blur = 0;
  if (chainIn) { sc *= iv(t, x.s, x.s + WH * 1.6, 1.22, 1); blur += iv(t, x.s, x.s + WH * 1.4, 22, 0); }
  else if (x.s > 0) blur += iv(t, x.s, x.s + TR, 16, 0);
  if (!chainOut) blur += iv(t, x.e, x.e + TR, 0, 16);
  const sat = x.bw ? iv(t, x.bw - 0.05, x.bw + 0.35, 0.95, 0.08) : 0.95;
  return (
    <AbsoluteFill style={{overflow: 'hidden', background: '#000'}}>
      <Img src={staticFile(x.src!)} style={{width: '100%', height: '100%', objectFit: 'cover', transform: `scale(${sc}) translateY(${y}%)`, filter: `blur(${blur}px) saturate(${sat}) contrast(1.04)`}} />
      <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(0,0,0,.40) 0%, rgba(0,0,0,0) 22%, rgba(0,0,0,0) 55%, rgba(0,0,0,.55) 100%)'}} />
      <AbsoluteFill style={{background: 'radial-gradient(ellipse 85% 75% at 50% 45%, rgba(0,0,0,0) 60%, rgba(0,0,0,.35) 100%)'}} />
      {children}
    </AbsoluteFill>
  );
};

// word that blurs in from grey (Metro caption behaviour)
const BlurWord: React.FC<{t: number; at: number; children: React.ReactNode; style?: React.CSSProperties}> = ({t, at, children, style}) => {
  const p = iv(t, at - 0.06, at + 0.14, 0, 1);
  return <span style={{display: 'inline-block', opacity: 0.15 + 0.85 * p, filter: `blur(${(1 - p) * 10}px)`, transform: `translateY(${(1 - p) * 10}px)`, ...style}}>{children}</span>;
};

// ---- HOOK: 250+ count over the skyline, swaps to 70+ developers ----
const Hook: React.FC<{t: number}> = ({t}) => {
  const n = Math.round(lin(t, 0.0, 1.15, 0, 250) ** 1);
  const swap = false;
  const n2 = Math.round(lin(t, 4.5, 5.2, 0, 70));
  const up = iv(t, 4.42, 4.62, 0, 1, eIn);
  const big = (v: string, o: number, dy: number) => (
    <div style={{position: 'absolute', top: 640 + dy, width: '100%', textAlign: 'center', opacity: o, fontFamily: SANS, fontWeight: 800, fontSize: 300, letterSpacing: -14, color: C.cream, lineHeight: 1, textShadow: '0 10px 60px rgba(0,0,0,.45)', fontVariantNumeric: 'tabular-nums'}}>{v}</div>
  );
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(5,12,9,.55) 0%, rgba(5,12,9,.15) 40%, rgba(5,12,9,.65) 100%)'}} />
      {!swap && big(`${n}+`, 1, -up * 120)}
      {swap && big(`${n2}+`, 1, iv(t, 4.5, 4.75, 120, 0))}
      <div style={{position: 'absolute', top: 960, width: '100%', textAlign: 'center', color: C.cream}}>
        {!swap ? (
          <>
            <div style={{fontFamily: SERIF, fontStyle: 'italic', fontSize: 86, lineHeight: 1.05, color: C.goldHi}}>
              <BlurWord t={t} at={2.32}>high-rise</BlurWord> <BlurWord t={t} at={2.88}>projects</BlurWord>
            </div>
            <div style={{fontFamily: SANS, fontWeight: 600, fontSize: 34, letterSpacing: 9, marginTop: 26, opacity: 0.9}}>
              <BlurWord t={t} at={1.72}>UNDER CONSTRUCTION</BlurWord> <BlurWord t={t} at={3.56}>· GURGAON</BlurWord>
            </div>
          </>
        ) : (
          <div style={{fontFamily: SERIF, fontStyle: 'italic', fontSize: 92, color: C.goldHi}}>
            <BlurWord t={t} at={5.5}>developers</BlurWord>
          </div>
        )}
      </div>
    </AbsoluteFill>
  );
};

// ---- the obvious checks -> subtle signs ----
const Chip: React.FC<{t: number; at: number; label: string; struck: number; solid?: boolean}> = ({t, at, label, struck, solid}) => {
  const p = iv(t, at - 0.04, at + 0.3, 0, 1);
  return (
    <div style={{display: 'flex', alignItems: 'center', gap: 22, padding: '22px 34px', borderRadius: 60, background: solid ? 'rgba(11,31,23,.92)' : 'rgba(243,237,226,.08)', border: solid ? '1.5px solid rgba(201,164,92,.75)' : '1.5px solid rgba(243,237,226,.28)', boxShadow: solid ? '0 12px 40px rgba(0,0,0,.45)' : 'none', opacity: p * (1 - struck * 0.55), transform: `translateY(${(1 - p) * 40}px) scale(${0.92 + 0.08 * p})`, position: 'relative'}}>
      <div style={{width: 44, height: 44, borderRadius: 22, background: C.gold, display: 'flex', alignItems: 'center', justifyContent: 'center', color: C.green, fontFamily: SANS, fontWeight: 800, fontSize: 28}}>✓</div>
      <div style={{fontFamily: SANS, fontWeight: 600, fontSize: 50, color: C.cream, letterSpacing: -1}}>{label}</div>
      <div style={{position: 'absolute', left: 24, right: 24, top: '50%', height: 3, background: C.cream, transform: `scaleX(${struck})`, transformOrigin: 'left'}} />
    </div>
  );
};
const Obvious: React.FC<{t: number}> = ({t}) => {
  const st = iv(t, 12.24, 12.6, 0, 1);
  const shift = iv(t, 12.3, 12.75, 0, -230);
  return (
    <AbsoluteFill style={{background: `radial-gradient(ellipse 90% 70% at 50% 40%, #143326 0%, ${C.green} 70%)`}}>
      <div style={{position: 'absolute', top: 560 + shift, width: '100%', display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 30}}>
        <div style={{fontFamily: SANS, fontWeight: 600, fontSize: 30, letterSpacing: 8, color: C.gold, opacity: iv(t, 9.15, 9.5, 0, 1) * (1 - st * 0.6), marginBottom: 20}}>THE OBVIOUS CHECKS</div>
        <Chip t={t} at={9.16} label="Financials" struck={st} />
        <Chip t={t} at={10.06} label="Past track record" struck={st} />
        <div style={{fontFamily: SANS, fontWeight: 500, fontSize: 34, color: C.cream, opacity: iv(t, 11.5, 11.8, 0, 0.7) * (1 - st)}}>all necessary.</div>
      </div>
      <div style={{position: 'absolute', top: 1060, width: '100%', textAlign: 'center', fontFamily: SERIF, fontStyle: 'italic', fontSize: 150, lineHeight: 1, color: C.goldHi, textShadow: '0 0 40px rgba(228,200,135,.35)'}}>
        <BlurWord t={t} at={12.62}>subtle</BlurWord> <BlurWord t={t} at={12.98}>signs.</BlurWord>
      </div>
      <div style={{position: 'absolute', top: 1250, width: '100%', textAlign: 'center', fontFamily: SANS, fontWeight: 600, fontSize: 44, color: C.cream}}>
        <BlurWord t={t} at={13.4}>that define</BlurWord> <BlurWord t={t} at={13.9}>top developers</BlurWord>
      </div>
    </AbsoluteFill>
  );
};

// ---- numbered sign card: paper, giant numeral, gold highlight block wipes in under the title ----
const Sign: React.FC<{x: Ins; t: number}> = ({x, t}) => {
  const a = x.s;
  const zoom = iv(t, a, a + 0.35, 1.25, 1) * lin(t, a, x.e, 1, 1.04);
  const blur = iv(t, a, a + 0.25, 14, 0);
  const block = iv(t, a + 0.05, a + 0.26, 0, 1);
  const txt = iv(t, a + 0.14, a + 0.3, 0, 1);
  return (
    <AbsoluteFill style={{background: C.paper, overflow: 'hidden'}}>
      <AbsoluteFill style={{background: 'radial-gradient(ellipse 80% 60% at 50% 45%, rgba(255,255,255,.6) 0%, rgba(0,0,0,.06) 100%)'}} />
      <div style={{position: 'absolute', inset: 0, transform: `scale(${zoom})`, filter: `blur(${blur}px)`}}>
        <div style={{position: 'absolute', top: 470, width: '100%', textAlign: 'center', fontFamily: SERIF, color: C.ink, lineHeight: 0.8}}>
          <span style={{fontStyle: 'italic', fontSize: 110, verticalAlign: 'top', position: 'relative', top: 40, marginRight: 10, color: C.gold}}>No.</span>
          <span style={{fontSize: 520, letterSpacing: -20}}>0{x.n}</span>
        </div>
        <div style={{position: 'absolute', top: 1010, left: 90, right: 90, display: 'flex', justifyContent: 'center'}}>
          <div style={{position: 'relative', padding: '18px 30px'}}>
            <div style={{position: 'absolute', inset: 0, background: C.gold, transform: `scaleX(${block})`, transformOrigin: 'left', borderRadius: 4}} />
            <div style={{position: 'relative', fontFamily: SANS, fontWeight: 700, fontSize: 56, letterSpacing: -1.5, color: C.ink, textAlign: 'center', opacity: txt, lineHeight: 1.1}}>{x.title}</div>
          </div>
        </div>
      </div>
    </AbsoluteFill>
  );
};

// ---- beyond the project boundary diagram ----
const BICONS = [
  {x: -175, y: 60, label: 'Green belt', svg: <><path d="M24 44V30" /><path d="M24 6c-7 0-12 6-12 12 0 5 4 9 9 9h6c5 0 9-4 9-9 0-6-5-12-12-12z" /><path d="M16 44h16" /></>},
  {x: 695, y: 60, label: 'Street lights', svg: <><path d="M16 44V10a4 4 0 0 1 4-4h10" /><path d="M30 6l6 6H24z" /><path d="M30 16v3" /><path d="M10 44h12" /></>},
  {x: -175, y: 330, label: 'Approach road', svg: <><path d="M18 4L10 44" /><path d="M30 4l8 40" /><path d="M24 8v6M24 20v6M24 32v6" /></>},
  {x: 695, y: 330, label: 'Revenue road', svg: <><path d="M4 18h40M4 34h40" /><path d="M8 26h6M20 26h8M34 26h6" /></>},
];

const Boundary: React.FC<{x: Ins; t: number}> = ({x, t}) => {
  const a = x.s;
  const draw = iv(t, a + 0.15, a + 0.9, 0, 1);
  const ring = iv(t, 28.66, 29.5, 0, 1);
  const per = 4 * 520;
  return (
    <AbsoluteFill style={{overflow: 'hidden'}}>
      <Img src={staticFile('A2_green_belt.png')} style={{width: '100%', height: '100%', objectFit: 'cover', transform: `scale(${lin(t, a, x.e, 1.1, 1.18)})`, filter: `blur(${iv(t, a, a + TR, 16, 7)}px) brightness(.42) saturate(.7)`}} />
      <AbsoluteFill style={{display: 'flex', alignItems: 'center', justifyContent: 'center', top: -220}}>
        <div style={{position: 'relative', width: 520, height: 520}}>
          <div style={{position: 'absolute', inset: -215 * ring, borderRadius: 40 + 90 * ring, border: `3px solid rgba(201,164,92,${0.9 * ring})`, background: `rgba(201,164,92,${0.10 * ring})`, boxShadow: `0 0 ${60 * ring}px rgba(201,164,92,.35)`}} />
          <svg width={520} height={520} style={{position: 'absolute', inset: 0}}>
            <rect x={3} y={3} width={514} height={514} rx={18} fill="rgba(243,237,226,.07)" stroke={C.cream} strokeWidth={4} strokeDasharray="22 14" strokeDashoffset={0} style={{strokeDasharray: `${per * draw} ${per}`}} />
          </svg>
          <div style={{position: 'absolute', inset: 0, display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: SANS, fontWeight: 700, fontSize: 38, letterSpacing: 8, color: C.cream, opacity: iv(t, a + 0.5, a + 0.8, 0, 1)}}>PROJECT</div>
          <div style={{position: 'absolute', top: -215 * ring - 80, width: '100%', textAlign: 'center', fontFamily: SERIF, fontStyle: 'italic', fontSize: 64, color: C.goldHi, opacity: iv(t, 28.8, 29.2, 0, 1)}}>beyond the boundary</div>
          {BICONS.map((ic, k) => {
            const at = 28.95 + k * 0.12;
            const p = iv(t, at, at + 0.35, 0, 1, Easing.bezier(0.34, 1.56, 0.64, 1));
            return (
              <div key={k} style={{position: 'absolute', left: ic.x, top: ic.y, width: 210, marginLeft: -105, textAlign: 'center', opacity: Math.min(1, p * 1.5), transform: `scale(${0.4 + 0.6 * p})`}}>
                <svg width={120} height={120} viewBox="0 0 48 48" fill="none" stroke={C.goldHi} strokeWidth={2.4} strokeLinecap="round" strokeLinejoin="round" style={{display: 'block', margin: '0 auto', filter: 'drop-shadow(0 4px 14px rgba(0,0,0,.5))'}}>{ic.svg}</svg>
                <div style={{fontFamily: SANS, fontWeight: 600, fontSize: 32, color: C.cream, marginTop: 8, textShadow: '0 2px 10px rgba(0,0,0,.7)'}}>{ic.label}</div>
              </div>
            );
          })}
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// ---- recap checklist: what the brochure won't show ----
const RECAP = ['Green belt & roads', 'Old projects, aged well', 'Landscaping & common areas', 'Invisible infrastructure'];
const Recap: React.FC<{x: Ins; t: number}> = ({x, t}) => {
  const a = x.s;
  return (
    <AbsoluteFill style={{background: C.paper}}>
      <div style={{position: 'absolute', top: 400, left: 110, right: 110, transform: `scale(${iv(t, a, a + 0.3, 1.12, 1)})`, filter: `blur(${iv(t, a, a + 0.22, 12, 0)}px)`}}>
        <div style={{fontFamily: SANS, fontWeight: 600, fontSize: 30, letterSpacing: 8, color: C.mute}}>NOT IN ANY BROCHURE</div>
        <div style={{height: 2, background: 'rgba(18,21,19,.15)', margin: '28px 0 16px'}} />
        {RECAP.map((r, i) => {
          const at = a + 0.25 + i * 0.28;
          const p = iv(t, at, at + 0.3, 0, 1);
          const tick = iv(t, at + 0.12, at + 0.32, 0, 1);
          return (
            <div key={r} style={{display: 'flex', alignItems: 'center', gap: 30, padding: '30px 0', borderBottom: '2px solid rgba(18,21,19,.10)', opacity: p, transform: `translateX(${(1 - p) * -40}px)`}}>
              <div style={{fontFamily: SERIF, fontSize: 64, color: C.gold, width: 90}}>0{i + 1}</div>
              <div style={{flex: 1, fontFamily: SANS, fontWeight: 600, fontSize: 50, color: C.ink, letterSpacing: -1}}>{r}</div>
              <div style={{width: 56, height: 56, borderRadius: 28, background: C.green, color: C.goldHi, display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: 32, fontWeight: 800, fontFamily: SANS, transform: `scale(${tick})`}}>✓</div>
            </div>
          );
        })}
        <div style={{marginTop: 80, textAlign: 'center', fontFamily: SERIF, fontStyle: 'italic', fontSize: 104, lineHeight: 1.05, color: C.ink}}>
          <BlurWord t={t} at={62.06}>standards</BlurWord> <BlurWord t={t} at={62.42} style={{color: C.gold}}>&amp;</BlurWord> <BlurWord t={t} at={62.76}>mindset.</BlurWord>
        </div>
      </div>
    </AbsoluteFill>
  );
};

// chips over the basement photo
const Basement: React.FC<{t: number}> = ({t}) => (
  <>
  <AbsoluteFill style={{opacity: iv(t, 36.7, 37.1, 0, 1), background: 'radial-gradient(ellipse 70% 32% at 50% 42%, rgba(5,12,9,.55) 0%, rgba(5,12,9,0) 100%)'}} />
  <AbsoluteFill style={{opacity: iv(t, 36.7, 37.1, 0, 0.35), backgroundImage: 'radial-gradient(rgba(0,0,0,.9) 1.4px, transparent 1.8px)', backgroundSize: '9px 9px', maskImage: 'radial-gradient(ellipse 70% 32% at 50% 42%, #000 30%, transparent 100%)', WebkitMaskImage: 'radial-gradient(ellipse 70% 32% at 50% 42%, #000 30%, transparent 100%)'}} />
  <div style={{position: 'absolute', top: 690, width: '100%', display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 22}}>
    {[['Maintenance', 37.0], ['Ventilation', 38.04], ['Seepage', 38.88]].map(([l, at]) => (
      <Chip key={l as string} t={t} at={at as number} label={l as string} struck={0} solid />
    ))}
  </div>
  </>
);

// small persistent sign pill on the photos of each sign
const PILLS: [number, number, string][] = [[18.2, 22.92, '01 · Green belt & roads'], [31.4, 40.74, '02 · Stood the test of time'], [43.08, 45.98, '03 · Common areas'], [46.8, 53.02, '04 · Invisible infrastructure']];
const Pill: React.FC<{t: number}> = ({t}) => {
  const p = PILLS.find(([s, e]) => t >= s && t < e + TR);
  if (!p) return null;
  const o = Math.min(iv(t, p[0] + 0.1, p[0] + 0.35, 0, 1), iv(t, p[1] - 0.1, p[1] + 0.1, 1, 0));
  return (
    <div style={{position: 'absolute', top: 92, left: 56, opacity: o, transform: `translateY(${(1 - o) * -16}px)`, padding: '14px 26px', borderRadius: 40, background: 'rgba(11,31,23,.72)', border: '1.5px solid rgba(201,164,92,.6)', fontFamily: SANS, fontWeight: 600, fontSize: 30, color: C.cream, letterSpacing: 0.5}}>
      {p[2]}
    </div>
  );
};

const Insert: React.FC<{x: Ins; t: number}> = ({x, t}) => {
  const {chainOut} = edges(x);
  if (t < x.s - 0.001 || t > x.e + (chainOut ? WH : TR)) return null;
  const outO = chainOut ? 1 : iv(t, x.e, x.e + TR, 1, 0);
  const inO = x.s === 0 || edges(x).chainIn ? 1 : iv(t, x.s, x.s + TR, 0, 1);
  let body: React.ReactNode = null;
  if (x.k === 'hook') body = <Photo x={{...x, kb: [1.22, 1.06, 2, -1]}} t={t}><Hook t={t} /></Photo>;
  else if (x.k === 'photo') body = <Photo x={x} t={t}>{x.src!.startsWith('A5') && <Basement t={t} />}</Photo>;
  else if (x.k === 'obvious') body = <Obvious t={t} />;
  else if (x.k === 'sign') body = <Sign x={x} t={t} />;
  else if (x.k === 'boundary') body = <Boundary x={x} t={t} />;
  else if (x.k === 'recap') body = <Recap x={x} t={t} />;
  // outgoing whip: blur + push into next shot
  const whipOut = chainOut ? iv(t, x.e - 0.05, x.e + WH, 0, 1, eIn) : 0;
  return (
    <AbsoluteFill style={{opacity: inO * outO * (1 - whipOut), transform: `scale(${1 + whipOut * 0.18})`, filter: `blur(${whipOut * 20}px)`}}>{body}</AbsoluteFill>
  );
};

// ---------------- captions ----------------
// [text, start, gold?] ; '|' starts a new group
type W = [string, number, boolean?];
const CAP: (W | '|')[] = [
  ['But', 6.38], ['how', 6.56], ['do', 6.84], ['you', 7.1], ['know', 7.42], '|',
  ['which', 7.6], ['builders', 7.76], ['are', 8.3], ['better?', 8.42, true], '|',
  ['define', 14.5], ['top', 14.8], ['developers.', 14.96, true], '|',
  ['The', 18.24], ['builder', 18.4], ['is', 18.66], ['maintaining', 18.84], '|',
  ['the', 19.34], ['green', 19.56, true], ['belt,', 19.78, true], '|',
  ['approach', 20.4], ['roads', 20.82], '|', ['and', 21.14], ['revenue', 21.38], ['roads', 21.74], '|',
  ['around', 22.12], ['the', 22.42], ['project.', 22.6], '|',
  ["It's", 22.92], ['a', 23.3], ['very', 23.38], ['subtle', 23.4, true], ['sign', 23.88], '|',
  ['that', 24.18], ['tells', 24.38], ['you', 24.5], '|', ['the', 24.64], ['builder', 25.1], '|',
  ['thinks', 25.58], ["it's", 25.78], ['a', 26.12], '|', ['perfect', 26.54, true], ['experience', 27.0], '|',
  ['And', 28.02], ['that', 28.24], ['too', 28.46], '|',
  ['the', 31.4], ['old', 31.58], ['projects', 31.8], '|', ['have', 32.2], ['stood', 32.38], '|',
  ['the', 32.68], ['test', 32.86], ['of', 33.0], ['time.', 33.15, true], '|',
  ['The', 33.52], ['basement', 34.12, true], '|', ['tells', 35.3], ['a', 35.56], ['different', 35.7], ['story.', 35.82], '|',
  ['in', 39.46], ['the', 39.6], ['right', 39.8], ['order,', 39.94, true], '|',
  ["that's", 40.74], ['a', 41.18], ['huge', 41.28, true], ['plus.', 41.46], '|',
  ['the', 43.08], ['landscaping,', 43.32, true], '|', ['the', 44.1], ['common', 44.14], ['areas', 44.42], '|',
  ['still', 44.96], ['maintained', 45.14], ['well.', 45.5], '|',
  ['the', 46.8], ['invisible', 46.9, true], ['infrastructure', 47.44], '|',
  ['like', 48.2], ['sewage', 48.5], ['disposal,', 48.96], '|', ['waste', 49.68], ['management', 49.94], '|',
  ['and', 50.44], ['water', 50.7], ['systems', 51.02], '|',
  ['all', 51.5], ['in', 52.0], ['working', 52.22], ['condition', 52.54], '|',
  ['and', 53.02], ['maintained', 53.4], ['well.', 54.18], '|',
  ['And', 54.86], ['residents', 55.16, true], '|', ['praise', 55.7], ['this', 56.2], ['thing.', 56.5], '|',
  ['These', 57.68], ['things', 57.98], '|', ['are', 58.3], ['not', 58.4], ['in', 58.46], '|', ['sales', 58.5], ['brochures.', 58.8, true], '|',
  ['And', 63.44], ['this', 63.58], ['is', 63.84], ['the', 63.92], ['mindset', 64.06, true], '|',
  ['that', 64.22], ['makes', 65.16], ['the', 65.54], ['developer', 65.74], '|',
];
const GROUPS: W[][] = [];
{
  let cur: W[] = [];
  for (const w of CAP) {
    if (w === '|') { if (cur.length) GROUPS.push(cur); cur = []; } else cur.push(w);
  }
  if (cur.length) GROUPS.push(cur);
}
const NO_CAP = INS.filter((x) => x.k !== 'photo' && x.k !== 'boundary');
const Captions: React.FC<{t: number}> = ({t}) => {
  if (NO_CAP.some((x) => t >= x.s && t < x.e) || t >= 66.0) return null;
  const gi = GROUPS.findIndex((g, i) => {
    const s = g[0][1] - 0.08;
    const nx = GROUPS[i + 1] ? GROUPS[i + 1][0][1] - 0.08 : 999;
    const e = Math.min(nx, g[g.length - 1][1] + 1.3);
    return t >= s && t < e;
  });
  if (gi < 0) return null;
  const g = GROUPS[gi];
  const nx = GROUPS[gi + 1] ? GROUPS[gi + 1][0][1] - 0.08 : 999;
  const e = Math.min(nx, g[g.length - 1][1] + 1.3);
  const out = iv(t, e - 0.1, e, 1, 0);
  return (
    <div style={{position: 'absolute', top: 1330, left: 70, right: 70, textAlign: 'center', opacity: out, filter: `blur(${(1 - out) * 6}px)`}}>
      {g.map(([w, at, gold], i) => (
        <React.Fragment key={i}>
          <BlurWord t={t} at={at} style={gold ? {fontFamily: SERIF, fontStyle: 'italic', fontWeight: 400, fontSize: 92, color: C.goldHi, letterSpacing: 0} : {}}>{w}</BlurWord>{' '}
        </React.Fragment>
      ))}
    </div>
  );
};

// ---- 70+ developers over the A-roll, in the caption zone ----
const Seventy: React.FC<{t: number}> = ({t}) => {
  if (t < 4.5 || t > 6.45) return null;
  const n = Math.round(lin(t, 4.55, 5.25, 0, 70));
  const o = iv(t, 6.2, 6.38, 1, 0);
  const p = iv(t, 4.5, 4.8, 0, 1);
  return (
    <div style={{position: 'absolute', top: 1200, width: '100%', textAlign: 'center', opacity: o * p, transform: `translateY(${(1 - p) * 50}px)`, filter: `blur(${(1 - p) * 8}px)`}}>
      <div style={{fontFamily: SANS, fontWeight: 800, fontSize: 190, letterSpacing: -9, lineHeight: 1, color: C.cream, textShadow: '0 8px 40px rgba(0,0,0,.55)', fontVariantNumeric: 'tabular-nums'}}>{n}+</div>
      <div style={{fontFamily: SERIF, fontStyle: 'italic', fontSize: 84, color: C.goldHi, marginTop: -4, textShadow: '0 3px 24px rgba(0,0,0,.6)'}}><BlurWord t={t} at={5.5}>developers</BlurWord></div>
    </div>
  );
};

// ---- "stand out." hero line ----
const StandOut: React.FC<{t: number}> = ({t}) => {
  if (t < 66.0 || t > END + 0.3) return null;
  const o = iv(t, END - 0.05, END + 0.25, 1, 0);
  return (
    <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center', opacity: o}}>
      <div style={{fontFamily: SERIF, fontStyle: 'italic', fontSize: 210, color: C.cream, textShadow: '0 0 50px rgba(228,200,135,.55), 0 0 120px rgba(228,200,135,.25)', marginTop: 260}}>
        <BlurWord t={t} at={66.12}>stand</BlurWord> <BlurWord t={t} at={66.5} style={{color: C.goldHi}}>out.</BlurWord>
      </div>
    </AbsoluteFill>
  );
};

// ---- end card: logo, poster, number ----
const EndCard: React.FC<{t: number}> = ({t}) => {
  if (t < END) return null;
  const a = END;
  const bg = iv(t, a, a + 0.3, 0, 1);
  const lg = iv(t, a + 0.15, a + 0.6, 0, 1);
  const ps = iv(t, a + 0.35, a + 0.95, 0, 1);
  const ph = iv(t, a + 0.85, a + 1.3, 0, 1);
  const ad = iv(t, a + 1.1, a + 1.5, 0, 1);
  return (
    <AbsoluteFill style={{opacity: bg, background: `radial-gradient(ellipse 90% 65% at 50% 45%, #163a2b 0%, ${C.green} 72%)`, alignItems: 'center'}}>
      <Img src={staticFile('logo_cream.png')} style={{position: 'absolute', top: 210, width: 360, opacity: lg, transform: `translateY(${(1 - lg) * 30}px)`}} />
      <div style={{position: 'absolute', top: 590, width: 920, opacity: ps, transform: `translateY(${(1 - ps) * 60}px) scale(${0.96 + 0.04 * ps})`, borderRadius: 18, overflow: 'hidden', boxShadow: '0 40px 90px rgba(0,0,0,.5)', border: `2px solid ${C.gold}`}}>
        <Img src={staticFile('poster.png')} style={{width: '100%', display: 'block'}} />
      </div>
      <div style={{position: 'absolute', top: 1310, opacity: ph, transform: `translateY(${(1 - ph) * 30}px)`, display: 'flex', alignItems: 'center', gap: 22, padding: '26px 52px', borderRadius: 70, background: C.gold, color: C.green, fontFamily: SANS, fontWeight: 800, fontSize: 64, letterSpacing: 1}}>
        +91 70110 56517
      </div>
      <div style={{position: 'absolute', top: 1470, opacity: ad, fontFamily: SANS, fontWeight: 500, fontSize: 34, color: C.cream, letterSpacing: 2}}>108 Arjun Marg, DLF-1, Gurugram</div>
    </AbsoluteFill>
  );
};

// white flash on sign entries + hook swap (2 frames)
const FLASHES = [...SIGN_STARTS, 4.5, 59.96];
const Flash: React.FC<{t: number}> = ({t}) => {
  const f = FLASHES.find((s) => t >= s - 0.001 && t < s + 0.1);
  if (f === undefined) return null;
  return <AbsoluteFill style={{background: '#fff', opacity: lin(t, f, f + 0.1, 0.85, 0)}} />;
};

export const V2: React.FC = () => {
  const t = useCurrentFrame() / 30;
  return (
    <AbsoluteFill style={{background: '#000', fontFamily: SANS, fontWeight: 600, fontSize: 64, color: '#fff', letterSpacing: -1.2, lineHeight: 1.15}}>
      <ARoll t={t} />
      {INS.map((x, i) => <Insert key={i} x={x} t={t} />)}
      <Pill t={t} />
      <Seventy t={t} />
      <div style={{textShadow: '0 3px 24px rgba(0,0,0,.55)'}}><Captions t={t} /></div>
      <StandOut t={t} />
      <EndCard t={t} />
      {t < END && <Img src={staticFile('logo_circle.png')} style={{position: 'absolute', right: 40, top: 70, width: 118, opacity: 0.75}} />}
      <Flash t={t} />
    </AbsoluteFill>
  );
};
