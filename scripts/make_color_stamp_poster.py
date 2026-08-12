from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

try:
    from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont, ImageOps
except ImportError as exc:  # pragma: no cover - dependency failure path
    raise SystemExit("Pillow is required. Install it with: python -m pip install Pillow") from exc


STAMP_ASPECTS = {"portrait": 0.73, "landscape": 1.35, "square": 1.0}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Create a grayscale travel poster with an aligned color postage-stamp window."
    )
    parser.add_argument("input", type=Path, help="Source JPG, PNG, or WEBP image")
    parser.add_argument("output", type=Path, help="Output PNG path")
    parser.add_argument("--canvas-width", type=int, default=1080)
    parser.add_argument("--canvas-height", type=int, default=1440)
    parser.add_argument("--focus-x", type=float, default=0.5, help="Horizontal cover-crop focus, 0..1")
    parser.add_argument("--focus-y", type=float, default=0.5, help="Vertical cover-crop focus, 0..1")
    parser.add_argument("--stamp-mode", choices=tuple(STAMP_ASPECTS), default="portrait")
    parser.add_argument("--stamp-center-x", type=float, default=0.5, help="Stamp center, 0..1")
    parser.add_argument("--stamp-center-y", type=float, default=0.52, help="Stamp center, 0..1")
    parser.add_argument("--stamp-width", type=float, default=0.54, help="Fraction of canvas width, 0.30..0.86")
    parser.add_argument("--date", default="")
    parser.add_argument("--label", default="TRAVEL NOTES")
    parser.add_argument("--city", default="")
    parser.add_argument("--local-title", default="")
    parser.add_argument("--no-text", action="store_true")
    parser.add_argument("--font", type=Path, help="Optional Latin font file")
    parser.add_argument("--cjk-font", type=Path, help="Optional CJK font file")
    parser.add_argument("--grayscale-contrast", type=float, default=1.08)
    return parser.parse_args()


def check_fraction(value: float, name: str) -> None:
    if not 0 <= value <= 1:
        raise ValueError(f"{name} must be between 0 and 1; got {value}")


def cover(image: Image.Image, size: tuple[int, int], focus: tuple[float, float]) -> Image.Image:
    src_w, src_h = image.size
    dst_w, dst_h = size
    scale = max(dst_w / src_w, dst_h / src_h)
    resized = image.resize(
        (round(src_w * scale), round(src_h * scale)), Image.Resampling.LANCZOS
    )
    max_x = max(0, resized.width - dst_w)
    max_y = max(0, resized.height - dst_h)
    left = round(max_x * focus[0])
    top = round(max_y * focus[1])
    return resized.crop((left, top, left + dst_w, top + dst_h))


def spaced_positions(length: int, radius: int, requested_step: int) -> list[int]:
    usable = max(1, length - radius * 2)
    count = max(2, round(usable / requested_step) + 1)
    return [round(radius + usable * index / (count - 1)) for index in range(count)]


def stamp_mask(size: tuple[int, int], notch_radius: int, step: int) -> Image.Image:
    width, height = size
    mask = Image.new("L", size, 255)
    draw = ImageDraw.Draw(mask)
    for x in spaced_positions(width, notch_radius, step):
        draw.ellipse(
            (x - notch_radius, -notch_radius, x + notch_radius, notch_radius), fill=0
        )
        draw.ellipse(
            (
                x - notch_radius,
                height - 1 - notch_radius,
                x + notch_radius,
                height - 1 + notch_radius,
            ),
            fill=0,
        )
    for y in spaced_positions(height, notch_radius, step):
        draw.ellipse(
            (-notch_radius, y - notch_radius, notch_radius, y + notch_radius), fill=0
        )
        draw.ellipse(
            (
                width - 1 - notch_radius,
                y - notch_radius,
                width - 1 + notch_radius,
                y + notch_radius,
            ),
            fill=0,
        )
    return mask


def font_candidates(cjk: bool) -> list[Path]:
    if cjk:
        return [
            Path("C:/Windows/Fonts/msyhbd.ttc"),
            Path("C:/Windows/Fonts/msyh.ttc"),
            Path("/System/Library/Fonts/PingFang.ttc"),
            Path("/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"),
        ]
    return [
        Path("C:/Windows/Fonts/arialbd.ttf"),
        Path("C:/Windows/Fonts/arial.ttf"),
        Path("/System/Library/Fonts/Helvetica.ttc"),
        Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"),
    ]


def load_font(size: int, explicit: Path | None = None, *, cjk: bool = False) -> ImageFont.FreeTypeFont:
    candidates = ([explicit] if explicit else []) + font_candidates(cjk)
    for candidate in candidates:
        if candidate and candidate.exists():
            return ImageFont.truetype(str(candidate), size=size)
    return ImageFont.load_default(size=size)


def fit_font(
    draw: ImageDraw.ImageDraw,
    text: str,
    max_width: int,
    start_size: int,
    explicit: Path | None,
    *,
    cjk: bool = False,
    minimum: int = 24,
) -> ImageFont.FreeTypeFont:
    for size in range(start_size, minimum - 1, -2):
        candidate = load_font(size, explicit, cjk=cjk)
        box = draw.textbbox((0, 0), text, font=candidate)
        if box[2] - box[0] <= max_width:
            return candidate
    return load_font(minimum, explicit, cjk=cjk)


def text_size(draw: ImageDraw.ImageDraw, text: str, chosen_font: ImageFont.ImageFont) -> tuple[int, int]:
    box = draw.textbbox((0, 0), text, font=chosen_font)
    return box[2] - box[0], box[3] - box[1]


def draw_soft_text(
    base: Image.Image,
    xy: tuple[int, int],
    text: str,
    chosen_font: ImageFont.ImageFont,
    *,
    shadow_opacity: int = 66,
) -> None:
    if not text:
        return
    shadow = Image.new("RGBA", base.size, (0, 0, 0, 0))
    shadow_draw = ImageDraw.Draw(shadow)
    shadow_draw.text(
        (xy[0] + 2, xy[1] + 2),
        text,
        font=chosen_font,
        fill=(0, 0, 0, shadow_opacity),
    )
    base.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(radius=1.3)))
    ImageDraw.Draw(base).text(xy, text, font=chosen_font, fill=(255, 255, 255, 255))


def resolve_stamp_box(args: argparse.Namespace) -> tuple[int, int, int, int]:
    canvas_w, canvas_h = args.canvas_width, args.canvas_height
    stamp_w = round(canvas_w * args.stamp_width)
    stamp_h = round(stamp_w / STAMP_ASPECTS[args.stamp_mode])
    max_h = round(canvas_h * 0.78)
    if stamp_h > max_h:
        ratio = max_h / stamp_h
        stamp_w = round(stamp_w * ratio)
        stamp_h = max_h
    requested_x = round(canvas_w * args.stamp_center_x - stamp_w / 2)
    requested_y = round(canvas_h * args.stamp_center_y - stamp_h / 2)
    x = min(max(requested_x, 0), canvas_w - stamp_w)
    y = min(max(requested_y, 0), canvas_h - stamp_h)
    return x, y, stamp_w, stamp_h


def create_poster(args: argparse.Namespace) -> dict[str, object]:
    if not args.input.is_file():
        raise FileNotFoundError(f"Input image not found: {args.input}")
    if args.output.suffix.lower() != ".png":
        raise ValueError("Output must use a .png extension")
    if args.canvas_width < 640 or args.canvas_height < 640:
        raise ValueError("Canvas width and height must each be at least 640 pixels")
    if not 0.30 <= args.stamp_width <= 0.86:
        raise ValueError("--stamp-width must be between 0.30 and 0.86")
    if not 0.7 <= args.grayscale_contrast <= 1.5:
        raise ValueError("--grayscale-contrast must be between 0.7 and 1.5")
    for value, name in (
        (args.focus_x, "--focus-x"),
        (args.focus_y, "--focus-y"),
        (args.stamp_center_x, "--stamp-center-x"),
        (args.stamp_center_y, "--stamp-center-y"),
    ):
        check_fraction(value, name)

    with Image.open(args.input) as opened:
        original = ImageOps.exif_transpose(opened).convert("RGB")
    if min(original.size) < 640:
        raise ValueError(f"Input is too small for a clean poster: {original.size}")

    canvas_size = (args.canvas_width, args.canvas_height)
    color = cover(original, canvas_size, (args.focus_x, args.focus_y))
    gray = ImageOps.grayscale(color)
    gray = ImageEnhance.Contrast(gray).enhance(args.grayscale_contrast)
    result = Image.merge("RGB", (gray, gray, gray)).convert("RGBA")

    x, y, width, height = resolve_stamp_box(args)
    border = max(18, round(min(width, height) * 0.045))
    notch_radius = max(8, round(border * 0.42))
    mask = stamp_mask((width, height), notch_radius, max(28, round(notch_radius * 2.7)))

    shadow_mask = mask.filter(ImageFilter.GaussianBlur(radius=max(10, border * 0.55)))
    shadow_patch = Image.new("RGBA", (width, height), (0, 0, 0, 96))
    empty = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    shadow = Image.composite(shadow_patch, empty, shadow_mask)
    result.alpha_composite(shadow, (x + 7, y + 11))

    paper = Image.new("RGBA", (width, height), (250, 250, 247, 255))
    result.alpha_composite(Image.composite(paper, empty, mask), (x, y))

    inner = (x + border, y + border, x + width - border, y + height - border)
    result.alpha_composite(color.crop(inner).convert("RGBA"), (inner[0], inner[1]))

    if not args.no_text:
        left, top, right, bottom = inner
        text_layer = Image.new("RGBA", canvas_size, (0, 0, 0, 0))
        text_draw = ImageDraw.Draw(text_layer)
        pad = max(20, round(width * 0.045))
        small_font = load_font(max(24, round(width * 0.050)), args.font)
        label_font = fit_font(
            text_draw,
            args.label,
            max(100, round((right - left) * 0.56)),
            max(23, round(width * 0.047)),
            args.font,
            minimum=19,
        )
        city_font = fit_font(
            text_draw,
            args.city,
            right - left - pad * 2,
            max(50, round(width * 0.115)),
            args.font,
            minimum=30,
        )
        local_font = fit_font(
            text_draw,
            args.local_title,
            right - left - pad * 2,
            max(21, round(width * 0.040)),
            args.cjk_font,
            cjk=True,
            minimum=18,
        )

        draw_soft_text(text_layer, (left + pad, top + pad), args.date, small_font)
        label_w, _ = text_size(text_draw, args.label, label_font)
        draw_soft_text(text_layer, (right - pad - label_w, top + pad), args.label, label_font)

        local_w, local_h = text_size(text_draw, args.local_title, local_font)
        local_y = bottom - pad - local_h
        draw_soft_text(
            text_layer,
            (right - pad - local_w, local_y),
            args.local_title,
            local_font,
        )
        city_w, city_h = text_size(text_draw, args.city, city_font)
        city_y = local_y - city_h - (12 if args.local_title else 0)
        draw_soft_text(
            text_layer,
            (right - pad - city_w, city_y),
            args.city,
            city_font,
        )
        result.alpha_composite(text_layer)

    args.output.parent.mkdir(parents=True, exist_ok=True)
    result.convert("RGB").save(args.output, format="PNG", optimize=True)
    with Image.open(args.output) as verification:
        if verification.size != canvas_size or verification.mode != "RGB":
            raise RuntimeError("Saved output failed size or color-mode verification")

    return {
        "input": str(args.input.resolve()),
        "output": str(args.output.resolve()),
        "source_size": list(original.size),
        "canvas_size": list(canvas_size),
        "stamp_mode": args.stamp_mode,
        "stamp_box": [x, y, width, height],
        "text_enabled": not args.no_text,
        "local_processing_only": True,
    }


def main() -> int:
    try:
        summary = create_poster(parse_args())
    except Exception as exc:  # noqa: BLE001 - CLI should produce one clean error
        print(f"error: {exc}", file=sys.stderr)
        return 1
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
