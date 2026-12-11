# Image Asset Prompt Contract

Apply this contract to every `IMG-CHAR`, `IMG-SCENE`, `IMG-PROP`, and `IMG-FX` asset that will be generated or regenerated.

## Required Output Modes

Each image asset must contain two independent, copy-ready prompt forms:

1. `支持负面提示词的 AI`: a complete positive prompt plus a complete negative prompt.
2. `不支持负面提示词的 AI`: one complete prompt for a tool with only one prompt field.

Do not output a terse keyword fragment, a reusable prefix, “排除项” without usage instructions, “同上”, or a prompt that requires the user to merge fields manually.

Use this exact shape inside the asset definition:

````markdown
##### 支持负面提示词的 AI
- 正向提示词:
```text
...
```
- 负面提示词:
```text
...
```

##### 不支持负面提示词的 AI
- 单框完整提示词:
```text
...
```
````

## Positive Prompt Requirements

The positive prompt must stand alone and state, as applicable:

- asset purpose and deliverable layout, such as a character three-view, clean scene plate, prop state sheet, or effect state sequence;
- stable identity or geometry, materials, period/region, scale, state, and continuity-critical marks;
- composition, viewpoint, subject placement, background, lighting direction, and color relationships;
- observable surface response and the concrete content that carries the intended look, described only through silhouette, proportion, construction, material, color, and light — never through a style, medium, engine, artist, or quality label;
- state variants that must appear in one sheet, with explicit separation and no incompatible identities or costumes;
- structural quality constraints such as full body in frame, normal anatomy, readable silhouette, coherent perspective, or physically plausible particles.

Prefer observable descriptions over abstract praise. A quality adjective is not an acceptable substitute and is no longer permitted as a supplement: convert it into a structural constraint such as full body in frame, readable silhouette, or plausible particle behavior.

## Drafting Order: Hard Locks Before Expressive Treatment

Build each prompt in two conceptual layers. The delivered prompt remains one natural, copy-ready block; these are drafting checks, not mandatory visible headings or bracket syntax.

1. `Hard locks`: asset purpose, source-reference role, identity/geometry, period, costume or object state, subject count, spatial layout, viewpoint, crop, and continuity anchors.
2. `Expressive treatment`: observable expression and action, environment interaction, lighting, color relationships, material response, atmosphere, and emotional tone carried by visible evidence.

This ordering borrows the useful “实/虚” distinction without treating vague mood words as substitutes for visible design. Translate abstract character impressions into evidence. For example, replace “三分讥笑、三分凉薄、四分漫不经心” with observable mouth-corner asymmetry, relaxed eyelids, gaze direction, chin angle, posture, hand behavior, and distance from other subjects. Use precise detail only when it changes the image; do not inflate prompts with role-play claims or praise such as “大师级” and “审美极高”.

## Prohibited Parameters: Style, Aspect Ratio, Resolution

Neither prompt form may contain a visual style, medium, genre-style, art-style, artist/studio/engine label, aspect ratio or orientation, or a resolution or quality parameter:

- no style vocabulary such as 国风, 古风, 日系, 动漫风, 电影感, 写实, 赛博朋克, `anime`, `cinematic`, `photorealistic`, `oil painting`, `3D render`, `in the style of …`;
- no ratio or orientation wording such as `16:9`, `9:16`, 竖屏, 横屏, 宽银幕;
- no resolution or quality padding such as `1080p`, `2K`, `4K`, `8K`, `HDR`, 高清, 超清, `masterpiece`, `best quality`, `ultra detailed`;
- no pixel dimensions, `DPI`, or “high-definition” phrasing.

These settings are applied once in the operator's image tool, or inherited from one approved appearance reference, and each asset prompt must survive that global setting without restating it. The prompt carries the look through concrete, gradeable content instead: silhouette, proportion, construction, material surface response, color relationships, light direction and contrast, and atmosphere produced by weather, dust, and air. If a generation tool has no usable global setting, the appearance is anchored by one approved reference image mapped in the prompt, not by style adjectives.

The negative prompt obeys the same rule: it rejects content-level drift (extra subjects, wrong period, wrong costume, readable text, watermarks, anatomy and reflection errors), never a style label, orientation, or resolution. Verbatim visible text is exempt, because the exact wording of a sign or screen is content, not a style parameter.

## Prompt Opening: Content First

Every prompt starts with what the frame shows: subject, count, identity or geometry, deliverable layout, environment, camera. It must not start with a task instruction (生成, 创建, 制作, 绘制, 画出, 出图, `generate`, `create`, `make`) or with a deliverable label followed by a colon or comma (角色身份表, 身份设定页, 道具状态表, 清洁底图, 状态序列, 物理特效状态页, `character sheet:`).

The asset ID heading, the `- 类型:` line, and the layout sentences inside the prompt already say what is being produced, so an opener only repeats it and spends control budget on nothing. Start with the first concrete decision instead:

- wrong: `生成原创沈砚角色身份表：28岁东亚男性…`
- right: `从左到右三格：左格面部近景，正面头肩取景到胸口，脸宽约占左格七成；中格正面全身，右格背面全身，两格等高、头顶与脚底基线对齐；28岁东亚男性，…；纯白背景，无缝、无地面、无投影…`

No continuity claim may open the prompt either. A phrase such as `必须与基础身份保持完全同一张脸：同一名28岁…` names another image instead of describing this one, and a text-to-image model has no such referent. If a trait must survive, state the visible trait itself: `左眉尾有一道浅白旧疤，位于眉峰内侧`. If removing the label would drop the sheet layout, restate that layout as a content sentence inside the prompt instead of keeping the header.

## No Consistency Restatement Inside Prompts

A prompt describes what this one frame shows. Cross-image agreement is carried by three mechanisms, never by wording: the `- 生成方式:` chain and its source image, the negative prompt, and the layout sentence that opens the prompt. A prompt must not argue that it is consistent; it must show the content.

- Do not write identity or costume back-references: `同一名`, `同一张脸`, `同一套服装`, `同一发型`, `同一体型`, `保持同一`, `仅呈现同一名`, `只呈现同一名`, `仅有同一名`, `the same person`, `the same outfit`, `same face`.
- Do not wrap subject count in a negation-derived clause. Put the count in the noun phrase — `画面中一名28岁男性…` — and let the negative prompt reject a second person. `只呈现同一名…` is neither a count nor a description.
- Do not repeat a shared trait in every cell of a sheet. State the shared layout, backdrop, and camera scale once at the top, then describe each cell by its own view, action, and expression.
- For an image-to-image state, write only the visible delta, such as `灰褐内袍外罩靛青巡仓使长袍，腰间仍挂赤铜秤砣`. The source already owns the face, build, and garment construction.
- `- 固定特征:` and `- 可变特征:` are registry metadata for reviewers, the negative prompt, and QC. Never paste them into a positive prompt.

Why this matters: `同一名` is unexecutable for text-to-image because there is nothing to compare against, and for image-to-image it duplicates the source while inviting a re-roll of exactly the face and proportions the asset chain exists to protect. Only content-level statements belong in the prompt, such as `四组视图并置` or `占画面下方三分之一`.

- bad: `只呈现同一名28岁男性，保持同一张脸与同一套服装，三视图…`
- good: `28岁东亚男性，眉尾有一道浅白旧疤，灰褐粗麻囚衣扣到第二颗；从左到右三格，左格面部近景，中格正面全身，右格背面全身，两格等高、头顶与脚底基线对齐，均置于纯白背景前…`

## Composition And Spatial Geometry

When placement matters downstream, express relationships explicitly rather than saying only “电影感” or “氛围感”:

- framing and viewpoint: extreme close-up/close/medium/full/establishing, eye-level/high/low/overhead, front/three-quarter/profile/back;
- frame geometry: left/center/right, foreground/midground/background, subject height or occupied-frame percentage, headroom, lead room, negative space, and safe areas;
- subject relations: who stands where, facing direction, gaze target, contact point, occlusion order, scale ratio, and separation distance;
- depth and optics: focal plane, foreground occluder when purposeful, background clarity or defocus, perspective strength, and lens behavior described by its visible effect;
- lighting integration: key-light direction, softness, contrast, rim/fill behavior, cast shadows, reflections, and whether all composited subjects share one believable light field.

Use exact ratios only when they are useful generation constraints, such as “the installation is about 1.5 times the person's height” or “the UI occupies no more than two-fifths of the frame”. Do not add arbitrary numbers merely to sound precise.

## Reference-Driven Transformation

For an asset derived from one or more supplied references, write an internal preserve/change split before drafting:

- `Preserve`: identity, facial structure, gender presentation when relevant, age range, body proportions, hairstyle, costume anchors, signature colors, accessories, silhouette, or source geometry that must survive.
- `Change`: scale, pose, environment, camera, lighting, expression, or state that the requested transformation is allowed to alter.
- `Reconcile`: explain how the retained subject belongs physically in the new scene through contact, weight, shadows, reflections, color spill, weather, cloth/hair response, and perspective.

The final prompt states the retained traits as visible content and the changed attributes directly; it never argues continuity with the source. When a retained trait is at real risk of drifting, write the trait itself (`灰褐粗麻囚衣，袖口磨破`) rather than `保持主体不变` or `与源图同一张脸`, which name no pixels. Enumerate continuity-critical traits when the transformation could plausibly alter them, and leave the rest to the negative prompt. When combining references, assign each source one role and each subject one position so identities, costumes, and ownership do not bleed across subjects. Do not describe a source by its medium or style label.

## Reference Sheet Backdrop: Plain White

Character sheets (three-view, face/expression, state) and prop state sheets share one plain white backdrop: `纯白背景`. The backdrop is content — the empty area around the subject — so it stays in the prompt and is stated once in the layout sentence.

- white means a flat white field with no gradient, no studio sweep, no horizon line, no ground plane, no vignette, no scenery, and no cast shadow falling on the backdrop;
- a visible floor line or a soft shadow under the feet is a backdrop failure, not lighting: it tells the generator it is looking at a studio set, and the same sweep then leaks into every later shot that uses this reference;
- the negative prompt rejects `灰色背景`, `渐变背景`, `影棚背景`, `场景背景`, `投影背景`, `地面`, `地平线` as backdrop failure modes;
- scene clean plates are exempt: they keep their own environment, because the place is the asset;
- FX sheets are exempt: they stay on a transparent background so they can be composited;
- never invent a colored or textured backdrop to make a sheet look richer; a uniform white field is what lets silhouette, proportion, and material read.

## Character Reference Sheet: Subject First, One Layout Sentence

A character reference sheet — the asset this skill calls a 三视图 — is two parts and nothing else:

1. **the character**, written as ordinary prompt prose: age and build, face shape and features, hair, skin and identifying marks, costume layers with materials and colors, accessories. Written once, in one paragraph.
2. **one closing layout sentence** that names the four views: `在一张图片上绘制人物面部特写、正视图、侧视图、后视图`.

Do not describe the sheet cell by cell. There is no `左格`, `中格`, `右格`, no `第一格`/`第二格`, no per-cell width split, no per-cell height share, and no camera distance per cell. The layout sentence is the entire layout instruction; the model divides the canvas itself.

- the four views are one person in one costume on one plain `纯白背景`;
- keep the subject paragraph free of consistency claims (`同一名`, `同一张脸`, `保持同一`) — the sheet is one image of one character, so the claim adds nothing;
- the face close-up is why the sheet exists: it is what every later close-up and every H3 reference actually reads, so face shape, eye shape, brow, nose, scar, and skin must be concrete before the layout sentence;
- a fifth angle, an expression set, or an action view is a separate asset.

Ban inside the sheet prompt: 左格, 中格, 右格, 第一格, 第二格, 第三格, 第四格, 第一排, 第二排, 格宽, 宽度占比, 每格, 四宫格, 网格线, 拼贴 — any sentence that assigns one named panel to one named place.

Copy-ready shape — subject prose, then the fixed layout sentence, then the backdrop:

```text
<年龄与体态>，<脸型与五官>，<发型与发色>，<皮肤与识别特征>，<服装层次与材质>，<配饰>；在一张图片上绘制人物面部特写、正视图、侧视图、后视图。纯白背景，无缝、无渐变、无地平线、无地面、无投影、无暗角。
```

The matching negative prompt targets the failure modes this shape actually produces — enumerated panels, cropped limbs, and a studio sweep:

```text
左格，右格，分格线，网格线，四宫格，拼贴，裁切，断手断脚，灰色背景，渐变背景，影棚背景，地面，地平线，投影，多余人物，文字，水印。
```

The single-field form carries those same exclusions as one closing sentence inside the block; it never asks the reader to combine two fields.

## Sheets, Grids, And State Variants

For an expression sheet, state sequence, or grid, define the sheet as a controlled production layout:

- row/column count, reading order, consistent cell size, margins, background, camera scale, and whether labels are intentionally absent;
- the exact content of every cell or view, including pose/action/expression/state;
- the layout sentence declares one identity, one costume/state unless a named state change is the purpose, one backdrop, and one camera scale; the shared medium comes from the platform's global setting and is never restated per cell, and cells describe only their own view, action, and expression;
- differences permitted per cell, with no accidental extra characters, duplicate body parts, merged panels, or cropped extremities.

Do not request incompatible ages, costumes, identities, locations, or lighting conditions in one identity sheet. Split them into separate global assets when they represent distinct continuity states, and generate those separate state assets by image-to-image from the base form as described below.

## State Variants: Image-To-Image From The Base Form

When one character, costume set, prop, or place has several continuity states, generate the base form once by text-to-image and derive every other state by image-to-image from that base asset. A separate text-to-image prompt per state re-rolls the face, proportions, and costume construction, which is exactly the drift the asset registry exists to prevent.

Declare the derivation on the asset and write a delta prompt:

```markdown
#### IMG-CHAR-005 沈砚巡仓使形态
- 类型: 角色状态图（巡仓使形态）
- 生成方式: 图生图（源：IMG-CHAR-001）
- 来源/权利状态: 待确认
- 固定特征: 面部骨相与发束走向、眉尾旧疤位置、体型比例、袍服构造，以源图为准（仅登记，不写入提示词）
- 可变特征: 灰褐内袍外加朴素靛青巡仓使长袍，腰间仍挂赤铜秤砣
- 使用范围: SEG-E04-001
```

- `- 生成方式:` is mandatory on every generated image asset: `文生图` for a base form, `图生图（源：IMG-…）` for a derived state. The source must already exist earlier in the document and in the generation order.
- The prompt states only the visible state delta. Identity, build, and garment construction are carried by the source image and by `- 固定特征:` metadata; the positive prompt never re-asserts them with 同一… phrasing or any other back-reference, and the negative prompt owns drift rejection.
- The negative prompt rejects drift on the preserved traits (换脸、眉疤移位、年龄变化、服装层次错位) and any state element that must not appear yet.
- Derive from the nearest already-defined state only when that state is genuinely closer; otherwise derive from the base asset so a chain cannot accumulate drift.
- Promote the variant to its own base asset, generated by text-to-image, when the state changes silhouette, age range, costume construction, camera framing, or sheet layout so much that image-to-image cannot hold it. State that reason on the asset so QC does not read it as a missing derivation.
- A state sequence or before/after sheet drawn inside one image stays one text-to-image asset; this rule applies to states delivered as separate assets.

## Materials And Environmental Response

Name material through visible behavior rather than a bare material label. Specify relevant surface response such as weave, grain, translucency, roughness, gloss, edge wear, subsurface softness, reflections, refraction, folds, weight, and deformation. Then state how the environment affects it: wind direction, wetness, dust, footprints, contact compression, cast shadow, bounce light, or reflected color. This is especially important for cloth, skin, hair, metal, glass, lacquer, wood, stone, smoke, particles, inflatable objects, plush objects, and miniature scenes.

Avoid mutually incompatible physical claims inside one asset, such as smooth studio light and hard noon sun on the same body, or dry dust and soaked cloth in the same unbroken moment. Medium conflicts cannot arise in the prompt because the medium is set once by the platform, not described per asset.

## Visible Text And Typography

When text is truly required in an image, specify:

- the exact text verbatim, language, line breaks, reading order, placement, size hierarchy, color, and contrast;
- script/font category and observable stroke structure, thickness, joins, terminals, spacing, alignment, material, extrusion, or glow;
- the surface or object carrying the text and whether it must remain legible at the target crop.

Do not rely only on a calligrapher's or living artist's name to define a style. Describe observable letterform properties, and avoid asking for imitation of a living artist. Because image models may corrupt text, mark important text as an execution risk and provide a fallback: generate a clean text-safe area or blank sign, then typeset the exact text during compositing. Never silently accept misspelled visible text.

## Prompt Economy And Conflict Pass

Before delivery, remove duplicated phrases, quality padding, irrelevant software names, style labels, ratio or resolution wording, and competing camera instructions. Every prohibited parameter listed above must be gone from both prompt forms; none of it may be replaced by a synonym. Resolve remaining conflicts in subject count, layout, period, state, lighting direction, camera angle, material behavior, and text before writing the negative or single-field form.

## Negative Prompt Requirements

The negative prompt is a copy-ready list or sentence for a dedicated negative-prompt field. Include only likely or damaging failure modes:

- identity, age, costume, era, geometry, or state drift;
- unwanted effects, props, backgrounds, extra subjects, or readable text;
- anatomy, duplication, cropping, perspective, texture, watermark, logo, and low-quality artifacts;
- unsafe or noncompliant content that conflicts with the locked brief.

Do not negate a required positive feature. Avoid bloated generic lists that dilute asset-specific constraints. Never put a style label, medium name, orientation, aspect ratio, or resolution into the negative prompt either: the platform setting owns those decisions, and a negative style instruction silently fights it.

## Single-Field Prompt Requirements

The single-field prompt must repeat all information needed to create the asset. Do not refer to the positive or negative prompt above.

Lead with affirmative constraints: specify exactly what the image contains, how it is arranged, and what each subject does. Then close with only the exclusions this asset actually risks, written as short content statements such as “画面中不出现第二个人”, “身后没有家具”, “衣领处没有配饰”. For models that weakly follow negation, convert an important exclusion into affirmative content rather than into a consistency claim:

- write “背景是整块浅灰布” instead of “仅有同一名角色，背景不复杂”;
- write “灰褐粗麻囚衣扣到第二颗” instead of “只穿同一件囚衣”;
- write “四组视图共用一块浅灰背景与一个镜头尺度，每格只写该格视角” instead of “所有视图保持同一张脸和同一套服装”.

Never use “仅呈现…”, “只呈现…”, “仅有同一名…”, “保持同一…”, or a repeated “同一…” as the carrier of count, identity, or consistency; those clauses describe no pixels. Count belongs in the noun phrase, identity belongs to the source image or the sheet layout sentence, and drift belongs to the negative prompt.

The single-field prompt must be usable as pasted, even if the tool ignores negative syntax entirely.

## Existing-Asset Exception

When a user-supplied image is intentionally used as-is and no generation or regeneration is requested, replace the dual prompts with both lines:

```markdown
- 图像提示词状态: 不适用（用户提供且不重绘）
- 不适用原因: <why the original asset is authoritative and where its source/rights are recorded>
```

Do not use this exception merely because writing prompts is inconvenient. If any derivative view, expression, state, clean plate, repair, or extension must be generated, provide the dual prompts for that derivative asset.

## Cross-Mode Reconciliation

Before delivery, confirm that the positive prompt and single-field prompt describe the same visible identity, state, layout, and material behavior. The negative prompt and the single-field exclusions must reject the same material failure modes. If one mode would visibly produce a different asset, repair both forms before advancing.

Also run a semantic image-prompt review; do not reduce it to keyword presence:

- Can a generator identify the exact deliverable type and subject count?
- Does any sentence restate identity, costume, or count consistency — `同一名`, `同一张脸`, `保持同一`, `只呈现` — instead of describing the frame?
- Is the count inside the noun phrase, and are the closing exclusions limited to the failures this asset actually risks?
- Are identity/geometry locks and allowed changes distinguishable?
- Can the frame be blocked from the stated spatial relations, camera, and crop?
- Do light, material, contact, and environmental response agree?
- Are multi-cell layouts and state changes enumerated without hidden contradictions?
- Does a character reference sheet declare exactly three cells — 面部近景, 正面全身, 背面全身 — with the face cell widest, no side cell, and no fourth angle, duplicate front, expression, gesture, or detail cell inside it?
- Does the face cell state a real scale (face height share, eye line), or does it only say “面部近景” and leave the model free to shrink it?
- Is any visible text exact, structurally described, and backed by a compositing fallback when critical?
- Is every style, medium, artist, engine, ratio, resolution, and quality term absent, with the look carried by concrete content instead?
- Does the prompt open with visible content rather than a generation verb or a sheet label ending in a colon?
- Does every derived state declare `- 生成方式: 图生图（源：IMG-…）` with an earlier source, and carry a visible delta only instead of a full re-description or a continuity claim?
- Is any prohibited parameter concealed behind a synonym, such as “高级感”, “大片质感”, “极致清晰”, or “写实光影”?
- Would both prompt modes plausibly produce the same reusable asset?
