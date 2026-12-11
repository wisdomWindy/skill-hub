# Prompt Anatomy · 七层结构手册

> 所有提示词都按这个顺序写。顺序本身就是权重：越靠前，模型越优先满足。
> 依据：对 2504 条实战案例的槽位统计，长提示词在光线（77% vs 15%）、构图（70% vs 12%）、
> 材质（68% vs 15%）上的覆盖率是短提示词的 3–5 倍。这三项是"效果好"的主要来源。

---

## 层 1｜硬约束 / 身份（Identity & Hard Constraints）

**作用**：定义不可谈判的前提。放最前面，因为模型对开头内容服从度最高。

**写什么**
- 有参考图：这张图是什么角色（"唯一身份参考"/"产品精确参考"/"仅作结构参考"）。
- 不许变什么：脸、发、服装、姿态、构图、光线、品牌资产。
- 硬性规格：画幅、是否允许文字、是否允许加人。

**句法**
```
使用上传图作为唯一身份参考：保持完全相同的 <脸型/五官比例/肤色/发型/服装/姿态/构图>。
不做美颜、不换脸、不改年龄性别、不添加人物。
```

```
[IDENTITY & REALISM — CRITICAL PRIORITY]
Preserve the exact facial structure, proportions and skin tone from the reference.
No face swap, no beautify, no age change.
```

**常见错误**：把身份约束写在最后 → 被后面内容冲淡，出图脸漂。

---

## 层 2｜主体（Subject）

**作用**：决定 80% 画面内容。必须是**可被画出来的名词**，不是概念。

**五要素**：谁/什么 + 外观 + 材质 + 状态 + 与环境的尺度关系。

**写法对比**
| 弱 | 强 |
|---|---|
| 一个漂亮的女孩 | 24 岁东亚女性，鹅蛋脸，杏眼，及肩微卷黑发 |
| 一件高级的裙子 | 象牙白粗花呢连衣裙，圆领，金属扣，表面有清晰编织颗粒 |
| 一个香水瓶 | 磨砂玻璃香水瓶，金色矩形瓶盖，瓶内淡金液体，无标签 |

**词库**
- 人物：年龄、族裔、脸型（鹅蛋/心形/方）、眼色、眉眼、鼻梁、唇形、肤质、发长/发色/发质。
- 物件：材质（磨砂玻璃/拉丝金属/哑光陶瓷/植鞣皮/粗花呢/亚克力）+ 工艺（倒角/浮雕/烫金/缝线）+ 状态（有水珠/有划痕/微微磨损）。
- 状态词：崭新、半新、做旧、湿润、覆尘、带指纹。

**常见错误**：只有品类没有材质 → 出图"塑料感"。

---

## 层 3｜镜头与构图（Camera & Composition）

**作用**：决定"像不像专业摄影"。这一层是业余与专业最大的分水岭。

**四件事必须给**
1. **焦段**：24mm（环境/夸张）｜35mm（纪实）｜50mm（自然）｜85mm（人像）｜100mm macro（细节）
2. **景别**：大远景 / 全景 / 中景 / 近景 / 特写 / 微距
3. **机位**：平视 / 低角度仰拍 / 俯拍 / 顶拍平铺 / 过肩 / 第一人称
4. **构图**：居中 / 三分法 / 对角线 / 对称 / 前景遮挡 / 大面积负空间（注明留给什么）

**可加**：景深（浅景深/全景深）、焦外（bokeh）、画幅裁切（宽银幕 2.39:1）。

**示例**
```
85mm, f/1.8, medium shot, slightly low angle, subject offset to the right third,
generous negative space in the upper left for headline typography.
```

```
35mm 广角，低角度仰拍，人物居左下三分之一，背景街道纵深压缩，右上留白
```

**常见错误**：只写"特写"不写机位 → 角度随机，构图失控。

---

## 层 4｜光线（Lighting）

**作用**：决定质感与情绪。**必须带方向**。

**三段式**：方向 + 性质 + 色温/颜色

| 维度 | 可选值 |
|------|--------|
| 方向 | 正面 / 45° 侧光 / 90° 侧光 / 逆光 / 侧逆光 / 顶光 / 底光 / 窗光侧入 |
| 性质 | 硬光（锐利阴影）/ 柔光（柔光箱）/ 漫射（阴天）/ 点光（聚光）/ 体积光（可见光束） |
| 色温 | 3200K 暖钨丝 / 4300K 中性 / 5600K 日光 / 7500K 冷蓝 |
| 特殊 | 轮廓光 rim、补光 fill、反射光 bounce、实用光源 practical、霓虹、烛光 |

**示例**
```
Single softbox from camera-left at 45°, warm 3200K key, cool rim light along the hair edge,
soft fill from a white bounce on the right, shallow shadow falloff on the background.
```

```
左上 45° 侧窗光，柔和漫射，色温偏冷，人物右脸留三分之一阴影，发丝有暖色轮廓光
```

**常见错误**：写"柔和的光"却不给方向 → 平光、无立体感。

---

## 层 5｜色彩（Color）

**作用**：决定品牌感、统一性、情绪。控制在 2–3 色。

**写法**：主色 + 辅色 + 点缀色 + 饱和度 + 对比 + 调色风格

| 风格 | 特征 |
|------|------|
| 高级低饱和 | muted、desaturated、pastel、ivory/sage/sand |
| 电影感 | teal-orange、low-key、filmic contrast |
| 商业干净 | high-key、white background、accurate color |
| 复古 | warm amber、faded、Kodak Portra |
| 赛博 | neon cyan/magenta、high contrast、glow |

**示例**
```
Palette: warm ivory + sand + a single muted terracotta accent; low saturation,
soft filmic contrast, no neon, cohesive warm grading.
```

**常见错误**：写了 6 种颜色 → 画面脏。

---

## 层 6｜环境与氛围（Environment & Mood）

**作用**：决定故事感与"这不是素材图"。

**三件事**：地点/时间 + 空气介质 + 情绪词。

- 空气介质：雾、尘、蒸汽、雨、烟、飞絮、光斑、体积光。
- 情绪词：给 3 个，互相不冲突（`quiet / introspective / restrained`）。
- 反向情绪更有用：`quiet dread rather than horror spectacle`。

**前中后景各派一个任务**（场景不乱的通用解法）：
- 前景：遮挡或引导（树枝、栏杆、失焦物件）
- 中景：主体与动作
- 背景：一个身份锚点（地标/光源/天际线）

---

## 层 7｜收尾（Format / Quality / Negative）

**作用**：收口，防跑偏。三段：画幅 + 画质 + 禁止项。

**画幅分两层，别混为一谈**

| 层 | 是什么 | 在哪生效 | 写法 |
|---|-------|---------|------|
| 画布比例 | 出图像素尺寸 | **模型参数**（size / aspect_ratio / width×height / `--ar`） | 参数里设，如 `864x1536`、`aspect_ratio=9:16` |
| 构图比例感 | 画面怎么用这个比例 | 提示词文本 | `vertical composition, full-body in 9:16 frame, headroom above, negative space at bottom` |

提示词里只写 "9:16" 通常**不会改变画布**，只会（在部分模型上）轻微影响构图。所以：**参数定画布，文本定构图**。详见 `model-playbooks.md` 的「画幅：参数还是文字」。

**常用比例**：`9:16 竖版`｜`16:9 横版`｜`1:1 方图`｜`4:5 社媒`｜`3:4 印刷`｜`2.39:1 宽银幕`

**画质**：优先写具体（`8K、超清、皮肤可见毛孔、织物可见纤维`），少用 `masterpiece / best quality`。

**禁止项清单（按需选 3–6 条）**
```
无文字、无水印、无边框、无多余人物、无多余手指、解剖结构正确、
不要塑料感皮肤、不要过度磨皮、不要插画感、不要 CGI 感、
不要过度 HDR、不要色差溢出、不要错字乱码
```

英文版：
```
no text, no watermark, no extra limbs, correct anatomy, no plastic skin,
no over-smoothing, no illustration look, no HDR halos, no garbled text
```

---

## 附：中英混写规则

| 内容 | 语言 | 理由 |
|------|------|------|
| 主体、场景、情绪、文化元素 | 中文 | 语义丰富，国产模型对齐好 |
| 焦段、光圈、光位、调色术语 | 英文 | 模型训练语料里的标准 token |
| 画面内文字 | 原文语言 | 要什么字写什么字 |

示例：
```
年轻东亚女性，白色粗花呢外套，窗边侧光。85mm, f/1.8, shallow depth of field,
editorial photography, soft rim light, muted ivory palette, 3:4.
```

---

## 附：长度建议

| 类型 | 建议长度 | 说明 |
|------|---------|------|
| SD / Flux | 40–90 词 | 过长会互相稀释，负面词单独放 |
| Midjourney | 20–60 词 | 短句 + 参数 |
| 即梦 / 可灵 | 80–250 字 | 逗号流，一条线写到底 |
| GPT-Image / Nano Banana | 150–600 词 | 能吃长文与分块，复杂版面首选 |
| 信息图 / 海报 | 300–800 词 | 必须分区块写 |
