export function BrandMark({ size = 18 }: { size?: number }) {
  return (
    <svg
      width={size}
      height={size}
      viewBox="0 0 20 20"
      fill="none"
      xmlns="http://www.w3.org/2000/svg"
      aria-hidden="true"
    >
      <path d="M3 4.5H17M10 4.5V16" stroke="currentColor" strokeWidth="1.75" strokeLinecap="square" />
      <path d="M10 10.5H15.5" stroke="currentColor" strokeWidth="1.5" strokeLinecap="square" opacity="0.45" />
    </svg>
  );
}
