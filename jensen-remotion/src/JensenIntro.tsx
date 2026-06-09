import React, { useMemo } from "react";
import {
  AbsoluteFill,
  interpolate,
  spring,
  useCurrentFrame,
  useVideoConfig,
  Sequence,
  staticFile,
} from "remotion";

// ── NVIDIA Brand Color ───────────────────────────────────────────────────────
const GREEN = "#76B900";
const GREEN_DIM = "rgba(118,185,0,0.18)";
const GREEN_GLOW = "rgba(118,185,0,0.55)";

// ── Utility ──────────────────────────────────────────────────────────────────
const clamp = (v: number, lo: number, hi: number) =>
  Math.min(Math.max(v, lo), hi);

// ── Background: white + radial noise texture ────────────────────────────────
const Background: React.FC = () => {
  const frame = useCurrentFrame();
  const noiseOffset = (frame * 0.4) % 100;
  return (
    <AbsoluteFill
      style={{
        background: `
          radial-gradient(ellipse at 60% 40%, rgba(118,185,0,0.07) 0%, transparent 70%),
          radial-gradient(ellipse at 20% 80%, rgba(0,0,0,0.04) 0%, transparent 60%),
          #f8f8f8
        `,
      }}
    >
      {/* SVG noise overlay */}
      <svg width="100%" height="100%" style={{ position: "absolute", opacity: 0.04 }}>
        <filter id="noise">
          <feTurbulence
            type="fractalNoise"
            baseFrequency="0.75"
            numOctaves="4"
            seed={Math.floor(noiseOffset)}
          />
          <feColorMatrix type="saturate" values="0" />
        </filter>
        <rect width="100%" height="100%" filter="url(#noise)" />
      </svg>
    </AbsoluteFill>
  );
};

// ── Scanner Line ─────────────────────────────────────────────────────────────
const ScannerLine: React.FC = () => {
  const frame = useCurrentFrame();
  const x = interpolate(frame % 120, [0, 120], [-4, 1924], {
    extrapolateRight: "clamp",
  });
  return (
    <div
      style={{
        position: "absolute",
        left: x,
        top: 0,
        width: 3,
        height: "100%",
        background: `linear-gradient(to bottom, transparent, ${GREEN_GLOW}, ${GREEN}, ${GREEN_GLOW}, transparent)`,
        boxShadow: `0 0 18px 6px ${GREEN_GLOW}`,
        opacity: 0.7,
      }}
    />
  );
};

// ── Corner Brackets ───────────────────────────────────────────────────────────
const Bracket: React.FC<{ x: number; y: number; rotate: number; frame: number }> = ({
  x, y, rotate, frame,
}) => {
  const scale = spring({ frame, fps: 30, from: 0, to: 1, config: { damping: 14, stiffness: 120 } });
  return (
    <div
      style={{
        position: "absolute",
        left: x,
        top: y,
        width: 60,
        height: 60,
        transform: `rotate(${rotate}deg) scale(${scale})`,
        borderTop: `3px solid ${GREEN}`,
        borderLeft: `3px solid ${GREEN}`,
        boxShadow: `0 0 10px ${GREEN_GLOW}`,
        opacity: 0.9,
      }}
    />
  );
};

const CornerBrackets: React.FC = () => {
  const frame = useCurrentFrame();
  return (
    <>
      <Bracket x={40} y={40} rotate={0} frame={frame} />
      <Bracket x={1820} y={40} rotate={90} frame={frame} />
      <Bracket x={40} y={980} rotate={270} frame={frame} />
      <Bracket x={1820} y={980} rotate={180} frame={frame} />
    </>
  );
};

// ── Matrix Data Streams ───────────────────────────────────────────────────────
const CHARS = "01アイウエオカキクケコNVIDIA><{}[]#$%@!";
const COLS = 32;

const MatrixStream: React.FC<{ col: number; frame: number }> = ({ col, frame }) => {
  const x = (1920 / COLS) * col;
  const speed = 0.6 + (col % 7) * 0.15;
  const offset = (col * 137) % 80;
  const chars = useMemo(
    () =>
      Array.from({ length: 22 }, (_, i) =>
        CHARS[Math.floor((frame * speed + i * 3.7 + offset) % CHARS.length)]
      ),
    [frame, speed, offset]
  );
  return (
    <div
      style={{
        position: "absolute",
        left: x,
        top: 0,
        display: "flex",
        flexDirection: "column",
        opacity: 0.13,
        fontFamily: "monospace",
        fontSize: 14,
        color: GREEN,
        letterSpacing: 2,
        userSelect: "none",
      }}
    >
      {chars.map((c, i) => (
        <span
          key={i}
          style={{
            opacity: 1 - i / 22,
            transform: `translateY(${((frame * speed * 8 + col * 40) % (1080 + 300)) - 300 + i * 22}px)`,
            position: "absolute",
          }}
        >
          {c}
        </span>
      ))}
    </div>
  );
};

const MatrixStreams: React.FC = () => {
  const frame = useCurrentFrame();
  return (
    <AbsoluteFill style={{ overflow: "hidden" }}>
      {Array.from({ length: COLS }, (_, i) => (
        <MatrixStream key={i} col={i} frame={frame} />
      ))}
    </AbsoluteFill>
  );
};

// ── Tech Rings ────────────────────────────────────────────────────────────────
const TechRings: React.FC = () => {
  const frame = useCurrentFrame();
  const rings = [
    { r: 340, speed: 0.4,  dash: "24 12", opacity: 0.18 },
    { r: 420, speed: -0.28, dash: "8 18",  opacity: 0.12 },
    { r: 510, speed: 0.18,  dash: "40 6",  opacity: 0.09 },
  ];
  return (
    <svg
      viewBox="0 0 1920 1080"
      width={1920}
      height={1080}
      style={{ position: "absolute", top: 0, left: 0 }}
    >
      {rings.map((ring, i) => (
        <circle
          key={i}
          cx={1350}
          cy={540}
          r={ring.r}
          fill="none"
          stroke={GREEN}
          strokeWidth={2}
          strokeDasharray={ring.dash}
          opacity={ring.opacity}
          transform={`rotate(${frame * ring.speed}, 1350, 540)`}
        />
      ))}
    </svg>
  );
};

// ── Floating Geometric Particles ─────────────────────────────────────────────
const PARTICLES = Array.from({ length: 18 }, (_, i) => ({
  id: i,
  x: 800 + ((i * 173) % 1000),
  y: (i * 97) % 1080,
  size: 10 + (i % 3) * 8,
  shape: i % 2 === 0 ? "triangle" : "hexagon",
  speed: 0.3 + (i % 5) * 0.12,
  phase: i * 0.8,
}));

const Particle: React.FC<{ p: (typeof PARTICLES)[0]; frame: number }> = ({ p, frame }) => {
  const floatY = Math.sin(frame * p.speed * 0.07 + p.phase) * 22;
  const rotate = frame * p.speed * 1.2;
  const opacity = 0.08 + Math.abs(Math.sin(frame * 0.04 + p.phase)) * 0.1;

  if (p.shape === "triangle") {
    return (
      <div
        style={{
          position: "absolute",
          left: p.x,
          top: p.y + floatY,
          width: 0,
          height: 0,
          borderLeft: `${p.size}px solid transparent`,
          borderRight: `${p.size}px solid transparent`,
          borderBottom: `${p.size * 1.7}px solid ${GREEN}`,
          transform: `rotate(${rotate}deg)`,
          opacity,
        }}
      />
    );
  }
  // Hexagon via SVG
  const s = p.size;
  const pts = Array.from({ length: 6 }, (_, i) => {
    const a = (Math.PI / 3) * i - Math.PI / 6;
    return `${s + s * Math.cos(a)},${s + s * Math.sin(a)}`;
  }).join(" ");
  return (
    <svg
      width={s * 2}
      height={s * 2}
      style={{
        position: "absolute",
        left: p.x,
        top: p.y + floatY,
        transform: `rotate(${rotate}deg)`,
        opacity,
        overflow: "visible",
      }}
    >
      <polygon points={pts} fill="none" stroke={GREEN} strokeWidth={1.5} />
    </svg>
  );
};

const Particles: React.FC = () => {
  const frame = useCurrentFrame();
  return (
    <AbsoluteFill>
      {PARTICLES.map((p) => (
        <Particle key={p.id} p={p} frame={frame} />
      ))}
    </AbsoluteFill>
  );
};

// ── Main Title: JENSEN HUANG ──────────────────────────────────────────────────
const MainTitle: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const scale = spring({
    frame,
    fps,
    from: 3,
    to: 1,
    config: { damping: 18, stiffness: 90, mass: 1.2 },
  });

  const opacity = interpolate(frame, [0, 10], [0, 1], {
    extrapolateRight: "clamp",
  });

  return (
    <div
      style={{
        position: "absolute",
        top: 160,
        left: 0,
        right: 0,
        textAlign: "center",
        transform: `scale(${scale})`,
        opacity,
      }}
    >
      {/* Glow shadow layer */}
      <div
        style={{
          fontFamily: "'Knewave', 'Anton', 'Impact', sans-serif",
          fontSize: 168,
          fontWeight: 900,
          color: "transparent",
          WebkitTextStroke: `2px ${GREEN}`,
          textShadow: `0 0 80px ${GREEN_GLOW}, 0 0 30px ${GREEN_GLOW}`,
          letterSpacing: 8,
          lineHeight: 1,
          userSelect: "none",
          position: "absolute",
          width: "100%",
          top: 0,
          left: 0,
          opacity: 0.4,
        }}
      >
        JENSEN HUANG
      </div>
      {/* Solid text */}
      <div
        style={{
          fontFamily: "'Knewave', 'Anton', 'Impact', sans-serif",
          fontSize: 168,
          fontWeight: 900,
          color: GREEN,
          letterSpacing: 8,
          lineHeight: 1,
          userSelect: "none",
          textShadow: `0 4px 40px ${GREEN_GLOW}`,
        }}
      >
        JENSEN HUANG
      </div>
    </div>
  );
};

// ── Jensen Image with Glitch ──────────────────────────────────────────────────
const JensenImage: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const relativeFrame = frame - 40;

  const x = spring({
    frame: relativeFrame,
    fps,
    from: 600,
    to: 0,
    config: { damping: 16, stiffness: 100, mass: 1 },
  });

  const floatY = Math.sin(relativeFrame * 0.04) * 18;

  // Glitch: triggers every ~80 frames for 6 frames
  const glitchCycle = relativeFrame % 80;
  const isGlitching = glitchCycle < 6;
  const skewX = isGlitching ? Math.sin(glitchCycle * 3.1) * 6 : 0;
  const hueRotate = isGlitching ? glitchCycle * 30 : 0;

  const opacity = interpolate(relativeFrame, [0, 8], [0, 1], {
    extrapolateRight: "clamp",
  });

  return (
    <div
      style={{
        position: "absolute",
        right: 80 + x,
        bottom: 0,
        width: 680,
        height: 860,
        opacity,
        transform: `translateY(${floatY}px) skewX(${skewX}deg)`,
        filter: `drop-shadow(0 0 40px ${GREEN_GLOW}) hue-rotate(${hueRotate}deg)`,
        transition: "filter 0.05s",
      }}
    >
      {/* Glitch color-split overlay when glitching */}
      {isGlitching && (
        <>
          <img
            src={staticFile("jensen.png")}
            style={{
              position: "absolute",
              width: "100%",
              height: "100%",
              objectFit: "contain",
              objectPosition: "bottom",
              opacity: 0.5,
              transform: `translateX(${skewX * 2}px)`,
              filter: "hue-rotate(120deg)",
              mixBlendMode: "screen",
            }}
          />
          <img
            src={staticFile("jensen.png")}
            style={{
              position: "absolute",
              width: "100%",
              height: "100%",
              objectFit: "contain",
              objectPosition: "bottom",
              opacity: 0.5,
              transform: `translateX(${-skewX * 2}px)`,
              filter: "hue-rotate(-60deg)",
              mixBlendMode: "screen",
            }}
          />
        </>
      )}
      <img
        src={staticFile("jensen.png")}
        style={{
          width: "100%",
          height: "100%",
          objectFit: "contain",
          objectPosition: "bottom",
        }}
      />
    </div>
  );
};

// ── Glassmorphism HUD Panel ───────────────────────────────────────────────────
const HUDPanel: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const relativeFrame = frame - 40;

  const x = spring({
    frame: relativeFrame,
    fps,
    from: -700,
    to: 0,
    config: { damping: 20, stiffness: 80, mass: 1.3 },
  });

  const opacity = interpolate(relativeFrame, [0, 12], [0, 1], {
    extrapolateRight: "clamp",
  });

  // Text slide-in: staggered per line
  const makeTextX = (delay: number) =>
    spring({
      frame: relativeFrame - delay,
      fps,
      from: -600,
      to: 0,
      config: { damping: 22, stiffness: 70 },
    });

  const lines = [
    { label: "TITLE",    value: "CEO & Co-Founder",     delay: 4  },
    { label: "COMPANY",  value: "NVIDIA Corporation",    delay: 8  },
    { label: "FOUNDED",  value: "1993",                  delay: 12 },
    { label: "NET WORTH",value: "$100B+",                delay: 16 },
    { label: "HQ",       value: "Santa Clara, CA",       delay: 20 },
    { label: "VISION",   value: "Accelerated Computing",  delay: 24 },
  ];

  return (
    <div
      style={{
        position: "absolute",
        left: 60 + x,
        top: 320,
        width: 520,
        opacity,
        background: "rgba(10, 20, 0, 0.72)",
        backdropFilter: "blur(18px)",
        WebkitBackdropFilter: "blur(18px)",
        border: `1px solid ${GREEN}`,
        borderRadius: 4,
        padding: "36px 40px",
        clipPath:
          "polygon(0 0, calc(100% - 32px) 0, 100% 32px, 100% 100%, 32px 100%, 0 calc(100% - 32px))",
        boxShadow: `0 0 60px rgba(118,185,0,0.2), inset 0 0 30px rgba(118,185,0,0.05)`,
      }}
    >
      {/* Top accent bar */}
      <div
        style={{
          position: "absolute",
          top: 0,
          left: 0,
          right: 0,
          height: 3,
          background: `linear-gradient(to right, transparent, ${GREEN}, transparent)`,
        }}
      />

      {/* Status badge */}
      <div
        style={{
          display: "flex",
          alignItems: "center",
          gap: 10,
          marginBottom: 28,
        }}
      >
        <div
          style={{
            width: 10,
            height: 10,
            borderRadius: "50%",
            background: GREEN,
            boxShadow: `0 0 12px ${GREEN}`,
            animation: "pulse 1s infinite",
          }}
        />
        <span
          style={{
            fontFamily: "monospace",
            fontSize: 13,
            color: GREEN,
            letterSpacing: 4,
            textTransform: "uppercase",
          }}
        >
          // PROFILE LOADED
        </span>
      </div>

      {/* Data lines */}
      {lines.map((line, i) => (
        <div
          key={i}
          style={{
            transform: `translateX(${makeTextX(line.delay)}px)`,
            marginBottom: 18,
            overflow: "hidden",
          }}
        >
          <div
            style={{
              fontFamily: "monospace",
              fontSize: 11,
              color: "rgba(118,185,0,0.5)",
              letterSpacing: 3,
              marginBottom: 2,
            }}
          >
            [{line.label}]
          </div>
          <div
            style={{
              fontFamily: "monospace",
              fontSize: i === 0 ? 22 : 16,
              color: i === 0 ? GREEN : "#e8e8e8",
              fontWeight: i === 0 ? 700 : 400,
              letterSpacing: 1,
              textShadow: i === 0 ? `0 0 20px ${GREEN_GLOW}` : "none",
            }}
          >
            {line.value}
          </div>
        </div>
      ))}

      {/* Bottom accent */}
      <div
        style={{
          position: "absolute",
          bottom: 0,
          left: 0,
          right: 0,
          height: 2,
          background: `linear-gradient(to right, ${GREEN}, transparent)`,
          opacity: 0.6,
        }}
      />
    </div>
  );
};

// ── Subtitle tagline ──────────────────────────────────────────────────────────
const Tagline: React.FC = () => {
  const frame = useCurrentFrame();
  const opacity = interpolate(frame, [20, 40], [0, 1], { extrapolateRight: "clamp" });
  const y = interpolate(frame, [20, 50], [30, 0], { extrapolateRight: "clamp" });

  return (
    <div
      style={{
        position: "absolute",
        bottom: 60,
        left: 0,
        right: 0,
        textAlign: "center",
        opacity,
        transform: `translateY(${y}px)`,
      }}
    >
      <span
        style={{
          fontFamily: "monospace",
          fontSize: 22,
          color: "rgba(0,0,0,0.5)",
          letterSpacing: 10,
          textTransform: "uppercase",
        }}
      >
        The Man Who Owns the Future of AI
      </span>
      <div
        style={{
          width: 200,
          height: 2,
          background: `linear-gradient(to right, transparent, ${GREEN}, transparent)`,
          margin: "12px auto 0",
        }}
      />
    </div>
  );
};

// ── Root Composition ──────────────────────────────────────────────────────────
export const JensenIntro: React.FC = () => {
  const frame = useCurrentFrame();

  return (
    <AbsoluteFill style={{ overflow: "hidden" }}>
      {/* Layer 0 — Background */}
      <Background />

      {/* Layer 1 — Matrix data streams */}
      <MatrixStreams />

      {/* Layer 2 — Tech rings (behind Jensen) */}
      <TechRings />

      {/* Layer 3 — Floating particles */}
      <Particles />

      {/* Layer 4 — Main title pop-in */}
      <MainTitle />

      {/* Layer 5 — Jensen image (starts at frame 40) */}
      {frame >= 40 && <JensenImage />}

      {/* Layer 6 — HUD panel (starts at frame 40) */}
      {frame >= 40 && <HUDPanel />}

      {/* Layer 7 — Scanner line */}
      <ScannerLine />

      {/* Layer 8 — Corner brackets */}
      <CornerBrackets />

      {/* Layer 9 — Bottom tagline */}
      <Tagline />
    </AbsoluteFill>
  );
};
