// A football: centre pentagon and seams. `fill` is the leather, `ink` the panels and seams.
export function Ball({ size = 18, fill = '#e8f0ea', ink = '#030806', className = '' }: { size?: number; fill?: string; ink?: string; className?: string }) {
  return (
    <svg viewBox="0 0 24 24" width={size} height={size} className={className} aria-hidden>
      <circle cx="12" cy="12" r="11" fill={fill} stroke={ink} strokeWidth="1" />
      <polygon points="12,7.2 16.56,10.52 14.82,15.88 9.18,15.88 7.44,10.52" fill={ink} />
      <path d="M12 7.2V1 M16.56 10.52l5.9-1.92 M14.82 15.88l3.65 5.02 M9.18 15.88l-3.65 5.02 M7.44 10.52L1.54 8.6" stroke={ink} strokeWidth="1.1" fill="none" />
    </svg>
  )
}
