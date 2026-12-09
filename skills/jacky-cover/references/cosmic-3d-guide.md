# AI 无限生长星球 · 小王子星河 3D 真人版制作指南

这是 Jacky Cover 的 **3D 真人出镜主力路线**（与「温暖水彩小王子绘本风」共享同一个「AI 无限生长星球 × 小王子畅游外太空」世界观），彻底告别单一纸蓝底与硬拼黑渐变的割裂感，适合工具实操、AI 组合/工作流、多 Agent 协作与强个人 IP 识别的选题。

---

## 一、核心审美红线（全部经过实图定调，缺一不可）

1. **艺术化小王子星河世界，严禁“酒吧/夜店霓虹光”**：
   - 背景是浅景深虚化（`f/1.8`）的「AI 无限生长星球」诗意宇宙：深青靛蓝绒面夜空（`#101E2E`–`#192F44`）、远处柔和微光的小星球/土星/月亮、细腻星尘云雾、前景苔藓微光小行星岩石与点缀的一朵小玫瑰。
   - 画面氛围可随选题微调色调（深青靛 / 暮色靛紫 / 暖夜墨绿），但**严禁激光束、酒吧蓝紫射灯、廉价赛博网格和反光夜店铁板**。
2. **5600K 纯净中性棚拍白光锁脸（绝不打 AI 暖黄/彩色光）**：
   - 必须同时上传 `assets/jacky-reference-front.jpg`、`assets/jacky-reference-side.jpg` 与纯空手动作参考（优先 5 王牌动作：`K13` 指向、`K30` 展示、`K11` 轻托、`K02` 全局操控、`K31` 托下巴思考）。
   - 人物脸部严格使用纯净中性白光（5600K），**严禁把暖橙光、蓝紫光打在人物脸上或做 AI 磨皮换脸**，穿纯黑圆领短袖 T 恤。
3. **芽仔 + 巨型单物/原版官方图标隐喻（不缩进呆板桌面窗口）**：
   - 芽仔严格 1 只（大圆白头盔、双绿叶、光滑无五官黑面罩带柔和反光、灰圆耳罩、红臂纹、胸前蓝红双键、灰腿纹、圆靴），大比例直接操作/按合核心物件。
   - 涉及具体软件或模型（如 Orca、Gemini、Claude 等），**必须先从本机 App 或官方来源提取真实高清原版图标**作为额外参考图（image 5、image 6）上传，让图标做大做实，不要塞进杂乱小窗口。
4. **标题绝对第一权重 + 零多余小字**：
   - 字体严格锁死 `assets/fonts/Alibaba-PuHuiTi-Bold.ttf`，配色锁死纯白 `#FFFFFF` + 品牌橙 `#F79300`，**不换橙色底块白字，不堆顶部胶囊、底部卖点标签或弯箭头**。
   - **横版（16:9 / 4:3）**：标题放左侧，保持水平端正，采用 **左边缘垂直锚定、右侧向画面深处推进约 18° 的真 3D Y 轴透视** + 立体微 3D 厚边；4:3 主动微收最右侧人物外缘留白，死保标题主权重。
   - **竖版（3:4）**：标题放在底部，**0° 横着直排、不做透视倾斜**，落在自动采样的同色系深星河渐层上。

---

## 二、标准生产流程

### 步骤 1：准备参考图与生成完整星河场景图（不透明 `opaque`）

固定参考图上传顺序：
1. `assets/jacky-reference-front.jpg`（正脸原照）
2. `assets/jacky-reference-side.jpg`（侧脸原照）
3. `../jacky-illustration/assets/ip/yazai-paper-blue-anchor-v1.png`（3D 芽仔锚点）
4. `assets/poses/K13.png`（或 `K30` / `K11` / `K02` / `K31` 五大高频纯空手动作）
5. （可选）官方原版工具图标 1（如 Orca `1024×1024` PNG）
6. （可选）官方原版工具图标 2（如 Gemini `1024×1024` PNG）

横版（16:9 & 4:3 共用一张 `1536x1024` 3:2 场景图）：

```sh
ZENMUX_API_KEY_FILE=~/.config/zenmux/api_key \
ZENMUX_IMAGE_SIZE=1536x1024 \
ZENMUX_IMAGE_BACKGROUND=opaque \
python3 scripts/zenmux_imagegen.py <项目>/scene-landscape-v1.png <项目>/prompt-landscape.txt \
  assets/jacky-reference-front.jpg \
  assets/jacky-reference-side.jpg \
  ../jacky-illustration/assets/ip/yazai-paper-blue-anchor-v1.png \
  assets/poses/K13.png \
  <icon1.png> <icon2.png>
```

竖版 3:4（单独出一张 `1024x1536` 3:4 场景图，人物与隐喻在中上、底部留出星河暗部给直排标题）：

```sh
ZENMUX_API_KEY_FILE=~/.config/zenmux/api_key \
ZENMUX_IMAGE_SIZE=1024x1536 \
ZENMUX_IMAGE_BACKGROUND=opaque \
python3 scripts/zenmux_imagegen.py <项目>/scene-portrait-v1.png <项目>/prompt-portrait.txt \
  assets/jacky-reference-front.jpg \
  assets/jacky-reference-side.jpg \
  ../jacky-illustration/assets/ip/yazai-paper-blue-anchor-v1.png \
  assets/poses/K13.png \
  <icon1.png> <icon2.png>
```

### 步骤 2：编写短标题 JSON 并一键合成三画幅

`<项目>/text-cosmic.json`（推荐 2–3 行精炼短标题，品牌橙突出最抓眼的 1 个核心词）：

```json
{
  "lines": [
    {"text": "Orca+Neon", "emphasis": "+"},
    {"text": "王炸组合", "emphasis": "王炸组合"},
    {"text": "太香了"}
  ]
}
```

运行合成：

```sh
python3 scripts/compose_cosmic_cover.py --format 16x9 --scene <项目>/scene-landscape-v1.png --text <项目>/text-cosmic.json --output <项目>/cover-16x9.png --report <项目>/cover-16x9.json
python3 scripts/compose_cosmic_cover.py --format 4x3  --scene <项目>/scene-landscape-v1.png --text <项目>/text-cosmic.json --output <项目>/cover-4x3.png  --report <项目>/cover-4x3.json
python3 scripts/compose_cosmic_cover.py --format 3x4  --scene <项目>/scene-portrait-v1.png  --text <项目>/text-cosmic.json --output <项目>/cover-3x4.png  --report <项目>/cover-3x4.json
```

---

## 三、开箱即用 Prompt 模板

### 模板 A：横版 3:2（`1536x1024`，供 16:9 与 4:3 共用）

```text
An artistic, poetic, studio-grade 3D tech-creator cover photograph (3:2 horizontal, full-bleed, NO text, NO white sticker outlines): a photorealistic man and tactile 3D hero objects in the foreground, set against a softly blurred, dreamy artistic "Little Prince" cosmic miniature-planet backdrop — refined, calm, museum-quality artistic atmosphere. STRICTLY NO nightclub/bar neon lighting, NO cyberpunk laser beams, NO harsh purple/magenta club lights, NO shiny metallic dancefloor!

COMPOSITION & NEGATIVE SPACE (TITLE FIRST):
- The LEFT 48% of the frame is clean, tranquil, softly out-of-focus deep midnight teal-indigo starry sky (rich velvety dark Prussian blue / deep teal-indigo #101E2E to #192F44, with very subtle painterly starlight dust and gentle atmospheric depth — dark, calm, and uncluttered so huge white & orange typography stands out cleanly on the left). Strictly NO bright foreground objects enter the left 48%.
- The RIGHT 52% of the frame holds the crisp, grounded foreground subjects:
  1. THE HERO METAPHOR (center-right, x = 48% to 75%): {描述 1–2 个巨型高质感 3D 实体物件/官方图标（image 5、image 6）resting gently on a dark matte mossy asteroid-stone horizon surface，用 1 个实体亮橙色核心部件串联动作}.
  2. YAZAI FIGURE (image 3): ONE unmistakably clear 3D physical vinyl collectible Yazai figure {描述芽仔的大幅核心动作：按合 / 推动 / 点亮 / 指挥}. Clean crisp neutral highlights, fitting naturally in his own Little-Prince-inspired cosmic world.
  3. THE MAN (compact on the FAR RIGHT, x = 74% to 98%): keep his body compact on the far right edge so the left title stays dominant. Use images 1 and 2 for his EXACT real face and natural skin tone — lit by clean, neutral 5600K soft white studio daylight (100% faithful to the real man in images 1 and 2, ZERO AI beautification, ZERO warm yellow/orange club light or blue-purple tint on his face!). Natural confident friendly smile looking straight at camera, wearing a plain BLACK CREW-NECK T-shirt, matching the restrained pose of image 4. Cut cleanly at lower chest/waist by bottom edge; full head cleanly inside frame.

BACKGROUND ARTISTIC "LITTLE PRINCE" COSMIC WORLD (SOFT BOKEH ATMOSPHERE ONLY):
- Inspired by Pixar's "The Little Prince" / refined fine-art storybook cinema: behind the subjects, a serene, poetic, softly blurred (f/1.8 shallow depth of field) miniature-planet night sky — deep velvety teal-indigo twilight clouds, two or three tiny distant softly glowing warm-cream and sage-green miniature planets/moons hovering far in the misty background, delicate pinpricks of gentle starlight and soft painterly dust, and one tiny red rose accent on the foreground mossy asteroid rock. Quiet, imaginative, artistic, high-taste — ZERO neon bars, ZERO laser beams, ZERO sci-fi wireframes, ZERO cluttered detail.

Identity: images 1 and 2 are original photos of the SAME real man; strictly preserve his exact face shape, eyes, eyebrows, nose, lips, ears, short spiky black undercut hair, natural skin tone and age; NO face drift, NO colored light on skin, NO glasses. Natural five fingers per hand.
Body (image 4): keep his natural restrained posture and proportions from image 4, tucked compactly on the far right third.
Yazai (image 3): strictly ONE Yazai with exact design — round white helmet, two green sprout leaves on top, featureless glossy black visor with clean soft reflection, gray round ear covers, red arm bands, white/blue/red chest buttons, short body, short legs, round boots.
Strictly NO text, NO letters, NO numbers, NO white cutout outlines.
```

### 模板 B：竖版 3:4（`1024x1536`，供 3:4 底部横排直排标题使用）

```text
An artistic, poetic, studio-grade 3D tech-creator vertical cover photograph (3:4 portrait, full-bleed, NO text, NO white sticker outlines): a photorealistic man and tactile 3D hero objects in the upper-middle foreground, set against a softly blurred, dreamy artistic "Little Prince" cosmic miniature-planet backdrop. STRICTLY NO nightclub/bar neon lighting, NO cyberpunk laser beams, NO harsh purple/magenta club lights!

COMPOSITION & NEGATIVE SPACE (BOTTOM TITLE SAFE ZONE):
- The UPPER & MIDDLE 68% of the frame holds the crisp hero cluster: the man stands on the right half (chest-up, full head cleanly inside frame with generous top starry-sky headroom) pointing or gesturing naturally toward the center-left, where Yazai (image 3) and {描述 1–2 个巨型高质感 3D 实体物件/官方图标（image 5、image 6）} sit on a mossy dark asteroid rock horizon in the middle-left.
- The BOTTOM 32% of the frame smoothly falls off into darker velvety mossy shadow / deep cosmic night space, kept clean and low-contrast so large horizontal straight white & orange typography reads effortlessly across the bottom.

BACKGROUND ARTISTIC "LITTLE PRINCE" COSMIC WORLD (SOFT BOKEH ATMOSPHERE ONLY):
- Deep velvety midnight teal-indigo starry sky (#101E2E to #192F44), soft twilight clouds, two tiny distant softly glowing miniature planets/moons in f/1.8 bokeh above the subjects, delicate starlight dust, and one tiny red rose accent on the foreground mossy rock.

Identity: images 1 and 2 are original photos of the SAME real man; lit by clean neutral 5600K soft white studio daylight (100% faithful real face and natural skin tone, ZERO AI smoothing, ZERO warm yellow/orange or colored tint on face, NO glasses). Plain BLACK CREW-NECK T-shirt, five natural fingers per hand.
Body (image 4): keep his natural restrained posture and head-to-body ratio from image 4.
Yazai (image 3): strictly ONE Yazai with exact design — round white helmet, two green sprout leaves on top, featureless glossy black visor with clean soft reflection, gray round ear covers, red arm bands, white/blue/red chest buttons, short body, short legs, round boots.
Strictly NO text, NO letters, NO numbers, NO white cutout outlines.
```
