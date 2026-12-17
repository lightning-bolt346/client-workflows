import {Easing, interpolate, spring} from 'remotion';
import type {Motion} from './theme';

// Entrance/exit progress 0..1 with a feel chosen per video.
// snap = punchy (mass, comedy), smooth = neutral, elegant = slow and soft (classic, serious).
export const IN_FRAMES: Record<Motion, number> = {snap: 7, smooth: 10, elegant: 16};
export const OUT_FRAMES: Record<Motion, number> = {snap: 6, smooth: 8, elegant: 12};

export const enter = (frame: number, fps: number, motion: Motion, delay = 0) => {
  const f = frame - delay;
  if (motion === 'snap') {
    return spring({frame: f, fps, config: {damping: 18, stiffness: 260, mass: 0.6}});
  }
  const d = IN_FRAMES[motion];
  const ease = motion === 'elegant' ? Easing.bezier(0.22, 1, 0.36, 1) : Easing.bezier(0.33, 1, 0.68, 1);
  return interpolate(f, [0, d], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: ease});
};

export const exit = (frame: number, duration: number, motion: Motion) => {
  const d = OUT_FRAMES[motion];
  return interpolate(frame, [duration - d, duration], [1, 0], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
    easing: Easing.bezier(0.55, 0, 0.75, 0.06),
  });
};

// Combined visibility: in * out.
export const life = (frame: number, fps: number, duration: number, motion: Motion, delay = 0) =>
  Math.min(enter(frame, fps, motion, delay), exit(frame, duration, motion));
