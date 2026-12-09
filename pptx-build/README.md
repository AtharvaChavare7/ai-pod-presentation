# Building the editable PowerPoint

1. Serve the deck: `python -m http.server 3000` from the repo root.
2. `node pptx-build/extract.js <outdir>` captures each slide's art without text (`bg*.png`) and every text block (`meta.json`).
3. `node pptx-build/build-editable.js <outdir> . "AI Pod - Your AI Intern Just Started.pptx"` places the art, real text boxes and the videos.

Needs `playwright` and `pptxgenjs`. Install the fonts in `fonts/` (Geist, Geist Mono, Instrument Serif) on any computer that opens the deck.
