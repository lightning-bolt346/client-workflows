// Theme = the per-video art direction. Nothing here is a brand rule:
// every video's DIRECTION.md picks its own palette, type and motion feel,
// and timeline.json passes it to every graphic.

export type FontSpec = {
  family: string; // CSS family name to use
  file?: string; // path relative to the public dir (e.g. "fonts/Anton-Regular.ttf")
  weight?: string; // e.g. "400" or "100 900" for variable fonts
};

export type Motion = 'snap' | 'smooth' | 'elegant';

export type Theme = {
  colors: {
    primary: string; // main accent (numbers, rank, key word)
    secondary: string; // second accent (names, highlights)
    text: string; // main text colour
    plate: string; // background plate behind text (can include alpha)
    bg: string; // full-screen card background
    stroke: string; // outline colour for bold labels
  };
  fonts: {
    display: FontSpec; // big titles, numbers, labels
    body: FontSpec; // small text, chips, captions
    hindi?: FontSpec; // Devanagari text
  };
  motion: Motion;
  radius: number; // corner radius for plates (px at 1920 wide)
  stroke: number; // outline width for bold labels (px)
  shadow: boolean;
  grain: number; // 0..1 film grain on full-screen cards
};

export const defaultTheme: Theme = {
  colors: {
    primary: '#E8202A',
    secondary: '#FFD23F',
    text: '#FFFFFF',
    plate: 'rgba(10,10,12,0.82)',
    bg: '#0B0B0D',
    stroke: '#0B0B0D',
  },
  fonts: {
    display: {family: 'Anton', file: 'fonts/Anton-Regular.ttf', weight: '400'},
    body: {family: 'Oswald', file: 'fonts/Oswald-Variable.ttf', weight: '200 700'},
    hindi: {family: 'Mukta', file: 'fonts/Mukta-ExtraBold.ttf', weight: '800'},
  },
  motion: 'snap',
  radius: 6,
  stroke: 10,
  shadow: true,
  grain: 0.06,
};

export const mergeTheme = (t?: Partial<Theme>): Theme => ({
  ...defaultTheme,
  ...(t ?? {}),
  colors: {...defaultTheme.colors, ...(t?.colors ?? {})},
  fonts: {...defaultTheme.fonts, ...(t?.fonts ?? {})},
});
