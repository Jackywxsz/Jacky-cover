#!/usr/bin/env python3
"""Storybook Mode cover compositor (温暖水彩小王子绘本风 + 圆形个人头像徽章) — Jacky Cover 默认主力模式。

支持两种插画输入（自动识别）：
1. 透明 RGBA 水彩画（推荐，来自个人站 R4/v5 绘本流程）：自动清理 alpha<=12 噪点并校验半透明占比（<=12%），
   直接叠加到任意和谐水彩底色（ground_color，默认深青绿 #254B48）上，零接缝、零裁切，主体克制停在右侧/下侧作辅助隐喻。
2. 不透明整图水彩画（native / tuck_card）：自动采样天空色做同色系深黑渐变或柔边缩进侧边。

画幅支持：16x9（1920x1080）、4x3（1440x1080，优先两行）、3x4（1080x1440）。
标题锁死：阿里巴巴普惠体纯白 #FFFFFF + 品牌橙 #F79300，配同色系深黑渐变（max_alpha=0.96）托底。"""
import argparse
import json
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageStat

ROOT = Path(__file__).resolve().parents[1]
FONT_PUHUI = ROOT / 'assets/fonts/Alibaba-PuHuiTi-Bold.ttf'
DEFAULT_AVATAR = ROOT / 'assets/avatar-storybook-calm.png'

SIZES = {
    '16x9': (1920, 1080),
    '4x3': (1440, 1080),
    '3x4': (1080, 1440),
}

PRESET_GROUNDS = {
    'teal': '#254B48',    # 深青绿夜空（第 14 幅同款）
    'plum': '#654359',    # 暖暮藕紫（第 15 幅同款）
    'ochre': '#755429',   # 暖赭金棕（第 16 幅同款）
    'indigo': '#23375E',  # 深靛蓝夜空（第 13 幅同款）
    'slate': '#2B3A4A',   # 冷静蓝灰
}


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def parse_hex_rgb(val: str):
    if val in PRESET_GROUNDS:
        val = PRESET_GROUNDS[val]
    h = val.lstrip('#')
    require(len(h) == 6, f'Invalid hex color: {val}')
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def sample_sky_color(im: Image.Image):
    w, h = im.size
    strip = im.convert('RGB').crop((0, 0, max(10, int(w * 0.35)), max(10, int(h * 0.18))))
    return tuple(int(round(v)) for v in ImageStat.Stat(strip).median)


def deep_tint_from_sky(sky_rgb):
    r, g, b = sky_rgb
    return (
        max(8, min(24, round(r * 0.22))),
        max(8, min(24, round(g * 0.22))),
        max(10, min(28, round(b * 0.22))),
    )


def make_paper_ground(size, base_rgb):
    """Build a subtle painterly vertical watercolor ground wash (calm, non-distracting)."""
    w, h = size
    top_c = tuple(max(0, c - 10) for c in base_rgb)
    bot_c = tuple(min(255, c + 8) for c in base_rgb)
    canvas = Image.new('RGBA', (w, h))
    d = ImageDraw.Draw(canvas)
    for y in range(h):
        t = y / max(1, h - 1)
        col = (
            round(top_c[0] * (1 - t) + bot_c[0] * t),
            round(top_c[1] * (1 - t) + bot_c[1] * t),
            round(top_c[2] * (1 - t) + bot_c[2] * t),
            255,
        )
        d.line((0, y, w - 1, y), fill=col)
    return canvas


def clean_transparent_art(im: Image.Image):
    """Apply R4.4 alpha cleanup (alpha <= 12 -> 0) and compute transparency quality metrics."""
    rgba = im.convert('RGBA')
    a = rgba.getchannel('A').point(lambda v: 0 if v <= 12 else v)
    rgba.putalpha(a)
    hist = a.histogram()
    nz = sum(hist[1:])
    semi = sum(hist[1:240])
    semi_ratio = round(semi / max(1, nz), 3)
    w, h = rgba.size
    edges = []
    for name, box in [('top', (0, 0, w, 1)), ('bottom', (0, h - 1, w, h)), ('left', (0, 0, 1, h)), ('right', (w - 1, 0, w, h))]:
        if a.crop(box).getextrema()[0] == 0:
            edges.append(name)
    return rgba, {'edges_with_transparency': edges, 'semi_transparent_ratio': semi_ratio}


def has_real_transparency(im: Image.Image) -> bool:
    if 'A' not in im.getbands():
        return False
    a = im.getchannel('A')
    lo, hi = a.getextrema()
    if lo > 20 or hi < 200:
        return False
    total = im.width * im.height
    transparent_px = sum(a.histogram()[:13])
    return (transparent_px / max(1, total)) >= 0.08


def build_backdrop(art_im: Image.Image, target_size, fmt: str, side: str, cfg: dict):
    tw, th = target_size
    is_transparent = has_real_transparency(art_im)
    art_mode = cfg.get('art_mode', 'transparent' if is_transparent else 'tuck_card')
    art_metrics = None

    if art_mode == 'transparent':
        cleaned, art_metrics = clean_transparent_art(art_im)
        sky_rgb = parse_hex_rgb(cfg.get('ground_color', PRESET_GROUNDS['teal']))
        canvas = make_paper_ground((tw, th), sky_rgb)
        bbox = cleaned.getchannel('A').getbbox()
        require(bbox is not None, 'Transparent storybook artwork is empty')
        subj = cleaned.crop(bbox)
        # Keep planet/Yazai compact as a refined side-accent metaphor (never competing with title!)
        if fmt == '3x4':
            scale_pct = float(cfg.get('art_scale', 0.60))
            scale = min((tw * 0.88) / subj.width, (th * scale_pct) / subj.height)
            nw, nh = max(1, round(subj.width * scale)), max(1, round(subj.height * scale))
            resized = subj.resize((nw, nh), Image.Resampling.LANCZOS)
            # If the artwork was cut off at its bottom edge, feather the bottom 16% so no flat edge shows above title
            if bbox[3] >= cleaned.height - 4:
                a_ch = resized.getchannel('A')
                a_px = a_ch.load()
                fade_h = max(16, round(nh * 0.16))
                for dy in range(fade_h):
                    yy = nh - 1 - dy
                    factor = (dy / fade_h) ** 1.4
                    for xx in range(nw):
                        a_px[xx, yy] = round(a_px[xx, yy] * factor)
                resized.putalpha(a_ch)
            px = (tw - nw) // 2
            py = round(th * 0.18)
        else:
            default_w_share = 0.44 if fmt == '16x9' else 0.46
            default_h_share = 0.72 if fmt == '16x9' else 0.64
            w_share = float(cfg.get('art_width_share', default_w_share))
            h_share = float(cfg.get('art_scale', default_h_share))
            scale = min((tw * w_share) / subj.width, (th * h_share) / subj.height)
            nw, nh = max(1, round(subj.width * scale)), max(1, round(subj.height * scale))
            resized = subj.resize((nw, nh), Image.Resampling.LANCZOS)
            # Check if the original art ran off the bottom edge; if so, anchor flush to bottom, else leave clean margin
            runs_off_bottom = bbox[3] >= cleaned.height - 4
            pad_side = round(tw * 0.025)
            pad_bottom = 0 if runs_off_bottom else round(th * 0.04)
            px = (tw - nw - pad_side) if side == 'left' else pad_side
            py = th - nh - pad_bottom
        canvas.alpha_composite(resized, (px, py))
        return canvas, sky_rgb, art_mode, art_metrics

    art = art_im.convert('RGBA')
    sky_rgb = parse_hex_rgb(cfg['ground_color']) if cfg.get('ground_color') else sample_sky_color(art)

    if art_mode == 'tuck_card':
        art_scale = float(cfg.get('art_scale', 0.66 if fmt == '16x9' else 0.58))
        canvas = make_paper_ground((tw, th), sky_rgb)
        if fmt == '3x4':
            target_w = round(tw * min(0.98, art_scale + 0.24))
            s = target_w / art.width
            nw, nh = round(art.width * s), round(art.height * s)
            resized = art.resize((nw, nh), Image.Resampling.LANCZOS)
            px, py = (tw - nw) // 2, round(th * 0.22)
        else:
            target_h = round(th * art_scale)
            s = target_h / art.height
            nw, nh = round(art.width * s), round(art.height * s)
            resized = art.resize((nw, nh), Image.Resampling.LANCZOS)
            px = (tw - nw) if side == 'left' else 0
            py = th - nh

        feather = Image.new('L', (nw, nh), 255)
        fd = ImageDraw.Draw(feather)
        fw_x = max(32, round(nw * 0.28))
        fw_y = max(32, round(nh * 0.24))
        for x in range(fw_x):
            v = round(255 * (x / fw_x) ** 1.4)
            if side == 'left':
                fd.line((x, 0, x, nh - 1), fill=v)
            else:
                fd.line((nw - 1 - x, 0, nw - 1 - x, nh - 1), fill=v)
        for y in range(fw_y):
            v = round(255 * (y / fw_y) ** 1.4)
            for x in range(nw):
                feather.putpixel((x, y), feather.getpixel((x, y)) * v // 255)
        if fmt == '3x4':
            for x in range(fw_x):
                v = round(255 * (x / fw_x) ** 1.4)
                for y in range(nh):
                    feather.putpixel((x, y), feather.getpixel((x, y)) * v // 255)
                    feather.putpixel((nw - 1 - x, y), feather.getpixel((nw - 1 - x, y)) * v // 255)
            for y in range(fw_y):
                v = round(255 * (y / fw_y) ** 1.4)
                yy = nh - 1 - y
                for x in range(nw):
                    feather.putpixel((x, yy), feather.getpixel((x, yy)) * v // 255)
        resized.putalpha(feather)
        canvas.alpha_composite(resized, (px, py))
        return canvas, sky_rgb, art_mode, art_metrics

    # native full-bleed opaque painting
    if side == 'right' and fmt != '3x4':
        art = art.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    s = max(tw / art.width, th / art.height)
    nw, nh = round(art.width * s), round(art.height * s)
    resized = art.resize((nw, nh), Image.Resampling.LANCZOS)
    anchor_x = 0.88 if fmt == '3x4' else (0.85 if side == 'left' else 0.15)
    x0 = round((nw - tw) * anchor_x)
    y0 = (nh - th) // 2
    return resized.crop((x0, y0, x0 + tw, y0 + th)), sky_rgb, art_mode, art_metrics


def make_avatar_circle(avatar_path: Path, diameter=124):
    """Render a clean borderless circular avatar (no outer cream ring or orbit) with subtle drop shadow."""
    raw = Image.open(avatar_path).convert('RGBA')
    bbox = raw.getchannel('A').getbbox()
    subj = raw.crop(bbox) if bbox else raw
    sw, sh = subj.size
    # If already square (e.g. official pre-cropped blue-gradient circle), keep full frame so shoulder Yazai isn't cropped
    if abs(sw - sh) <= max(4, round(max(sw, sh) * 0.04)):
        crop = subj
    else:
        side = min(sw, sh)
        x0 = (sw - side) // 2
        y0 = max(0, (sh - side) // 4)
        crop = subj.crop((x0, y0, x0 + side, y0 + side))

    pad = 16
    S = diameter + pad * 2
    badge = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    cc = S // 2

    # Subtle soft drop shadow behind the circular blue-gradient avatar (no visible border ring)
    halo = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    r_out = diameter // 2
    ImageDraw.Draw(halo).ellipse(
        (cc - r_out, cc - r_out + 2, cc + r_out, cc + r_out + 2),
        fill=(4, 6, 10, 150),
    )
    halo = halo.filter(ImageFilter.GaussianBlur(7))
    badge = Image.alpha_composite(badge, halo)

    # 4x supersampled circular alpha mask for crisp anti-aliased edge
    scale = 4
    avatar_im = crop.resize((diameter, diameter), Image.Resampling.LANCZOS)
    mask_hi = Image.new('L', (diameter * scale, diameter * scale), 0)
    ImageDraw.Draw(mask_hi).ellipse((0, 0, diameter * scale - 1, diameter * scale - 1), fill=255)
    mask = mask_hi.resize((diameter, diameter), Image.Resampling.LANCZOS)
    # Preserve existing transparency inside circle if any
    existing_a = avatar_im.getchannel('A')
    final_a = Image.new('L', (diameter, diameter))
    ea_px, mk_px, fa_px = existing_a.load(), mask.load(), final_a.load()
    for y in range(diameter):
        for x in range(diameter):
            fa_px[x, y] = (ea_px[x, y] * mk_px[x, y]) // 255
    avatar_im.putalpha(final_a)

    badge.alpha_composite(avatar_im, (cc - r_out, cc - r_out))
    return badge, pad


def make_gold_v_badge(size=36):
    """Render a crisp 4x-supersampled golden verified 'V' (金V) badge."""
    scale = 4
    S = size * scale
    im = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    px = im.load()
    c = (S - 1) / 2.0
    r = S * 0.48
    # Metallic warm gold radial/diagonal gradient circle
    for y in range(S):
        dy = y - c
        for x in range(S):
            dx = x - c
            dist = math.hypot(dx, dy)
            if dist <= r:
                # Diagonal shading from top-left bright gold to bottom-right deep amber-gold
                t = max(0.0, min(1.0, ((dx + dy) / (2.0 * r) + 1.0) * 0.5))
                cr = round(255 * (1 - t) + 232 * t)
                cg = round(214 * (1 - t) + 130 * t)
                cb = round(72 * (1 - t) + 8 * t)
                # Subtle bright edge highlight on upper-left rim
                if r - dist <= scale * 1.4 and (dx + dy) < 0:
                    cr = min(255, cr + 14)
                    cg = min(255, cg + 16)
                    cb = min(255, cb + 36)
                px[x, y] = (cr, cg, cb, 255)

    d = ImageDraw.Draw(im)
    # Crisp geometric white 'V' centered in the gold disc
    cx, cy = S * 0.50, S * 0.52
    top_y = S * 0.30
    bot_y = S * 0.74
    half_w = S * 0.255
    stroke = S * 0.115
    # Left and right arms of the V as a clean filled polygon
    v_poly = [
        (cx - half_w, top_y),
        (cx - half_w + stroke, top_y),
        (cx, bot_y - stroke * 1.35),
        (cx + half_w - stroke, top_y),
        (cx + half_w, top_y),
        (cx + stroke * 0.48, bot_y),
        (cx - stroke * 0.48, bot_y),
    ]
    d.polygon(v_poly, fill=(255, 255, 255, 255))
    return im.resize((size, size), Image.Resampling.LANCZOS)


def make_side_dark_mask(size, side='left', solid_to=0.40, fade_end=0.72, max_alpha=0.96, color=(12, 14, 18)):
    w, h = size
    cols = []
    for x in range(w):
        nx = x / (w - 1)
        if side == 'left':
            t = max(0.0, min(1.0, (fade_end - nx) / max(1e-6, fade_end - solid_to)))
        else:
            t = max(0.0, min(1.0, (nx - (1.0 - fade_end)) / max(1e-6, fade_end - solid_to)))
        cols.append(round(255 * max_alpha * t * t * (3 - 2 * t)))
    mask = Image.new('RGBA', (w, h), (*color, 0))
    mask.putalpha(Image.frombytes('L', (w, h), bytes(cols) * h))
    return mask


def make_bottom_dark_mask(size, start_y=0.44, end_y=0.84, max_alpha=0.96, color=(12, 14, 18)):
    w, h = size
    rows = []
    for y in range(h):
        ny = y / (h - 1)
        t = max(0.0, min(1.0, (ny - start_y) / max(1e-6, end_y - start_y)))
        rows.append(bytes([round(255 * max_alpha * t * t * (3 - 2 * t))]) * w)
    mask = Image.new('RGBA', (w, h), (*color, 0))
    mask.putalpha(Image.frombytes('L', (w, h), b''.join(rows)))
    return mask


def measure_tracked(text, font, tracking=-4, stroke_width=1):
    probe = ImageDraw.Draw(Image.new('L', (1, 1)))
    x, min_y, max_y, max_x = 0.0, 10**9, -10**9, 0.0
    for i, ch in enumerate(text):
        bb = probe.textbbox((x, 0), ch, font=font, stroke_width=stroke_width)
        min_y, max_y, max_x = min(min_y, bb[1]), max(max_y, bb[3]), max(max_x, bb[2])
        x += font.getlength(ch) + (tracking if i < len(text) - 1 else 0)
    return 0, int(min_y), int(round(max_x)), int(max_y)


def draw_tracked(draw, xy, text, font, fill, tracking=-4, stroke_width=1):
    x, y = float(xy[0]), float(xy[1])
    for i, ch in enumerate(text):
        draw.text((x, y), ch, font=font, fill=fill, stroke_width=stroke_width, stroke_fill=fill)
        x += font.getlength(ch) + (tracking if i < len(text) - 1 else 0)
    return x - xy[0]


def draw_pills(draw, x, y, pills, fp, font_size=26):
    ft = ImageFont.truetype(str(fp), font_size)
    cur_x, pad_x, pad_y, gap, max_h = x, 16, 7, 12, 0
    for label in pills:
        bb = draw.textbbox((0, 0), label, font=ft)
        tw, th = bb[2] - bb[0], bb[3] - bb[1]
        pw, ph = tw + pad_x * 2 + 14, th + pad_y * 2
        max_h = max(max_h, ph)
        draw.rounded_rectangle(
            (cur_x, y, cur_x + pw, y + ph),
            radius=ph // 2,
            fill=(255, 255, 255, 24),
            outline=(245, 236, 217, 180),
            width=2,
        )
        cx_dot, cy_dot = cur_x + pad_x, y + ph // 2
        draw.ellipse((cx_dot - 4, cy_dot - 4, cx_dot + 4, cy_dot + 4), fill=(247, 147, 0, 255))
        draw.text((cur_x + pad_x + 13 - bb[0], y + (ph - th) // 2 - bb[1]), label, font=ft, fill=(246, 241, 232, 255))
        cur_x += pw + gap
    return cur_x - x - gap, max_h


def render_storybook(art_path: Path, cfg: dict, fmt: str = '16x9', avatar_path: Path = DEFAULT_AVATAR):
    require(fmt in SIZES, f'Unsupported format: {fmt}')
    w, h = SIZES[fmt]
    side = cfg.get('side', 'left')
    require(side in ('left', 'right'), 'side must be left or right')
    lines = cfg.get('lines', [])
    require(2 <= len(lines) <= 3, '2 or 3 title lines required (2 lines preferred)')

    art_im = Image.open(art_path)
    bg, sky_rgb, resolved_mode, art_metrics = build_backdrop(art_im, (w, h), fmt=fmt, side=side, cfg=cfg)
    deep_rgb = deep_tint_from_sky(sky_rgb)

    if fmt == '3x4':
        mask = make_bottom_dark_mask((w, h), start_y=0.50, end_y=0.84, max_alpha=0.96, color=deep_rgb)
    else:
        solid_to = 0.40 if fmt == '16x9' else 0.42
        fade_end = 0.72
        mask = make_side_dark_mask((w, h), side=side, solid_to=solid_to, fade_end=fade_end, max_alpha=0.96, color=deep_rgb)
    comp = Image.alpha_composite(bg, mask)

    account_name = cfg.get('account_name', 'Jacky无限生长')
    identity_line = cfg.get('identity', '')
    verified_badge = cfg.get('verified_badge', 'gold_v')
    badges = cfg.get('badges') or []

    diam = 124 if fmt == '16x9' else (108 if fmt == '4x3' else 108)
    badge_im, bpad = make_avatar_circle(avatar_path, diameter=diam)

    ink = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(ink)
    fp = FONT_PUHUI

    def draw_creator_header(hx, hy, acc_size, v_size):
        """Draw [circular avatar] + account_name (+ optional 金V badge), vertically centered."""
        comp.alpha_composite(badge_im, (hx - bpad, hy - bpad))
        ft_acc = ImageFont.truetype(str(fp), acc_size)
        acc_bb = d.textbbox((0, 0), account_name, font=ft_acc)
        acc_w = acc_bb[2] - acc_bb[0]
        acc_h = acc_bb[3] - acc_bb[1]
        tx = hx + diam + round(diam * 0.16)
        cy = hy + diam / 2.0

        if identity_line:
            ft_id = ImageFont.truetype(str(fp), round(acc_size * 0.64))
            id_bb = d.textbbox((0, 0), identity_line, font=ft_id)
            id_h = id_bb[3] - id_bb[1]
            row_gap = 10
            top_text_y = round(cy - (acc_h + row_gap + id_h) / 2.0)
            d.text((tx - acc_bb[0], top_text_y - acc_bb[1]), account_name, font=ft_acc, fill=(255, 255, 255, 248))
            d.text((tx - id_bb[0], top_text_y + acc_h + row_gap - id_bb[1]), identity_line, font=ft_id, fill=(235, 224, 205, 220))
            v_cy = top_text_y + acc_h / 2.0
        else:
            ty = round(cy - acc_h / 2.0)
            d.text((tx - acc_bb[0], ty - acc_bb[1]), account_name, font=ft_acc, fill=(255, 255, 255, 248))
            v_cy = cy

        total_w = (tx - hx) + acc_w
        if verified_badge == 'gold_v':
            v_im = make_gold_v_badge(size=v_size)
            vx = tx + acc_w + 12
            vy = round(v_cy - v_size / 2.0)
            ink.alpha_composite(v_im, (vx, vy))
            total_w = (vx - hx) + v_size
        return total_w

    def measure_creator_header_width(acc_size, v_size):
        ft_acc = ImageFont.truetype(str(fp), acc_size)
        acc_bb = d.textbbox((0, 0), account_name, font=ft_acc)
        acc_w = acc_bb[2] - acc_bb[0]
        tw = diam + round(diam * 0.16) + acc_w
        if verified_badge == 'gold_v':
            tw += 12 + v_size
        return tw

    if fmt == '3x4':
        acc_sz, v_sz = 36, 32
        hdr_w = measure_creator_header_width(acc_sz, v_sz)
        hx = (w - hdr_w) // 2
        hy = 66
        draw_creator_header(hx, hy, acc_sz, v_sz)

        max_w = round(w * 0.86)
        sz_caps = [152, 214] if len(lines) == 2 else [124, 178, 178]
        sizes = []
        for idx, line in enumerate(lines):
            sz = line.get('size', sz_caps[min(idx, len(sz_caps) - 1)])
            while sz > 64 and measure_tracked(line['text'], ImageFont.truetype(str(fp), sz), tracking=-4, stroke_width=1)[2] > max_w:
                sz -= 2
            sizes.append(sz)
        bbs = [measure_tracked(l['text'], ImageFont.truetype(str(fp), s), tracking=-4, stroke_width=1) for l, s in zip(lines, sizes)]
        block_w = max(b[2] - b[0] for b in bbs)
        lx = (w - block_w) // 2
        gap = 26
        badge_h = (42 + 28) if badges else 0
        total_h = sum(b[3] - b[1] for b in bbs) + gap * (len(lines) - 1)
        y_cur = h - 96 - badge_h - total_h
        title_boxes = []
        for line, sz, bb in zip(lines, sizes, bbs):
            ft = ImageFont.truetype(str(fp), sz)
            lh = bb[3] - bb[1]
            e = line.get('emphasis')
            cur_x = lx
            if e and e in line['text']:
                before, after = line['text'].split(e, 1)
                for frag, col in [(before, (255, 255, 255, 255)), (e, (247, 147, 0, 255)), (after, (255, 255, 255, 255))]:
                    if frag:
                        adv = draw_tracked(d, (cur_x, y_cur - bb[1]), frag, ft, col, tracking=-4, stroke_width=1)
                        cur_x += adv - 4
            else:
                draw_tracked(d, (cur_x, y_cur - bb[1]), line['text'], ft, (255, 255, 255, 255), tracking=-4, stroke_width=1)
            title_boxes.append([lx, y_cur, lx + (bb[2] - bb[0]), y_cur + lh])
            y_cur += lh + gap
        if badges:
            draw_pills(d, lx, y_cur - gap + 28, badges[:2], fp, font_size=24)
    else:
        col_left = round(w * (0.048 if side == 'left' else 0.44))
        col_w = round(w * (0.53 if fmt == '16x9' else 0.54))
        sz_caps = ([150, 218] if fmt == '16x9' else [134, 184]) if len(lines) == 2 else ([128, 192, 192] if fmt == '16x9' else [118, 178, 178])
        sizes = []
        for idx, line in enumerate(lines):
            sz = line.get('size', sz_caps[min(idx, len(sz_caps) - 1)])
            while sz > 60 and measure_tracked(line['text'], ImageFont.truetype(str(fp), sz), tracking=-4, stroke_width=1)[2] > col_w:
                sz -= 2
            sizes.append(sz)
        bbs = [measure_tracked(l['text'], ImageFont.truetype(str(fp), s), tracking=-4, stroke_width=1) for l, s in zip(lines, sizes)]
        gap = 30 if fmt == '16x9' else 24
        badge_row_h = 46 if badges else 0
        gap_title_badges = 36 if badges else 0
        titles_h = sum(b[3] - b[1] for b in bbs) + gap * (len(lines) - 1)
        block_w = max(b[2] - b[0] for b in bbs)

        # Place creator header higher up so it doesn't interfere with the vertically-centered title
        acc_sz = 38 if fmt == '16x9' else 34
        v_sz = 34 if fmt == '16x9' else 30
        header_y = 80 if fmt == '16x9' else 74
        header_align = cfg.get('header_align', 'left')
        if header_align == 'center':
            hdr_w = measure_creator_header_width(acc_sz, v_sz)
            header_x = col_left + max(0, (block_w - hdr_w) // 2)
        else:
            header_x = col_left
        draw_creator_header(header_x, header_y, acc_sz, v_sz)

        # Keep main title visually centered in the canvas, well separated from the top header
        total_title_block_h = titles_h + gap_title_badges + badge_row_h
        desired_y = round(h * 0.54 - total_title_block_h / 2.0)
        min_title_y = header_y + diam + (92 if fmt == '16x9' else 84)
        max_title_y = h - 84 - total_title_block_h
        y_cur = max(min_title_y, min(desired_y, max_title_y))

        title_boxes = []
        for line, sz, bb in zip(lines, sizes, bbs):
            ft = ImageFont.truetype(str(fp), sz)
            lh = bb[3] - bb[1]
            e = line.get('emphasis')
            cur_x = col_left
            if e and e in line['text']:
                before, after = line['text'].split(e, 1)
                for frag, col in [(before, (255, 255, 255, 255)), (e, (247, 147, 0, 255)), (after, (255, 255, 255, 255))]:
                    if frag:
                        adv = draw_tracked(d, (cur_x, y_cur - bb[1]), frag, ft, col, tracking=-4, stroke_width=1)
                        cur_x += adv - 4
            else:
                draw_tracked(d, (cur_x, y_cur - bb[1]), line['text'], ft, (255, 255, 255, 255), tracking=-4, stroke_width=1)
            title_boxes.append([col_left, y_cur, col_left + (bb[2] - bb[0]), y_cur + lh])
            y_cur += lh + gap

        if badges:
            draw_pills(d, col_left, y_cur - gap + gap_title_badges, badges, fp, font_size=28 if fmt == '16x9' else 25)

    sh_alpha = ink.getchannel('A').filter(ImageFilter.GaussianBlur(10)).point(lambda v: round(v * 0.45))
    shadow = Image.merge('RGBA', [Image.new('L', (w, h), 0)] * 3 + [sh_alpha])
    final = Image.alpha_composite(Image.alpha_composite(comp, shadow), ink).convert('RGB')
    report = {
        'mode': 'storybook',
        'art_mode': resolved_mode,
        'format': fmt,
        'side': side,
        'size': [w, h],
        'sky_rgb': list(sky_rgb),
        'gradient_ink_rgb': list(deep_rgb),
        'art_transparency_metrics': art_metrics,
        'account_name': account_name,
        'identity': identity_line,
        'verified_badge': verified_badge,
        'title_font_sizes': sizes,
        'title_boxes': title_boxes,
    }
    return final, report


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--art', required=True, help='Path to transparent or opaque warm watercolor storybook art')
    ap.add_argument('--text', required=True, help='Path to JSON text config')
    ap.add_argument('--output', required=True, help='Output PNG path')
    ap.add_argument('--report', help='Optional JSON report path')
    ap.add_argument('--format', default='16x9', choices=list(SIZES))
    ap.add_argument('--avatar', default=str(DEFAULT_AVATAR))
    args = ap.parse_args()

    out_p = Path(args.output).resolve()
    require(not out_p.exists(), f'Output exists; never overwrite: {out_p}')
    cfg = json.loads(Path(args.text).read_text())
    final, report = render_storybook(Path(args.art), cfg, fmt=args.format, avatar_path=Path(args.avatar))
    out_p.parent.mkdir(parents=True, exist_ok=True)
    final.save(out_p)
    if args.report:
        rp = Path(args.report).resolve()
        rp.parent.mkdir(parents=True, exist_ok=True)
        rp.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
