# Prompt-Only Deliverable Contract

The internal workflow still creates and audits the brief, story bible, story spine, episode beats, professional screenplay, storyboard, continuity ledger, and rewrite passes. Those are working artifacts, not final-delivery sections. Produce one concise Markdown file containing only the generation-ready material below, in this exact order.

## Required Top-Level Sections

1. `## 1. 生成规格与范围`: project name, delivery scope, concrete episode count/finale when known, episode duration, language, appearance-anchor handling, H3 mode and segment ceiling, music model, available reference status, and concise generation-relevant rights warnings.
2. `## 2. 参考资产 AI 提示词`: every image, voice, SFX, and music reference required by the H3 blocks, with immutable global IDs, complete copy-ready prompts, usage IDs, and source/rights status. Generated instrumental cues use full `minimax_h3_music` prompts. This package carries no reference-video asset and no `<Video N>` mapping.
3. `## 3. 参考生视频片段索引`: one concise row per generation segment containing episode, duration, covered internal shot IDs, required global assets, generation risk, fallback, and assembly order.
4. `## 4. MiniMax H3 参考生视频提示词`: one complete model-ready block per segment using the H3 contract.
5. `## 5. 生成与剪辑执行顺序`: dependency-correct image and music generation order, with every image-to-image state generated after its declared source; episode-segment generation order; handles; retry priority; assembly order; subtitle/visible-text handling; final-audio strategy and mix notes; one line stating that the appearance settings are applied in the platform before any prompt is run; and only the continuity notes needed during execution.
6. `## 6. 交付校验摘要`: validation result, episode/segment/image/music totals, unresolved generation warnings, missing user-owned inputs, rights/compliance dependencies, and current constraint date.

## Prohibited Parameters: Style, Aspect Ratio, Resolution

The delivered file must not declare a visual style, an aspect ratio or orientation, or a resolution or quality parameter anywhere: not in the generation specification, not in any image or H3 prompt, not in the segment index, execution order, or validation summary. Those settings are applied once in the operator's generation platform, or inherited from one approved appearance reference image, so repeating them per prompt adds no control and can contradict the tool.

- Never write: visual style, medium, genre-style, art-style, artist/studio/engine labels, or rendering-style vocabulary; ratio values such as `16:9` or `9:16`, orientation and screen-format wording; resolution values such as `1080p`, `2K`, `4K`, `HDR`, `UHD`, or pixel dimensions; quality padding such as `masterpiece`, `best quality`, `ultra detailed`, `high definition`.
- Never write those words in explanatory prose either, including the execution notes and `## 6. 交付校验摘要`. When the delivery must refer to them, write “按平台侧统一参数生成”.
- Exempt: verbatim dialogue, lyrics, and visible text inside `<d>...</d>` or quotation marks, because user-owned lines must never be rewritten to satisfy a wording rule; and `style_and_emotion` inside a `minimax_h3_music` prompt, because musical genre and emotion are the substance of that prompt rather than a redundant visual parameter.
- Required instead: `- 外观基准: ...` in `## 1. 生成规格与范围` names who applies these settings, for example “由生成平台统一设置，或由一张已确认参考图承担”. It states the mechanism, not the values.
- Carry the look with concrete, gradeable content instead: silhouette, proportion, costume construction, material surface response, color relationships, light direction and contrast, and atmosphere carried by weather, dust, and air. A generator must be able to place, light, and materialize the shot from that description alone.

## Prompt Openers: Content First

Image prompts start with the visible content — subject, count, layout, environment — never with a task instruction or a deliverable label. `生成原创沈砚角色身份表：28岁…` is wrong; `28岁东亚男性，…` is right. The asset heading, `- 类型:`, and the layout sentences inside the prompt already declare what is produced, so an opener is redundant text that competes with real control information. Full rule and examples: `image-asset-prompt-contract.md`. H3 prompts are unaffected because their first line is the required field name.

## Excluded Internal Material

Do not include any of the following in the final file unless the user explicitly requests it:

- project strategy discussion, audience analysis, platform rationale, or assumption register beyond fields needed to run generation;
- story bible, world-rule exposition, character motivation cards, relationships, story spine, setup/payoff ledger, episode-count derivation, or finale analysis;
- episode beat sheets, writer-design cards, scene cards, professional rewrite reports, exact standalone screenplay, or dialogue timing tables;
- full storyboard tables, camera-theory explanations, continuity ledgers, asset usage matrices, or internal acceptance-gate reasoning;
- generic tutorials, feature explanations, or self-praise.

Do not delete the decisions carried by those artifacts. Encode them where execution needs them: fixed asset traits, exact dialogue, observable action, shot timing, entry/exit state, reference mappings, sound, continuity notes, generation risks, fallbacks, and H3 prompt timelines. The final H3 prompt must be usable without consulting the omitted script or storyboard.

## Scope Metadata

Place concise scope metadata in `## 1. 生成规格与范围`:

```markdown
- 项目名: ...
- 交付范围: 完整剧集
- 总集数: <由内部故事结构自然推导出的有限整数>
- 大结局集: E<与总集数对应；至少两位，不足补零>
- 单集时长: ...
- 语言: ...
- 外观基准: <由生成平台统一设置承担，或由一张已确认参考图承担；此处只写承担方式，不写具体参数>
- H3 模式: Ref2VA
- 单片段时长上限: 10.000s（硬上限，任何一集的任何片段都不得超过）
- 音乐生成模型: minimax_h3_music
- 参考资产状态: 待生成 / 部分已有 / 已齐备
- 生成相关权利状态: ...
```

The angle-bracket text describes the required value; use concrete values in the delivered file. Do not expose episode-count derivation or story-closure analysis here. Use `- 交付范围: 限定范围` only when the user explicitly requests a pilot, selected episodes, or a limited production layer; then include a concise `- 限定范围依据:`. Do not add style, aspect-ratio, or resolution fields to this block or to any other part of the file; `- 外观基准:` is the only line that refers to them, and it names the mechanism rather than the values.

## Ordering By Generation Mode

Group generated image assets by `- 生成方式:` so a reader meets one prompt family per method:

- every `文生图` base asset first;
- then every `图生图（源：IMG-…）` derived state, in dependency order, after its source;
- never let a derived state interrupt the base assets, and never repeat a base asset after a derived block.

Use `### 人物参考图 · 文生图` and `### 人物参考图 · 图生图` subheadings when the character set mixes both methods, and the same grouping for scenes, props, and effects when they mix. A derived state still resolves to a source defined earlier in the file and earlier in the generation order.

## Reference Asset Definitions

Define every referenced asset once with a level-four heading. Generated or regenerated image assets use the dual prompt structure from `image-asset-prompt-contract.md`:

````markdown
#### IMG-CHAR-001 角色名主形象
- 类型: 角色参考图
- 生成方式: 文生图
- 来源/权利状态: 待确认
- 固定特征: ...
- 可变特征: ...
- 使用范围: SEG-E01-001, SEG-E01-002

##### 支持负面提示词的 AI
- 正向提示词:
```text
可直接复制的完整正向提示词，不引用其他字段。
```
- 负面提示词:
```text
可直接复制的完整负面提示词。
```

##### 不支持负面提示词的 AI
- 单框完整提示词:
```text
可直接复制到唯一提示词框的完整提示词，包含目标约束和必要排除要求，不写“同上”。
```
````

A user-supplied image used without regeneration may instead declare `- 图像提示词状态: 不适用（用户提供且不重绘）` and a non-empty `- 不适用原因:`. Character assets normally include one three-cell reference sheet plus only the profile, expression, or action sheets the H3 prompts actually need, each as its own asset: the sheet is character prose followed by one fixed layout sentence — `在一张图片上绘制人物面部特写、正视图、侧视图、后视图` — with no cell-by-cell plan inside it. Character and prop state sheets share one plain `纯白背景`, stated once in the layout sentence, with no gradient, horizon, ground, scenery, or projected shadow behind the subject; scene clean plates keep their own environment; effect sheets stay on a transparent background. Scene assets include clean plates and spatial anchors. Props/effects with state changes define before/after states.

Every generated image asset declares `- 生成方式:`. A base form uses `文生图`; a different form of the same character, costume set, prop, or place uses `图生图（源：IMG-…）` pointing to an asset defined earlier in the file, and its prompt carries only the visible delta: the source image owns identity and construction, `- 固定特征:` records them for reviewers, and the negative prompt rejects drift. Full rule: `image-asset-prompt-contract.md`.

Motion, camera, and timing live in the H3 episode prompt. Do not write a `VID-MOTION-*` block, do not map `<Video N>`, and do not reference `video-music-asset-prompt-contract.md`; a physical action is described inside the segment that plays it. An outside video the operator chooses to supply is not an asset of this package and gets no prompt block.

Generated non-diegetic instrumental music uses `music-asset-prompt-contract.md`. Every cue has `- 类型: 无人声配乐`, `- 生成模型: minimax_h3_music`, duration, usage, entry/exit/reuse behavior, and `- 完整文生音乐提示词:` followed by one English `text` block containing these exact fields in order: `narrative_function`, `style_and_emotion`, `tempo_and_rhythm`, `instrumentation`, `timeline`, `mix_and_ending`, and `exclusions`. The exclusions must explicitly prohibit vocals, spoken word/dialogue, and chanting when the cue is instrumental. A supplied cue or a vocal song handled elsewhere uses a not-applicable status plus a reason.

## Segment Index

Use one row per generation segment in `## 3. 参考生视频片段索引`:

```markdown
| 片段 ID | 集数 | 时长 | 内部分镜 | 必需资产 | 风险 | 失败降级 | 组接序号 |
| --- | --- | ---: | --- | --- | --- | --- | ---: |
| SEG-E01-001 | E01 | 12.000s | SH-E01-S01-001, SH-E01-S01-002 | IMG-CHAR-001, IMG-SCENE-001, AUD-VOICE-001 | 双人身份与口型 | 拆为单人反打 | 1 |
```

The shot IDs are compact traceability handles from the internal storyboard, not a request to reproduce the storyboard table. Every shot cited by an H3 block must appear in this index. Every complete-series episode must have at least one indexed segment.

## H3 Segment Block

Use this metadata immediately under every `### SEG-E{NN+}-{NNN+}` heading in `## 4. MiniMax H3 参考生视频提示词`:

```markdown
### SEG-E01-001
- 集数: E01
- 时长: 12.000s
- H3 模式: Ref2VA
- 覆盖分镜: SH-E01-S01-001, SH-E01-S01-002
- 图片映射: <Picture 1> = IMG-SCENE-001
- 图片映射: <Picture 1> = IMG-CHAR-001
- 音频映射: <Audio 1> = AUD-VOICE-001
- 主体映射: <Subject 1> = IMG-CHAR-001; <Subject 2> = IMG-SCENE-001
- 配乐策略: 引用已生成配乐（AUD-MUSIC-001） / H3 不生成配乐，后期混入 AUD-MUSIC-001 @ 00:00.000
- 生成风险: ...
- 失败降级: ...
```

Omit a mapping category only when unused. Include `- 配乐策略:` whenever the segment uses an `AUD-MUSIC-*` cue and choose one path, not both. Then provide the exact H3 prompt in a `text` code block. Local Picture, Video, Audio, and Subject numbering restarts at 1 for every segment and remains contiguous.

## Reconciliation Rules

- For `完整剧集`, indexed segments and H3 blocks cover the contiguous range E01 through `总集数`; `大结局集` equals the final expected episode.
- Every H3 segment exists in the segment index, has the same episode/duration/shot coverage, and resolves every local mapping to one defined global asset.
- Every indexed shot is covered by the intended H3 block; no full storyboard table is required in the final file.
- Every asset usage list agrees with the segments that map it. Do not include unused asset prompts.
- Every generated image asset declares `- 生成方式:`. Each `图生图（源：IMG-…）` asset names a source that is defined earlier in the file and in the generation order, never itself, and its prompt carries only the visible delta, with no 同一… continuity phrasing. A state that cannot hold in image-to-image is declared as its own `文生图` base and says why.
- No `VID-MOTION-*` asset and no `<Video N>` mapping appears anywhere; motion is described inside the H3 episode prompt.
- Every generated instrumental `AUD-MUSIC-*` asset has a complete `minimax_h3_music` prompt. Every segment that uses it declares exactly one final-audio strategy, and H3-native music does not compete with a separately mixed cue.
- Adjacent segment end/start states agree or the execution notes name the edit transition that hides the change.
- Episode duration reconciles with the sum of its segment durations plus named editorial holds/transitions.
- The H3 prompt contains all exact dialogue, visible action, environment, sound, camera, timing, and continuity information required for generation; omitted internal documents are never prerequisites.
- The file contains no style, aspect-ratio, orientation, resolution, or quality-padding parameter anywhere, and `## 1. 生成规格与范围` carries exactly one `- 外观基准:` line naming the mechanism that supplies those settings. Every prompt stands on observable content alone.
- `## 6. 交付校验摘要` distinguishes `PASS`, accepted `WARNING`, and blocking `FAIL`. No active `FAIL` may remain.
