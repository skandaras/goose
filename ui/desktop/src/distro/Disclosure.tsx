/**
 * Tri/disclosure: a solid triangle that points right when closed and down when
 * open. Stands in for components/ui/Expand.tsx (see distro/vite-overrides.mts).
 */
export default function Disclosure({ size, isExpanded }: { size: number; isExpanded: boolean }) {
  return (
    <svg
      viewBox="0 0 24 24"
      aria-hidden="true"
      data-glyph="disclosure"
      className={`distro-disclosure shrink-0 w-${size} h-${size} text-text-secondary transition-transform origin-center ${isExpanded ? 'rotate-90' : ''}`}
    >
      <path d="M8.5 6.4L17.2 12L8.5 17.6Z" fill="currentColor" />
    </svg>
  );
}
