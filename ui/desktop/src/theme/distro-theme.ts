/**
 * Void — the distro's only theme. Values mirror the Figma variables in
 * https://www.figma.com/design/8VwNEYbFZ4G9agouPwZZuy (Primitives → Color).
 * Shapes, the lattice and the neumorphic extras live in styles/distro.css.
 */
import type { McpUiStyleVariableKey } from '@modelcontextprotocol/ext-apps/app-bridge';

/** The theme every window resolves to. Set to null to restore upstream's theme choice. */
export const DISTRO_THEME: 'void' | null = 'void';

export const voidPalette = {
  void950: '#07080c',
  void900: '#0c0e14',
  void850: '#12151d',
  void800: '#181c26',
  void700: '#1e2330',
  void600: '#2a3142',
  void550: '#555f76',
  void500: '#3a4358',
  void450: '#677086',
  void350: '#838ca2',
  void250: '#a0a8bd',
  void100: '#e4e8f2',
  bio400: '#5cffc8',
  bio500: '#2ee6b0',
  ion400: '#a98bff',
  danger400: '#ff6b7a',
  warning400: '#ffc966',
  info400: '#6fc3ff',
  /** Brightest line of the background lattice: white at 3.5% over void/850. */
  lattice: '#1a1d25',
} as const;

const p = voidPalette;

/** Native window background, so windows open dark before the renderer paints. */
export const distroWindowBackground: string | undefined = DISTRO_THEME ? p.void900 : undefined;

const raised = '-6px -6px 14px rgb(255 255 255 / 0.07), 6px 6px 16px rgb(0 0 0 / 0.62)';
const raisedSm = '-3px -3px 7px rgb(255 255 255 / 0.07), 3px 3px 8px rgb(0 0 0 / 0.62)';
const floating = '-8px -8px 24px rgb(255 255 255 / 0.07), 0 24px 48px -8px rgb(0 0 0 / 0.62)';

export const voidTokens: Record<McpUiStyleVariableKey, string> = {
  '--font-sans': "'Sora Variable', 'Sora', system-ui, sans-serif",
  '--font-mono': "'JetBrains Mono Variable', 'JetBrains Mono', ui-monospace, monospace",

  '--font-weight-normal': '400',
  '--font-weight-medium': '500',
  '--font-weight-semibold': '600',
  '--font-weight-bold': '700',

  '--font-text-xs-size': '0.75rem',
  '--font-text-sm-size': '0.875rem',
  '--font-text-md-size': '1rem',
  '--font-text-lg-size': '1.125rem',
  '--font-heading-xs-size': '1rem',
  '--font-heading-sm-size': '1.125rem',
  '--font-heading-md-size': '1.25rem',
  '--font-heading-lg-size': '1.5rem',
  '--font-heading-xl-size': '1.875rem',
  '--font-heading-2xl-size': '2.25rem',
  '--font-heading-3xl-size': '3rem',
  '--font-text-xs-line-height': '1rem',
  '--font-text-sm-line-height': '1.25rem',
  '--font-text-md-line-height': '1.5rem',
  '--font-text-lg-line-height': '1.75rem',
  '--font-heading-xs-line-height': '1.5rem',
  '--font-heading-sm-line-height': '1.75rem',
  '--font-heading-md-line-height': '1.75rem',
  '--font-heading-lg-line-height': '2rem',
  '--font-heading-xl-line-height': '2.25rem',
  '--font-heading-2xl-line-height': '2.5rem',
  '--font-heading-3xl-line-height': '3.5rem',

  '--border-radius-xs': '4px',
  '--border-radius-sm': '8px',
  '--border-radius-md': '12px',
  '--border-radius-lg': '18px',
  '--border-radius-xl': '26px',
  '--border-radius-full': '9999px',
  '--border-width-regular': '1px',

  '--color-background-primary': p.void850,
  '--color-background-secondary': p.void900,
  '--color-background-tertiary': p.void800,
  '--color-background-inverse': p.bio400,
  '--color-background-ghost': 'transparent',
  '--color-background-info': p.info400,
  '--color-background-danger': p.danger400,
  '--color-background-success': p.bio500,
  '--color-background-warning': p.warning400,
  '--color-background-disabled': p.void800,

  '--color-text-primary': p.void100,
  '--color-text-secondary': p.void250,
  '--color-text-tertiary': p.void350,
  '--color-text-inverse': p.void950,
  '--color-text-ghost': p.void250,
  '--color-text-info': p.info400,
  '--color-text-danger': p.danger400,
  '--color-text-success': p.bio400,
  '--color-text-warning': p.warning400,
  '--color-text-disabled': p.void550,

  '--color-border-primary': p.void700,
  '--color-border-secondary': p.void600,
  '--color-border-tertiary': p.void500,
  '--color-border-inverse': p.void100,
  '--color-border-ghost': 'transparent',
  '--color-border-info': p.info400,
  '--color-border-danger': p.danger400,
  '--color-border-success': p.bio500,
  '--color-border-warning': p.warning400,
  '--color-border-disabled': p.void700,

  '--color-ring-primary': p.bio400,
  '--color-ring-secondary': p.ion400,
  '--color-ring-inverse': p.void950,
  '--color-ring-info': p.info400,
  '--color-ring-danger': p.danger400,
  '--color-ring-success': p.bio400,
  '--color-ring-warning': p.warning400,

  '--shadow-hairline': `0 0 0 1px ${p.void700}`,
  '--shadow-sm': raisedSm,
  '--shadow-md': raised,
  '--shadow-lg': floating,
};
