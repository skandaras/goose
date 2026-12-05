import { render } from '@testing-library/react';
import { describe, expect, it } from 'vitest';
import { ChevronDown, Wallet, X, XIcon } from 'lucide-react';
import Close from '../../components/icons/Close';
import { Gear } from '../../components/icons/Gear';
import { Terminal } from '../../components/icons/toolcalls';
import Expand from '../../components/ui/Expand';
import { GPSIcon } from '../../components/ui/icons';
import Stop from '../../components/ui/Stop';
import data from './glyphs.json';

const glyphOf = (ui: React.ReactElement) =>
  render(ui).container.querySelector('svg')?.getAttribute('data-glyph');

describe('glyph swap-in', () => {
  it('replaces lucide icons that have a glyph', () => {
    expect(glyphOf(<X />)).toBe('x');
    expect(glyphOf(<XIcon />)).toBe('x');
    expect(glyphOf(<ChevronDown />)).toBe('chevron-down');
  });

  it('leaves lucide icons without a glyph alone', () => {
    expect(glyphOf(<Wallet />)).toBeNull();
  });

  it('replaces the app’s own icon files', () => {
    expect(glyphOf(<Close />)).toBe('x');
    expect(glyphOf(<Gear />)).toBe('settings');
    expect(glyphOf(<Terminal />)).toBe('terminal');
  });

  it('replaces Stop, GPSIcon and Expand', () => {
    expect(glyphOf(<Stop />)).toBe('square');
    expect(glyphOf(<GPSIcon size={12} />)).toBe('globe');
    expect(glyphOf(<Expand size={3} isExpanded={false} />)).toBe('disclosure');
    const open = render(<Expand size={3} isExpanded />).container.querySelector('svg')!;
    expect(open.classList).toContain('rotate-90');
  });

  it('keeps lucide’s props and class names', () => {
    const svg = render(<X size={16} strokeWidth={2.5} className="extra" />).container.querySelector(
      'svg'
    )!;
    expect(svg.getAttribute('width')).toBe('16');
    expect(svg.getAttribute('stroke-width')).toBe(String(2.5 * (data.strokeWidth / 2)));
    expect(svg.classList).toContain('lucide-x');
    expect(svg.classList).toContain('extra');
  });

  it('points every alias at a glyph', () => {
    for (const id of Object.values(data.aliases)) {
      expect(data.glyphs).toHaveProperty(id);
    }
  });
});
