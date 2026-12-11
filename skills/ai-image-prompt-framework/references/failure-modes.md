# Failure Modes · 翻车诊断

> 用于 `prompt-review` 的"出图后"阶段，也用于回答"为什么我这条提示词效果不好"。
> 核心方法：**先定位是哪一层失效，再改那一层**；不要靠加形容词。

---

## 一、诊断顺序

```
1. 症状归类（下表）→ 得出失效层
2. 只改该层的一句话
3. 重生成；仍失败 → 升级：换写法（分块/优先级/语序）→ 换模型
```

**一次只改一处。** 改三处等于没做实验。

---

## 二、症状 → 失效层

| 症状 | 失效层 | 典型原因 |
|------|-------|---------|
| 主体不像/不对 | 层 2 主体 | 只有品类没有材质；外貌描述抽象 |
| 脸不像参考图 | 层 1 身份 | 身份约束太弱或位置太靠后 |
| 构图乱/主体太小 | 层 3 镜头构图 | 没给机位、景别、位置、占比 |
| 平光/没层次 | 层 4 光线 | 无方向、无主光、无阴影 |
| 画面脏/花 | 层 5 色彩 | 颜色超过 3 种；饱和度失控 |
| 没有氛围 | 层 6 环境 | 缺介质（雾/尘/光斑）与情绪词 |
| 多了文字/水印 | 层 7 收尾 | 缺禁止项 |
| 比例不对 | 层 7 收尾 | 没写画幅 |
| 风格漂移 | 层 1 + 层 7 | 未做风格锁 |
| 改了不该改的 | 层 1（图生图） | 缺保留清单 |

---

## 三、人像

| 症状 | 修复句 |
|------|--------|
| 脸崩/不像 | `strict identity lock: exact facial structure, eye spacing, nose bridge, jawline; no identity drift, no face swap` |
| 塑料皮肤 | `visible pores, peach fuzz, subtle imperfections; no over-smoothing, no beauty filter` |
| 手指畸形 | `correct hand anatomy, exactly five fingers, natural joints, no fused fingers` |
| 眼神空洞 | `clear catchlights in both eyes, focused gaze, natural eye moisture` |
| 网红脸 | `natural unretouched face, keep original proportions, no slimming, no eye enlargement` |
| 表情僵 | `corners of mouth slightly raised, lower eyelids relaxed, brow smooth` |
| 姿态假 | `weight on back leg, hips shifted, one shoulder lower, hands relaxed` |

---

## 四、产品 / 商业

| 症状 | 修复句 |
|------|--------|
| 产品变形 | `preserve exact product silhouette, proportions, label placement; do not redesign` |
| logo 乱码 | `render the label text exactly as "<原文>", crisp, correctly spelled, no extra glyphs` |
| 材质假 | `physically accurate material: anisotropic highlights, micro-scratches, real reflections` |
| 平光 | `single directional key light from <方向>, hard shadow falloff, rim light` |
| 背景抢戏 | `product is the sole hero, background defocused, minimal props, negative space` |
| 光影不匹配 | `match light direction, color temperature and shadow softness between subject and background` |
| 食物不诱人 | `appetizing steam, glossy sauce highlights, crisp texture, fresh garnish, warm side light` |

---

## 五、文字 / 版式

| 症状 | 修复句 |
|------|--------|
| 字糊/乱码 | `typography crisp, large, high-contrast, perfectly legible; no distortion, no gibberish` |
| 多余文字 | `no additional text, no captions, no watermark, no decorative lettering` |
| 中文出繁体 | `所有文字必须为简体中文，笔画正确，不要繁体、不要拼音、不要英文替代` |
| 字体不对 | `use <宋体/黑体/衬线> style typeface, correct stroke contrast, no decorative script` |
| 版面挤 | `only <N> text elements, strict hierarchy, generous negative space` |
| 不齐 | `strict left alignment, consistent baseline grid, equal margins` |
| 标题弱 | `headline 3× larger than body copy, single dominant focal hierarchy` |

---

## 六、场景 / 电影感

| 症状 | 修复句 |
|------|--------|
| 像插画 | `live-action film still, photographic realism, natural lens characteristics, no illustration, no CGI look` |
| 没电影感 | `cinematic still, anamorphic lens, shallow depth of field, film grain, subtle halation` |
| 画面空 | `foreground occlusion + midground action + background depth layers` |
| 人景脱节 | `subject lit by the same practical light as the environment, matching color temperature, contact shadow` |
| 构图呆板 | `asymmetrical composition, subject off-center, diagonal leading lines, negative space` |
| 太亮太平 | `low-key lighting, deep shadow areas, single light source, chiaroscuro contrast` |

---

## 七、风格 / 一致性

| 症状 | 修复句 |
|------|--------|
| 系列不一致 | `maintain identical art style, rendering technique, color grading and lighting` |
| 混入写实 | `no photorealism, no realistic textures, keep flat graphic style` |
| 国风串味 | `不要西式盔甲、哥特边框、赛博元素、影楼风；整体为东方美学` |
| 色彩脏 | `limit palette to 3 colors, low saturation, cohesive grading` |
| 过曝 | `preserve highlight detail, avoid clipped whites, balanced exposure` |

---

## 八、图生图专属

| 症状 | 修复句 |
|------|--------|
| 改了不该改的 | `preserve everything except <对象>; do not alter face, hair, outfit, pose, framing or background` |
| 该改的没改 | `apply the change ONLY to <对象> and make it clearly visible` |
| 加人加物 | `single subject only, no additional people or objects` |
| 边缘穿帮 | `clean edges, no halo, no smudging, natural contact shadow, seamless blend` |
| 画幅被改 | `preserve original aspect ratio and framing exactly` |
| 整张重画 | `local edit, not a re-generation: keep 95% of the original intact` |
| 把参考图画进去 | `do not render the reference sheet; use it only as guidance` |

---

## 九、万能修复句

```
提高服从度：follow the instructions exactly, do not add elements not requested
提高清晰度：sharp focus on the subject, clean edges, no compression artifacts
去 AI 味：natural imperfections, film grain, slight vignette, authentic texture
收束画面：one clear focal point, restrained composition, generous negative space
排除干扰：no text, no watermark, no extra limbs, no duplicate objects, correct anatomy
```

---

## 十、升级路径（改一句话无效时）

1. **改位置**：把失效层的那句话提到提示词最前面。
2. **改写法**：逗号流 → 分块；分块 → 带优先级的区块标题。
3. **改密度**：太长就砍到 6 层核心；太短就补光线与材质。
4. **换模型**：连续两次同症状失败，说明是该模型的能力边界（如 MJ 写中文、SD 写长文）。
5. **改流程**：文字/logo 类改用"出无字底图 + 后期排版"，比硬生成稳。

---

## 十一、不要做

- 不要靠"更精致/更高级/更唯美/大师作品"硬堆——对模型是噪声。
- 不要在一条里同时修多个症状。
- 不要忽略画幅：比例错会让构图全废。
- 不要把"参考图"当保证：身份与产品一致性始终有漂移概率，商用必须人工复核。
