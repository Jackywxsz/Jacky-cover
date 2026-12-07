#!/usr/bin/env python3
"""生成动作库带编号总览图（Contact Sheet），用于出方案与选动作。
用法：pose_sheet.py [输出路径.jpg] [--dir 动作目录] [--cols 5]"""
import argparse
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]


def build_sheet(pose_dir: Path, out_path: Path, cols: int = 5, cell: int = 320):
    poses = sorted(p for p in pose_dir.glob('*.png') if not p.name.startswith('.'))
    if not poses:
        raise ValueError(f'No PNG poses found in {pose_dir}')
    rows = (len(poses) + cols - 1) // cols
    sheet = Image.new('RGB', (cols * cell, rows * (cell + 40)), (242, 245, 249))
    draw = ImageDraw.Draw(sheet)
    font_path = ROOT / 'assets/fonts/Alibaba-PuHuiTi-Bold.ttf'
    font = ImageFont.truetype(str(font_path), 20) if font_path.is_file() else ImageFont.load_default()
    for idx, p in enumerate(poses):
        with Image.open(p) as src:
            orig_size = src.size
            im = src.convert('RGBA')
        im.thumbnail((cell - 16, cell - 16), Image.Resampling.LANCZOS)
        r, c = divmod(idx, cols)
        x0, y0 = c * cell, r * (cell + 40)
        bg = Image.new('RGB', (cell - 8, cell - 8), (222, 226, 232))
        bg.paste(im, ((cell - 8 - im.width) // 2, (cell - 8 - im.height) // 2), im)
        sheet.paste(bg, (x0 + 4, y0 + 36))
        draw.text((x0 + 10, y0 + 8), f'{p.stem} ({orig_size[0]}x{orig_size[1]})', font=font, fill=(24, 28, 36))
    out_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_path, quality=88)
    return out_path, [p.stem for p in poses]


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('output', nargs='?', default=str(ROOT / 'assets/poses/contact-sheet.jpg'))
    ap.add_argument('--dir', dest='pose_dir', default=str(ROOT / 'assets/poses'))
    ap.add_argument('--cols', type=int, default=5)
    args = ap.parse_args()
    out, names = build_sheet(Path(args.pose_dir), Path(args.output), cols=args.cols)
    print(f'OK {out} ({len(names)} poses): {", ".join(names)}')


if __name__ == '__main__':
    main()
