#!/usr/bin/env python3
"""给透明前景加白色贴纸描边和浅投影。
用法：sticker_edge.py <in.png> <out.png> [描边px=14] [--threshold 160] [--bleed left|right]

左、右、上加宽画布让描边完整；底边是身体腰线收口，不加描边。
默认严格校验左、右、上边缘零裁切（人物头、肩、手臂、芽仔必须完整留在画幅内），触边直接报错。
高阈值（默认 160）+ 开运算自动滤除生图里的半透明光雾、拖尾与杂散噪点，避免白边糊成块。"""
import sys
from pathlib import Path
from PIL import Image, ImageFilter
from PIL.PngImagePlugin import PngInfo

args = sys.argv[1:]
bleed = set()
threshold = 160
while '--bleed' in args:
    i = args.index('--bleed')
    bleed.add(args[i + 1])
    del args[i:i + 2]
while '--threshold' in args:
    i = args.index('--threshold')
    threshold = int(args[i + 1])
    del args[i:i + 2]
if not bleed <= {'left', 'right'}:
    sys.exit('--bleed 只能是 left 或 right')
if not (1 <= threshold <= 250):
    sys.exit('--threshold 必须在 1..250 之间')
src, out = args[0], args[1]
width = int(args[2]) if len(args) > 2 else 14
if Path(out).exists():
    sys.exit(f'已存在，不覆盖：{out}')

im = Image.open(src).convert('RGBA')
a = im.getchannel('A')
w, h = im.size
for name, box in [('left', (0, 0, 2, h)), ('right', (w - 2, 0, w, h)), ('top', (0, 0, w, 2))]:
    rows = a.crop(box).point(lambda v: 1 if v >= threshold else 0).histogram()[1] // 2
    if rows > 10 and name not in bleed:
        sys.exit(f'CROPPED {name}: {src}')

pad = width * 3
canvas = Image.new('RGBA', (w + pad * 2, h + pad * 2), (0, 0, 0, 0))
canvas.alpha_composite(im, (pad, pad))

# High threshold + morphological open eliminates semi-transparent glow/mist/trails before outlining.
alpha = canvas.getchannel('A').point(lambda v: 255 if v >= threshold else 0)
alpha = alpha.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.MaxFilter(3))

# Extend the bottom waist cut downward so no white outline forms along the bottom edge.
alpha.paste(
    alpha.crop((0, pad + h - 1, w + pad * 2, pad + h)).resize((w + pad * 2, pad + 1)),
    (0, pad + h - 1),
)
if 'left' in bleed:
    alpha.paste(alpha.crop((pad, 0, pad + 1, h + pad * 2)).resize((pad + 1, h + pad * 2)), (0, 0))
if 'right' in bleed:
    alpha.paste(alpha.crop((pad + w - 1, 0, pad + w, h + pad * 2)).resize((pad + 1, h + pad * 2)), (pad + w - 1, 0))

edge = alpha.filter(ImageFilter.MaxFilter(width * 2 + 1)).filter(ImageFilter.GaussianBlur(1.2))
edge = edge.point(lambda v: 255 if v > 120 else 0).filter(ImageFilter.GaussianBlur(0.8))
shadow = edge.filter(ImageFilter.GaussianBlur(width)).point(lambda v: v * 32 // 100)

result = Image.new('RGBA', canvas.size, (0, 0, 0, 0))
result.alpha_composite(Image.merge('RGBA', [Image.new('L', canvas.size, 0)] * 3 + [shadow]), (0, width // 2))
result.alpha_composite(Image.merge('RGBA', [Image.new('L', canvas.size, 255)] * 3 + [edge]))
result.alpha_composite(canvas)

meta = PngInfo()
meta.add_text('jacky_cover_bleed', ','.join(sorted(bleed)))
meta.add_text('jacky_cover_edge_threshold', str(threshold))
result.crop((
    pad if 'left' in bleed else 0,
    0,
    pad + w if 'right' in bleed else w + pad * 2,
    pad + h,
)).save(out, pnginfo=meta)
