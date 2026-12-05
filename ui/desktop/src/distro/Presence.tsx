/**
 * The agent's presence mark: a hexagon of six triangles that light up in turn.
 * Stands in for AnimatedIcons and FlyingBird (see distro/vite-overrides.mts);
 * styled in styles/distro.css (Figma: Tri/presence).
 */
const CENTRE = 10;
const RADIUS = 9;

const corner = (i: number) => {
  const a = ((-90 + 60 * i) * Math.PI) / 180;
  return `${(CENTRE + RADIUS * Math.cos(a)).toFixed(2)} ${(CENTRE + RADIUS * Math.sin(a)).toFixed(2)}`;
};

const TRIANGLES = Array.from(
  { length: 6 },
  (_, i) => `M${CENTRE} ${CENTRE}L${corner(i)}L${corner(i + 1)}Z`
);

interface PresenceProps {
  className?: string;
  cycleInterval?: number;
  variant?: 'thinking' | 'waiting' | 'streaming';
}

export default function Presence({
  className = '',
  cycleInterval = 600,
  variant = 'thinking',
}: PresenceProps) {
  return (
    <svg
      width="20"
      height="20"
      viewBox="0 0 20 20"
      aria-hidden="true"
      className={`distro-presence ${className}`}
      data-variant={variant}
      style={{ '--presence-step': `${Math.max(cycleInterval, 120)}ms` } as React.CSSProperties}
    >
      {TRIANGLES.map((d, i) => (
        <path key={d} d={d} style={{ '--i': i } as React.CSSProperties} />
      ))}
    </svg>
  );
}

export function StreamingPresence({ className = '', cycleInterval = 150 }: PresenceProps) {
  return <Presence className={className} cycleInterval={cycleInterval} variant="streaming" />;
}
