# 温暖水彩小王子绘本风：稳定生图规范（R4/v5 实战版）

本规范直接吸收自「AI 无限生长星球」个人站《芽仔的星球奇旅》R4/v5 实战跑通版（第 13–16 幅实测稳定），与 `scripts/compose_storybook_cover.py` 配套，是 **`jacky-cover` 的默认主力出图路线**。

## 一、核心架构（透明水彩画 + 任意和谐底色）

1. **生图只画透明底水彩主体**：用 ZenMux `openai/gpt-image-2.6-sunburst` 生成**真透明 PNG（`background=transparent`）**——只画手绘水彩小星球、水彩芽仔与极简核心道具，不画天空和背景色块。
2. **底色灵活可换、标题白橙锁死**：
   - 标题永远锁死 **阿里巴巴普惠体纯白 `#FFFFFF` + 品牌橙 `#F79300`** + 同色系极深墨黑渐变托底（`max_alpha=0.96`）；
   - 后方水彩纸底色（`ground_color`）可按选题气质灵活切换低饱和深调（亮明度约 20%–45%，不抢戏），例如：
     - 深青绿夜空 `#254B48`（产品/个人站/方法论）
     - 深暮藕紫 `#654359`（增长拆解/商业分析）
     - 暖赭金棕 `#755429`（年度工具盘点/实操工作流）
     - 深靛蓝夜空 `#23375E`（自动化/Agent/系统架构）
   - **先定底色再写提示词**：把选定的底色写进提示词的 `{GROUND}`，让模型把外边缘颜色画得和底色自然拉开对比、不吃边。

## 二、生图命令与三张固定参考图顺序

直接使用 `scripts/zenmux_imagegen.py`（默认 `model=openai/gpt-image-2.6-sunburst`、`quality=high`、`background=transparent`、`input_fidelity=high`）：

```sh
ZENMUX_API_KEY_FILE=~/.config/zenmux/api_key ZENMUX_IMAGE_SIZE=1024x1024 \
python3 scripts/zenmux_imagegen.py <项目>/art-raw-v1.png <项目>/prompt-art-v1.txt \
  assets/storybook-refs/yazai-character.webp \
  assets/storybook-refs/style-green-planet.png \
  assets/storybook-refs/anchor-16-top10-skills.webp
```

**三张参考图严格按顺序对应 Image 1 / Image 2 / Image 3**：
1. `assets/storybook-refs/yazai-character.webp` — 芽仔角色身份参考图（注意：仅作身份参考，提示词强制重绘成手绘水彩，绝不保留 3D 质感）。
2. `assets/storybook-refs/style-green-planet.png` — 水彩纸感、小人/大星球比例与实心笔触星星锚点（不抄它的星球和黑底）。
3. 任选 1 张同系列已上线水彩成图锁定棕色钢笔线与水彩芽仔笔触（优先 `anchor-16-top10-skills.webp` 或 `anchor-14-personal-site.webp`，另备 `anchor-15-oil-flywheel.webp`）。

> 个人站已有现成的透明水彩绘本图（如第 13–16 幅）时，**直接拿来做视频封面，免重画**！

## 三、完整提示词模板（v5 公共底板 + 8 字段场景段）

将 `{GROUND}` 替换为选定底色英文名与 hex（如 `deep forest-teal (#254B48)`），将 `{SCENE}` 替换为单期场景段：

```text
A hand-made picture-book illustration: loose, slightly wobbly pen-and-pencil line with watercolour washes, and gouache for the opaque lights, on rough paper. You can see the hand: uneven washes, pigment pooling at the edges of shapes, dry-brush texture, a line that does not quite close. Shapes are simple and a little naive, perspective is flat and childlike. It is a PAINTING, not a render: no 3D, no clay or vinyl look, no isometric diorama, no glossy highlights, no rim light around things, no sticker outline, no photographic depth of field.

Spirit: Saint-Exupery's own watercolours for "The Little Prince". A very small planet, so small you could walk around it in a minute, with one inhabitant doing one job. Quiet, tender, a little solitary, a little funny. Scale is poetic, not realistic: a figure can be as tall as a tree, a planet no bigger than a house. Use the emptiness around the planet as part of the picture.

Character: Image 1 is "Yazai" (芽仔): a small chibi astronaut in a cream-white suit, a big round helmet with a glossy black visor and NO face, a bright green two-leaf sprout on top of the helmet, red stripes on the arms, grey stripes on the legs, a chest panel with one blue and one red button. Redraw him in this painting hand (line and wash, no thick black outline, no 3D shading). Exactly ONE Yazai. When he is small in the picture, simplify him to what matters: white body, black visor, green sprout, red arm stripes. His action is done with the whole body and can be read without words.
Image 2 is a reference ONLY for the grain of the paint, the tiny figure against a big planet, and stars painted as small solid shapes. Do not copy its planet, its stars or its figure, and ignore its black background.
Image 3 is by the same artist: match its loose brown pen line, soft watercolour washes, and charming Yazai proportions only, not its planet, colours or composition.

Colour: a limited palette. Use only the three or four colours named in "Palette" below, plus off-white, plus Yazai's own green, red and black. Let one colour dominate.

The sky is not painted. This picture will be shown on a flat sheet of {GROUND} coloured paper, and that colour IS the sky of the picture, like gouache painted on coloured paper. So:
- Everything must read clearly against {GROUND}: keep the outer shapes lighter or clearly different in hue from {GROUND}; never use a colour close to {GROUND} at an outer edge.
- Do not paint any sky, background wash, horizon haze, vignette, cast shadow under the planet or glow halo. No soft mist fading out into nothing: the outer edge of every shape is a painted edge, irregular and hand-made, but solid.
- Light is painted ON the things (a lit window is a flat yellow shape; lamplight is a warmer colour on the objects it touches), never as a glow around them.
- Small things in the sky (stars, a moon, snowflakes, raindrops, birds, drifting objects) are allowed only as the few solid painted marks listed in "Sky" below. Nothing else floats.
- Where "Composition" says a shape runs off an edge of the picture, paint it right up to that edge.

One idea, one planet, one action. Leave out everything that does not serve the idea: no extra houses, lanterns, bunting, flowers or tools as decoration.

Props (v5): every object listed in the "Props" line MUST be in the picture and MUST be recognisable at a glance. Everyday objects from a computer worker's desk are drawn the way a child would draw them with a pen and then tinted (bold simple outline, flat wash, no perspective tricks, slightly oversized): window (rounded rectangle + top bar with three dots), browser window (plus address bar), terminal window (dark inside + arrow-head + short light dashes), laptop, phone, card with one simple pictogram, calendar, kanban board, code mark (`</>` as three bold strokes), plus allowed pictograms (ticks, arrows, play triangle, record dot, paper plane, blank speech bubble).

No words, letters of any alphabet, numbers, real brand logos, real app screenshots, watermark, signature, border or frame. Windows, paper, cards, signs and dials show only blank bars, simple abstract marks and the pictograms allowed above.

Background: fully transparent (real alpha) everywhere that is not painted.
Format: square. Follow "Composition" exactly for where the planet sits, how much of the picture stays empty and how big Yazai is; do not centre everything by habit.

This picture:
{SCENE}
```

### `{SCENE}` 固定 8 字段（隐喻句式：芽仔用【一个动作】对待【一个核心物件】）

- `Planet:` 小星球形态与出画边（常贴底边出画）
- `Palette:` 3–4 个画面主色，指定 1–2 个主导色，避开 `{GROUND}` 相近色
- `Light:` 光源方向与时段，光画在物体表面而非周围发光
- `Composition:` 留白比例（上方留空 40–50%）、星球占比、芽仔占高（22%–30%）与站位
- `Line:` `loose warm-brown pen-and-pencil line with soft watercolour washes`
- `Props:` 必须一眼可辨的核心物件清单
- `Scene:` 芽仔全身动作与核心物件的叙事互动
- `Sky:` 极少数实心笔触星星/弯月（或 `nothing`）

## 四、六条核心避坑红线

1. **三图齐传，不混旧风**：严禁拿早期 3D 浮岛旧图当参考；固定传 `yazai-character.webp` + `style-green-planet.png` + 1 张 `anchor-14/15/16`。
2. **正面 + 反面双锁反 3D**：保留提示词里所有反 3D 约束，靠 Image 3 把芽仔拉回棕褐钢笔水彩笔触。
3. **零软雾与外发光**：禁止半透明羽化、雾气与外发光（否则叠深底发灰脏边）。合成脚本自动将 `alpha <= 12` 压 0，并校验半透明像素占比 `<= 12%`、透明边 `>= 3` 条。
4. **先定 `{GROUND}` 底色再画图**：底色亮度控制在 20%–45%，防止外轮廓吃色。
5. **严格零文字**：画面里禁止任何汉字、字母、数字与真实 Logo，用简笔符号（`</>`、播放三角、窗口三点）表达概念。
6. **一画一星球一动作 + 放大质检**：不堆装饰物；出图后放大核查芽仔严格 1 只、双绿叶完整、无五官黑面罩、红臂纹、灰腿纹、胸前蓝红双键无变形，单张最多重出 3 次。
