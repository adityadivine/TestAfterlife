export function BrandMark({ size = 24 }: { size?: number }) {
  return (
    <svg
      width={size}
      height={size}
      viewBox="0 0 28 28"
      fill="none"
      xmlns="http://www.w3.org/2000/svg"
      aria-hidden="true"
    >
      <rect
        x="1"
        y="1"
        width="26"
        height="26"
        rx="6"
        fill="var(--accent-soft)"
        stroke="var(--accent)"
        strokeWidth="1.5"
      />
      <path
        d="M7 18.5H13.5C15.433 18.5 17 16.933 17 15V9.5"
        stroke="var(--accent)"
        strokeWidth="2"
        strokeLinecap="round"
      />
      <path
        d="M17 14L21 10"
        stroke="var(--text)"
        strokeWidth="1.75"
        strokeLinecap="round"
        strokeDasharray="2 2.5"
      />
      <circle cx="7" cy="18.5" r="2.25" fill="var(--accent)" />
      <circle cx="17" cy="9.5" r="2.25" fill="var(--accent)" />
      <circle cx="21" cy="18.5" r="2" fill="var(--fail-fg)" />
      <path
        d="M13.5 18.5H18.5"
        stroke="var(--muted)"
        strokeWidth="1.5"
        strokeLinecap="round"
      />
    </svg>
  );
}
