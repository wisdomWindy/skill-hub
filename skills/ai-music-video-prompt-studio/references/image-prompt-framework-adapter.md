# Image Prompt Framework Adapter — Draft Then Normalize

How Step 5 produces image prompts: the external skill `ai-image-prompt-framework` writes the **complete** prompt,
then Step 5 **strips** what this studio's contract does not allow. Read this once before the first asset of a session.

**Source skill**: `ai-image-prompt-framework`, installed at
`C:\Users\yangjianlin\.agents\skills\ai-image-prompt-framework\`. Framework paths below are relative to that root.

---

## 0. Role split

| Role | Owns | Must not do |
| --- | --- | --- |
| **Framework (author)** | A complete seven-layer prompt: subject, camera, light, color, material, atmosphere, **ratio, quality, style anchor**, exclusions — plus a handoff list | Guess this studio's bans, pre-delete, or self-censor |
| **Step 5 (normalizer)** | Strip prohibited parameters, translate style into observable content, reshape into this studio's forms | Rewrite the creative content, or invent assets the framework did not describe |

The framework writes more than we ship; a stripped prompt only stays rich if the draft was rich.

---

## 1. What to request from the framework

Ask for its normal output plus a handoff list with four fields:

```markdown
## 交接清单
- 完整提示词：<seven-layer prompt, with ratio / quality / style included>
- 外观项（本 studio 会剥离并移入 `- 外观基准:`）：
  - 画幅 / 朝向 / 分辨率 / 画质 / 风格锚点 / 媒介
- 保留锚点（剥离后必须仍然成立）：
  - 身份：…
  - 构图与机位：…
  - 光向与色彩关系：…
  - 材质与表面响应：…
- 剥离后的替代表达：
  - 「电影感」→ …
  - 「8K 超清」→ …
  - 「9:16 竖版」→ …
- 禁止项（作为负向提示词种子）：…
```

For a `VID-MOTION-*` plate, also require: the single action, its start state, and its settled end state — so the
plate stays one take and one action after normalization.

If only the prompt arrives without a handoff list, reconstruct the four fields from the rewrite map in section 3
before stripping, and record the reconstruction in this exact shape:

```markdown
- 归一化假设（无交接清单，由替换映射表反推）：
  - 判定为外观项：<列出划入外观基准的原文>
  - 判定为保留锚点：<列出必须存活的原文>
  - 采用替换：<原文风格词> → <可观察替代表达>
  - 判定为禁止项：<列出被当作负向种子的原文>
  - 风险：<最可能被误判的一项，以及误判后画面会怎么变>
```

The block is for the operator, not the delivered file. Never strip silently: an unmarked guess rewrites the author's
intent with no trace.

---

## 2. Normalize pass (run in order)

1. **Receive.** Keep the full draft intact; do not edit in place.
2. **Lift appearance.** Move ratio, orientation, resolution, quality, style, medium, and engine values into the
   single `- 外观基准:` line (or the platform setup it names). Record each value once; never restate it in a prompt.
3. **Translate style.** Replace every style/medium label with the observable content that would prove it, using the
   rewrite map in section 3. Deleting without replacing is content loss, not cleanup.
4. **Downgrade quality padding.** Convert `8K`, `超清`, `masterpiece`, `ultra detailed` into structural constraints:
   full figure in frame, readable silhouette, distinguishable material surface, plausible particle behavior.
5. **Strip consistency wording.** Remove `同一名`, `同一张脸`, `保持同一`, `只呈现…`, `the same person`. Identity
   moves to `- 固定特征:` and `- 生成方式:`; drift moves to the negative prompt.
6. **Reshape into the two forms.** Positive (content first, no generation verb, no asset-label opener) + negative
   (this asset's real drift modes) + one self-contained single-field form.
7. **Repair the sheet layout if needed.** If the draft planned a sheet cell by cell, collapse it to one paragraph of
   character prose followed by one fixed layout sentence: `在一张图片上绘制人物面部特写、正视图、侧视图、后视图`.
8. **Reduce derived states to a delta.** Keep only what visibly changes; declare `- 生成方式: 图生图（源：IMG-…）`.
9. **Keep plates single-action.** If the draft's plate prompt contains a second action or a cut, split it into separate
   assets rather than merging them.
10. **Reconcile and economize.** Remove duplication, competing camera instructions, software names, role-play claims,
    and any clause that cannot be painted. Then run the prohibited scan in section 5.

---

## 3. Rewrite map

| Framework draft says | Delivered form |
| --- | --- |
| `9:16 竖版` | deleted; composition kept as `人物占画面高度约85%，顶部留白` |
| `电影感` / `cinematic` | `低机位平视，单一主光自左45°，暗部占画面三分之一` |
| `胶片颗粒` / `film grain` | deleted (medium); if texture matters, `织物可见纤维，皮肤可见纹理` |
| `8K` / `超清` / `masterpiece` | `全身入画，轮廓边缘清晰，材质表面可辨` |
| `写实摄影` / `photorealistic` | deleted; carried by `自然光下的皮肤与织物表面响应` |
| `国风` / `水墨` | deleted; carried by `绢本纸色，墨线勾勒，大面积空白` — only if those facts are true of the asset |
| `85mm` / `浅景深` | kept — camera and crop are content, not style |
| `同一名角色` | deleted; `- 固定特征:` + negative `换脸` |
| `保持同一套服装` | deleted; negative `服装层次错位` |
| `大师级构图` | deleted |
| `no text, no watermark` | kept as negative-prompt content |
| `{argument name=... default=...}` placeholders | resolved to fixed content before delivery |

---

## 4. Non-destructive rule

The strip pass may not remove a **retained anchor** from the framework's handoff list: identity, framing and camera,
light direction, color relationship, material surface response. If an anchor was only expressed through a prohibited
term, rewrite it into observable content first, then delete the term.

Example: `电影感逆光剪影` must become `人物背对窗，主光自其后方进入，面部处于暗部，轮廓被光勾出` — not merely lose
the word `电影感`.

For song-cut framing, anchors also include `occupied-frame size` and `screen direction`; both must survive so adjacent
shots still cut together.

---

## 5. Verification before the step gate

**5.1 Prohibited-parameter scan** over both prompt forms and the negative prompt:

```text
9:16 16:9 4:5 3:4 1:1 竖版 横版 竖屏 横屏 宽银幕 2K 4K 8K HDR 高清 超清 DPI px
masterpiece best quality ultra detailed anime cinematic photorealistic realistic
国风 古风 日系 动漫风 电影感 写实 赛博朋克 3D render in the style of
```

Any hit is a fail — including in the negative prompt, whose job is content drift only.

**5.2 Anchor survival**: every retained anchor has a counterpart sentence in the delivered positive prompt.

**5.3 Two-form parity**: positive and single-field describe the same visible result; the negative prompt and the
single-field exclusions reject the same drift modes.

**5.4 Content-first opener**: the first words name what the frame shows, never `生成/创建/制作/绘制/画出` or an
asset label with a colon.

**5.5 Plate integrity**: each `VID-MOTION-*` prompt names exactly one action and one settled end state.

---

## 6. Fallback when the framework is absent

Step 5 does the whole job itself: draft the seven layers inline, then run sections 2 and 5 unchanged. Only the draft's
richness depends on the framework; the normalize pass does not.

---

## 7. Self-check add-on (this studio's gates still bind)

Score seven items 0–2 after the normal pass. Any 0 fails; ≥ 10 / 14 passes.

| Item | 0 | 1 | 2 |
| --- | --- | --- | --- |
| Every sentence resolves to pixels | Abstract praise | Mostly concrete | Fully concrete |
| Style was translated, not just deleted | Style word gone and nothing added | Partial replacement | Observable replacement present |
| Subject count and layout unambiguous | Ambiguous | Count stated | Count in the noun phrase, layout declared once |
| Material and surface response | Absent | Material named | Material + process + response to light/wet/dust |
| Light and color relationship | Absent | Direction only | Direction + contrast + color relationship |
| Prohibited-parameter scan | Any hit | — | Zero hits |
| Prompt economy | Duplication or padding | Acceptable | No duplicate or unpaintable clause |

Internal gate only. Never print the score in the delivered file.
