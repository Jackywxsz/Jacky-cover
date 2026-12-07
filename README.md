# Jacky Cover

做 Jacky 视频与图文封面的 Skill（v2.0），覆盖 **16:9 横版（YouTube / B站桌面 / 抖音横版）**、**4:3 卡片（B站 App 信息流）** 和 **3:4 竖版（小红书 / 视频号 / 抖音竖版）**。

- **当前实现**：`skills/jacky-cover/`（`main` 分支即当前版本，2026-12-07 升级至 v2.0）。
- **入口**：[skills/jacky-cover/SKILL.md](skills/jacky-cover/SKILL.md)，只从这里加载规则。
- **双路线架构**：
  1. **默认主路线：温暖水彩小王子绘本风 + 圆形个人头像徽章**（`compose_storybook_cover.py`）——沿用个人站 R4/v5 透底温暖水彩绘本工艺，底色按主题灵活切换，标题锁死普惠体纯白 `#FFFFFF` + 品牌橙 `#F79300` 与深色同色系渐变蒙版，顶部带 Jacky 温和圆形头像与身份标签。
  2. **可选路线：纸蓝真人 3D 贴纸风**（`compose_interaction_cover.py`）——适合需要真人半身出镜 + 大只芽仔场景的选题；横版 16:9 / 4:3 采用左右黑渐变分栏（`side_split_dark`，左右可互换），竖版 3:4 沿用经典纸蓝底 + 底部黑渐变；主动作库收口为 18 张纯空手动作（`K02–K33`，10 张旧道具动作已归档至 `assets/poses/legacy/`）。
- **公开复用说明**：本仓库公开分享 `jacky-cover` 的完整工作流、提示词规范与封面合成引擎；仓库内的真人原照、动作库图片及个人头像仅作示例，复用时请替换为自己的参考图与身份信息。

## 一期封面怎么做

### 1. 默认路线（温暖水彩小王子绘本风）

```
选题 → 确定 1 句核心隐喻 + 3 个可画元素 → 写 R4/v5 透底水彩提示词 → zenmux_imagegen.py 生成 1024×1024 透明 PNG → compose_storybook_cover.py 合成 16:9 / 4:3 / 3:4 → 自检 → 用户验收
```

详见 `skills/jacky-cover/SKILL.md` 第 1 节与 `skills/jacky-cover/references/storybook-guide.md`。

### 2. 可选路线（纸蓝真人 3D 贴纸风）

```
选题 → 从风格库给 2–3 个方案并推荐一个 → 用户选定 → 传 4 张参考图生成 3:4 透明前景（零裁切） → sticker_edge.py 加白边并检查零裁切 → compose_interaction_cover.py 合成 16:9 / 4:3 / 3:4 → 自检 → 用户验收
```

详见 `skills/jacky-cover/SKILL.md` 第 2 节与 `skills/jacky-cover/references/scene-types.md`。所有命令默认在 `skills/jacky-cover/` 目录下运行。

## 目录

| 路径 | 内容 |
|---|---|
| `skills/jacky-cover/` | 当前 Skill：`SKILL.md`、脚本、测试、素材 |
| `skills/jacky-cover/assets/` | front / side 原照、温和圆形头像 `avatar-storybook-calm.png`、绘本锚点图 `storybook-refs/`、纸蓝底与 v3 模板清单、字体、18 张纯空手动作 `poses/K02–K33` 及 `poses/legacy/` |
| `skills/jacky-cover/references/` | `storybook-guide.md`（R4/v5 绘本生图指南）、`scene-types.md`（风格库）、`pose-library.md`（动作库说明）、`interaction-profile*.json`（3:4 / 16:9 / 4:3 版式参数）、`cover-log.md`（每期记录） |
| `skills/jacky-cover/scripts/` | `zenmux_imagegen.py`（生图）、`compose_storybook_cover.py`（绘本封面合成）、`sticker_edge.py`（白边与零裁切检查）、`compose_interaction_cover.py`（纸蓝贴纸封面合成）、`note_space.py`（留白计算）、`pose_sheet.py`（动作表生成） |
| `skills/jacky-illustration/` | 依赖：芽仔锚点图等，不覆盖 Cover 规则 |
| `experiments/`、`research/`、`archive/` | 历史方案与实跑记录，只作参考证据，不加载、不执行 |

## 安装与使用

**本机**：把 `skills/jacky-cover` 软链进 Agent 的 skills 目录：

```sh
ln -s <仓库路径>/skills/jacky-cover ~/.agents/skills/jacky-cover
```

**依赖**：Python 3.10+ 和 Pillow（`requirements.txt`）。字体优先读系统字体目录，未安装时自动回退到仓库自带字体。

## 校验与测试

在 `skills/jacky-cover/` 目录下运行：

```sh
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -v
```

测试只证明脚本、防碰撞与零裁切校验正确，不能代替人物相似度、构图和审美验收。

## 素材

含真人原照、生成的动作图和第三方参考，不应把整个仓库当作统一开源授权。上游许可见 [ASSETS.md](ASSETS.md)。
