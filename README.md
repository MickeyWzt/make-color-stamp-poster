# Make Color Stamp Poster

[English](README.md) | [简体中文](README.zh-CN.md)

Turn one photograph into a pixel-aligned travel poster: the full scene becomes grayscale while one perforated postage-stamp window keeps the original color.

![Color stamp poster example](examples/demo-poster.png)

## Gallery

Every poster below was processed locally by this Skill. The four fictional source scenes were created specifically for this repository, so no third-party stock photos are redistributed.

| Portrait street | Landscape railway |
| --- | --- |
| ![Fictional city street poster](examples/demo-poster.png) | ![Fictional alpine railway poster](examples/alpine-landscape-poster.png) |

| Rainy night | Square coast |
| --- | --- |
| ![Fictional rainy alley poster](examples/rainy-alley-portrait-poster.png) | ![Fictional Mediterranean coast poster](examples/coast-square-poster.png) |

The composition is deterministic and local. The script does not redraw the photograph, call a network service, or invent image content; the color window reuses the exact source pixels at the same coordinates.

## Features

- Portrait, landscape, and square stamp layouts
- Pixel-aligned grayscale background and color window
- Perforated off-white paper edge with a soft shadow
- Optional date, label, city, and local-language title
- Optional text-free output
- JPG, JPEG, PNG, and WEBP input; RGB PNG output
- Local-only processing with Pillow
- Codex Skill metadata included

## Install as a Codex Skill

Clone the repository into your Codex skills directory:

```powershell
git clone https://github.com/MickeyWzt/make-color-stamp-poster.git "$HOME/.codex/skills/make-color-stamp-poster"
python -m pip install -r "$HOME/.codex/skills/make-color-stamp-poster/requirements.txt"
```

Then invoke it in a new Codex task:

```text
Use $make-color-stamp-poster to turn this photo into a travel poster.
Use a portrait stamp, date 2026.08, city CHENGDU, and local title 成都.
```

## Use the script directly

```powershell
python scripts/make_color_stamp_poster.py input.jpg output.png `
  --stamp-mode portrait `
  --stamp-center-x 0.58 --stamp-center-y 0.52 --stamp-width 0.54 `
  --focus-x 0.55 --focus-y 0.50 `
  --date "2026.08" --label "TRAVEL NOTES" `
  --city "TOKYO" --local-title "东京"
```

Use `--no-text` for a clean version. Run the script with `--help` to see all controls.

## Privacy and image rights

The included script performs no uploads and imports no networking library. You remain responsible for having the rights to process and publish your source photograph. Existing ownership marks are preserved by default.

The repository's demonstration scenes were generated specifically for this project with OpenAI's image-generation tool. They do not depict identified real locations or people. No third-party stock photo is bundled. The original file for the first example is included so the local transformation can be reproduced; the additional gallery entries keep only the processed outputs to keep the repository smaller.

## License

Code and Skill instructions are available under the [MIT License](LICENSE).
