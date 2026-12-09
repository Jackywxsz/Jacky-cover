#!/usr/bin/env python3
"""用 ZenMux 的 OpenAI Images 接口（/images/edits）生成一张透明背景图。

用法：zenmux_imagegen.py <输出.png> <提示词文件> <参考图1> [参考图2 ...]
参考图按顺序即提示词里的 image 1、image 2……一次全部上传。
API Key 从环境变量 ZENMUX_API_KEY 读，或用 ZENMUX_API_KEY_FILE 指向只含 key 的文件。
可选环境变量：ZENMUX_IMAGE_MODEL、ZENMUX_IMAGE_SIZE、ZENMUX_IMAGE_QUALITY。
文档：https://zenmux.ai/docs/guide/advanced/openai-image-generation.html
"""
import base64
import io
import json
import os
import sys
import urllib.error
import urllib.request
import uuid
from pathlib import Path

from PIL import Image, ImageOps

URL = "https://zenmux.ai/api/v1/images/edits"
MAX_SIDE = 2048  # 上传前把长边缩到这个尺寸，原照有十几 MB


def api_key() -> str:
    key = os.environ.get("ZENMUX_API_KEY", "").strip()
    key_file = os.environ.get("ZENMUX_API_KEY_FILE", "")
    if not key and key_file:
        key = Path(key_file).read_text().strip()
    if not key:
        sys.exit("缺少 ZENMUX_API_KEY（或 ZENMUX_API_KEY_FILE）")
    return key


def upload_bytes(path: Path) -> bytes:
    im = ImageOps.exif_transpose(Image.open(path))
    im.thumbnail((MAX_SIDE, MAX_SIDE), Image.LANCZOS)
    buf = io.BytesIO()
    im.convert("RGBA" if "A" in im.getbands() else "RGB").save(buf, "PNG")
    return buf.getvalue()


def main() -> None:
    if len(sys.argv) < 4:
        sys.exit(__doc__)
    out, prompt_file, refs = Path(sys.argv[1]), Path(sys.argv[2]), [Path(p) for p in sys.argv[3:]]
    if out.exists():
        sys.exit(f"已存在，不覆盖：{out}")
    for ref in refs:
        if not ref.is_file():
            sys.exit(f"参考图不存在：{ref}")
    key = api_key()
    background = os.environ.get("ZENMUX_IMAGE_BACKGROUND", "transparent").strip() or "transparent"
    fields = {
        "model": os.environ.get("ZENMUX_IMAGE_MODEL", "openai/gpt-image-2.6-sunburst"),
        "prompt": prompt_file.read_text(),
        "size": os.environ.get("ZENMUX_IMAGE_SIZE", "1536x1536"),
        "quality": os.environ.get("ZENMUX_IMAGE_QUALITY", "high"),
        "background": background,
        "output_format": "png",
        "input_fidelity": "high",
        "n": "1",
    }
    boundary = uuid.uuid4().hex
    body = io.BytesIO()
    for name, value in fields.items():
        body.write(f'--{boundary}\r\nContent-Disposition: form-data; name="{name}"\r\n\r\n'.encode())
        body.write(value.encode() + b"\r\n")
    for i, ref in enumerate(refs, 1):
        body.write(
            f'--{boundary}\r\nContent-Disposition: form-data; name="image[]"; filename="image{i}.png"\r\n'
            "Content-Type: image/png\r\n\r\n".encode()
        )
        body.write(upload_bytes(ref) + b"\r\n")
    body.write(f"--{boundary}--\r\n".encode())
    req = urllib.request.Request(
        URL,
        data=body.getvalue(),
        headers={"Authorization": f"Bearer {key}", "Content-Type": f"multipart/form-data; boundary={boundary}"},
    )
    try:
        with urllib.request.urlopen(req, timeout=900) as rsp:
            data = json.load(rsp)
    except urllib.error.HTTPError as err:
        sys.exit(f"ZenMux 返回 {err.code}：{err.read().decode(errors='replace')[:2000]}")
    item = (data.get("data") or [{}])[0]
    if item.get("b64_json"):
        png = base64.b64decode(item["b64_json"])
    elif item.get("url"):
        png = urllib.request.urlopen(item["url"], timeout=300).read()
    else:
        sys.exit(f"没有返回图片：{json.dumps(data, ensure_ascii=False)[:2000]}")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(png)
    im = Image.open(out)
    alpha = im.getchannel("A").getextrema() if "A" in im.getbands() else None
    print(f"OK {out} {im.size} {im.mode} alpha={alpha} model={fields['model']}")
    print("usage:", json.dumps(data.get("usage"), ensure_ascii=False))
    if background == "transparent" and (not alpha or alpha[0] > 0):
        print("WARN 输出没有透明区域：需要按 SKILL.md 用纯色底 + 抠图", file=sys.stderr)


if __name__ == "__main__":
    main()
