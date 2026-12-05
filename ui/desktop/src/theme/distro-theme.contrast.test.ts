import { describe, expect, it } from 'vitest';
import { voidTokens } from './distro-theme';

type Rgb = [number, number, number];

const LATTICE_ALPHA = 0.035;
const BORDER_STRONG = '#677086';

function parse(hex: string): Rgb {
  const h = hex.replace('#', '');
  return [0, 2, 4].map((i) => parseInt(h.slice(i, i + 2), 16)) as Rgb;
}

function overWhite(bg: Rgb, alpha: number): Rgb {
  return bg.map((c) => c + (255 - c) * alpha) as Rgb;
}

function luminance([r, g, b]: Rgb): number {
  const lin = (c: number) => {
    const s = c / 255;
    return s <= 0.03928 ? s / 12.92 : ((s + 0.055) / 1.055) ** 2.4;
  };
  return 0.2126 * lin(r) + 0.7152 * lin(g) + 0.0722 * lin(b);
}

function contrast(a: Rgb, b: Rgb): number {
  const [hi, lo] = [luminance(a), luminance(b)].sort((x, y) => y - x);
  return (hi + 0.05) / (lo + 0.05);
}

const token = (key: keyof typeof voidTokens) => parse(voidTokens[key]);

// Every surface text can sit on, including the brightest lattice line drawn over each.
const surfaces: Record<string, Rgb> = {};
for (const key of [
  '--color-background-primary',
  '--color-background-secondary',
  '--color-background-tertiary',
] as const) {
  surfaces[key] = token(key);
  surfaces[`${key} + lattice`] = overWhite(token(key), LATTICE_ALPHA);
}

const cases = (fg: string[], min: number) =>
  fg.flatMap((f) => Object.entries(surfaces).map(([name, bg]) => ({ f, name, bg, min })));

describe('Void contrast (WCAG 2.2 AA)', () => {
  it.each(
    cases(
      [
        '--color-text-primary',
        '--color-text-secondary',
        '--color-text-tertiary',
        '--color-text-ghost',
        '--color-text-info',
        '--color-text-danger',
        '--color-text-success',
        '--color-text-warning',
      ],
      4.5
    )
  )('$f on $name is at least $min:1', ({ f, bg, min }) => {
    expect(contrast(token(f as keyof typeof voidTokens), bg)).toBeGreaterThanOrEqual(min);
  });

  it.each(cases(['--color-ring-primary', '--color-ring-secondary', '--color-border-danger'], 3))(
    '$f on $name is at least $min:1 (non-text)',
    ({ f, bg, min }) => {
      expect(contrast(token(f as keyof typeof voidTokens), bg)).toBeGreaterThanOrEqual(min);
    }
  );

  it.each(Object.entries(surfaces))('border/strong on %s is at least 3:1', (_, bg) => {
    expect(contrast(parse(BORDER_STRONG), bg)).toBeGreaterThanOrEqual(3);
  });

  it('text on the primary action fill is at least 4.5:1', () => {
    expect(
      contrast(token('--color-text-inverse'), token('--color-background-inverse'))
    ).toBeGreaterThanOrEqual(4.5);
  });

  it.each([
    '--color-background-danger',
    '--color-background-success',
    '--color-background-warning',
    '--color-background-info',
  ] as const)('inverse text on %s is at least 4.5:1', (bg) => {
    expect(contrast(token('--color-text-inverse'), token(bg))).toBeGreaterThanOrEqual(4.5);
  });
});
