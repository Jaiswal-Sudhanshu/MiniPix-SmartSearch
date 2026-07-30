import React from "react";

/**
 * MiniPIX logo.
 *
 * Note: this is a stylized SVG recreation using MiniPIX's real brand color
 * (#FF0091, taken from minipix.in's theme-color meta tag) since the
 * original raster logo asset isn't accessible from this build environment.
 * Swap the <svg> below for the real logo file (e.g. import a .svg/.png
 * from src/assets/) if you have access to MiniPIX's brand asset kit.
 */
export default function Logo({ className = "h-7 w-auto" }) {
  return (
    <svg viewBox="0 0 140 32" className={className} xmlns="http://www.w3.org/2000/svg" role="img" aria-label="MiniPIX">
      <circle cx="14" cy="16" r="14" fill="#FF0091" />
      <path d="M11 9.5L20.5 16L11 22.5V9.5Z" fill="white" />
      <text x="32" y="22" fontFamily="Arial, sans-serif" fontSize="18" fontWeight="700" fill="white">
        Mini<tspan fill="#FF0091">PIX</tspan>
      </text>
    </svg>
  );
}
