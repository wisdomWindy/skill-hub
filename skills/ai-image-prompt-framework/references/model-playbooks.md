# Model Playbooks · 各模型方言

> 同一份内容，不同模型要换写法。**结构不变，方言要变。**
> 版本能力会随更新变化，标注"需实测"的项请以官方文档为准。

---

## 一、速查表

| 模型 | 中文 | 长度耐受 | 画面内文字 | 参考图 | 负面词 | 参数写法 |
|------|:---:|:---:|:---:|:---:|:---:|------|
| GPT-Image 2 / 2.5 | 强 | 长（600 词+） | **最强** | 支持编辑 | 用自然语言"avoid…" | 比例写在正文 |
| Nano Banana Pro | 强 | 中长 | 强 | 强（一致性） | 自然语言 | 比例写在正文 |
| 即梦 Seedream 4.x | **最强** | 中长 | 强（中文） | 支持 | 部分支持 | "9:16 竖版" |
| 可灵 Kling | 强 | 中 | 中 | 强 | 弱 | 正文描述 |
| 通义万相 | 强 | 中 | 中 | 支持 | 支持 | 正文 |
| Midjourney v7 | 弱 | 短 | 弱 | 图参考 | `--no` | `--ar 9:16 --stylize 200` |
| Stable Diffusion (SDXL) | 弱 | 短 | 差 | ControlNet | **必须单独写** | `(word:1.2)` 权重 |
| Flux | 中 | 中长 | 中 | 弱 | 自然语言 | 自然语言 |

---

## 一·补｜画幅：参数还是文字（重要）

**画布比例是生成参数，不是提示词文案。** 提示词里写 "9:16" 对多数模型只是弱引导，对 SD 类基本无效。

| 模型 | 画幅在哪设 | 提示词里写比例有效吗 | 注意 |
|------|-----------|:---:|------|
| SDXL / SD1.5 | `width`×`height` | **基本无效** | 用原生档位；总面积约 1MP；极端比例易出双头/镜像复制 |
| Flux | `aspect_ratio` 参数 | 弱 | 以参数为准 |
| Midjourney | `--ar 9:16` | 无效（比例靠参数） | 有比例范围限制，超限会被纠正 |
| GPT-Image 2 | `size` 参数；`gpt-image-2` 支持任意 `WxH`（16 的倍数，比例 1:3–3:1） | 聊天界面常能理解；API 以 `size` 为准 | 标准竖版是 1024×1536；要 9:16 用 864×1536 |
| Nano Banana Pro | `aspect_ratio` 枚举（9:16 / 16:9 / 21:9 / 4:5 …） | 弱到中 | 用枚举值，别自造 |
| Seedream 4.5 | `size` / 分辨率档；官方文档也支持"提示词描述比例"映射 | **有效**（文档明确） | 仍建议参数优先 |
| 可灵 / 通义万相 | 界面或接口比例参数 | 弱到中 | 以界面选择为准 |

**三条规则**

1. **能设参数就设参数**，提示词里只写构图倾向（`vertical composition, headroom above`）。
2. **参数与文字冲突时通常参数赢**——别在提示词里写和参数矛盾的值。
3. **画布 ≠ 构图**：比例设对了，也要写"纵向延伸 / 上下留白 / 主体占高比"，否则画面会被塞在一个方框感里。

**输出时怎么说**：给用户标明来源——`画幅：9:16（参数 size=864x1536）`，而不是只写一句"9:16 竖版"。

---

## 二、GPT-Image 2 / 2.5

**口味**：能吃长文、能分块、能理解复杂版式与指令。文字渲染目前最强。

**写法**
- 用 Markdown 小标题或 `【】` 分块，块内写完整句子。
- 需要可变参数时用 `{argument name="…" default="…"}` 占位（ChatGPT 侧会显示为输入框）。
- 负面约束用自然语言：`no text, no watermark, avoid plastic skin`。

**示例**
```
[IDENTITY] Preserve exact facial structure and skin tone from the reference. No face swap.

[CAMERA] 85mm, f/1.8, medium shot, slightly low angle.

[LIGHT] Single softbox from camera-left at 45°, warm key, cool rim light.

[FORMAT] 3:4, 8K.

[AVOID] no text, no watermark, no plastic skin, no extra fingers.
```

**擅长**：海报、信息图、UI 样机、多行中文文案、精确排版。
**弱项**：极短提示词容易"过度自由发挥"，反而要给足约束。

---

## 三、Nano Banana Pro（Gemini 图像）

**口味**：多语言、强一致性、擅长"基于参考图保持人物/产品"。中文文字也稳。

**写法**
- 明确"用哪张图作为什么参考"，并逐项锁死。
- 适合做系列图与改图，身份保持优于多数模型。
- 比例与用途写在开头一句。

**示例**
```
Based on the uploaded portrait as strict identity reference: keep the same face, hairstyle,
skin tone and outfit unchanged. Change only the background to a rainy Tokyo street at night,
keep the original lighting direction on the face. Vertical 9:16.
```

**擅长**：人物一致性、多语言海报、品牌改图、电商换背景。

---

## 四、即梦 Seedream 4.x（国产首选）

**口味**：中文语义最好，逗号流一条线写到底，出中文文字稳，国风强。

**写法**
- 一条长句，逗号分隔，**语序即权重**：风格 → 光 → 场景 → 人 → 妆造 → 姿态 → 氛围 → 参数。
- 比例写 `9:16 竖版` 或 `--ar 9:16`（兼容）。
- 不要写太多英文术语，会稀释中文语义。

**示例**
```
模拟35毫米胶片摄影，柔和轻盈的日系美学，温柔漫射的自然窗户光，轻微过曝，柔和色调，
低对比度，靠近窗户配有白色窗帘的极简室内环境，年轻东亚女性，自然极简妆容，柔和真实的皮肤纹理，
长长的微乱黑发，超大号白色纽扣衬衫，自然站立，面朝镜头，温柔柔和的微笑，柔和的胶片颗粒，9:16 竖版
```

**擅长**：国风、中文海报、生活感人像、中式场景。
**注意**：长到 300 字以上时，把最重要的三项放最前。

---

## 五、可灵 Kling

**口味**：镜头感与动作强，图生图（尤其是姿势与表情迁移）表现好。

**写法**：强调"动作状态"与"镜头运动感"，描述要有时序感（正在做、刚刚、即将）。

```
女子正从画面右侧走入，右手抬起整理被风吹乱的头发，转身看向镜头，
低角度跟拍，背景是黄昏的街道，逆光勾出发丝轮廓。
```

---

## 六、通义万相 / 混元

**口味**：中文排版、信息图、国风稳定。写法接近即梦，分块也可用。

**建议**：需要中文信息图时优先；描述比英文更省字。

---

## 七、Midjourney v7

**口味**：短、英文、审美强、文字弱。参数是灵魂。

**写法**
- 20–60 词，逗号分隔，越靠前权重越高。
- 参数：`--ar 9:16`、`--stylize 100–750`（越低越贴提示词）、`--no text, watermark`、`--chaos`。
- 图参考：贴图 URL 或 `--sref`（风格参考）/ `--cref`（人物参考）。

**示例**
```
editorial portrait of an East Asian woman in ivory tweed coat, window side light,
85mm, shallow depth of field, muted palette, film grain --ar 3:4 --stylize 150 --no text, watermark
```

**注意**：不要指望它写对中文；长文会被截断理解。

---

## 八、Stable Diffusion / SDXL

**口味**：短句 + 权重 + 独立负面词。结构要"词块化"，不是自然语言。

**写法**
```
masterpiece, best quality, 1girl, solo, East Asian, long black hair, white shirt,
window light, rim light, film grain, 85mm, depth of field,
(muted colors:1.2), (realistic skin texture:1.1)
```
负面词单独一段：
```
lowres, bad anatomy, extra fingers, watermark, text, jpeg artifacts, plastic skin,
oversaturated, blurry
```

**注意**：`masterpiece/best quality` 在 SDXL 上仍有一定作用，但在 Flux/GPT-Image 上边际收益接近 0。

---

## 九、Flux

**口味**：偏好自然语言，比 SD 更懂长句与指令，文字也相对好。

**写法**：接近 GPT-Image，但更短；少用权重括号；负面用 `avoid …` 或单独负面提示。

**示例**
```
A quiet editorial portrait of an East Asian woman by a window, soft diffused daylight from
the left, white curtain, oversized white shirt, natural skin texture, 85mm, shallow depth
of field, muted filmic colors. Avoid text, watermark, plastic skin.
```

---

## 十、同一需求的三种方言

需求：*"一张咖啡馆里看书的女生，午后阳光，电影感，竖版"*

### 即梦（中文逗号流）
```
午后咖啡馆靠窗座位，柔和阳光斜射入室，木质桌面与半杯拿铁，年轻东亚女性低头看书，
米色针织开衫，发丝被阳光勾出轮廓，浅景深虚化背景，暖色调，电影感构图，安静氛围，9:16 竖版，超清
```

### GPT-Image（英文分块）
```
[SUBJECT] A young East Asian woman reading a book at a window seat in a quiet café.
[CAMERA] 50mm, medium shot, eye level, subject in the right third, negative space left.
[LIGHT] Warm afternoon sun raking through the window from camera-left, soft shadow falloff, dust motes in the beam.
[COLOR] Warm amber and cream, muted contrast, filmic grading.
[STYLE] Cinematic still, naturalistic, no illustration.
[FORMAT] 9:16, 8K.
[AVOID] no text, no watermark, no extra people.
```

### Midjourney
```
young woman reading in a sunlit café, window light, warm amber tones, cinematic still,
50mm, shallow depth of field, film grain --ar 9:16 --stylize 200 --no text, watermark
```

**结论**：内容是同一套七层，只是"密度"和"语法"不同。

---

## 十一、选型建议

| 需求 | 首选 | 备选 |
|------|------|------|
| 中文海报/信息图 | GPT-Image 2.5 / 即梦 | Nano Banana Pro |
| 人物一致性套图 | Nano Banana Pro | GPT-Image |
| 国风/古风 | 即梦 / 通义万相 | 混元 |
| 电商产品图 | GPT-Image / Seedream | 可灵 |
| 电影感场景 | GPT-Image / MJ | Flux |
| 快速批量草图 | SDXL / Flux | MJ |
| 中文文字必须准确 | GPT-Image / Seedream | 万相 |

**通用策略**：先用最快最便宜的模型试构图，定稿再用文字/一致性更强的模型出终版。
