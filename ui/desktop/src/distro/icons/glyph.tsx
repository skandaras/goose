import { forwardRef, type SVGProps } from 'react';
import data from './glyphs.json';

type GlyphEntry = { meaning: string; d?: string; base?: string; rotate?: number };

const glyphs = data.glyphs as Record<string, GlyphEntry>;

// Callers pass lucide stroke widths (default 2); the glyph set is drawn at 1.6.
const LUCIDE_STROKE = 2;
const STROKE_SCALE = data.strokeWidth / LUCIDE_STROKE;

export interface GlyphProps extends Omit<SVGProps<globalThis.SVGSVGElement>, 'ref'> {
  size?: number | string;
  color?: string;
  strokeWidth?: number | string;
  absoluteStrokeWidth?: boolean;
}

function kebab(name: string): string {
  return name
    .replace(/([a-z0-9])([A-Z])/g, '$1-$2')
    .replace(/([A-Z])([A-Z][a-z])/g, '$1-$2')
    .toLowerCase();
}

/**
 * A component that renders glyph `id` and accepts lucide's props, so it can stand
 * in for a lucide icon or one of the app's own icon components.
 */
export function createGlyph(id: string, displayName: string, defaultSize: number | string = 24) {
  const entry = glyphs[id];
  if (!entry) throw new Error(`unknown glyph ${id}`);
  const shape = entry.base ? glyphs[entry.base] : entry;
  const path = <path d={shape.d} />;
  const body = entry.rotate ? <g transform={`rotate(${entry.rotate} 12 12)`}>{path}</g> : path;
  const nameClass = `lucide-${kebab(displayName)}`;

  const Glyph = forwardRef<globalThis.SVGSVGElement, GlyphProps>(
    (
      {
        size = defaultSize,
        color = 'currentColor',
        strokeWidth = LUCIDE_STROKE,
        absoluteStrokeWidth,
        className,
        children,
        ...rest
      },
      ref
    ) => {
      const scaled = Number(strokeWidth) * STROKE_SCALE;
      const width = absoluteStrokeWidth && typeof size === 'number' ? (scaled * 24) / size : scaled;
      return (
        <svg
          ref={ref}
          xmlns="http://www.w3.org/2000/svg"
          width={size}
          height={size}
          viewBox="0 0 24 24"
          fill="none"
          stroke={color}
          strokeWidth={width}
          strokeLinecap="round"
          strokeLinejoin="round"
          className={['lucide', nameClass, 'distro-glyph', className].filter(Boolean).join(' ')}
          data-glyph={id}
          aria-hidden={rest['aria-label'] ? undefined : true}
          {...rest}
        >
          {body}
          {children}
        </svg>
      );
    }
  );
  Glyph.displayName = displayName;
  return Glyph;
}
