#!/usr/bin/env python3
"""Fixed-background cover compositor. No generative face edits or scene cropping."""
import argparse
import hashlib
import io
import json
from pathlib import Path
import sys
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont, ImageStat

ROOT = Path(__file__).resolve().parents[1]
FORMATS = {
    '3x4': {
        'size': [1080, 1440],
        'profile': 'references/interaction-profile.json',
        'base': 'assets/covers/paper-blue-interaction-v4.png',
        'mask': 'assets/covers/black-gradient-v7.png',
        'manifest': 'assets/covers/template-manifest-v7.json',
    },
    '4x3': {
        'size': [1440, 1080],
        'profile': 'references/interaction-profile-4x3.json',
        'base': 'assets/covers/paper-blue-landscape-4x3-v1.png',
        'mask': None,
        'manifest': 'assets/covers/template-manifest-4x3-v3.json',
    },
    '16x9': {
        'size': [1920, 1080],
        'profile': 'references/interaction-profile-16x9.json',
        'base': 'assets/covers/paper-blue-landscape-16x9-v1.png',
        'mask': None,
        'manifest': 'assets/covers/template-manifest-16x9-v3.json',
    },
}
PROFILE, BASE, MASK, MANIFEST = (FORMATS['3x4'][k] for k in ('profile', 'base', 'mask', 'manifest'))


def require(ok, message):
    if not ok:
        raise ValueError(message)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def png(im):
    buffer = io.BytesIO()
    im.save(buffer, format='PNG')
    return buffer.getvalue()


def profile(root=ROOT, fmt='3x4'):
    require(fmt in FORMATS, f'Unknown format: {fmt}; use one of {", ".join(FORMATS)}')
    raw = (root / FORMATS[fmt]['profile']).read_bytes()
    p = json.loads(raw)
    require(p['size'] == FORMATS[fmt]['size'], 'Unsupported template size/version')
    g = p.get('black_gradient')
    if g is not None:
        require(
            g['interpolation'] in ('smoothstep', 'ease_out')
            and 0 <= g['start_y'] < g['end_y'] <= 1
            and 0 < g['max_alpha'] < 1,
            'Invalid continuous gradient',
        )
    return p, raw


def rgb(value):
    return tuple(bytes.fromhex(value.lstrip('#')))


def alpha_rows(p):
    h = p['size'][1]
    g = p.get('black_gradient')
    if g is None:
        return [0] * h
    values = []
    for row in range(h):
        t = max(0, min(1, (row / (h - 1) - g['start_y']) / (g['end_y'] - g['start_y'])))
        curve = 1 - (1 - t) ** 2 if g['interpolation'] == 'ease_out' else t * t * (3 - 2 * t)
        values.append(round(255 * g['max_alpha'] * curve))
    return values


def make_side_gradient(size, cfg, side='left'):
    w, h = size
    solid_to = cfg['solid_to']
    fade_end = cfg['fade_end']
    max_alpha = cfg['max_alpha']
    r, g, b = rgb(cfg.get('color', '#0D1117'))
    cols = []
    for x in range(w):
        nx = x / (w - 1)
        if side == 'left':
            t = max(0.0, min(1.0, (fade_end - nx) / max(1e-6, fade_end - solid_to)))
        else:
            t = max(0.0, min(1.0, (nx - (1.0 - fade_end)) / max(1e-6, fade_end - solid_to)))
        curve = t * t * (3 - 2 * t)
        cols.append(round(255 * max_alpha * curve))
    alpha = Image.frombytes('L', (w, h), bytes(cols) * h)
    mask = Image.new('RGBA', (w, h), (r, g, b, 0))
    mask.putalpha(alpha)
    return mask


def make_template(p, root=ROOT):
    w, h = p['size']
    asset = root / p['background']['asset']
    require(digest(asset.read_bytes()) == p['background']['sha256'], 'Reference background changed')
    with Image.open(asset) as source:
        require(source.size == (w, h), 'Fixed background dimensions differ')
        base = source.convert('RGBA')
    alpha = Image.frombytes('L', (w, h), b''.join(bytes([v]) * w for v in alpha_rows(p)))
    mask = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    mask.putalpha(alpha)
    return base, mask


def build_template(root=ROOT, fmt='3x4'):
    p, raw = profile(root, fmt)
    base, mask = make_template(p, root)
    base_rel, mask_rel, manifest_rel = (FORMATS[fmt][k] for k in ('base', 'mask', 'manifest'))
    payloads = {base_rel: png(base)}
    if mask_rel:
        payloads[mask_rel] = png(mask)
    record = {
        'template_id': p['template_id'],
        'profile_sha256': digest(raw),
        'files': {k: digest(v) for k, v in payloads.items()},
    }
    payloads[manifest_rel] = (json.dumps(record, indent=2) + '\n').encode()
    for rel, data in payloads.items():
        path = root / rel
        require(
            not path.exists() or path.read_bytes() == data,
            f'Template differs: {rel}; do not overwrite an active template',
        )
    for rel, data in payloads.items():
        path = root / rel
        if not path.exists():
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open('xb') as handle:
                handle.write(data)
    return record


def load_template(root=ROOT, fmt='3x4'):
    p, raw = profile(root, fmt)
    base_rel, mask_rel, manifest_rel = (FORMATS[fmt][k] for k in ('base', 'mask', 'manifest'))
    m = json.loads((root / manifest_rel).read_text())
    require(m['profile_sha256'] == digest(raw), 'Template profile/hash mismatch')
    rels = (base_rel, mask_rel) if mask_rel else (base_rel,)
    for rel in rels:
        require(digest((root / rel).read_bytes()) == m['files'][rel], f'Template asset/hash mismatch: {rel}')
    base = Image.open(root / base_rel).convert('RGBA')
    mask = Image.open(root / mask_rel).convert('RGBA') if mask_rel else Image.new('RGBA', tuple(p['size']), (0, 0, 0, 0))
    require(base.size == mask.size == tuple(p['size']), 'Template dimensions differ')
    require(base.getchannel('A').getextrema() == (255, 255), 'Background must be opaque')
    require(all(c.getextrema() == (0, 0) for c in mask.split()[:3]), 'Mask must be pure black')
    expected = b''.join(bytes([v]) * base.width for v in alpha_rows(p))
    require(mask.getchannel('A').tobytes() == expected, 'Actual alpha curve differs from profile')
    return p, base, mask, m


def shown(path):
    path = Path(path).resolve()
    repo = ROOT.parents[1]
    return str(path.relative_to(repo)) if path.is_relative_to(repo) else path.name


def font_file(spec, override=None):
    candidates = (
        [Path(override).expanduser()]
        if override
        else [
            Path.home() / 'Library/Fonts' / spec['filename'],
            Path('/Library/Fonts') / spec['filename'],
            ROOT / 'assets/fonts' / spec['filename'],
        ]
    )
    found = next((p for p in candidates if p.is_file()), None)
    require(found is not None, f'Missing real font: {spec["filename"]}; no substitution')
    f = ImageFont.truetype(str(found), 32)
    require(f.getname() == (spec['family'], spec['style']), f'Font identity mismatch: {f.getname()}')
    return found.resolve()


def measure_tracked(text, font, tracking=0, stroke_width=0):
    if not text:
        return (0, 0, 0, 0)
    probe = ImageDraw.Draw(Image.new('L', (1, 1)))
    x = 0.0
    min_y, max_y, max_x = 10**9, -10**9, 0.0
    for i, ch in enumerate(text):
        bb = probe.textbbox((x, 0), ch, font=font, stroke_width=stroke_width)
        min_y = min(min_y, bb[1])
        max_y = max(max_y, bb[3])
        max_x = max(max_x, bb[2])
        x += font.getlength(ch) + (tracking if i < len(text) - 1 else 0)
    return (0, int(min_y), int(round(max_x)), int(max_y))


def draw_tracked(draw, xy, text, font, fill, tracking=0, stroke_width=0):
    x, y = float(xy[0]), float(xy[1])
    for i, ch in enumerate(text):
        draw.text((x, y), ch, font=font, fill=fill, stroke_width=stroke_width, stroke_fill=fill)
        x += font.getlength(ch) + (tracking if i < len(text) - 1 else 0)
    return x - xy[0]


def draw_badges(draw, x, y, badges, fp, font_size=30, style='dark_glass'):
    ft = ImageFont.truetype(str(fp), font_size)
    cur_x = x
    pad_x, pad_y, gap = 20, 9, 14
    boxes = []
    max_h = 0
    for label in badges:
        require(isinstance(label, str) and label.strip(), 'Empty badge text')
        bb = draw.textbbox((0, 0), label, font=ft)
        tw, th = bb[2] - bb[0], bb[3] - bb[1]
        pw, ph = tw + pad_x * 2 + 16, th + pad_y * 2
        max_h = max(max_h, ph)
        if style == 'dark_glass':
            bg, border, fg, dot = (255, 255, 255, 26), (247, 147, 0, 225), (255, 255, 255, 255), (247, 147, 0, 255)
        else:
            bg, border, fg, dot = (255, 255, 255, 238), (7, 46, 206, 255), (22, 24, 29, 255), (247, 147, 0, 255)
        box = (cur_x, y, cur_x + pw, y + ph)
        draw.rounded_rectangle(box, radius=ph // 2, fill=bg, outline=border, width=3)
        cx_dot, cy_dot = cur_x + pad_x, y + ph // 2
        draw.ellipse((cx_dot - 5, cy_dot - 5, cx_dot + 5, cy_dot + 5), fill=dot)
        draw.text((cur_x + pad_x + 15 - bb[0], y + (ph - th) // 2 - bb[1]), label, font=ft, fill=fg)
        boxes.append(list(box))
        cur_x += pw + gap
    return boxes, max_h


def place_scene(path, p, anchor_cut=True, side='left'):
    with Image.open(path) as source:
        require(source.format == 'PNG' and 'A' in source.getbands(), 'Scene must be a PNG with real alpha')
        require(not getattr(source, 'is_animated', False), 'Animated scene is unsupported')
        im = source.convert('RGBA')
        bleed = set(filter(None, source.info.get('jacky_cover_bleed', '').split(',')))
    if p.get('strict_uncropped'):
        require(not bleed, 'Uncropped scene required: character edges must not be clipped (--bleed forbidden)')
    a = im.getchannel('A')
    require(a.getextrema() == (0, 255), 'Scene needs transparent background and opaque subjects')
    visible = sum(a.histogram()[1:]) / (im.width * im.height)
    require(visible < 0.85, 'Scene is almost a full background; no white/chessboard substitute')
    bbox = a.getbbox()
    require(bbox is not None, 'Scene is empty')
    subject = im.crop(bbox)
    w, h = p['size']
    sx0, sy0, sx1, sy1 = p['scene_box']
    align = p.get('scene_align', 'center')
    if side == 'right' and p['title'].get('layout') == 'side_split_dark':
        sx0, sx1 = 1.0 - sx1, 1.0 - sx0
        align = 'left' if align == 'right' else 'right'
    x0, y0, x1, y1 = round(sx0 * w), round(sy0 * h), round(sx1 * w), round(sy1 * h)

    solid = a.point(lambda v: 255 if v > 40 else 0).getbbox()

    def opaque_width(dy):
        return a.crop((solid[0], solid[3] - dy, solid[2], solid[3] - dy + 1)).point(
            lambda v: 1 if v > 200 else 0
        ).histogram()[1]

    near, higher = opaque_width(20), opaque_width(40)
    body_cut = near >= 0.15 * (solid[2] - solid[0]) and near >= 0.85 * higher
    anchored = body_cut and anchor_cut
    if anchored:
        y1 = round(h * p['body_cut_anchor_y'])
    bleed_left, bleed_right = 'left' in bleed, 'right' in bleed
    if bleed_left:
        x0 = 0
    if bleed_right:
        x1 = w
    scale = min((x1 - x0) / subject.width, (y1 - y0) / subject.height)
    size = (max(1, round(subject.width * scale)), max(1, round(subject.height * scale)))
    resized = subject.resize(size, Image.Resampling.LANCZOS)
    valign = p.get('scene_valign', 'top')
    x = (
        x1 - size[0]
        if bleed_right or (align == 'right' and not bleed_left)
        else x0
        if bleed_left or align == 'left'
        else x0 + ((x1 - x0) - size[0]) // 2
    )
    y = y1 - size[1] if (anchored or valign == 'bottom') else y0
    xy = (x, y)
    layer = Image.new('RGBA', (w, h))
    layer.alpha_composite(resized, xy)
    box = layer.getchannel('A').getbbox()
    require(box[0] >= x0 and box[1] >= y0 and box[2] <= x1 and box[3] <= y1, 'Scene exceeds fixed safe area')
    fade_height = p['scene_bottom_fade_px']
    fade_end = box[3]
    fade_start = max(box[1], fade_end - fade_height)
    if fade_height > 0:
        dissolve = Image.new('L', (w, h), 255)
        dd = ImageDraw.Draw(dissolve)
        for yy in range(fade_start, fade_end):
            v = (yy - fade_start) / max(1, fade_end - fade_start - 1)
            dd.line((0, yy, w - 1, yy), fill=round(255 * (1 - v * v * (3 - 2 * v))))
        layer.putalpha(ImageChops.multiply(layer.getchannel('A'), dissolve))
    return layer, {
        'source_size': list(im.size),
        'source_alpha_bbox': list(bbox),
        'placed_bbox_before_dissolve': list(box),
        'placed_bbox': list(layer.getchannel('A').getbbox()),
        'scale': scale,
        'source_upscaled': scale > 1,
        'bottom_dissolve_y': [fade_start, fade_end],
        'top_gap_px': box[1] - y0,
        'bleed_sides': [n for n, b in (('left', bleed_left), ('right', bleed_right)) if b],
        'body_cut_detected': body_cut,
        'body_cut_anchored': anchored,
        'transform': 'uniform whole-scene fit; bottom alpha dissolve into title shadow; no RGB/face edits',
    }


def render(scene_path, text, font=None, note_font=None, root=ROOT, fmt='3x4'):
    p, base, mask, manifest = load_template(root, fmt)
    t = p['title']
    layout = t.get('layout', 'block_centered_lines_left')
    is_split = layout in ('left_split', 'side_split_dark')
    side = text.get('side', 'left')
    require(side in ('left', 'right'), 'side must be "left" or "right"')
    if layout == 'side_split_dark' and side == 'right':
        base = base.transpose(Image.Transpose.FLIP_LEFT_RIGHT)

    scene_path = Path(scene_path).expanduser().resolve()
    scene, placement = place_scene(scene_path, p, anchor_cut=text.get('hide_cut_behind_title', True), side=side)
    lines = text.get('lines', [])
    w, h = p['size']
    require(
        (2 <= len(lines) <= 3) if is_split else len(lines) == 2,
        '2 or 3 title lines required for landscape split' if is_split else 'Exactly two title lines are required',
    )
    for line in lines:
        require(isinstance(line.get('text'), str) and line['text'].strip(), 'Empty title line')
        require('\n' not in line['text'], 'Title line contains newline')
        emphasis = line.get('emphasis')
        require(not emphasis or line['text'].count(emphasis) == 1, 'Emphasis must occur exactly once')

    fp = font_file(p['title'], font)
    if layout == 'side_split_dark' and side == 'right':
        left = round(w * (1.0 - t['right']))
        right = round(w * (1.0 - t['left']))
    else:
        left, right = round(w * t['left']), round(w * t['right'])

    text_color_key = t.get('text_color', 'white')
    emph_color_key = t.get('emphasis_color', 'orange')
    tracking = int(t.get('tracking', 0))
    stroke_w = int(t.get('stroke_width', 0))

    def measure_line_width(s, sz):
        ft_probe = ImageFont.truetype(str(fp), sz)
        if tracking or stroke_w:
            bb = measure_tracked(s, ft_probe, tracking=tracking, stroke_width=stroke_w)
            return bb[2] - bb[0]
        return ft_probe.getlength(s)

    def fill_size(s, cap=None):
        sz = min(t['max_auto_size'], cap) if cap else t['max_auto_size']
        while sz >= t['min_size'] and measure_line_width(s, sz) > right - left:
            sz -= 1
        require(sz >= t['min_size'], 'Title too long; do not squeeze glyphs')
        return sz

    ink = Image.new('RGBA', (w, h))
    draw = ImageDraw.Draw(ink)
    title_boxes = []
    title_runs = []
    badge_boxes = []
    badges = text.get('badges') or []
    require(isinstance(badges, list), 'badges must be a list of short strings')

    if is_split:
        defaults_key = 'line_sizes_3line' if (len(lines) == 3 and 'line_sizes_3line' in t) else 'line_sizes_default'
        defaults = t.get(defaults_key, [t['max_auto_size']] * len(lines))
        sizes = []
        for row, line in enumerate(lines):
            if 'size' in line:
                require(
                    isinstance(line['size'], int) and t['min_size'] <= line['size'] <= t['max_override_size'],
                    'Requested title size outside range',
                )
                require(
                    measure_line_width(line['text'], line['size']) <= right - left,
                    'Requested title size overflows; do not stretch or silently reflow',
                )
                sizes.append(line['size'])
            else:
                cap = defaults[min(row, len(defaults) - 1)]
                sizes.append(fill_size(line['text'], cap=cap))
        gaps_cfg = t.get('line_gaps', [t['line_gap']] * max(1, len(lines) - 1))
        line_gaps = [gaps_cfg[min(i, len(gaps_cfg) - 1)] for i in range(len(lines) - 1)]
        region_top = round(h * t['region_top']) + t['top_pad']
        bottom = h - round(h * t['bottom_margin'])

        badge_cfg = p.get('badges', {'font_size': 30, 'gap_to_title': 32, 'style': 'dark_glass'})
        badge_reserve_h = 0
        if badges:
            probe_img = Image.new('RGBA', (w, 120))
            _, bh = draw_badges(ImageDraw.Draw(probe_img), 0, 0, badges, fp, font_size=badge_cfg['font_size'], style=badge_cfg['style'])
            badge_reserve_h = bh + badge_cfg['gap_to_title']

        note_cfg = text.get('note')
        note_auto_below = bool(note_cfg and 'xy' not in note_cfg)
        note_reserve_h = 0
        if note_auto_below:
            nf_probe = font_file(p['note'], note_font)
            ns_probe = note_cfg.get('size', p['note'].get('default_size', 44))
            ft_np = ImageFont.truetype(str(nf_probe), ns_probe)
            nb_probe = (
                draw.multiline_textbbox((0, 0), note_cfg['text'], font=ft_np, spacing=round(ns_probe * 0.3))
                if '\n' in note_cfg['text']
                else draw.textbbox((0, 0), note_cfg['text'], font=ft_np, anchor='lt')
            )
            note_reserve_h = t.get('note_gap', 42) + (nb_probe[3] - nb_probe[1])

        def split_metrics(szs):
            bbs = [
                measure_tracked(line['text'], ImageFont.truetype(str(fp), s), tracking=tracking, stroke_width=stroke_w)
                for line, s in zip(lines, szs)
            ]
            total_h = badge_reserve_h + sum(b[3] - b[1] for b in bbs) + sum(line_gaps) + note_reserve_h
            return bbs, total_h

        while True:
            bbs, total_h = split_metrics(sizes)
            start_y = round(h * t['start_y']) if t.get('valign') == 'top' and 'start_y' in t else (h - total_h) // 2
            if start_y >= region_top and start_y + total_h <= bottom:
                break
            auto = [i for i, line in enumerate(lines) if 'size' not in line and sizes[i] > t['min_size']]
            require(auto, 'Title block too tall for the title region')
            for i in auto:
                sizes[i] -= 1

        y_cur = start_y
        if badges:
            badge_boxes, bh = draw_badges(
                draw, left, y_cur, badges, fp, font_size=badge_cfg['font_size'], style=badge_cfg['style']
            )
            for b_box in badge_boxes:
                require(b_box[2] <= right + 8, 'Badge overflows title column; shorten badges')
                require(scene.getchannel('A').crop(tuple(b_box)).getextrema()[1] <= 2, 'Badge overlaps foreground')
            y_cur += bh + badge_cfg['gap_to_title']

        for row, line in enumerate(lines):
            ft = ImageFont.truetype(str(fp), sizes[row])
            bb = bbs[row]
            lh = bb[3] - bb[1]
            dx = left - bb[0]
            dy = y_cur - bb[1]
            e = line.get('emphasis')
            if e:
                before, after = line['text'].split(e)
                cur_x = dx
                for fragment, ckey in [(before, text_color_key), (e, emph_color_key), (after, text_color_key)]:
                    if fragment:
                        adv = draw_tracked(
                            draw, (cur_x, dy), fragment, ft, fill=p['colors'][ckey], tracking=tracking, stroke_width=stroke_w
                        )
                        cur_x += adv + tracking
            else:
                draw_tracked(draw, (dx, dy), line['text'], ft, fill=p['colors'][text_color_key], tracking=tracking, stroke_width=stroke_w)
            box = [int(left), int(y_cur), int(left + (bb[2] - bb[0])), int(y_cur + lh)]
            require(
                box[0] >= left - 4 and box[2] <= right + 6 and box[1] >= region_top - 4 and box[3] <= bottom + 4,
                'Title overflow',
            )
            require(
                scene.getchannel('A').crop(tuple(box)).getextrema()[1] <= 2,
                'Title overlaps foreground; shorten title or adjust side/layout',
            )
            title_boxes.append(box)
            title_runs.append({'text': line['text'], 'emphasis': line.get('emphasis'), 'size': sizes[row], 'bbox': box})
            y_cur += lh + (line_gaps[row] if row < len(line_gaps) else 0)
        title_sizes = sizes
        size = max(sizes)
    else:
        line2_size = fill_size(lines[1]['text'])
        line1_units = sum(1 if ord(ch) > 0x2E80 else 0.5 for ch in lines[0]['text'] if not ch.isspace())
        line1_ratio = t['line1_ratio_short'] if line1_units <= t['short_line1_units'] else t['line1_ratio']
        sizes = []
        for row, line in enumerate(lines):
            if 'size' in line:
                require(
                    isinstance(line['size'], int) and t['min_size'] <= line['size'] <= t['max_override_size'],
                    'Requested title size outside range',
                )
                require(
                    ImageFont.truetype(str(fp), line['size']).getlength(line['text']) <= right - left,
                    'Requested title size overflows; do not stretch or silently reflow',
                )
                sizes.append(line['size'])
            elif row == 0:
                sizes.append(min(fill_size(line['text']), round(line2_size * line1_ratio), t['max_auto_size']))
            else:
                sizes.append(line2_size)

        def ink_boxes(szs):
            probe = ImageDraw.Draw(Image.new('L', (1, 1)))
            return [probe.textbbox((0, 0), line['text'], font=ImageFont.truetype(str(fp), s), anchor='ls') for line, s in zip(lines, szs)]

        region_top = round(h * t['region_top']) + t['top_pad']

        def block_metrics(szs):
            widths = [ImageFont.truetype(str(fp), s).getlength(line['text']) for line, s in zip(lines, szs)]
            side_m = round((w - max(widths)) / 2)
            margin = round(h * t['bottom_margin']) if 'bottom_margin' in t else min(round(side_m * t['bottom_margin_ratio']), round(0.14 * h))
            return widths, side_m, h - margin

        while True:
            boxes = ink_boxes(sizes)
            widths, block_x, bottom = block_metrics(sizes)
            if sum(b[3] - b[1] for b in boxes) + t['line_gap'] <= bottom - region_top:
                break
            auto = [i for i, line in enumerate(lines) if 'size' not in line and sizes[i] > t['min_size']]
            require(auto, 'Title block too tall for the title region')
            for i in auto:
                sizes[i] -= 1

        baselines = [0, 0]
        baselines[1] = bottom - boxes[1][3]
        baselines[0] = baselines[1] + boxes[1][1] - t['line_gap'] - boxes[0][3]
        for row, line in enumerate(lines):
            ft = ImageFont.truetype(str(fp), sizes[row])
            x = block_x + (round(max(widths) - widths[row]) if t.get('line_align') == 'right' else 0)
            baseline = baselines[row]
            box = draw.textbbox((x, baseline), line['text'], font=ft, anchor='ls')
            require(box[0] >= left - 1 and box[2] <= right + 1 and box[3] <= bottom + 1 and box[1] >= region_top - 1, 'Title overflow')
            if title_boxes:
                require(box[1] >= title_boxes[-1][3] + t['min_line_gap'], 'Title lines collide')
            e = line.get('emphasis')
            if e:
                before, after = line['text'].split(e)
                for fragment, offset, color in [
                    (before, 0, text_color_key),
                    (e, ft.getlength(before), emph_color_key),
                    (after, ft.getlength(before + e), text_color_key),
                ]:
                    if fragment:
                        draw.text((x + offset, baseline), fragment, font=ft, fill=p['colors'][color], anchor='ls')
            else:
                draw.text((x, baseline), line['text'], font=ft, fill=p['colors'][text_color_key], anchor='ls')
            title_boxes.append(list(box))
            title_runs.append({'text': line['text'], 'emphasis': line.get('emphasis'), 'size': sizes[row], 'bbox': list(box)})
        title_sizes = sizes
        size = max(sizes)
        if badges:
            badge_boxes, _ = draw_badges(draw, round(0.06 * w), round(0.036 * h), badges, fp, font_size=28, style='blue_outline')
            for b_box in badge_boxes:
                require(scene.getchannel('A').crop(tuple(b_box)).getextrema()[1] <= 2, 'Badge overlaps foreground')

    pre_mask = Image.alpha_composite(base, scene)
    if p.get('side_gradient'):
        side_mask = make_side_gradient((w, h), p['side_gradient'], side=side)
        under_text = Image.alpha_composite(Image.alpha_composite(base, side_mask), scene)
        mask = side_mask
    elif p.get('black_gradient') is None:
        under_text = pre_mask
    elif p.get('scene_over_mask'):
        under_text = Image.alpha_composite(Image.alpha_composite(base, mask), scene)
    else:
        under_text = Image.alpha_composite(pre_mask, mask)

    shadow = None
    if t.get('shadow'):
        sh = t['shadow']
        blurred = ink.getchannel('A').filter(ImageFilter.GaussianBlur(sh['blur'])).point(lambda v: round(v * sh['alpha']))
        shadow = Image.new('RGBA', (w, h), (0, 0, 0, 0))
        shadow.paste(Image.merge('RGBA', [Image.new('L', (w, h), 0)] * 3 + [blurred]), (0, sh['offset_y']))

    note_info = None
    if text.get('note'):
        note = text['note']
        nf = font_file(p['note'], note_font)
        ns = note.get('size', p['note'].get('default_size', 34))
        require(p['note']['min_size'] <= ns <= p['note']['max_size'], 'Handwritten note size outside profile')
        require(isinstance(note.get('text'), str) and all(part.strip() for part in note['text'].split('\n')), 'Invalid note')
        multi = '\n' in note['text']
        spacing = round(ns * 0.3)
        ft_note = ImageFont.truetype(str(nf), ns)
        if is_split and 'xy' not in note:
            nx = left
            ny = title_boxes[-1][3] + t.get('note_gap', 42)
            bb0 = (
                draw.multiline_textbbox((0, 0), note['text'], font=ft_note, spacing=spacing)
                if multi
                else draw.textbbox((0, 0), note['text'], font=ft_note, anchor='lt')
            )
            pos = (nx - bb0[0], ny - bb0[1])
            nb = (
                draw.multiline_textbbox(pos, note['text'], font=ft_note, spacing=spacing)
                if multi
                else draw.textbbox(pos, note['text'], font=ft_note, anchor='lt')
            )
            require(nb[0] >= round(0.04 * w) and nb[2] <= round(0.96 * w) and nb[1] >= 0 and nb[3] <= h - round(0.04 * h), 'Note outside safe gap')
        else:
            xy = note.get('xy')
            require(isinstance(xy, list) and len(xy) == 2, 'Note needs normalized xy')
            note_w = max(ft_note.getlength(part) for part in note['text'].split('\n'))
            nx = (
                min(b[0] for b in title_boxes)
                if xy[0] == 'title_left'
                else round(max(b[2] for b in title_boxes) - note_w)
                if xy[0] == 'title_right'
                else round(xy[0] * w)
            )
            pos = (nx, round(xy[1] * h))
            nb = (
                draw.multiline_textbbox(pos, note['text'], font=ft_note, spacing=spacing)
                if multi
                else draw.textbbox(pos, note['text'], font=ft_note, anchor='lt')
            )
            if is_split:
                require(nb[0] >= round(0.04 * w) and nb[2] <= round(0.96 * w) and nb[1] >= 0 and nb[3] <= h - round(0.04 * h), 'Note outside safe gap')
            else:
                require(nb[0] >= round(0.05 * w) and nb[2] <= round(0.95 * w) and nb[1] >= 0 and nb[3] < title_boxes[0][1] - 16, 'Note outside safe gap')
        require(scene.getchannel('A').crop(nb).getextrema()[1] <= 2, 'Note overlaps foreground; choose actual negative space')
        lum = ImageStat.Stat(under_text.convert('L').crop(nb)).mean[0]
        note_color = (
            p['colors'].get('sub', p['colors']['white'])
            if (layout == 'side_split_dark' and lum < 140)
            else p['colors'].get('sub', p['colors']['ink'])
            if (is_split and lum >= 140)
            else (p['colors']['ink'] if lum >= 140 else p['colors']['white'])
        )
        if multi:
            draw.multiline_text(pos, note['text'], font=ft_note, fill=note_color, spacing=spacing)
        else:
            draw.text(pos, note['text'], font=ft_note, fill=note_color, anchor='lt')
        note_info = {
            'font_file': shown(nf),
            'font_sha256': digest(nf.read_bytes()),
            'family_style': ft_note.getname(),
            'size': ns,
            'bbox': list(nb),
            'color': note_color,
        }

    final = Image.alpha_composite(Image.alpha_composite(under_text, shadow) if shadow else under_text, ink)
    g = p.get('black_gradient')
    alpha_samples = [mask.getpixel((0, round(y * (h - 1))))[3] for y in g['sample_y']] if g else [0] * 9
    report = {
        'template_id': p['template_id'],
        'format': fmt,
        'side': side if layout == 'side_split_dark' else None,
        'size': [w, h],
        'profile_sha256': manifest['profile_sha256'],
        'template_files': manifest['files'],
        'scene_file': shown(scene_path),
        'scene_sha256': digest(scene_path.read_bytes()),
        'scene': placement,
        'black_gradient': g,
        'side_gradient': p.get('side_gradient'),
        'alpha_8bit_samples': alpha_samples,
        'font_file': shown(fp),
        'font_sha256': digest(fp.read_bytes()),
        'font_family_style': ft.getname(),
        'font_size': size,
        'title_font_sizes': title_sizes,
        'title_runs': title_runs,
        'title_boxes': title_boxes,
        'badge_boxes': badge_boxes,
        'title_region_bbox': [0, round(h * p['title']['region_top']), w, h],
        'title_line_gap_px': title_boxes[1][1] - title_boxes[0][3],
        'note': note_info,
        'self_check': 'technical_checks_passed_visual_review_required',
        'user_acceptance': 'not_claimed',
        'visual_review_required': [
            'original-photo likeness and skin',
            'body orientation consistent and arms connected',
            'character edges strictly uncropped',
            'Yazai identity as 3D figure',
            'semantic relationship',
            'overall reference family and phone thumbnail',
        ],
    }
    layers = {'background.png': base, 'foreground.png': scene, 'black-mask.png': mask, 'pre-mask.png': pre_mask, 'text.png': ink}
    return final, report, layers


def save_result(image, report, layers, output, report_path, layers_dir=None):
    output, report_path = Path(output).resolve(), Path(report_path).resolve()
    require(output.suffix.lower() == '.png' and report_path.suffix.lower() == '.json', 'Output must be PNG; report must be JSON')
    payloads = {
        output: png(image.convert('RGB')),
        report_path: (json.dumps(report, ensure_ascii=False, indent=2) + '\n').encode(),
    }
    require(output != report_path, 'Output paths collide')
    if layers_dir:
        ld = Path(layers_dir).resolve()
        require(not ld.exists(), 'Layers directory exists; choose a new version')
        for name, im in layers.items():
            payloads[ld / name] = png(im)
        payloads[ld / 'thumbnail.png'] = png(
            image.resize((round(360 * image.width / image.height), 360), Image.Resampling.LANCZOS).convert('RGB')
        )
    require(all(not path.exists() for path in payloads), 'An output exists; never overwrite')
    created = []
    try:
        for path, data in payloads.items():
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open('xb') as handle:
                handle.write(data)
            created.append(path)
    except Exception:
        for path in created:
            path.unlink()
        raise


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--build-template', action='store_true')
    for name in ['scene', 'text', 'output', 'report', 'layers-dir', 'font', 'note-font']:
        ap.add_argument('--' + name)
    ap.add_argument('--format', default='3x4', choices=list(FORMATS), help='cover aspect ratio (default 3x4 portrait)')
    args = ap.parse_args()
    try:
        if args.build_template:
            require(not any([args.scene, args.text, args.output, args.report, args.layers_dir]), 'Build does not accept run arguments')
            print(json.dumps(build_template(fmt=args.format), indent=2))
            return 0
        require(all([args.scene, args.text, args.output, args.report]), 'Require --scene --text --output --report')
        image, record, layers = render(args.scene, json.loads(Path(args.text).read_text()), args.font, args.note_font, fmt=args.format)
        save_result(image, record, layers, args.output, args.report, args.layers_dir)
        print(json.dumps(record, ensure_ascii=False, indent=2))
        return 0
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print(f'ERROR: {exc}', file=sys.stderr)
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
