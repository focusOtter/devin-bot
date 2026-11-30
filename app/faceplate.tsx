export function Faceplate() {
  return (
    <svg className="faceplate" viewBox="0 0 1280 720" focusable="false">
      <defs>
        <linearGradient id="shell" x2="0.8" y2="1" gradientUnits="objectBoundingBox">
          <stop stopColor="#49cce2" />
          <stop offset="0.45" stopColor="#28b5cf" />
          <stop offset="1" stopColor="#1189aa" />
        </linearGradient>
        <linearGradient id="shell-edge" x2="0.15" y2="1" gradientUnits="objectBoundingBox">
          <stop stopColor="#90e1ea" />
          <stop offset="0.34" stopColor="#30adc1" />
          <stop offset="1" stopColor="#09516b" />
        </linearGradient>
        <linearGradient id="recess" x2="0.04" y2="1" gradientUnits="objectBoundingBox">
          <stop stopColor="#115c7d" />
          <stop offset="0.12" stopColor="#0c789a" />
          <stop offset="0.30" stopColor="#1595b0" />
          <stop offset="0.73" stopColor="#1aa3bd" />
          <stop offset="1" stopColor="#24abc2" />
        </linearGradient>
        <linearGradient id="recess-edge" x2="0.1" y2="1" gradientUnits="objectBoundingBox">
          <stop stopColor="#075d7e" />
          <stop offset="0.52" stopColor="#168ca6" />
          <stop offset="1" stopColor="#48bed0" />
        </linearGradient>
        <linearGradient id="hole" x2="0.1" y2="1" gradientUnits="objectBoundingBox">
          <stop stopColor="#00131a" />
          <stop offset="1" stopColor="#153a45" />
        </linearGradient>
        <linearGradient id="lower-hole" x2="0.2" y2="1" gradientUnits="objectBoundingBox">
          <stop stopColor="#9eacbf" />
          <stop offset="1" stopColor="#ced6df" />
        </linearGradient>
      </defs>
      <path
        d="M301 8H979Q993 8 1004 19L1149 163Q1161 175 1161 191V529Q1161 545 1149 557L1004 701Q993 712 979 712H301Q287 712 276 701L131 557Q119 545 119 529V191Q119 175 131 163L276 19Q287 8 301 8Z"
        fill="url(#shell)"
        stroke="url(#shell-edge)"
        strokeWidth="3"
      />
      <path
        d="M489 105H791C818 105 833 124 833 148V168H855C959 168 1026 227 1026 333V429C1026 532 964 598 855 598H425C316 598 254 532 254 429V333C254 227 321 168 425 168H447V148C447 124 462 105 489 105Z"
        fill="url(#recess)"
        stroke="url(#recess-edge)"
        strokeWidth="4"
      />
      <g fill="url(#hole)" stroke="url(#shell-edge)" strokeWidth="3">
        <circle cx="365" cy="72" r="19" />
        <circle cx="915" cy="72" r="19" />
        <circle cx="365" cy="650" r="19" fill="url(#lower-hole)" />
        <circle cx="915" cy="650" r="19" fill="url(#lower-hole)" />
      </g>
    </svg>
  );
}
