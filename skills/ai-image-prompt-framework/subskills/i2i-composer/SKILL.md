---
name: ai-image-prompt-framework-i2i-composer
description: Image-to-image composer subskill. Use when a reference image exists and the user wants an edit, a reference-driven new image, or a consistent series. Builds a preserve-list plus a change-list so the model alters only what was asked.
---

# I2I Composer Subskill

## 触发场景

- 用户提供图片，要求换背景 / 换装 / 换表情 / 换姿势 / 去物 / 加物 / 扩图 / 风格迁移 / 修手。
- 用户提供图片，要求"参考这个人/这个产品画新场景"。
- 用户要多张一致的人像、产品图、分镜、漫画。

## 必要输入

- 图片（数量、每张的角色：身份参考 / 产品参考 / 结构参考 / 风格参考）。
- 模式变体：`edit` / `reference` / `series`。
- 明确"必须不变"的项、"允许改变"的项。
- 目标模型（决定是否支持参考图与局部重绘）。

## 执行步骤

### 第 1 步：给每张图标角色

一句话说清：`图 1 = 人物身份唯一参考`、`图 2 = 背景结构参考`。不做这一步，模型会混用。

### 第 2 步：写保留清单（六类逐项）

| 类别 | 逐项锁死 |
|------|---------|
| 面部 | 脸型、五官比例、眼距、鼻梁、下颌线 |
| 皮肤 | 肤色、真实纹理、可见毛孔 |
| 发型 | 长度、颜色、刘海、蓬松度 |
| 服装 | 款式、颜色、材质、配饰 |
| 姿态 | 姿势、手位、重心、是否看镜头 |
| 构图与光 | 人物位置、机位角度、景别、光向与色温 |

### 第 3 步：写改动清单（越窄越好）

只写要变的，用 `仅修改：` 开头。一句一项，不要合并。

### 第 4 步：处理新增元素

新增的东西必须给：**位置 + 相对大小 + 材质 + 与主体的关系（遮挡/投影/反射）**。

### 第 5 步：按变体调整

| 变体 | 关键差异 |
|------|---------|
| `edit` | 构图必须不变 → 加 `preserve original framing and aspect ratio`；加 `local edit, keep 95% of the original intact` |
| `reference` | 允许重构图 → 锁身份/产品，放开构图；给新场景与新镜头 |
| `series` | 加"三件套"：身份锁 + 风格锁 + 镜头锁；每张都原样复用同一段 |

### 第 6 步：选对编辑动词

| 意图 | 写法 |
|------|------|
| 换背景 | `replace only the background with <描述>; keep subject lighting direction consistent` |
| 换装 | `change only the outfit to: <逐件清单>; keep pose and hair unchanged` |
| 换表情 | `modify only the expression to <情绪>; keep head angle and gaze` |
| 换姿势 | `adjust only the pose to <具体>; keep face, outfit, background, framing` |
| 去物 | `remove <对象> completely, fill with plausible <背景材质>, no smudge or blur patch` |
| 加物 | `add <对象> at <位置>, scale <相对大小>, contact shadow, consistent light` |
| 扩图 | `extend canvas to <比例>, continue existing scene at edges, match grain and lighting` |
| 风格迁移 | `restyle to <风格> while preserving composition, identity and pose` |
| 换色 | `recolor <对象> to <色>, preserve material texture and highlights` |
| 修手 | `fix hand anatomy: five fingers, natural joints, correct proportions` |

### 第 7 步：按模型换写法

- **Nano Banana Pro**：身份保持最强，写"严格身份参考 + 仅修改 X"即可。
- **GPT-Image**：可分块写保留/修改两段，理解力强。
- **即梦 / Seedream**：中文逗号流，保留清单前置。
- **可灵**：擅长姿势与表情迁移，动作写时序。
- **SD / Flux**：局部重绘 + 蒙版；提示词只写"改的那块"，别描述整图。

## 输出格式

```markdown
## 提示词
【图 1 = 人物身份唯一参考】
【保留 — 逐项锁死】…（六类）
【仅修改】…
【新增元素】…（位置/大小/材质/关系）
【输出】除上述改动外全部保持不变，<画幅>
【禁止】不换脸、不加人、不改画幅、文字水印

## 参数
- 模式：<edit | reference | series>
- 参考图：<图1 角色> / <图2 角色>
- 画幅：与原图一致（edit）/ <新比例>（reference）
- 模型建议：

## 为什么这样写
1. ...
```

## 验收标准

- 每张参考图都有明确角色，没有含糊的"参考一下"。
- 保留清单覆盖六类，逐项可校对（不是"保持不变"四个字）。
- 改动清单用 `仅修改：` 开头，范围窄且具体。
- `edit` 变体明确锁死构图与比例。
- `series` 变体包含身份/风格/镜头三锁。
- 给了"除上述外不变"的收口句。

## 安全边界

- 不承诺 100% 身份一致：明确告知仍有漂移概率，商用需人工复核。
- 不替换真实人物的脸用于误导性内容；涉及真人肖像时提示授权问题。
- 不把"去掉水印/logo"作为可执行需求（可能涉及侵权或规避标识）。
- 用户只给一张图却要求"多角度"时，说明这会产生新内容而非真实还原。
