# Asset Prompt Contract

Apply this contract to every `IMG-*` still, `VID-MOTION-*` action plate, and generated `AUD-MUSIC-*` cue that will be generated or regenerated. `AUD-MUSIC-001` is the user's MP3: it is supplied audio, not generated, so it never receives a fabricated prompt and its slices are the only music an H3 segment may reference as the master.

## Image Assets: Two Copy-Ready Forms

Every generated still carries both forms, in this order:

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

Each block must be pasteable without the reader merging fields, adding a prefix, or reading the other form. Keyword piles, “同上”, and a bare exclusion list without usage instructions are defects.

## Start With What The Frame Shows

The first sentence names the visible content: who or what is in frame, how many, the deliverable layout, the place, the viewpoint. It must not open with a task verb (生成, 创建, 制作, 绘制, 画出, 出图, `generate`, `create`, `make`) or with a sheet label followed by a colon or comma (角色身份表, 身份设定页, 道具状态表, 清洁底图, 状态序列, `character sheet:`).

- wrong: `生成女歌手角色身份表：22岁东亚女性…`
- right: `22岁东亚女性，短发被雨水贴在颊侧…；画面为正面、左侧面与背面三组全身视图，并置于一块整片浅灰背景前…`

The asset heading and `- 类型:` already declare what is produced, so an opener only spends control budget on a restatement. No continuity claim may open a prompt either: a phrase such as `必须与基础形象保持完全同一张脸：同一名22岁…` names another image instead of describing this one, and a text-to-image model has no such referent. If a trait must survive, state the visible trait itself: `左眉尾有一道浅白旧疤，位置在眉峰内侧`.

## No Consistency Restatement Inside Prompts

A prompt describes what this one frame shows. Cross-image agreement is carried by three mechanisms, never by wording: the `- 生成方式:` chain and its source image, the negative prompt, and the layout sentence that opens the prompt. So a prompt must not argue that it is consistent — it must show the content.

- Do not write identity or costume back-references: `同一名`, `同一张脸`, `同一套服装`, `同一发型`, `保持同一`, `仅呈现同一名`, `只呈现同一名`, `仅有同一名`, `the same person`, `the same outfit`, `same face`.
- Do not wrap subject count in a negation-derived clause. Put the count in the noun phrase — `画面中一名22岁女性…` — and let the negative prompt reject a second person. `只呈现同一名…` is neither a count nor a description.
- Do not repeat a shared trait in every cell of a sheet. State the shared layout, backdrop, and camera scale once at the top, then describe each cell by its own view, action, and expression.
- For an image-to-image state, write only the visible delta, such as `发梢与前额被雨气打湿贴住皮肤，开衫肩线被水压塌`. The source already owns the face, build, and garment construction.
- `- 固定特征:` and `- 可变特征:` are registry metadata for reviewers and for the negative prompt. Never paste them into a positive prompt.

Why this matters: `同一名` is unexecutable for text-to-image (nothing to compare against), and for image-to-image it duplicates the source while inviting a re-roll of exactly the face and proportions the asset chain exists to protect. Measurements or counts belong in the prompt only when they are content, such as `四组视图并置` or `占画面下方三分之一`.

- bad: `只呈现同一名22岁女性，保持同一张脸与同一套服装，三视图…`
- good: `22岁东亚女性，短发被雨水贴在颊侧，左眉尾有一道浅白旧疤；从左到右三格，左格面部近景，中格正面全身，右格背面全身，两格等高、头顶与脚底基线对齐，均置于纯白背景前…`

## Draft Order: Locks Before Treatment

Build each prompt in two conceptual layers and deliver them as one natural block:

1. `Locks`: deliverable purpose, source-reference role, identity or geometry, period, costume/object state, subject count, spatial layout, viewpoint, crop, continuity anchors.
2. `Treatment`: expression and action, environment interaction, light, color relationships, material response, atmosphere, emotional temperature.

Translate abstract impressions into observable evidence. Replace “落寞而倔强” with lowered eyelids, jaw set, shoulders held still, fingers gripping a strap, gaze fixed past the frame edge. Do not inflate a prompt with praise such as “大师级” or “审美极高”; a quality adjective is not control information and is prohibited in this delivery.

## Framing Geometry That Survives The Song Cut

Because shots are cut to musical events, the frame must be placeable and gradeable:

- scale and angle: extreme close-up / close / medium / full / establishing, eye-level / high / low / overhead, front / three-quarter / profile / back;
- frame geometry: left/center/right, foreground/midground/background, subject height or occupied-frame share, headroom, lead room, negative space;
- relations: who stands where, facing direction, gaze target, contact point, occlusion order, scale ratio, separation distance;
- depth: focal plane, purposeful foreground occluder, background clarity or defocus, perspective strength described by its visible effect;
- light integration: key direction, softness, contrast, rim/fill behavior, cast shadows, reflections, and whether subjects share one believable light field.

Use exact ratios only when they constrain generation usefully, such as “the lamp head is about twice the height of the seated figure”. Never state a frame aspect ratio, orientation, or screen format.

## Reference Sheet Backdrop: Plain White

Character sheets (three-view, face/expression, state) and prop state sheets share one plain white backdrop: `纯白背景`, stated once in the layout sentence. It is content — the empty area around the subject — not a style parameter.

- a flat white field only: no gradient, studio sweep, horizon, ground plane, vignette, scenery, or cast shadow on the backdrop;
- a visible floor line or a soft shadow under the feet is a backdrop failure, not lighting: it tells the generator it is looking at a studio set, and that sweep then leaks into every later shot that reuses the sheet;
- the negative prompt rejects `灰色背景`, `渐变背景`, `影棚背景`, `场景背景`, `投影背景`, `地面`, `地平线`;
- scene clean plates are exempt and keep their own environment; FX sheets stay on a transparent background;
- never add a colored or textured backdrop to make a sheet look richer.

## Character Reference Sheet: Subject First, One Layout Sentence

A character reference sheet — the 三视图 this document tracks as `IMG-CHAR-###` — is two parts and nothing else:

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

## Sheets, Grids, And State Variants

For an expression sheet, state sequence, or grid, define the sheet as a controlled production layout:

- row/column count, reading order, cell size, margins, background, camera scale, and whether labels are intentionally absent;
- the exact content of every cell: pose, action, expression, state;
- the layout sentence declares one person, one costume unless a named state change is the point, one backdrop, and one camera scale; cells describe only their own view, action, and expression, and never repeat the shared traits;
- permitted per-cell differences, with no accidental extra people, duplicated limbs, merged panels, or cropped extremities.

Do not request incompatible ages, costumes, identities, places, or lighting in one sheet. Split them into separate assets when they are distinct continuity states.

## Derived States: Image-To-Image

When one character, costume set, prop, or place has several continuity states, generate the base once by text-to-image and derive every other state by image-to-image from that base. A fresh text-to-image prompt per state re-rolls the face, proportions, and garment construction — exactly the drift the asset registry exists to prevent.

```markdown
#### IMG-CHAR-004 主唱湿透形态
- 类型: 角色状态图（雨中湿透）
- 生成方式: 图生图（源：IMG-CHAR-001）
- 固定特征: 面部骨相与短发长度、左眉断痕位置、体型比例、外套构造，以源图为准（仅登记，不写入提示词）
- 可变特征: 外套吸水变深、发丝贴额、领口被雨水压塌
- 使用范围: SEG-MV-003, SEG-MV-005
```

- `- 生成方式:` is mandatory on every generated still: `文生图` for a base form, `图生图（源：IMG-…）` for a derived state.
- The source must be defined earlier in the file and earlier in the generation order, and must never be the asset itself.
- The prompt states only the visible state delta. Identity, build, and garment construction are carried by the source image and by `- 固定特征:` metadata; the positive prompt never re-asserts them with 同一… phrasing or any other back-reference, and the negative prompt owns drift rejection.
- The negative prompt rejects drift on preserved traits (换脸, 眉痕移位, 年龄变化, 服装层次错位) and any state element that must not appear yet.
- Derive from the nearest genuinely closer state, otherwise from the base, so a chain cannot accumulate drift.
- Promote a variant to its own `文生图` base only when it changes silhouette, age range, costume construction, camera framing, or sheet layout beyond what image-to-image can hold, and record that reason.
- A state sequence drawn inside one image stays one text-to-image asset.

## Materials And Environment

Name material through visible behavior: weave, grain, translucency, roughness, gloss, edge wear, subsurface softness, reflections, refraction, folds, weight, deformation. Then state how the environment acts on it: wind direction, rain angle, wetness, dust, footprints, contact compression, cast shadow, bounce light, reflected color. This matters most for cloth, skin, hair, metal, glass, lacquer, wood, stone, smoke, particles, and miniature sets.

Reject physically incompatible claims in one asset, such as dry dust and soaked cloth in the same unbroken moment, or studio soft light and hard noon sun on one body.

## On-Screen Lyrics And Visible Text

Songs invite lettering, so treat text as content with a fallback:

- give the exact text verbatim, language, line breaks, reading order, placement, size hierarchy, color, and contrast;
- describe letterform properties rather than naming a living calligrapher: stroke weight, terminals, joins, spacing, alignment, material, extrusion, or glow;
- name the surface carrying it and whether it stays legible at the delivered frame size;
- because image models corrupt text, mark lyric lettering as a generation risk and provide a fallback: generate a clean text-safe area or blank wall/screen, then typeset the exact lyric during compositing.

Exact visible text is content, never a style parameter, so it stays verbatim even though every other descriptive choice must be observable content.

## Negative Prompt

The negative prompt is a copy-ready list or sentence for a dedicated field. Include only likely or damaging failure modes:

- identity, age, costume, era, geometry, or state drift;
- unwanted effects, props, backgrounds, extra subjects, or readable gibberish text;
- anatomy, duplication, cropping, perspective, texture, watermark, logo, and low-quality artifacts;
- content that conflicts with the locked brief.

Never negate a required positive feature. Never put a style label, medium name, orientation, aspect ratio, or resolution in the negative prompt either: the platform setting owns those decisions, and a negative style instruction silently fights it. Identity drift is rejected here, not by restating `同一张脸` in the positive prompt.

## Single-Field Prompt

The single-field form must repeat everything needed to create the asset; it may not say “同上” or point at the positive or negative block.

Lead with affirmative constraints: what the frame contains, how it is arranged, what each subject does. Then close with only the exclusions this asset actually risks, written as short content statements such as “画面中不出现第二个人”, “背景中没有家具”, “衣领处没有配饰”. For tools that barely follow negation, convert an important exclusion into affirmative content rather than into a consistency claim:

- write“背景是一整块浅灰布” instead of “仅有同一名角色，背景不复杂”;
- write“灰褐粗麻外套扣到第二颗扣子” instead of “只穿同一件外套”;
- write“四组视图共用一块浅灰背景与一个镜头尺度，每格只写该格视角” instead of “所有视图保持同一张脸和同一套服装”.

Never use “仅呈现…”, “只呈现…”, “仅有同一名…”, “保持同一…”, or a repeated “同一…” as the carrier of count, identity, or consistency; those clauses describe no pixels. Count belongs in the noun phrase, identity belongs to the source image or the sheet layout sentence, and drift belongs to the negative prompt.

The single-field prompt must work pasted as-is, even if the tool ignores negative syntax entirely.

## Supplied-Image Exception

When a user-supplied still is used as-is with no generation, replace both forms with:

```markdown
- 图像提示词状态: 不适用（用户提供且不重绘）
- 不适用原因: <为何原图已具权威性，其来源与权利记录在哪里>
```

Do not use this exception merely because writing prompts is inconvenient. If any derivative view, expression, state, clean plate, repair, or extension must be generated, give that derivative asset the dual prompts.

## Final Prompt Review

Before delivery, confirm:

- can a generator identify the deliverable type and subject count from the first sentence?
- does any sentence restate identity, costume, or count consistency — `同一名`, `同一张脸`, `保持同一`, `只呈现` — instead of describing the frame?
- is the count inside the noun phrase, and are the closing exclusions limited to the failures this asset actually risks?
- are identity/geometry locks and permitted changes distinguishable?
- can the frame be blocked from the stated spatial relations, camera, and crop?
- do light, material, contact, and environmental response agree?
- are multi-cell layouts and state changes enumerated without hidden contradictions?
- is every visible text exact, structurally described, and backed by a compositing fallback where critical?
- is every style, medium, artist, engine, ratio, resolution, and quality term absent, with the look carried by concrete content?
- does every derived state declare `- 生成方式: 图生图（源：IMG-…）` with an earlier source and a delta prompt?
- would both prompt forms plausibly produce the same reusable asset?

## Reference Video Plates: One Action Each

A `VID-MOTION-*` asset is a single-action motion plate: one verb with its object and physical goal, executed once, in one continuous take, with one camera setup and one settled end state. It is not a clip, a scene excerpt, or a mini-storyboard, because the downstream H3 segment adopts the whole temporal structure of a mapped `<Video N>` and would replay any extra action as unwanted footage.

One action may keep its own phases — approach, contact, follow-through, settle — provided they belong to that action, stay inside the same take, and are written as continuous motion rather than numbered shots.

These are separate actions and each needs its own asset:

- a second verb chained by 依次, 随后, 接着, 然后, 最后, 再次, 再度, “then”, or “followed by”;
- a second character's response, resistance, or reaction;
- a change of camera setup or an editorial cut;
- a prop state change owned by another beat;
- any lyric performance, dialogue line, or musical cue.

Split test: state one start state, one action, one end state, one camera. If the sentence needs “and then” to be complete, if two people each own an action, or if a cut is required, split it.

### Plate Structure

````markdown
#### VID-MOTION-002 抬手按住耳返
- 类型: 参考视频资产
- 来源/权利状态: 待确认
- 生成模型: MiniMax H3
- H3 模式: Ref2VA
- 时长: 4.000s
- 单一动作: 右手抬至耳侧按住耳返，压住不动
- 输入资产: IMG-CHAR-002, IMG-SCENE-004
- 图片映射: <Picture 1> = IMG-SCENE-004
- 主体映射: <Subject 1> = IMG-CHAR-002; <Subject 2> = IMG-SCENE-004
- 使用范围: SEG-MV-006, SEG-MV-009
- 生成风险: ...
- 失败降级: ...
- 完整视频生成提示词:
```text
subject_definitions:
...
summary:
[reference generation] One reusable action: ...
retention_analysis:
...
detailed_description:
The target reference video is a single-take motion plate. [Shot 1] ...
overall_soundscape:
...
non_diegetic_music:
...
```
````

- `- 单一动作:` names the action in one line, without a second verb and without 、 ； →; the asset title names the same action.
- Choose the mode from `h3-contract.md` and obey that mode's exact field order.
- The prompt contains exactly one `[Shot 1]` and no `[Shot 2]` or later marker. Camera movement inside the same setup — push, pull, follow, arc — is allowed and still one take. Timestamps may mark beats of the same action, never the start of a different one.
- The prompt defines identities, environment, start state, execution, settled end state, camera, timing, and physical sound on its own. It may be adapted from a segment prompt but must never say “参照 SEG…”, “同剧集提示词”, or require copying material from section 8.
- Map every local label to an already defined global asset and keep the output asset out of its own input mapping. Include only dialogue or music intrinsically required by the reusable plate; otherwise use physical sound or silence so the segment supplies its own lyric and score.
- Set the duration to the time that one action needs, never to the sum of several actions, and stay inside the locked generation ceiling.

### Plate Review

- title and `- 单一动作:` name the same single action;
- one start state, one end state, one camera, one take;
- timing fits the duration, and the sound design belongs to that action;
- the plate is reusable in every segment listed in its usage line without re-authoring;
- the prompt carries no style, medium, ratio, orientation, resolution, or quality wording.

## Generated Instrumental Cues

`AUD-MUSIC-001` is the supplied song. Any additional non-diegetic instrumental cue the user wants generated is its own `AUD-MUSIC-0NN` asset and uses the exact model `minimax_h3_music`:

````markdown
#### AUD-MUSIC-002 前奏铺垫
- 类型: 无人声配乐
- 来源/权利状态: 待确认
- 生成模型: minimax_h3_music
- 时长: 18.000s
- 使用范围: SEG-MV-001, SEG-MV-002
- 入点/出点与复用: 00:00.000 入，00:16.000 收束，尾部 2.000s 淡出；不可循环
- 完整文生音乐提示词:
```text
narrative_function: ...
style_and_emotion: ...
tempo_and_rhythm: ...
instrumentation: ...
timeline: 00:00.000-00:05.000 ...; 00:05.000-00:11.000 ...; 00:11.000-00:18.000 ...
mix_and_ending: ...
exclusions: Instrumental only. No vocals, no spoken word, no dialogue, no chanting, ...
```
````

- Lock purpose, emotional arc, tempo or BPM range, meter/groove, key character, lead and support instruments, density, section-level timeline, transition points, climax or restraint, ending behavior, stereo/mix priorities, and explicit exclusions.
- `style_and_emotion` carries musical genre and emotion and is exempt from the visual-style ban; everything else stays content-only, so no visual style, ratio, orientation, resolution, or quality padding enters the cue.
- Match the cue duration and dramatic turns to its segments. “史诗感”, “紧张配乐”, or a keyword list is not a prompt.
- A cue that is supplied by the user or produced outside this workflow declares `- 音乐提示词状态: 不适用（…）` plus `- 不适用原因:`. Every generated instrumental cue names `minimax_h3_music`; do not substitute another music model silently.

## Cross-Asset Agreement

The image prompts, action plates, generated cues, segment mappings, and edit notes must agree on identity, state, timing, entry/exit points, and whether music is native to H3 or mixed in post. A reference plate that contradicts its source still, or a cue whose length cannot fit its segments, is an asset defect to repair before packaging.
