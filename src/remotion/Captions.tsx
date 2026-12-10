// One-word captions, to the spec measured on the reference (report: editing, captions and audio):
//   white #FCFCFC fill, 4 px black outline, hard black shadow at (+2, +2) with no blur, x-height 36 px, cap height 44 px,
//   baseline at y = 680 of 960 as measured by the analysis; 682 here after matching glyph boxes on two reference frames, centred, never wraps, hard switch on the word's first frame, never blank
//   once speech has started, holds through pauses. All pixel values scale with the frame height.
// Captions are drawn in the DOM above the 3D canvas, so they are never shaken or motion-blurred.
import React, { useEffect, useState } from "react";
import { continueRender, delayRender, staticFile, useCurrentFrame, useVideoConfig } from "remotion";

export type Caption = { w: string; f: number }; // text as displayed, first frame

const FONT = "CaptionFont";
// Poppins metrics (units per em 1000): ascender 1050, x-height 548
const EM_PER_XHEIGHT = 1 / 0.548, ASCENT = 1.05;
export const CAPTION_TUNE = { xHeight: 36, baseline: 682, outline: 2.5, shadow: 2 }; // at 960 px frame height
// 2026-12-06 (the user): white only, a thin dark outline plus a soft shadow, a quick pop-in with a small bounce, kept inside
// the safe zone (a long word shrinks to fit 78 % of the width).

export const useCaptionFont = () => {
  const [ready, setReady] = useState(false);
  useEffect(() => {
    const h = delayRender("caption font");
    const face = new FontFace(FONT, `url(${staticFile("fonts/Poppins-Bold.ttf")})`);
    face.load().then((f) => {
      (document.fonts as unknown as { add: (f: FontFace) => void }).add(f);
      setReady(true);
      continueRender(h);
    });
  }, []);
  return ready;
};

export const Captions: React.FC<{ captions: Caption[] }> = ({ captions }) => {
  const frame = useCurrentFrame();
  const { height, width } = useVideoConfig();
  const ready = useCaptionFont();
  let word: string | null = null, since = 0;
  for (const c of captions) if (c.f <= frame) { word = c.w; since = frame - c.f; } else break;
  if (!ready || word === null) return null;
  const k = height / 960, full = CAPTION_TUNE.xHeight * EM_PER_XHEIGHT * k;
  const size = Math.min(full, (width * 0.78) / (word.length * 0.62));   // Poppins Bold averages ~0.62 em per letter
  // pop: 0.55 -> 1.12 by frame 3 -> 1.0 by frame 6
  const pop = since >= 6 ? 1 : since < 3 ? 0.55 + (1.12 - 0.55) * (since / 3) : 1.12 - 0.12 * ((since - 3) / 3);
  const base: React.CSSProperties = {
    position: "absolute", left: 0, width, textAlign: "center", whiteSpace: "nowrap",
    top: CAPTION_TUNE.baseline * k - ASCENT * size, fontFamily: FONT, fontSize: size, lineHeight: 1.4, fontWeight: 700,
    WebkitTextStroke: `${CAPTION_TUNE.outline * 2 * k}px #101014`, paintOrder: "stroke fill", letterSpacing: 0,
    transform: `scale(${pop})`, transformOrigin: `50% ${ASCENT * size}px`,
  };
  const s = CAPTION_TUNE.shadow * k;
  return <div style={{ ...base, color: "#FFFFFF", textShadow: `0 ${s}px ${s * 4}px rgba(0,0,0,0.65)` }}>{word}</div>;
};

/** Caption text rules measured on the reference: lowercase (also at sentence starts), no punctuation except
 *  apostrophes, capitals only for "I" and listed names, sound-effect words in ALL CAPS. */
export const captionText = (spoken: string, names: string[] = [], sfx: string[] = []) => {
  const bare = spoken.replace(/[^\p{L}\p{N}'’-]/gu, "").replace(/’/g, "'");
  const low = bare.toLowerCase();
  if (sfx.some((x) => x.toLowerCase() === low)) return bare.toUpperCase();
  const name = names.find((x) => x.toLowerCase() === low);
  if (name) return name;
  if (low === "i" || low.startsWith("i'")) return "I" + low.slice(1);
  return low;
};
