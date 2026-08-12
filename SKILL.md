---
name: make-color-stamp-poster
description: Create pixel-faithful travel posters from local JPG, JPEG, PNG, or WEBP photos by converting the full image to grayscale while preserving a precisely aligned color region inside a perforated postage-stamp frame. Use for city postcards, travel-vlog covers, photo zines, grayscale-and-color spotlight compositions, or requests resembling a movable color stamp window. Supports portrait, landscape, and square stamp layouts with optional date, label, city, and local-language text.
---

# Make Color Stamp Poster

Create the poster locally with `scripts/make_color_stamp_poster.py`. Do not send private photos to an image-generation service. Keep the source pixels intact; never redraw or hallucinate buildings, people, signs, or faces.

## Workflow

1. Inspect the input with `view_image` at high or original detail.
2. Choose a stamp mode:
   - `portrait`: default for people, streets, and vertical architecture.
   - `landscape`: use for coastlines, skylines, bridges, and broad scenery.
   - `square`: use only when the focal subject is compact.
3. Choose the photo crop focus and stamp center as normalized values from `0` to `1`. Keep the main subject inside the color window; intentional subject overlap across the stamp edge is allowed when it strengthens depth.
4. Run the script. Supply only text known from the user or photo metadata; do not guess a location from appearance. Omit unknown text.
5. Inspect the output with `view_image` at original detail.
6. Retry with adjusted `--focus-*`, `--stamp-center-*`, `--stamp-width`, or `--stamp-mode` if the composition cuts a face, hides the focal subject, clips text, or places the frame too close to an edge.
7. Deliver the PNG and report its dimensions. If a web photo was used, preserve its source link and attribution separately; never bundle third-party sample photos into this skill.

## Command

```powershell
python scripts/make_color_stamp_poster.py INPUT.jpg OUTPUT.png `
  --stamp-mode portrait `
  --stamp-center-x 0.58 --stamp-center-y 0.52 --stamp-width 0.54 `
  --focus-x 0.55 --focus-y 0.50 `
  --date "2026.08" --label "TRAVEL NOTES" `
  --city "TOKYO" --local-title "东京"
```

Use `--no-text` for a clean photo-only version. Run `python scripts/make_color_stamp_poster.py --help` for all options.

## Visual Rules

- Keep the full background neutral grayscale with moderate contrast; do not tint it warm or blue.
- Reuse the exact corresponding source pixels inside the stamp. The color crop and gray background must align without scale or perspective drift.
- Use an off-white paper border with evenly spaced concave perforations and a restrained soft shadow.
- Render typography in pure white without a visible black outline. Use only a subtle low-opacity shadow when required for readability.
- Keep the date at the upper left, the small label at the upper right, and the city/title at the lower right.
- Prefer one strong stamp rather than multiple frames or decorative elements.
- Preserve watermarks already present in a user-owned source. Do not add, remove, imitate, or crop around ownership marks unless the user has rights and explicitly requests it.

## QA Gate

Do not hand off until all checks pass:

- Output opens as RGB PNG at the requested canvas size.
- Background is grayscale and the stamp interior retains color.
- Color and grayscale structures meet at identical coordinates.
- Perforations remain visible on all four edges.
- The stamp stays within the canvas.
- No face or primary subject is accidentally clipped.
- Text remains within the color region and has no visible dark stroke.
- The output contains no invented branding, attribution, watermark, or location.

The script prints a JSON summary containing the resolved stamp box and output properties. Treat nonzero exit status as failure and fix the input or parameters before retrying.
