import React from 'react';
import {AbsoluteFill, Easing, Img, interpolate, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {enter, exit, life} from '../motion';
import {BaseProps, Grain, fontOf} from './common';
const src = (s: string) => (s.startsWith('http') ? s : staticFile(s));
export const SubscribeBar: React.FC<BaseProps & {logo: string; name: string; handle: string}> = ({durationInFrames, logo, name, handle}) => {
  const frame = useCurrentFrame();
  const ez = (a: number, b: number, e = [0.16, 1, 0.3, 1]) => interpolate(frame, [a, b], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.bezier(e[0], e[1], e[2], e[3])});
  const inn = ez(0, 12), out = 1 - ez(durationInFrames - 10, durationInFrames, [0.7, 0, 0.84, 0]);
  const v = Math.min(inn, out);
  const C1 = 30, C2 = 50, C3 = 68;
  const W = 1000, H = 116;
  const SUB = {x: 742, y: 58}, LIKE = {x: 560, y: 58}, BELL = {x: 930, y: 58}, START = {x: 1200, y: 260};
  const m1 = ez(10, C1 - 3, [0.45, 0, 0.2, 1]), m2 = ez(C1 + 5, C2 - 3, [0.45, 0, 0.2, 1]), m3 = ez(C2 + 5, C3 - 3, [0.45, 0, 0.2, 1]);
  const cx = START.x + (SUB.x - START.x) * m1 + (LIKE.x - SUB.x) * m2 + (BELL.x - LIKE.x) * m3;
  const cy = START.y + (SUB.y - START.y) * m1 + Math.sin(m1 * Math.PI) * -30;
  const press = (c: number) => interpolate(frame, [c - 2, c, c + 4], [1, 0.86, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const rip = (c: number, at: {x: number; y: number}) => {
    const r = interpolate(frame, [c, c + 12], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
    return r > 0 && r < 1 ? <div style={{position: 'absolute', left: at.x - 55 * r, top: at.y - 55 * r, width: 110 * r, height: 110 * r, borderRadius: 999, background: `rgba(0,0,0,${0.18 * (1 - r)})`}} /> : null;
  };
  const subbed = frame >= C1 + 1, liked = frame >= C2 + 1, belled = frame >= C3 + 1;
  const ring = belled ? Math.sin((frame - C3) * 1.3) * 22 * Math.max(0, 1 - (frame - C3) / 22) : 0;
  const cursorOut = 1 - ez(C3 + 10, C3 + 18);
  const font = 'Roboto, "Helvetica Neue", Arial, sans-serif';
  return (
    <AbsoluteFill style={{alignItems: 'center', justifyContent: 'flex-end', paddingBottom: 96}}>
      <div style={{position: 'relative', width: W, height: H, opacity: v, transform: `translateY(${(1 - inn) * 40}px) scale(${0.92 + 0.08 * inn})`}}>
        <div style={{position: 'absolute', inset: 0, background: '#fff', borderRadius: 999, boxShadow: '0 18px 50px rgba(0,0,0,0.45)', display: 'flex', alignItems: 'center', padding: '0 28px 0 18px', gap: 18}}>
          <Img src={src(logo)} style={{width: 82, height: 82, borderRadius: 999}} />
          <div style={{display: 'flex', flexDirection: 'column', width: 380}}>
            <span style={{fontFamily: font, fontWeight: 700, fontSize: 34, color: '#0f0f0f', lineHeight: 1.1}}>{name}</span>
            <span style={{fontFamily: font, fontSize: 22, color: '#606060'}}>{handle}</span>
          </div>
          <svg width="44" height="44" viewBox="0 0 24 24" style={{transform: `scale(${press(C2)})`}}><path fill={liked ? '#065fd4' : '#0f0f0f'} d="M2 21h4V9H2v12Zm20-11a2 2 0 0 0-2-2h-6.3l1-4.6v-.3c0-.4-.2-.8-.4-1.1L13.2 1 6.6 7.6c-.4.4-.6.9-.6 1.4v10a2 2 0 0 0 2 2h9c.8 0 1.5-.5 1.8-1.2l3-7.1c.1-.2.2-.5.2-.7v-2Z" /></svg>
          <div style={{width: 2, height: 50, background: '#e5e5e5', margin: '0 14px'}} />
          <div style={{width: 250, height: 70, borderRadius: 999, background: subbed ? '#606060' : '#ff0000', color: '#fff', display: 'flex', alignItems: 'center', justifyContent: 'center',
            fontFamily: font, fontWeight: 600, fontSize: 32, transform: `scale(${press(C1)})`}}>{subbed ? 'Subscribed' : 'Subscribe'}</div>
          <svg width="46" height="46" viewBox="0 0 24 24" style={{marginLeft: 22, transform: `scale(${press(C3)}) rotate(${ring}deg)`}}><path fill="#0f0f0f" d="M12 22a2.5 2.5 0 0 0 2.4-2h-4.8a2.5 2.5 0 0 0 2.4 2Zm7-6V11a7 7 0 0 0-5.5-6.8V3.5a1.5 1.5 0 0 0-3 0v.7A7 7 0 0 0 5 11v5l-2 2v1h18v-1Z" /></svg>
        </div>
        {rip(C1, SUB)}{rip(C2, LIKE)}{rip(C3, BELL)}
        <svg width="44" height="56" viewBox="0 0 20 26" style={{position: 'absolute', left: cx - 4, top: cy - 2, opacity: v * cursorOut, transform: `scale(${Math.min(press(C1), press(C2), press(C3))})`,
          transformOrigin: '4px 2px', filter: 'drop-shadow(0 3px 4px rgba(0,0,0,0.6))'}}>
          <path d="M2 1 L2 20 L7 15.5 L10.5 23.5 L13.5 22.2 L10 14.5 L16.5 14.5 Z" fill="#fff" stroke="#111" strokeWidth="1.4" strokeLinejoin="round" />
        </svg>
      </div>
    </AbsoluteFill>
  );
};

// Warm light leak for jump cuts: two soft amber/red blooms sweep across in ~0.5 s, peaking on the cut.
export const LightLeak: React.FC<BaseProps & {strength?: number; dir?: number}> = ({durationInFrames, strength = 0.55, dir = 1}) => {
  const frame = useCurrentFrame();
  const p = frame / Math.max(1, durationInFrames - 1);
  const a = Math.sin(Math.PI * p) ** 1.5 * strength;
  const x = dir > 0 ? -20 + 140 * p : 120 - 140 * p;
  return (
    <AbsoluteFill style={{opacity: a,
      background: `radial-gradient(ellipse 55% 75% at ${x}% 40%, rgba(255,170,70,0.95) 0%, rgba(255,110,40,0.55) 35%, rgba(255,60,30,0) 70%),
                   radial-gradient(ellipse 40% 60% at ${x + 25 * dir}% 75%, rgba(255,220,150,0.8) 0%, rgba(255,140,60,0) 65%)`}} />
  );
};

// End screen (client's first long video style), never empty: headline, WATCH NEXT slot, channel block, and the comment question with posters.
export const EndCard: React.FC<BaseProps & {logo: string; name: string; handle: string; question?: string; posters?: string[]; titles?: string[]; headA?: string; headB?: string; nextSub?: string}> = ({
  theme, durationInFrames, logo, name, handle, question, posters = [], titles = [], headA = 'Keep watching', headB = 'good cinema', nextSub = 'MORE MOVIE PICKS ›',
}) => {
  const frame = useCurrentFrame();
  const ez = (a: number, b: number) => interpolate(frame, [a, b], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.bezier(0.16, 1, 0.3, 1)});
  const out = interpolate(frame, [durationInFrames - 18, durationInFrames], [1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const h = ez(0, 16), box = ez(6, 24), ch = ez(12, 30), q = ez(22, 42);
  const glow = 0.5 + 0.5 * Math.sin(frame / 18);
  const disp = (t: string) => fontOf(theme, 'display', t);
  return (
    <AbsoluteFill style={{opacity: out, background: 'radial-gradient(ellipse 90% 80% at 20% 30%, #3a0b0d 0%, #1a0708 45%, #0b0b0d 100%)'}}>
      <AbsoluteFill style={{background: `radial-gradient(ellipse 40% 40% at 85% 85%, rgba(232,176,74,${0.18 + 0.08 * glow}) 0%, rgba(0,0,0,0) 70%)`}} />
      <div style={{position: 'absolute', top: 40, left: 60, right: 60, display: 'flex', justifyContent: 'space-between', fontFamily: fontOf(theme, 'body'), fontSize: 18, letterSpacing: 6, color: 'rgba(255,255,255,0.45)', textTransform: 'uppercase'}}>
        <span>{name}</span><span>Thanks for watching</span>
      </div>
      <div style={{position: 'absolute', top: 92, width: '100%', textAlign: 'center', fontFamily: disp('KEEP WATCHING'), fontSize: 74, color: '#fff', letterSpacing: interpolate(h, [0, 1], [24, 2]), opacity: h, textTransform: 'uppercase'}}>
        {headA} <span style={{color: theme.colors.primary}}>{headB}</span>
      </div>
      <div style={{position: 'absolute', left: 150, top: 250, width: 900, height: 506, border: '2px dashed rgba(255,255,255,0.35)', borderRadius: 14, opacity: box, transform: `scale(${0.96 + 0.04 * box})`,
        display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', background: 'rgba(255,255,255,0.03)'}}>
        <div style={{fontFamily: disp('WATCH NEXT'), fontSize: 64, color: '#fff', textTransform: 'uppercase'}}>Watch <span style={{color: '#ff3b3b'}}>next</span></div>
        <div style={{fontFamily: fontOf(theme, 'body'), fontSize: 22, letterSpacing: 8, color: theme.colors.primary, marginTop: 6}}>{nextSub}</div>
      </div>
      <div style={{position: 'absolute', left: 1180, top: 270, width: 560, display: 'flex', flexDirection: 'column', alignItems: 'center', opacity: ch, transform: `translateY(${(1 - ch) * 20}px)`}}>
        <div style={{width: 250, height: 250, borderRadius: 999, boxShadow: `0 0 ${40 + 30 * glow}px rgba(255,59,59,0.45)`, overflow: 'hidden', border: '4px solid #fff'}}>
          <Img src={src(logo)} style={{width: '100%', height: '100%', objectFit: 'cover'}} />
        </div>
        <div style={{marginTop: 24, fontFamily: disp(name), fontSize: 52, color: '#fff', textTransform: 'uppercase'}}>{name}</div>
        <div style={{fontFamily: fontOf(theme, 'body'), fontSize: 24, color: 'rgba(255,255,255,0.6)'}}>{handle}</div>
      </div>
      {question ? (
        <div style={{position: 'absolute', left: 150, right: 150, bottom: 70, height: 170, display: 'flex', alignItems: 'center', gap: 26, opacity: q, transform: `translateY(${(1 - q) * 24}px)`,
          background: 'rgba(0,0,0,0.45)', border: '1px solid rgba(255,255,255,0.08)', borderRadius: 16, padding: '0 26px'}}>
          <div style={{background: '#ff0000', color: '#fff', fontFamily: disp('COMMENT'), fontSize: 26, padding: '6px 14px', borderRadius: 6, letterSpacing: 2}}>COMMENT</div>
          <div style={{flex: 1, fontFamily: disp(question), fontSize: 40, color: '#fff', textTransform: 'uppercase', lineHeight: 1.05}}>{question}</div>
          {posters.map((p, i) => (
            <div key={i} style={{display: 'flex', flexDirection: 'column', alignItems: 'center', opacity: ez(30 + i * 5, 46 + i * 5)}}>
              <Img src={src(p)} style={{width: 86, height: 120, objectFit: 'cover', borderRadius: 6, boxShadow: '0 8px 20px rgba(0,0,0,0.5)'}} />
              {titles[i] ? <span style={{fontFamily: fontOf(theme, 'body'), fontSize: 14, color: 'rgba(255,255,255,0.7)', marginTop: 4, textTransform: 'uppercase'}}>{titles[i]}</span> : null}
            </div>
          ))}
        </div>
      ) : null}
    </AbsoluteFill>
  );
};
