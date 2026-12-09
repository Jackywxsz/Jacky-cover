#!/usr/bin/env python3
"""Cosmic Little-Prince 3D Real-Person Cover Compositor (16:9, 4:3, 3:4).

Design invariants locked by Jacky (2026-12-10):
- Typography locked strictly to Alibaba-PuHuiTi-Bold.ttf, pure white (#FFFFFF) + brand orange (#F79300).
- Zero extra badges, capsules, arrows, or clutter — title + 3D Yazai metaphor + real person only.
- Landscape (16:9 / 4:3): horizontal text with true Y-axis 3D perspective (left edge vertical & anchored,
  right edge receding into depth by ~18 deg) + subtle 3D extrusion bevel; 4:3 protects dominant title width.
- Portrait (3:4): title placed cleanly at bottom, strictly horizontal (0 deg, no perspective tilt) over a
  color-matched deep cosmic gradient.
"""
import argparse
import hashlib
import json
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps, ImageStat

ROOT = Path(__file__).resolve().parents[1]
FONT_PATH = ROOT / "assets/fonts/Alibaba-PuHuiTi-Bold.ttf"

WHITE = (255, 255, 255, 255)
ORANGE = (247, 147, 0, 255)
EXTRUDE_WHITE = (138, 158, 178, 255)
EXTRUDE_ORANGE = (170, 78, 0, 255)
OUTLINE_DARK = (11, 19, 30, 255)

FORMATS = {
    "16x9": (1920, 1080),
    "4x3": (1440, 1080),
    "3x4": (1080, 1440),
}


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def split_emphasis(text: str, emphasis: str | None) -> list[tuple[str, tuple[int, int, int, int]]]:
    if not emphasis or emphasis not in text:
        return [(text, WHITE)]
    idx = text.index(emphasis)
    segs = []
    if idx > 0:
        segs.append((text[:idx], WHITE))
    segs.append((emphasis, ORANGE))
    after = text[idx + len(emphasis):]
    if after:
        segs.append((after, WHITE))
    return segs


def solve_persp_coeffs(dst_pts, src_pts):
    """Gaussian elimination for 8 perspective coefficients mapping dst(x,y) -> src(u,v)."""
    A, B = [], []
    for (x, y), (u, v) in zip(dst_pts, src_pts):
        A.append([x, y, 1.0, 0.0, 0.0, 0.0, -u * x, -u * y])
        B.append(float(u))
        A.append([0.0, 0.0, 0.0, x, y, 1.0, -v * x, -v * y])
        B.append(float(v))
    n = 8
    for i in range(n):
        piv = max(range(i, n), key=lambda r: abs(A[r][i]))
        A[i], A[piv] = A[piv], A[i]
        B[i], B[piv] = B[piv], B[i]
        div = A[i][i]
        for j in range(i, n):
            A[i][j] /= div
        B[i] /= div
        for r in range(n):
            if r != i:
                f = A[r][i]
                for j in range(i, n):
                    A[r][j] -= f * A[i][j]
                B[r] -= f * B[i]
    return B


def apply_y_perspective(im: Image.Image, angle_deg: float = 18.0, focal_ratio: float = 1.95) -> Image.Image:
    """True Y-axis 3D recession: left edge stays vertical at x=0, right edge recedes into screen depth."""
    if abs(angle_deg) < 1e-3:
        return im
    w, h = im.size
    rad = math.radians(angle_deg)
    cos_a, sin_a = math.cos(rad), math.sin(rad)
    f = w * focal_ratio
    x_right = (w * cos_a) * (f / (f + w * sin_a))
    scale_right = f / (f + w * sin_a)
    dy = (h * (1.0 - scale_right)) / 2.0
    src_pts = [(0, 0), (w, 0), (w, h), (0, h)]
    dst_pts = [(0, 0), (x_right, dy), (x_right, h - dy), (0, h)]
    coeffs = solve_persp_coeffs(dst_pts, src_pts)
    return im.transform((max(1, math.ceil(x_right)), h), Image.Transform.PERSPECTIVE, coeffs, resample=Image.Resampling.BICUBIC)


def prep_background(src: Image.Image, fmt: str, right_trim_px: int = 80) -> Image.Image:
    src = src.convert("RGBA")
    w, h = FORMATS[fmt]

    if fmt == "16x9":
        scale = h / src.height
        nw = round(src.width * scale)
        src_rs = src.resize((nw, h), Image.LANCZOS)
        extra = w - nw
        if extra <= 0:
            return ImageOps.fit(src, (w, h), method=Image.LANCZOS, centering=(0.65, 0.5))
        edge = src_rs.crop((0, 0, min(56, nw), h)).filter(ImageFilter.GaussianBlur(radius=16)).resize((1, h), Image.BILINEAR)
        overlap = min(260, nw // 3)
        ext = edge.resize((extra + overlap, h), Image.BILINEAR)
        canvas = Image.new("RGBA", (w, h))
        canvas.paste(ext, (0, 0))
        fcols = [round(255 * ((x / overlap) ** 2 * (3 - 2 * (x / overlap)))) if x < overlap else 255 for x in range(nw)]
        mask = Image.frombytes("L", (nw, h), bytes(fcols) * h)
        canvas.paste(src_rs, (extra, 0), mask)
        return canvas

    if fmt == "4x3":
        src_h = int(h * 0.89)
        src_w = round(src.width * (src_h / src.height))
        src_rs = src.resize((src_w, src_h), Image.LANCZOS)
        edge_col = src_rs.crop((0, 0, min(56, src_w), src_h)).filter(ImageFilter.GaussianBlur(radius=18)).resize((1, h), Image.BILINEAR)
        canvas = edge_col.resize((w, h), Image.BILINEAR)
        top_row = src_rs.crop((0, 0, src_w, min(44, src_h))).filter(ImageFilter.GaussianBlur(radius=18)).resize((w, 1), Image.BILINEAR).resize((w, h), Image.BILINEAR)
        b_rows = [round(255 * 0.80 * (max(0.0, (0.24 - y / h) / 0.24) ** 2)) for y in range(h)]
        canvas.paste(top_row, (0, 0), Image.frombytes("L", (w, h), b"".join(bytes([v]) * w for v in b_rows)))
        mask = Image.new("L", (src_w, src_h), 255)
        px = mask.load()
        fl, ft = min(190, src_w // 4), min(100, src_h // 5)
        for y in range(src_h):
            ty = min(1.0, y / max(1, ft))
            cy = ty * ty * (3 - 2 * ty)
            for x in range(src_w):
                tx = min(1.0, x / max(1, fl))
                cx = tx * tx * (3 - 2 * tx)
                px[x, y] = round(255 * cx * cy)
        canvas.paste(src_rs, (w - src_w + right_trim_px, h - src_h), mask)
        return canvas

    if fmt == "3x4":
        fitted = ImageOps.fit(src, (w, h), method=Image.LANCZOS, centering=(0.5, 0.35))
        # Sample deep cosmic hue from top-left sky for harmonious bottom scrim (never muddy flat gray)
        sky = fitted.crop((0, 0, int(w * 0.4), int(h * 0.25))).convert("RGB")
        med = ImageStat.Stat(sky).median
        base_rgb = (max(8, int(med[0] * 0.42)), max(14, int(med[1] * 0.45)), max(22, int(med[2] * 0.50)))
        start_y, end_y, max_alpha = 0.54, 0.90, 0.94
        rows = []
        for y in range(h):
            ny = y / (h - 1)
            t = max(0.0, min(1.0, (ny - start_y) / max(1e-6, end_y - start_y)))
            curve = t * t * (3 - 2 * t)
            rows.append(round(255 * max_alpha * curve))
        grad = Image.new("RGBA", (w, h), (*base_rgb, 0))
        grad.putalpha(Image.frombytes("L", (w, h), b"".join(bytes([v]) * w for v in rows)))
        fitted.alpha_composite(grad)
        return fitted

    raise ValueError(f"Unsupported format: {fmt}")


def measure_segs_width(draw: ImageDraw.ImageDraw, segs, font, tracking: int) -> int:
    total = 0
    for text, _ in segs:
        for ch in text:
            bb = draw.textbbox((0, 0), ch, font=font)
            total += (bb[2] - bb[0]) + tracking
    return max(0, total - tracking)


def render_3d_title_block(
    rows_spec: list[tuple[list, int, int, int]],
    angle_deg: float,
    depth: int,
    outline: int,
    extrude_dir: tuple[float, float] = (0.72, 0.35),
) -> Image.Image:
    """2x supersampled Alibaba PuHuiTi Bold block with 3D bevel extrusion and optional Y-axis perspective."""
    SS = 2
    probe = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    metrics = []
    max_w = 0
    total_h = 0
    for idx, (segs, sz, tr, gap) in enumerate(rows_spec):
        font = ImageFont.truetype(str(FONT_PATH), sz * SS)
        w_line = measure_segs_width(probe, segs, font, tr * SS)
        txt = "".join(t for t, _ in segs)
        bb_full = probe.textbbox((0, 0), txt, font=font)
        lh = bb_full[3] - bb_full[1]
        metrics.append((segs, sz * SS, tr * SS, gap * SS, lh, bb_full[1]))
        max_w = max(max_w, w_line)
        total_h += lh + (gap * SS if idx < len(rows_spec) - 1 else 0)

    pad = 84 * SS
    bw, bh = max_w + pad * 2, total_h + pad * 2
    block = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))

    # Soft ambient drop shadow
    amb = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
    ad = ImageDraw.Draw(amb)
    cur_y = pad
    for segs, sz, tr, gap, lh, top_off in metrics:
        font = ImageFont.truetype(str(FONT_PATH), sz)
        cur_x = pad
        for text, _ in segs:
            for ch in text:
                ad.text(
                    (cur_x + round(depth * extrude_dir[0] * SS), cur_y - top_off + round((depth + 9) * SS)),
                    ch, font=font, fill=(0, 0, 0, 150), stroke_width=(outline + 2) * SS, stroke_fill=(0, 0, 0, 150),
                )
                bb = ad.textbbox((0, 0), ch, font=font)
                cur_x += (bb[2] - bb[0]) + tr
        cur_y += lh + gap
    amb = amb.filter(ImageFilter.GaussianBlur(radius=14 * SS))
    block.alpha_composite(amb)

    # 3D extruded bevel stack
    d = ImageDraw.Draw(block)
    for step in range(depth * SS, 0, -SS):
        ox = round(step * extrude_dir[0])
        oy = round(step * extrude_dir[1])
        cur_y = pad
        for segs, sz, tr, gap, lh, top_off in metrics:
            font = ImageFont.truetype(str(FONT_PATH), sz)
            cur_x = pad
            for text, color in segs:
                ext_col = EXTRUDE_ORANGE if color == ORANGE else EXTRUDE_WHITE
                ratio = 0.62 + 0.38 * (1.0 - step / max(1, depth * SS))
                shaded = (int(ext_col[0] * ratio), int(ext_col[1] * ratio), int(ext_col[2] * ratio), 255)
                for ch in text:
                    d.text(
                        (cur_x + ox, cur_y - top_off + oy),
                        ch, font=font, fill=shaded, stroke_width=max(2, (outline - 2) * SS), stroke_fill=OUTLINE_DARK,
                    )
                    bb = d.textbbox((0, 0), ch, font=font)
                    cur_x += (bb[2] - bb[0]) + tr
            cur_y += lh + gap

    # Front face
    cur_y = pad
    for segs, sz, tr, gap, lh, top_off in metrics:
        font = ImageFont.truetype(str(FONT_PATH), sz)
        cur_x = pad
        for text, color in segs:
            for ch in text:
                d.text((cur_x, cur_y - top_off), ch, font=font, fill=color, stroke_width=outline * SS, stroke_fill=OUTLINE_DARK)
                d.text((cur_x, cur_y - top_off), ch, font=font, fill=color, stroke_width=2 * SS, stroke_fill=color)
                bb = d.textbbox((0, 0), ch, font=font)
                cur_x += (bb[2] - bb[0]) + tr
        cur_y += lh + gap

    bb = block.getbbox()
    cropped = block.crop(bb) if bb else block
    if abs(angle_deg) >= 0.5:
        cropped = apply_y_perspective(cropped, angle_deg=angle_deg, focal_ratio=1.95)
    return cropped.resize((max(1, round(cropped.width / SS)), max(1, round(cropped.height / SS))), Image.LANCZOS)


def fit_rows(lines_cfg: list[dict], default_sizes: list[int], max_width_px: int, trackings: list[int], gaps: list[int]):
    probe = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    rows_spec = []
    used_sizes = []
    n = len(lines_cfg)
    for idx, item in enumerate(lines_cfg):
        segs = split_emphasis(item["text"], item.get("emphasis"))
        sz = int(item.get("size", default_sizes[min(idx, len(default_sizes) - 1)]))
        tr = trackings[min(idx, len(trackings) - 1)]
        while sz > 48:
            font = ImageFont.truetype(str(FONT_PATH), sz)
            if measure_segs_width(probe, segs, font, tr) <= max_width_px:
                break
            sz -= 4
        gap = gaps[min(idx, len(gaps) - 1)] if idx < n - 1 else 0
        rows_spec.append((segs, sz, tr, gap))
        used_sizes.append(sz)
    return rows_spec, used_sizes


def compose(fmt: str, scene_path: Path, text_cfg: dict, output_path: Path, angle_override: float | None = None) -> dict:
    if fmt not in FORMATS:
        raise ValueError(f"Unsupported format {fmt}; choose from {list(FORMATS)}")
    lines_cfg = text_cfg.get("lines") or []
    if not (1 <= len(lines_cfg) <= 3):
        raise ValueError("text.lines must contain 1 to 3 short title lines")

    src = Image.open(scene_path)
    canvas = prep_background(src, fmt)
    w, h = canvas.size

    if fmt == "16x9":
        angle = 18.0 if angle_override is None else angle_override
        default_sizes = [126, 224, 224] if len(lines_cfg) == 3 else [180, 220]
        rows_spec, used_sizes = fit_rows(lines_cfg, default_sizes, max_width_px=860, trackings=[-2, -6, -6], gaps=[24, 18])
        title_img = render_3d_title_block(rows_spec, angle_deg=angle, depth=9, outline=4, extrude_dir=(0.72, 0.35))
        px = 78
        py = max(24, (h - title_img.height) // 2)
        placement = "left_perspective_3d"
    elif fmt == "4x3":
        angle = 18.0 if angle_override is None else angle_override
        default_sizes = [98, 174, 174] if len(lines_cfg) == 3 else [148, 176]
        rows_spec, used_sizes = fit_rows(lines_cfg, default_sizes, max_width_px=680, trackings=[-2, -5, -5], gaps=[18, 14])
        title_img = render_3d_title_block(rows_spec, angle_deg=angle, depth=8, outline=4, extrude_dir=(0.72, 0.35))
        px = 52
        py = max(24, int(h * 0.45) - title_img.height // 2)
        placement = "left_perspective_3d"
    else:  # 3x4 portrait: strictly horizontal at bottom (0 deg, NO tilt!), block centered with left-aligned lines
        angle = 0.0
        default_sizes = [92, 144, 144] if len(lines_cfg) == 3 else [110, 146]
        rows_spec, used_sizes = fit_rows(lines_cfg, default_sizes, max_width_px=int(w * 0.84), trackings=[-2, -4, -4], gaps=[16, 12])
        title_img = render_3d_title_block(rows_spec, angle_deg=0.0, depth=7, outline=4, extrude_dir=(0.25, 0.85))
        px = max(36, (w - title_img.width) // 2)
        py = max(24, h - 72 - title_img.height)
        placement = "bottom_straight_horizontal"

    canvas.alpha_composite(title_img, (px, py))
    output_path.parent.mkdir(parents=True, exist_ok=True)
    if output_path.suffix.lower() in (".jpg", ".jpeg"):
        canvas.convert("RGB").save(output_path, quality=95)
    else:
        canvas.convert("RGB").save(output_path)

    return {
        "template_id": f"jacky-cosmic-3d-{fmt}-v1",
        "format": fmt,
        "size": [w, h],
        "placement": placement,
        "perspective_angle_deg": angle,
        "font_file": str(FONT_PATH.relative_to(ROOT)),
        "font_sha256": sha256_file(FONT_PATH),
        "title_sizes": used_sizes,
        "title_bbox": [px, py, px + title_img.width, py + title_img.height],
        "scene_file": str(scene_path),
        "output_file": str(output_path),
    }


def main():
    ap = argparse.ArgumentParser(description="Compose Jacky Cosmic Little-Prince 3D cover (16:9 / 4:3 / 3:4)")
    ap.add_argument("--format", required=True, choices=["16x9", "4x3", "3x4"])
    ap.add_argument("--scene", required=True, help="Full-bleed opaque 3D cosmic scene image")
    ap.add_argument("--text", required=True, help="JSON file with lines:[{text, emphasis?, size?}]")
    ap.add_argument("--output", required=True)
    ap.add_argument("--report", help="Optional JSON report path")
    ap.add_argument("--angle", type=float, default=None, help="Override landscape Y-axis 3D angle (default 18 deg; ignored in 3:4)")
    args = ap.parse_args()

    cfg = json.loads(Path(args.text).read_text(encoding="utf-8"))
    report = compose(args.format, Path(args.scene), cfg, Path(args.output), angle_override=args.angle)
    if args.report:
        Path(args.report).parent.mkdir(parents=True, exist_ok=True)
        Path(args.report).write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
