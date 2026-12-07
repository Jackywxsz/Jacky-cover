# 纸蓝封面：3D 抠图前景怎么写

生图出一张**透明背景的方图**：Jacky 真人半身 + 芽仔 3D 手办 + 立体物件组成的图解场景。之后由脚本加白色贴纸边，贴到纸蓝底上，再合成黑蒙版和标题。
写法借 [gbro-cover-design](https://github.com/pyang5166/gbro-cover-design)（许可见 `research/retired-from-v7/references/gbro-license.txt`）：人物姿势具体、主体元素详细、谁遮挡谁写清楚。

## 画面怎么想：直观、抓眼、一眼看懂

目标：在缩略图里 1 秒看懂这期讲什么，并且想点进来。**先直观，后隐喻。**

1. **先找最直观的那一幕**：能把这期的东西直接演出来，就不绕弯——工具真的在干活、成果真的冒出来、前后真的不一样。观点太抽象、直接画不出来时才用隐喻，而且用大家一看就懂的物件（跑道、钥匙、拼图、开关……）。
2. **一个钩子**：每张找一个让人多看一眼的点，按内容挑一个就够，不要堆：
   - 冲出来：成果或角色从屏幕、窗口里冲出画面；
   - 前后对比：一边灰的、乱的、旧的，一边亮的、整齐的、做好的；
   - 大小反差：手掌上的微缩世界，或者一大堆活被小小的芽仔搞定；
   - 结果看得见：曲线冲高、清单打满勾、作品排成一面墙。
3. **芽仔干最关键的那件事**：由它推、拉、举、搬、点亮、连接，动作幅度大、方向清楚；有芽仔时，**芽仔高度应占前景总高的 25%–30%**（缩略图里一眼看清它在干嘛，不做小挂件）。Jacky 用自然分享的兴奋神态互动，肢体克制不浮夸。
4. **少而清楚（去通用图标堆砌）**：优先用一个具象大物件演出来（不要堆零碎齿轮、发光圆盘、杂散小图标）；只有关键那一步或结果用橙色，其余灰、白、浅色，视线自然落到重点上。面板类优先画成苹果风圆角窗口，不画灰色平板。
5. **只写一个瞬间**：先一句事件，再写物件放在 Jacky 手托 / 手指的哪里、芽仔动作、物件上有什么、遮挡关系。Jacky 的身体照动作参考，不在提示词里重新描述他的站姿和手臂。不写坐标，不堆禁词。

## 风格库（给用户出方案时从这里选）

每期结合主题从这里挑 2–3 个给用户，推荐一个；内容需要时也可以提新风格。用户认可的新风格、用户给的新参考，在这里追加一行，并在下方示例补一条通过的提示词。动作参考见 [pose-library.md](pose-library.md)。

| 风格 | 用在 | Jacky（动作参考） | 芽仔 |
|---|---|---|---|
| A 微缩片场 | 管团队、编排、搭建 | 双手悬在微缩场景上方操控（K02），俯身撑桌看（K15），往里放东西（K18） | 在场景中央指挥一群不同造型的小机器人 |
| B 举设备 | AI 替你干活、新工具、成果 | 双手端电脑（K04）、电脑举在身旁（K25）、手机举在脸旁（K21）、伸手点电脑（K22） | 站在键盘或屏幕边，把结果从屏幕里推出来 |
| C 身后窗口 | 教程、步骤、流程、架构 | 双手摊掌展示（K08）、单手轻摊（K11）、食指指向（K13） | 从窗口下沿走出来，推动关键那一步 |
| D 微观世界（托在掌上） | 一个小系统在运转、看清内部、一件事的全过程 | 单手平托低头看（K09 / K01），或另一手指着其中一处（K06） | 在掌上的场景里推进关键一步 |
| E 桌面摆开 / 对比 | 工具盘点、A vs B | 双臂展开展示桌面（K20）、两边各一台电脑双手指（K23） | 在桌上的物件之间跑动、给胜出的那个插旗 |
| F 对观众说话 | 观点、入门、"你该这样做" | 指向镜头（K26）、伸手邀请（K24）、托下巴思考（K16） | 站在他肩上或手边，举着关键的那个结果 |
| G 具象单物强隐喻 | 增长机制、效率跃迁、工具底层逻辑 | 自然分享兴奋感微前倾、克制引导手势 | 大比例（25–30%）直接操作巨型拉杆/开关/核心单物，触发结果 |
| H 真实弹窗/数据钩子 | 真实产品、收益/增长对比、网站实战 | 看镜头自然展示 | 配合 `place_screen.py` 正面平视真截图或清晰数据卡 |
| I 左右冲突/对比 | 新旧对比、避坑、二选一 | 双手对称平托或避坑摆手 | 左右两态反差对比（灰乱旧 vs 亮爽新） |

新构思时可以换的维度：主物件（设备、窗口、模型、机关、书/卷轴、地图、拼图、开关……）、Jacky 的参与方式（托、举、推、指、摆放、观察、拉开、按下）、机位（平视、俯视、近景手部、纵深）、比例（巨人看微缩、等大同框、物件冲向镜头）、芽仔的动作（推、拉、搬、连接、点亮、修理、指挥）。

用户给了 logo、产品形象，作为 image 5、6 上传，写清“image 5 shown on …”，不用通用图标代替，不虚构功能和数字。

**用户给了截图、要放在屏幕或面板上**：不让模型照着截图重画（会画错内容、溢出边框）。屏幕留成纯洋红，生成后用 `scripts/place_screen.py` 把真截图贴进去。展示信息密度高的真实网站/工作台页面时，优先让窗口**正面平视、不倾斜**（`flat front-facing, parallel to the camera plane, zero perspective tilt`），并按面板实际宽高比把原截图裁成横版再 `--fit cover` 满铺；如果真实页面截图里本身已有芽仔，前景就不重复画 3D 芽仔。在提示词里这样写那块屏幕，截图不上传给模型：

```
The screen of the [laptop / phone / window] is ONE flat solid pure magenta (#FF00FF) rectangle, completely front-facing and parallel to the camera (no perspective tilt), with no reflection, glare, gradient, icon or UI on it; all four corners of the screen stay sharp and visible.
```

不要在画面周围加与主题无关的废纸团或带半透明动态拖尾/速度线的飞散物，避免 `sticker_edge.py` 按 alpha 阈值描出杂乱白边。

## 固定段（每次原文附在提示词末尾）

```
Identity: images 1 and 2 are original photos of the SAME real man; keep his exact face shape, eyes, eyebrows, nose, lips, ears, short spiky black undercut hair, skin tone and age; no glasses. He wears a plain BLACK CREW-NECK SHORT-SLEEVE T-shirt. Genuine warm excited expression like sharing a cool discovery with a close friend (lively and authentic, restrained posture — NOT a stiff passport smile, NOT exaggerated or cartoonish). Photorealistic skin, both arms complete, five fingers per hand.
Body (image 4): image 4 is this man's body for this picture. Keep his body exactly as in image 4 — same pose, same arm and hand positions, same body proportions, shoulder width and head-to-body ratio; do not slim, shrink, stretch or re-pose him. Objects described above go where his hands already hold or point. Ignore image 4's background and any props in it unless stated above; check his face against images 1 and 2.
Yazai (image 3) is a large, unmistakable 3D physical collectible figure (vinyl toy, about 25%–30% of the total subject height unless stated) with exactly this design: big round white helmet, two green sprout leaves on top, featureless glossy black visor with ONE soft reflection on one side, gray round ear covers, red arm bands, white/blue/red chest buttons, short body, short legs, round boots. Only one Yazai; other small characters must look clearly different (e.g. small gray round robots).
Look: photorealistic, cinematic soft studio key light, crisp detail, clean solid physical boundaries; Yazai and props are real 3D physical objects with real shadows and reflections (strictly NO semi-transparent glow halo, mist, motion blur, or speed lines). Any screen or panel is a premium Apple-style window: rounded corners, a thin light frame, red/yellow/green traffic-light dots at top-left, clean minimal UI — never a plain gray board. No readable words anywhere.
Framing: 3:4 VERTICAL PORTRAIT transparent cutout (1024x1536), compact vertical-friendly cluster (man + Yazai + single metaphor object tightly grouped so the SAME cutout fits 3:4, 4:3, and 16:9 covers without shrinking). Cut cleanly at the waist by the bottom edge ONLY. Maintain at least 12% EMPTY transparent margin on the LEFT, RIGHT, and TOP edges so his head, BOTH shoulders, BOTH sleeves/arms, hands, Yazai, and every object NEVER touch or get clipped by any edge.
Cut-out: fully transparent background (real alpha) around the man and the solid objects; NO room, NO wall, NO desk surface, NO floor, NO backdrop, NO text, NO title, NO dark gradient. Only the man and the described objects exist.
```

## 三画幅共用说明（3:4 / 4:3 / 16:9）

统一使用上述 **3:4 竖向紧凑零裁切透明图**（`1024×1536`），一图同时复用给 3:4 竖版、4:3 横版与 16:9 横版，**不再**为 4:3 另生 2:1 宽图；人物头、肩、手臂外轮廓严禁被左右边缘裁切。

## 示例（2026-11-07 测试通过的提示词，学具体程度，不照抄内容）

### A 微缩片场 · “一个人 / 管好一支AI团队”

```
One moment: the man leans over a miniature 3D office diorama like a giant and gently places a tiny robot into it, while Yazai leads the little AI team at work.
The man (images 1 and 2): calm focused slight smile, leaning in from the right; his right hand places a small gray robot figure at a desk, his left hand rests on the edge of the diorama base.
The diorama: a compact square wooden base about as wide as his shoulders, low glass partitions, five tiny desks with glowing blue mini monitors, five small gray round robot figures working; a small Apple-style whiteboard window with a three-node flow chart.
Yazai figure (image 3): standing on a tiny round podium in the center of the diorama, one arm pointing at the whiteboard, handing an orange task card to a robot.
Overlap: the diorama is in front of his torso; his face and both hands stay visible.
```

### B 举设备 · “告别写报告 / Opus 5.5接管比赛”

```
One moment: the man holds an open laptop toward the viewer; Yazai, standing on the keyboard, pushes a finished glowing presentation card out of the screen while crumpled paper drafts tumble away beside it.
The man (images 1 and 2): warm relaxed smile at camera, on the right, standing upright and facing the camera squarely. His two hands hold the left and right sides of the laptop base at chest height, laptop tilted toward the viewer.
Yazai figure (image 3): standing on the keyboard, both hands pushing a large white Apple-style slide window (simple orange bar chart rising) half out of the screen toward the upper-left; three crumpled paper balls falling from the laptop's left edge.
Overlap: the laptop covers his chest; his face and both hands stay visible.
```

### C 身后窗口 · “5步搭好 / 你的AI工作流”

```
One moment: a large Apple-style app window floats behind him on the left showing a five-step workflow; the man points at it while Yazai steps out of the window and pushes step 3 into place.
The man (images 1 and 2): standing in front on the right, three-quarter turned toward the window, his right index finger (viewer left) pointing at step 3; left arm relaxed; friendly natural smile at camera.
The window: tilted in 3D toward the viewer, about as tall as his upper body, upper-left and center. Inside, a clean UI with exactly FIVE rounded step cards in a rising diagonal joined by a thin line, each with a simple icon (note, gear, chat bubble, chart, flag); cards 1-2 orange with a check mark, card 3 half orange, cards 4-5 light gray.
Yazai figure (image 3): standing on the window's bottom edge as if stepping out of it, both hands pushing card 3 upward into the line.
Overlap: the window is behind him; his pointing hand is in front of its right edge; face fully visible.
```

数量要写死（如“exactly FIVE”），否则模型常少画一两个。
