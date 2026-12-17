import React from 'react';
import {AbsoluteFill, OffthreadVideo, Video, Audio, Sequence, staticFile, useCurrentFrame, useVideoConfig, interpolate, Easing, random} from 'remotion';
import {loadFont as anton} from '@remotion/google-fonts/Anton';
import {loadFont as mont} from '@remotion/google-fonts/Montserrat';
import {loadFont as play} from '@remotion/google-fonts/PlayfairDisplay';

export const ANTON = anton('normal', {weights: ['400'], subsets: ['latin']}).fontFamily;
export const MONT = mont('normal', {weights: ['500', '600', '700', '800'], subsets: ['latin']}).fontFamily;
export const SERIF = play('italic', {weights: ['500', '700'], subsets: ['latin']}).fontFamily;

export const HOOK_DUR = 21.4;
export const C = {white: '#F4F1EA', gold: '#D9B45A', goldHi: '#EBCB7A', ink: '#0B0C0E', plate: '#101215', doom: '#5E8C3A', paper: '#E8E1D0', paperInk: '#1A1813', red: '#9E2B25'};
export const eOut = Easing.bezier(0.16, 1, 0.3, 1);
export const eIn = Easing.bezier(0.7, 0, 0.84, 0);
export const iv = (t: number, a: number, b: number, x: number, y: number, e = eOut) =>
  interpolate(t, [a, b], [x, y], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: e});
export const lin = (t: number, a: number, b: number, x: number, y: number) => iv(t, a, b, x, y, Easing.linear);
export const win = (t: number, s: number, e: number) => t >= s && t < e;

// grade presets (CSS filter): footage cold + desaturated, face natural
export const GRADE_FOOT = 'contrast(1.08) saturate(0.78) brightness(0.96)';
export const GRADE_FACE = 'contrast(1.05) saturate(0.92)';

export const Grain: React.FC<{o?: number}> = ({o = 0.05}) => {
  const f = useCurrentFrame();
  return <AbsoluteFill style={{opacity: o, mixBlendMode: 'overlay', backgroundImage: `url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='300' height='300'><filter id='n'><feTurbulence type='fractalNoise' baseFrequency='0.9' numOctaves='2' seed='${f % 12}'/></filter><rect width='100%' height='100%' filter='url(%23n)'/></svg>")`}} />;
};
export const Vignette: React.FC<{k?: number}> = ({k = 0.55}) => (
  <AbsoluteFill style={{background: `radial-gradient(ellipse 75% 70% at 50% 45%, rgba(0,0,0,0) 50%, rgba(0,0,0,${k}) 100%)`}} />
);

// ---------- footage shot: frame-locked, own Ken Burns, cover-cropped ----------
const Shot: React.FC<{src: string; s: number; e: number; t: number; kb?: [number, number]; pos?: string; style?: React.CSSProperties}> = ({src, s, e, t, kb = [1.04, 1.12], pos = '50% 40%', style}) => {
  if (!win(t, s, e)) return null;
  const sc = lin(t, s, e, kb[0], kb[1]);
  return (
    <Sequence from={Math.round(s * 30)} durationInFrames={Math.round((e - s) * 30)} layout="none">
      <AbsoluteFill style={{overflow: 'hidden', ...style}}>
        <OffthreadVideo src={staticFile(src)} muted style={{width: '100%', height: '100%', objectFit: 'cover', objectPosition: pos, transform: `scale(${sc})`, filter: GRADE_FOOT}} />
      </AbsoluteFill>
    </Sequence>
  );
};

// ---------- kinetic word (blur-in, tracking settle) ----------
export const KWord: React.FC<{t: number; at: number; children: string; size: number; color?: string; serif?: boolean}> = ({t, at, children, size, color = C.white, serif}) => {
  const p = iv(t, at - 0.05, at + 0.22, 0, 1);
  return (
    <span style={{display: 'inline-block', marginRight: size * 0.22, opacity: p, filter: `blur(${(1 - p) * 10}px)`, transform: `translateY(${(1 - p) * 18}px) scale(${1.12 - 0.12 * p})`,
      fontFamily: serif ? SERIF : ANTON, fontStyle: serif ? 'italic' : 'normal', fontSize: size, color, letterSpacing: serif ? 0 : `${(1 - p) * 0.25 * size * 0.1 + 0.01 * size}px`, textTransform: serif ? 'none' : 'uppercase', lineHeight: 1}}>{children}</span>
  );
};

// ---------- micro label (universe tag) docked bottom-left of a shot ----------
export const Tag: React.FC<{t: number; s: number; e: number; top: string; main: string; accent?: string}> = ({t, s, e, top, main, accent = C.gold}) => {
  if (!win(t, s, e)) return null;
  const p = iv(t, s + 0.05, s + 0.4, 0, 1);
  const q = iv(t, e - 0.18, e - 0.04, 1, 0, eIn); // ends 1 frame before its shot cuts
  const bar = iv(t, s, s + 0.28, 0, 1);
  return (
    <div style={{position: 'absolute', left: 96, bottom: 110, opacity: p * q}}>
      <div style={{height: 3, width: 220 * bar, background: accent, marginBottom: 14}} />
      <div style={{fontFamily: MONT, fontWeight: 600, fontSize: 22, letterSpacing: 7, color: accent, textTransform: 'uppercase', transform: `translateY(${(1 - p) * 10}px)`}}>{top}</div>
      <div style={{fontFamily: ANTON, fontSize: 76, color: C.white, textTransform: 'uppercase', letterSpacing: 1, transform: `translateY(${(1 - p) * 16}px)`, filter: `blur(${(1 - p) * 8}px)`}}>{main}</div>
    </div>
  );
};

// ---------- RGB-split glitch, 6 frames, only on reality switches ----------
export const Glitch: React.FC<{t: number; at: number; children: React.ReactNode}> = ({t, at, children}) => {
  const g = t >= at && t < at + 0.2 ? 1 - (t - at) / 0.2 : 0;
  const f = Math.floor(t * 30);
  const dx = g * 26 * (random(`gx${f}`) - 0.5) * 2;
  const slice = g > 0 ? Math.floor(random(`gs${f}`) * 900) : 0;
  return (
    <AbsoluteFill>
      <AbsoluteFill>{children}</AbsoluteFill>
      {g > 0 && <>
        <AbsoluteFill style={{transform: `translateX(${dx}px)`, mixBlendMode: 'screen', opacity: 0.55, filter: 'sepia(1) saturate(6) hue-rotate(-50deg)'}}>{children}</AbsoluteFill>
        <AbsoluteFill style={{transform: `translateX(${-dx}px)`, mixBlendMode: 'screen', opacity: 0.55, filter: 'sepia(1) saturate(6) hue-rotate(170deg)'}}>{children}</AbsoluteFill>
        <div style={{position: 'absolute', left: 0, right: 0, top: slice, height: 60 + 80 * random(`gh${f}`), background: 'rgba(255,255,255,0.06)', transform: `translateX(${dx * 2}px)`}} />
      </>}
    </AbsoluteFill>
  );
};

// ---------- face A-roll with the house zoom rhythm ----------
const Face: React.FC<{t: number}> = ({t}) => {
  // wide -> slow push from 9.3 s (2 s) -> hold
  const z = 1 + iv(t, 9.3, 11.3, 0, 0.16, Easing.inOut(Easing.cubic));
  return (
    <AbsoluteFill style={{overflow: 'hidden', background: '#000'}}>
      <OffthreadVideo src={staticFile('face_hook.mov')} muted style={{width: '100%', height: '100%', objectFit: 'cover', transform: `scale(${z})`, transformOrigin: '50% 30%', filter: GRADE_FACE}} />
    </AbsoluteFill>
  );
};

// ---------- 1993 case-file clipping (left third, off the face) ----------
const Clipping: React.FC<{t: number; s: number; e: number}> = ({t, s, e}) => {
  if (!win(t, s, e)) return null;
  const p = iv(t, s, s + 0.45, 0, 1);
  const q = iv(t, e - 0.25, e, 1, 0, eIn);
  const stamp = iv(t, s + 0.75, s + 0.9, 0, 1, Easing.bezier(0.34, 1.56, 0.64, 1));
  const drift = lin(t, s, e, 0, -14);
  return (
    <div style={{position: 'absolute', left: 120, top: 210, width: 560, opacity: q, transform: `translateY(${(1 - p) * 60 + drift}px) rotate(${-3 + (1 - p) * -4}deg)`, filter: `blur(${(1 - p) * 8}px)`}}>
      <div style={{background: C.paper, padding: '34px 36px 40px', boxShadow: '0 30px 80px rgba(0,0,0,.6)', position: 'relative',
        backgroundImage: 'radial-gradient(ellipse at 30% 20%, rgba(255,255,255,.35), rgba(0,0,0,.08) 70%)'}}>
        <div style={{fontFamily: MONT, fontWeight: 700, fontSize: 15, letterSpacing: 5, color: '#5a554a', borderBottom: '2px solid #2a2720', paddingBottom: 10}}>THE FINANCIAL REVIEW · 1993</div>
        <div style={{fontFamily: ANTON, fontSize: 82, lineHeight: 0.95, color: C.paperInk, marginTop: 18, textTransform: 'uppercase'}}>Marvel on<br />the brink</div>
        <div style={{fontFamily: SERIF, fontSize: 28, color: '#3b372e', marginTop: 14}}>Comic giant heads toward bankruptcy</div>
        <div style={{display: 'flex', gap: 8, marginTop: 20}}>{[0, 1, 2, 3].map((i) => <div key={i} style={{height: 8, flex: 1, background: '#cfc6b0'}} />)}</div>
        <div style={{position: 'absolute', right: -30, bottom: -36, transform: `rotate(-12deg) scale(${2.2 - 1.2 * stamp})`, opacity: stamp, border: `5px solid ${C.red}`, color: C.red, fontFamily: ANTON, fontSize: 52, padding: '2px 18px', letterSpacing: 3}}>1993</div>
      </div>
      <div style={{fontFamily: MONT, fontSize: 13, letterSpacing: 3, color: 'rgba(244,241,234,.45)', marginTop: 16}}>ILLUSTRATIVE RECREATION</div>
    </div>
  );
};

// ---------- "who got sold" chips (left third) ----------
const Chips: React.FC<{t: number; s: number; e: number}> = ({t, s, e}) => {
  if (!win(t, s, e)) return null;
  const q = iv(t, e - 0.2, e, 1, 0, eIn);
  const items: [string, number][] = [['X-MEN', s], ['FANTASTIC FOUR', s + 0.9]];
  return (
    <div style={{position: 'absolute', left: 110, top: 380, opacity: q}}>
      <div style={{fontFamily: MONT, fontWeight: 600, fontSize: 20, letterSpacing: 7, color: C.gold, marginBottom: 18, opacity: iv(t, s - 0.3, s, 0, 1)}}>FILM RIGHTS ON SALE</div>
      {items.map(([w, at]) => {
        const p = iv(t, at, at + 0.34, 0, 1);
        const blk = iv(t, at - 0.06, at + 0.16, 0, 1);
        return (
          <div key={w} style={{position: 'relative', marginBottom: 16, height: 92, opacity: p > 0 || blk > 0 ? 1 : 0}}>
            <div style={{position: 'absolute', inset: 0, width: 520, background: C.plate, border: `1.5px solid ${C.gold}`, transformOrigin: 'left', transform: `scaleX(${blk})`}} />
            <div style={{position: 'relative', fontFamily: ANTON, fontSize: 64, color: C.white, padding: '8px 28px', opacity: p, filter: `blur(${(1 - p) * 8}px)`}}>{w}</div>
          </div>
        );
      })}
    </div>
  );
};

// ---------- $2.6 MILLION evidence plate (full screen) ----------
const Money: React.FC<{t: number; s: number; e: number; land: number; fox: number}> = ({t, s, e, land, fox}) => {
  if (!win(t, s, e)) return null;
  const inP = iv(t, s, s + 0.3, 0, 1);
  const v = lin(t, s + 0.1, land, 0, 2.6);
  const landed = t >= land;
  const punch = landed ? 1 + 0.06 * iv(t, land, land + 0.08, 1, 0) : 1;
  const st = iv(t, fox, fox + 0.14, 0, 1, Easing.bezier(0.34, 1.56, 0.64, 1));
  return (
    <AbsoluteFill style={{background: C.ink, opacity: inP}}>
      <AbsoluteFill style={{overflow: 'hidden', opacity: 0.22}}>
        <OffthreadVideo src={staticFile('s_xavier.mp4')} muted style={{width: '100%', height: '100%', objectFit: 'cover', filter: 'grayscale(1) blur(6px)', transform: `scale(${lin(t, s, e, 1.1, 1.2)})`}} />
      </AbsoluteFill>
      <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(11,12,14,.6), rgba(11,12,14,.92))'}} />
      <div style={{position: 'absolute', left: 0, right: 0, top: 250, textAlign: 'center', fontFamily: MONT, fontWeight: 600, fontSize: 24, letterSpacing: 10, color: C.gold}}>1993 · THE DEAL (REPORTED)</div>
      <div style={{position: 'absolute', left: 0, right: 0, top: 320, textAlign: 'center', fontFamily: ANTON, fontSize: 300, lineHeight: 1, color: C.white, letterSpacing: -6, fontVariantNumeric: 'tabular-nums', transform: `scale(${punch})`}}>
        ${v.toFixed(1)}<span style={{fontSize: 150, color: C.gold, marginLeft: 26}}>MILLION</span>
      </div>
      <div style={{position: 'absolute', left: 0, right: 0, top: 690, textAlign: 'center', fontFamily: SERIF, fontSize: 44, color: 'rgba(244,241,234,.82)', opacity: iv(t, land, land + 0.3, 0, 1)}}>
        for the film rights of Marvel&apos;s biggest heroes
      </div>
      <div style={{position: 'absolute', left: '50%', top: 790, transform: `translateX(-50%) rotate(-4deg) scale(${2 - st})`, opacity: st, border: `5px solid ${C.red}`, color: C.red, fontFamily: ANTON, fontSize: 58, padding: '4px 26px', letterSpacing: 4, background: 'rgba(158,43,37,.08)'}}>SOLD · 20TH CENTURY FOX</div>
      <Grain o={0.07} />
    </AbsoluteFill>
  );
};

// =====================================================================
// Option A ("doom"): cold open on Doom.   Option B ("black"): brief-literal black + type.
export const Hook: React.FC<{variant: 'doom' | 'black'; silent?: boolean; noFace?: boolean}> = ({variant, silent, noFace}) => {
  const f = useCurrentFrame();
  const t = f / 30;
  // word times on the A-cut (from 02_research/01.words.json, A-cut offset)
  const W = {ek: 0.0, serious: 0.4, problem: 0.84, hai: 1.22, xmen: 1.68, avengers: 3.42, to: 4.78, kaise: 6.12, gaye: 6.54, jawab: 7.24, y1993: 7.74, marvel: 9.28, bankrupt: 9.96, aur: 11.44, xm2: 14.38, ff: 15.28, sirf: 16.8, m26: 17.52, million: 18.58, fox: 19.8, end: 20.9};
  return (
    <AbsoluteFill style={{background: '#000'}}>
      {/* ---- A-roll (face) underneath everything ---- */}
      {!noFace && <Face t={t} />}

      {/* ---- 0.00-1.62  EK SERIOUS PROBLEM HAI ---- */}
      {t < W.xmen - 0.06 && (
        <AbsoluteFill style={{background: '#000'}}>
          {variant === 'doom' && <>
            <Shot src="s_doom_mask.mp4" s={0} e={0.95} t={t} kb={[1.18, 1.08]} pos="50% 35%" />
            <Shot src="s_doom_hand.mp4" s={0.95} e={1.32} t={t} kb={[1.1, 1.15]} />
            <Shot src="s_doom_arms.mp4" s={1.32} e={W.xmen - 0.06} t={t} kb={[1.1, 1.16]} />
            <AbsoluteFill style={{background: 'rgba(0,0,0,.42)'}} />
          </>}
          <AbsoluteFill style={{justifyContent: 'center', alignItems: 'center'}}>
            <div style={{textAlign: 'center', transform: `scale(${lin(t, 0, 1.6, 1, 1.06)})`}}>
              <KWord t={t} at={W.ek} size={150}>EK</KWord>
              <KWord t={t} at={W.serious} size={150}>SERIOUS</KWord>
              <br />
              <KWord t={t} at={W.problem} size={210} color={C.gold}>PROBLEM</KWord>
              <KWord t={t} at={W.hai} size={210}>HAI</KWord>
            </div>
          </AbsoluteFill>
          <Vignette k={0.7} />
        </AbsoluteFill>
      )}

      {/* ---- 1.62-3.36  X-MEN ki duniya ---- */}
      <Glitch t={t} at={W.xmen - 0.06}>
        <Shot src="s_xavier.mp4" s={W.xmen - 0.06} e={2.72} t={t} kb={[1.12, 1.04]} />
      </Glitch>
      <Shot src="s_cyclops.mp4" s={2.72} e={W.avengers - 0.06} t={t} kb={[1.05, 1.1]} />
      <Tag t={t} s={W.xmen - 0.06} e={W.avengers - 0.06} top="20th Century Fox · 2000" main="X-Men ki duniya" />

      {/* ---- 3.36-4.72  AVENGERS ki duniya ---- */}
      <Glitch t={t} at={W.avengers - 0.06}>
        <Shot src="s_avengers.mp4" s={W.avengers - 0.06} e={W.to - 0.06} t={t} kb={[1.06, 1.14]} />
      </Glitch>
      <Tag t={t} s={W.avengers - 0.06} e={W.to - 0.06} top="Marvel Studios · 2012" main="Avengers ki duniya" />

      {/* ---- 4.72-7.14  split screen + ? ---- */}
      {win(t, W.to - 0.06, W.jawab - 0.1) && (() => {
        const s = W.to - 0.06, e = W.jawab - 0.1;
        const open = iv(t, s, s + 0.45, 0, 1);
        const shake = t >= W.gaye && t < W.gaye + 0.25 ? (random(`sh${f}`) - 0.5) * 10 * (1 - (t - W.gaye) / 0.25) : 0;
        return (
          <AbsoluteFill style={{background: '#000', transform: `translateX(${shake}px)`}}>
            <div style={{position: 'absolute', left: 0, top: 0, bottom: 0, width: `${50 * open + 50 * (1 - open) * 0}%`, overflow: 'hidden', clipPath: `inset(0 ${(1 - open) * 100}% 0 0)`}}>
              <div style={{position: 'absolute', inset: 0, width: 1920, left: -480}}>
                <Shot src="s_wolverine.mp4" s={s} e={e} t={t} kb={[1.1, 1.18]} />
              </div>
            </div>
            <div style={{position: 'absolute', right: 0, top: 0, bottom: 0, width: '50%', overflow: 'hidden', clipPath: `inset(0 0 0 ${(1 - open) * 100}%)`}}>
              <div style={{position: 'absolute', inset: 0, width: 1920, left: -480}}>
                <Shot src="s_avengers_b.mp4" s={s} e={e} t={t} kb={[1.1, 1.18]} />
              </div>
            </div>
            <div style={{position: 'absolute', left: 958, top: 0, bottom: 0, width: 4, background: C.gold, boxShadow: `0 0 30px ${C.gold}`, transform: `scaleY(${open})`}} />
            <div style={{position: 'absolute', left: 140, top: 120, fontFamily: MONT, fontWeight: 700, fontSize: 24, letterSpacing: 8, color: C.white, opacity: open}}>X-MEN</div>
            <div style={{position: 'absolute', right: 140, top: 120, fontFamily: MONT, fontWeight: 700, fontSize: 24, letterSpacing: 8, color: C.white, opacity: open}}>AVENGERS</div>
            <AbsoluteFill style={{justifyContent: 'center', alignItems: 'center'}}>
              <div style={{fontFamily: ANTON, fontSize: 300, color: C.gold, opacity: iv(t, W.kaise, W.kaise + 0.25, 0, 1), transform: `scale(${iv(t, W.kaise, W.gaye + 0.1, 1.6, 1)})`, filter: `blur(${iv(t, W.kaise, W.kaise + 0.25, 12, 0)}px) drop-shadow(0 0 40px rgba(0,0,0,.8))`}}>?</div>
            </AbsoluteFill>
            <Vignette k={0.5} />
          </AbsoluteFill>
        );
      })()}

      {/* ---- face: 1993 + clipping + chips ---- */}
      {win(t, W.y1993 - 0.04, W.marvel) && (
        <div style={{position: 'absolute', left: 120, top: 300, fontFamily: ANTON, fontSize: 260, color: C.white, opacity: iv(t, W.y1993 - 0.04, W.y1993 + 0.2, 0, 1) * iv(t, W.marvel - 0.2, W.marvel, 1, 0), filter: `blur(${iv(t, W.y1993 - 0.04, W.y1993 + 0.2, 10, 0)}px)`, letterSpacing: iv(t, W.y1993 - 0.04, W.y1993 + 0.6, 30, 2)}}>1993</div>
      )}
      {win(t, W.y1993 - 0.1, W.sirf - 0.1) && <AbsoluteFill style={{background: 'linear-gradient(90deg, rgba(0,0,0,.55) 0%, rgba(0,0,0,.25) 34%, rgba(0,0,0,0) 46%)', opacity: iv(t, W.y1993 - 0.1, W.y1993 + 0.3, 0, 1) * iv(t, W.sirf - 0.4, W.sirf - 0.1, 1, 0)}} />}
      <Clipping t={t} s={W.marvel - 0.05} e={W.aur + 1.6} />
      <Chips t={t} s={W.xm2 - 0.05} e={W.sirf - 0.1} />
      <Money t={t} s={W.sirf - 0.1} e={HOOK_DUR} land={W.million} fox={W.fox} />

      <Grain o={0.045} />

      {/* ---- sound design (voice = unprocessed sample; Adobe Enhance runs after A-cut approval) ---- */}
      {!silent && <>
      <Audio src={staticFile('voice_hook.wav')} />
      <Audio src={staticFile('sfx/riser_suspense.wav')} volume={(fr) => interpolate(fr, [0, 44, 48, 54], [0.9, 1, 1, 0], {extrapolateRight: 'clamp'})} />
      <Sequence from={Math.round((W.xmen - 0.06) * 30)}><Audio src={staticFile('sfx/lowhit_dark.wav')} volume={0.55} /></Sequence>
      <Sequence from={Math.round((W.xmen - 0.06) * 30)}><Audio src={staticFile('sfx/glitch_02.wav')} volume={0.18} /></Sequence>
      <Sequence from={Math.round((W.avengers - 0.06) * 30)}><Audio src={staticFile('sfx/glitch_02.wav')} volume={0.18} /></Sequence>
      <Sequence from={Math.round(W.gaye * 30)}><Audio src={staticFile('sfx/braam_big.wav')} volume={0.5} /></Sequence>
      <Sequence from={Math.round((W.marvel + 0.7) * 30)}><Audio src={staticFile('sfx/stamp.wav')} volume={0.35} /></Sequence>
      <Sequence from={Math.round((W.sirf - 0.1) * 30)} durationInFrames={Math.round((W.million - W.sirf + 0.1) * 30)}><Audio src={staticFile('sfx/ticks.wav')} volume={0.22} /></Sequence>
      <Sequence from={Math.round(W.million * 30)}><Audio src={staticFile('sfx/lowhit_dark.wav')} volume={0.5} /></Sequence>
      <Sequence from={Math.round(W.fox * 30)}><Audio src={staticFile('sfx/stamp.wav')} volume={0.45} /></Sequence>
      {/* music enters on the braam, 24 dB under voice */}
      <Sequence from={Math.round(W.gaye * 30)}><Audio src={staticFile('music/bed.wav')} volume={(fr) => interpolate(fr, [0, 20], [0, 0.075], {extrapolateRight: 'clamp'})} /></Sequence>
      </>}
    </AbsoluteFill>
  );
};
