# Product motion library
Six original illustrative product scenes. These are conceptual representations, not screenshots or real account records.
The website uses the same frame-driven SVG scenes directly, with intersection-based playback, pause and reduced-motion support.
For MP4 exports, use Remotion 4.0.539 in a separate workspace with React 19 and the matching bundler/renderer. Copy motion/index.tsx.txt as index.tsx, motion/render.mjs and src/components/ProductMotion.tsx into that workspace (same folder), then run node render.mjs OUTPUT_DIR. The website requires no Remotion dependencies.

Los MP4 y fotogramas de referencia están disponibles en public/motion/.
