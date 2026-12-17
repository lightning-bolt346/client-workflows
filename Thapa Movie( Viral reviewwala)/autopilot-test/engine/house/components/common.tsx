import React from 'react';
import {AbsoluteFill, random, useCurrentFrame} from 'remotion';
import type {Theme} from '../theme';

export type BaseProps = {
  theme: Theme;
  durationInFrames: number;
};

export const colorOf = (theme: Theme, key?: string) => {
  if (!key) return theme.colors.text;
  if (key in theme.colors) return theme.colors[key as keyof Theme['colors']];
  return key; // raw CSS colour
};

// Thick outline that stays round on corners (paint-order stroke).
export const strokeStyle = (theme: Theme, width = theme.stroke): React.CSSProperties => ({
  WebkitTextStroke: `${width}px ${theme.colors.stroke}`,
  paintOrder: 'stroke fill',
});

export const textShadow = (theme: Theme) =>
  theme.shadow ? '0 6px 24px rgba(0,0,0,0.55), 0 2px 4px rgba(0,0,0,0.6)' : undefined;

// Animated film grain for full-screen cards (stops flat digital backgrounds looking cheap).
export const Grain: React.FC<{amount: number}> = ({amount}) => {
  const frame = useCurrentFrame();
  if (amount <= 0) return null;
  const seed = Math.floor(frame / 2);
  const x = Math.round(random(`gx${seed}`) * 200);
  const y = Math.round(random(`gy${seed}`) * 200);
  return (
    <AbsoluteFill style={{opacity: amount, mixBlendMode: 'overlay', pointerEvents: 'none'}}>
      <svg width="100%" height="100%">
        <filter id="grain">
          <feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves={2} seed={seed} />
          <feColorMatrix type="saturate" values="0" />
        </filter>
        <rect x={-x} y={-y} width="120%" height="120%" filter="url(#grain)" />
      </svg>
    </AbsoluteFill>
  );
};

export const fontOf = (theme: Theme, which: 'display' | 'body' | 'hindi', text?: string) => {
  // Auto-switch to the Hindi font when the text contains Devanagari.
  if (text && /[ऀ-ॿ]/.test(text) && theme.fonts.hindi) return theme.fonts.hindi.family;
  return theme.fonts[which]?.family ?? theme.fonts.display.family;
};
