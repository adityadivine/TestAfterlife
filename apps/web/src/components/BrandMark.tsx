export function BrandMark({ size = 20 }: { size?: number }) {
  return (
    <svg
      width={size}
      height={size}
      viewBox="0 0 24 24"
      fill="none"
      xmlns="http://www.w3.org/2000/svg"
      aria-hidden="true"
    >
      <path
        d="M5 17H11C12.657 17 14 15.657 14 14V7"
        stroke="currentColor"
        strokeWidth="1.75"
        strokeLinecap="round"
      />
      <circle cx="5" cy="17" r="2" fill="currentColor" />
      <circle cx="14" cy="7" r="2" fill="currentColor" />
      <circle cx="19" cy="17" r="1.75" fill="var(--link)" />
      <path
        d="M11 17H17"
        stroke="var(--muted)"
        strokeWidth="1.5"
        strokeLinecap="round"
        strokeDasharray="2 2"
      />
    </svg>
  );
}
