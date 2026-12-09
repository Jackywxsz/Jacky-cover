---
name: jacky-cover
description: 制作 Jacky 视频封面（16:9 / 4:3 横版与 3:4 竖版三画幅）：双主力路线——「温暖水彩小王子绘本风 + 圆形个人头像徽章」与「AI 无限生长星球 · 小王子星河 3D 真人版」（艺术化星河小星球背景 + 5600K 纯净中性光锁脸 + 芽仔巨型 3D 隐喻 + 横版左锚定右推 18° 真 3D 透视普惠体 / 竖版底部 0° 横排直排），另保留经典「纸蓝真人 3D 贴纸风」兼容。用于 Jacky Cover、JK Cover、Jacky 封面。
---

# Jacky Cover

**双主力路线**（共享「AI 无限生长星球 × 小王子畅游外太空」同一世界观，按选题择一）：
1. **路线一：温暖水彩小王子绘本风 + 圆形个人头像徽章**（下文第 1 节）——适合深度认知、人物/账号拆解、年度总结与个人站长文同步。
2. **路线二：AI 无限生长星球 · 小王子星河 3D 真人版**（下文第 2 节）——适合工具实操、AI 组合/工作流、多 Agent 协作与强真人个人 IP 识别。
- 经典兼容：**纸蓝真人 3D 贴纸风**（下文第 3 节），适合需贴入大块正面产品真截图（`place_screen.py`）或延续旧竖版纸蓝瀑布流时使用。

**全模式通用铁律**：
- **短标题与极简克制**：主标题精炼为 2–3 行短句，**不堆砌顶部胶囊、底部小字标签或多余箭头**，标题始终占第一视觉权重（4:3 下优先缩减人物外缘留白、死保标题突出）。
- **字体配色锁死**：阿里巴巴普惠体粗体（`assets/fonts/Alibaba-PuHuiTi-Bold.ttf`），纯白 `#FFFFFF` + 品牌橙 `#F79300` 直接落深暗底（不换橙底白字），确保在 320×180 / 240×180 缩略图里 0.5 秒读完。
- **质检红线**：交付前必须 1:1 放大核查脸部真实度（零 AI 暖黄/彩色滤镜、零磨皮跑偏）、芽仔造型（严格 1 只、双绿叶、无五官黑面罩、红臂纹、灰腿纹、胸前蓝红双键）、官方图标准确度、标题零碰撞，并核看 320×180 缩略图。

---

## 1. 路线一：温暖水彩小王子绘本风（+ 圆形个人头像徽章）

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

- `ground_color`：支持 `indigo`（`#23375E`）/ `teal`（`#254B48`）/ `plum`（`#654359`）/ `slate`（`#2B3A4A`）/ `ochre`（`#755429`）或任意十六进制色值；优先选用冷调深底色拉开与品牌橙标题的对比，避开橙棕撞色底。
- **作者标识栏**：固定无外框蓝渐变圆形头像 `assets/avatar-storybook-calm.png` + `Jacky无限生长` / `科技自媒体` + 金色八角认证勾；横版居中贴合主标题上方，竖版 3:4 放左侧并与标题左缘对齐。

```sh
python3 scripts/compose_storybook_cover.py --art <项目>/art-raw-v1.png --text <项目>/text-storybook.json --format 16x9 --output <项目>/cover-16x9-v1.png --report <项目>/cover-16x9-v1.json
python3 scripts/compose_storybook_cover.py --art <项目>/art-raw-v1.png --text <项目>/text-storybook.json --format 4x3  --output <项目>/cover-4x3-v1.png  --report <项目>/cover-4x3-v1.json
python3 scripts/compose_storybook_cover.py --art <项目>/art-raw-v1.png --text <项目>/text-storybook.json --format 3x4  --output <项目>/cover-3x4-v1.png  --report <项目>/cover-3x4-v1.json
```

---

## 2. 路线二：AI 无限生长星球 · 小王子星河 3D 真人版

完整审美规范、5600K 锁脸要求与横/竖两套开箱即用 Prompt 模板见 [cosmic-3d-guide.md](references/cosmic-3d-guide.md)。

```
选题与短标题 → 提取官方原版图标 → 一体生成小王子星河 3D 场景（opaque）→ compose_cosmic_cover.py 合成三画幅 → 放大与缩略图质检
```

- **世界观与灯光**：深青靛蓝绒面星河、柔和虚化小星球、前景苔藓微光小行星岩石与点缀小玫瑰（**严禁酒吧/夜店蓝紫霓虹光和反光铁板**）；人物严格用 **5600K 中性棚拍白光** 锁死真脸，穿纯黑圆领 T 恤，高频纯空手动作优先从 5 王牌动作挑选（`K13` 指向 / `K30` 展示 / `K11` 轻托 / `K02` 全局 / `K31` 思考，全库见 [pose-library.md](references/pose-library.md)）。
- **隐喻与图标**：芽仔大比例直接操作巨型 3D 实体物件；涉及具体产品或模型时，**必用官方原版高清图标**作为额外参考图上传，不缩进呆板桌面窗口。
- **三画幅排版铁律**：
  - **16:9 & 4:3 横版**：文字放左侧保持水平端正，采用 **左边缘垂直锚定、右侧向画面深处推进 ~18° 的真 3D Y 轴透视** + 立体微 3D 厚边；4:3 自动右收人物外缘留白，死保标题主权重。
  - **3:4 竖版**：标题放底部，**0° 横着直排（不倾斜）**，落在自动采样的同色系深星河渐层上。

### 2.1 生成不透明一体化星河场景图

横版（`1536x1024`，16:9 与 4:3 共用）与竖版（`1024x1536`，供 3:4 使用）：

```sh
ZENMUX_API_KEY_FILE=~/.config/zenmux/api_key ZENMUX_IMAGE_SIZE=1536x1024 ZENMUX_IMAGE_BACKGROUND=opaque \
python3 scripts/zenmux_imagegen.py <项目>/scene-landscape-v1.png <项目>/prompt-landscape.txt \
  assets/jacky-reference-front.jpg assets/jacky-reference-side.jpg \
  ../jacky-illustration/assets/ip/yazai-paper-blue-anchor-v1.png assets/poses/K13.png \
  <icon1.png> <icon2.png>

ZENMUX_API_KEY_FILE=~/.config/zenmux/api_key ZENMUX_IMAGE_SIZE=1024x1536 ZENMUX_IMAGE_BACKGROUND=opaque \
python3 scripts/zenmux_imagegen.py <项目>/scene-portrait-v1.png <项目>/prompt-portrait.txt \
  assets/jacky-reference-front.jpg assets/jacky-reference-side.jpg \
  ../jacky-illustration/assets/ip/yazai-paper-blue-anchor-v1.png assets/poses/K13.png \
  <icon1.png> <icon2.png>
```

### 2.2 一键合成 16:9 / 4:3 / 3:4 三画幅

写 `<项目>/text-cosmic.json`（只留 2–3 行纯主标题，无多余小字标签）：

```json
{
  "lines": [
    {"text": "Orca+Neon", "emphasis": "+"},
    {"text": "王炸组合", "emphasis": "王炸组合"},
    {"text": "太香了"}
  ]
}
```

```sh
python3 scripts/compose_cosmic_cover.py --format 16x9 --scene <项目>/scene-landscape-v1.png --text <项目>/text-cosmic.json --output <项目>/cover-16x9.png --report <项目>/cover-16x9.json
python3 scripts/compose_cosmic_cover.py --format 4x3  --scene <项目>/scene-landscape-v1.png --text <项目>/text-cosmic.json --output <项目>/cover-4x3.png  --report <项目>/cover-4x3.json
python3 scripts/compose_cosmic_cover.py --format 3x4  --scene <项目>/scene-portrait-v1.png  --text <项目>/text-cosmic.json --output <项目>/cover-3x4.png  --report <项目>/cover-3x4.json
```

---

## 3. 兼容模式：经典纸蓝真人 3D 贴纸风

当选题需要贴入大块正面产品真截图（`place_screen.py`）或延续旧竖版纸蓝瀑布流时使用。

- 风格与动作见 [scene-types.md](references/scene-types.md) 与 [pose-library.md](references/pose-library.md)。
- 统一生成 `1024x1536` 透明前景（`ZENMUX_IMAGE_BACKGROUND=transparent`），可选跑 `scripts/place_screen.py`，再跑 `scripts/sticker_edge.py`（默认阈值 `160` + 严格零裁切校验）：

```sh
ZENMUX_API_KEY_FILE=~/.config/zenmux/api_key ZENMUX_IMAGE_SIZE=1024x1536 \
python3 scripts/zenmux_imagegen.py <项目>/foreground-v1.png <项目>/prompt-v1.txt \
  assets/jacky-reference-front.jpg assets/jacky-reference-side.jpg \
  ../jacky-illustration/assets/ip/yazai-paper-blue-anchor-v1.png assets/poses/K13.png

python3 scripts/sticker_edge.py <项目>/foreground-v1.png <项目>/foreground-v1-edge.png
python3 scripts/compose_interaction_cover.py --format 3x4 --scene <项目>/foreground-v1-edge.png --text <项目>/text.json --output <项目>/cover-3x4.png --report <项目>/cover-3x4.json
```

> 另备历史暗调整图风见 [composition.md](references/composition.md)。交付后在 [cover-log.md](references/cover-log.md) 追加记录。

---

## 4. 维护与测试

- 单元测试（改动脚本或模板后必跑）：
  ```sh
  PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -v
  ```
- 固定纸蓝底图与模板清单由 `references/interaction-profile*.json` 校验哈希，不直接覆盖旧资产 PNG。
- 脸不像时整张重出，禁止换脸或局部重绘；同一选题最多 3 轮。
