---
name: jacky-cover
description: 制作 Jacky 视频封面（默认 16:9 / 4:3 横版与 3:4 竖版三画幅）：默认走「温暖水彩小王子绘本风 + 圆形个人头像徽章」（个人站 R4/v5 透明水彩绘本插画 + 协调低饱和底色 + 同色系深黑渐变 + 锁死阿里巴巴普惠体白橙短标题 + 固定温和真人圆窗），另保留「纸蓝真人 3D 贴纸风」作为可选真人出镜模式。用于 Jacky Cover、JK Cover、Jacky 封面。
---

# Jacky Cover

**默认主力路线：温暖水彩小王子绘本风 + 圆形个人头像徽章**（下文第 1 节）。当某期选题需要真人半身大面积出镜或贴入大块正面产品真截图时，可选用**模式二：纸蓝真人 3D 贴纸风**（下文第 2 节）。

**核心视觉铁律（全模式通用）**：
- **短标题原则**：主标题精炼在 **4–9 字**（数据/证明放 `badges` 圆角胶囊），16:9 用 2 行，**4:3 尽量 2 行（实在排不下才 3 行）**。
- **标题配色锁死**：阿里巴巴普惠体粗体（`Alibaba-PuHuiTi-Bold.ttf`），纯白 `#FFFFFF` + 品牌橙 `#F79300`，配扎实深黑渐变（`max_alpha=0.96`）托底，确保在 B 站 / YouTube / 抖音精选 / 视频号缩略图里 0.5 秒读完。
- **底色灵活协调、插画克制辅助**：默认绘本路线不锁死单一背景色，可随主题选用深青绿 `#254B48`、暖暮紫 `#654359`、暖赭金 `#755429`、深靛蓝 `#23375E` 等低饱和深调；水彩隐喻插画收小精巧摆在侧边做辅助理解，不抢标题主视觉。
- **质检红线**：交付前必须放大核查脸部/圆窗清晰度、芽仔造型（严格 1 只、双绿叶、无五官黑面罩、红臂纹、灰腿纹、胸前蓝红双键）、边缘无脏灰雾、标题零碰撞，并看 320×180 / 240×180 缩略图。

---

## 1. 默认主力模式：温暖水彩小王子绘本风（+ 圆形个人头像徽章）

完整生图提示词模板、三张参考图用法与六条避坑红线见 [storybook-guide.md](references/storybook-guide.md)。

```
选题与短标题 → 定底色 {GROUND} → 生成或复用透明水彩绘本画 → compose_storybook_cover.py 合成 16:9 / 4:3 / 3:4 → 放大与缩略图质检
```

### 1.1 生成（或复用）透明水彩绘本插画

- 如果个人站「无限创作」已有本期对应的透明水彩绘本原图（RGBA `.png` / `.webp`），**直接复用，无需重画**。
- 需要新画时，照 [storybook-guide.md](references/storybook-guide.md) 写 `<项目>/prompt-art-v1.txt`（公共 v5 底板 + 8 字段 `{SCENE}`，先写定 `{GROUND}` 底色），用 `scripts/zenmux_imagegen.py` **严格按顺序传三张参考图**：

```sh
ZENMUX_API_KEY_FILE=~/.config/zenmux/api_key ZENMUX_IMAGE_SIZE=1024x1024 \
python3 scripts/zenmux_imagegen.py <项目>/art-raw-v1.png <项目>/prompt-art-v1.txt \
  assets/storybook-refs/yazai-character.webp \
  assets/storybook-refs/style-green-planet.png \
  assets/storybook-refs/anchor-16-top10-skills.webp
```

> 参考图锚点均已内置在 `assets/storybook-refs/`（Image 3 可在 `anchor-14-personal-site.webp`、`anchor-15-oil-flywheel.webp`、`anchor-16-top10-skills.webp` 中任选一张）。

### 1.2 一键合成 16:9 / 4:3 / 3:4 三画幅

写 `<项目>/text-storybook.json`：

```json
{
  "side": "left",
  "ground_color": "indigo",
  "account_name": "Jacky无限生长",
  "identity": "科技自媒体",
  "verified_badge": "gold_check",
  "lines": [
    {"text": "2026年度必用"},
    {"text": "10大Skill", "emphasis": "10大Skill"}
  ]
}
```

- `ground_color`：支持预设名 `indigo`（`#23375E`，冷暖对比强、与蓝渐变头像最协调）/ `teal`（`#254B48`，深青绿小王子夜空）/ `plum`（`#654359`）/ `slate`（`#2B3A4A`）/ `ochre`（`#755429`），或任意十六进制色值。**配色避坑**：因主标题锁死品牌橙 `#F79300`，优先选用深靛蓝、深青绿等冷调深底色拉开冷暖对比，避免使用橙棕色系底色与标题撞色。
- `side`：横版标题位置，`"left"`（默认）或 `"right"`（一键左右互换）。
- `art_mode`：留空时自动检测——透明 RGBA 绘本画自动走 `transparent`（自动清理 `alpha <= 12`、校验半透明占比 `<= 12%` 并合理放大让芽仔与标题视线齐平）；不透明整图自动走 `tuck_card` 柔边融进同色系天幕。
- **作者标识栏（视频号认证风格）**：默认固定使用无外框蓝渐变圆形头像 `assets/avatar-storybook-calm.png`（仅保留内部蓝渐变圆，无外圈描边）+ 两行文字：`Jacky无限生长` / `科技自媒体` + 微信视频号同款金色八角认证勾（`verified_badge: "gold_check"`）；默认不加底部胶囊标签。横版（16:9 / 4:3）自然贴合在居中主标题上方（留 `64–72px` 舒适间距，不顶贴画幅上沿）；竖版 3:4 放左侧留安全边距并与主标题左缘严格对齐。

运行合成：

```sh
python3 scripts/compose_storybook_cover.py --art <项目>/art-raw-v1.png --text <项目>/text-storybook.json --format 16x9 --output <项目>/cover-16x9-v1.png --report <项目>/cover-16x9-v1.json
python3 scripts/compose_storybook_cover.py --art <项目>/art-raw-v1.png --text <项目>/text-storybook.json --format 4x3  --output <项目>/cover-4x3-v1.png  --report <项目>/cover-4x3-v1.json
python3 scripts/compose_storybook_cover.py --art <项目>/art-raw-v1.png --text <项目>/text-storybook.json --format 3x4  --output <项目>/cover-3x4-v1.png  --report <项目>/cover-3x4-v1.json
```

检查报告里的 `art_transparency_metrics`（透明图要求 `edges_with_transparency >= 3`、`semi_transparent_ratio <= 0.12`），并放大检查芽仔、圆窗头像与 320×180 / 240×180 缩略图。

---

## 2. 可选模式二：纸蓝真人 3D 贴纸风

当选题需要 Jacky 半身真人出镜或展示大块正面产品真截图时使用。

### 2.1 选题、动作与提示词

- 风格参考 [scene-types.md](references/scene-types.md)，动作仅从纯空手主库 [pose-library.md](references/pose-library.md) 挑选（可用 `python3 scripts/pose_sheet.py` 生成总览图供选；10 张旧道具动作已归档至 `assets/poses/legacy/`）。
- 表情保持「给朋友分享好东西的自然兴奋感」，**肢体克制不浮夸**；有芽仔时占前景高度 25%–30%。

### 2.2 生成 3:4 紧凑零裁切透明前景与加白边

四张参考图一次上传、顺序固定：
1. `assets/jacky-reference-front.jpg`（正脸原照）
2. `assets/jacky-reference-side.jpg`（侧脸原照）
3. `../jacky-illustration/assets/ip/yazai-paper-blue-anchor-v1.png`（3D 芽仔；真截图内已有芽仔时可省）
4. `assets/poses/Kxx.png`（纯空手动作模板）

统一生成 `1024x1536` 3:4 紧凑透明前景（一图同时复用给 3:4 / 4:3 / 16:9）：

```sh
ZENMUX_API_KEY_FILE=~/.config/zenmux/api_key ZENMUX_IMAGE_SIZE=1024x1536 \
python3 scripts/zenmux_imagegen.py <项目>/foreground-v1.png <项目>/prompt-v1.txt <image1> <image2> <image3> <image4>
```

有产品真截图需贴入纯洋红屏幕时，先跑 `scripts/place_screen.py <前景> <截图> <输出> --fit cover`，再加白边：

```sh
python3 scripts/sticker_edge.py <项目>/foreground-v1.png <项目>/foreground-v1-edge.png
```

**强制零裁切红线**：`sticker_edge.py` 默认高阈值 `160` + 开运算防白边糊块，并严格校验人物头、肩、手臂、芽仔**左/右/上边缘零裁切**；横版严禁使用 `--bleed` 贴边裁切，报 `CROPPED` 必须重新生成。

### 2.3 合成 3:4 竖版与 16:9 / 4:3 左右黑渐变横版

- **3:4 竖版**：纸蓝底 + 底部不透明黑渐变 + 普惠体白橙 2 行大字 + 可选 `badges` / `note`（可用 `scripts/note_space.py` 查空白带）。
- **16:9 & 4:3 横版**：固定纸蓝底 + 平滑侧边深黑渐变（`side_split_dark`，`"side": "left" | "right"` 一键互换）+ 普惠体白橙短标题 + 原生 `badges`；**4:3 优先 2 行（排不下可 3 行）**；脚本对全部标题行、胶囊与小字做前景像素级零碰撞硬校验。

```sh
python3 scripts/compose_interaction_cover.py --format 16x9 --scene <项目>/foreground-v1-edge.png --text <项目>/text-landscape.json --output <项目>/cover-16x9-v1.png --report <项目>/cover-16x9-v1.json
python3 scripts/compose_interaction_cover.py --format 4x3  --scene <项目>/foreground-v1-edge.png --text <项目>/text-landscape.json --output <项目>/cover-4x3-v1.png  --report <项目>/cover-4x3-v1.json
python3 scripts/compose_interaction_cover.py --format 3x4  --scene <项目>/foreground-v1-edge.png --text <项目>/text.json           --output <项目>/cover-3x4-v1.png  --report <项目>/cover-3x4-v1.json
```

> 另备历史暗调整图风见 [composition.md](references/composition.md)。交付后在 [cover-log.md](references/cover-log.md) 追加记录。

---

## 3. 维护与测试

- 单元测试（改动脚本或模板后必跑）：
  ```sh
  PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -v
  ```
- 固定纸蓝底图与模板清单由 `references/interaction-profile*.json` 校验哈希，不直接覆盖旧资产 PNG。
- 脸不像时整张重出，禁止换脸或局部重绘；同一选题最多 3 轮。
