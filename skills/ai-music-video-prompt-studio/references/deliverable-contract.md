# Deliverable Contract

Produce one Markdown file with these top-level sections in this exact order.

1. `## 1. 项目与音频简报`: source path/name, probe method, `- 音频时长: N.NNNs`, title/artist metadata, audience, platform, appearance-anchor mechanism, target model, generation ceiling, music policy, supplied inputs, assumptions, and rights/compliance status.
2. `## 2. 歌曲理解与证据`: technical observations, evidence ledger with source/confidence, lyrical/semantic summary, musical analysis, emotional curve, uncertainties, and analysis limitations.
3. `## 3. 短篇故事`: title, logline, theme, characters, setting, complete short-story prose, causal beat list, ending logic, and the chosen literal/metaphorical/performance relationship to the song.
4. `## 4. 歌曲结构与视觉节拍`: contiguous `SEC-###` song sections and `BEAT-###` story beats with time ranges, musical/lyric cues, energy, visual function, and transition rationale.
5. `## 5. 分镜时间线`: one row per `SH-MV-###` with master time range, duration, section/beat IDs, narrative function, framing/composition, camera, light/color, visible subjects and positions, action/state change, lyric or musical sync cue, source-audio event, entry/exit continuity, and transition.
6. `## 6. 参考资产与连续性`: global asset definitions with both required image prompt forms and a `- 生成方式:` derivation, single-action reference-video plates, generated music cues, source/rights status, usage, asset usage matrix, and segment continuity ledger.
7. `## 7. 视频生成片段规划`: segment-to-shot mapping, grouping rationale, editorial and generation durations, handles, action-plate coverage, risk, fallback, and assembly order.
8. `## 8. 参考生视频提示词`: one complete `### SEG-MV-###` block per generation segment using the metadata below and the target model's exact prompt contract.
9. `## 9. 剪辑与音画同步`: trim/handle instructions, transition placement inside editorial slots, master-audio replacement, lyric lettering and safe-area notes, effects mix, retry priority, export timebase, and final runtime check.
10. `## 10. 质检报告`: gate results as `PASS`, `WARNING`, or `FAIL`; duration and ID totals; accepted assumptions; warnings with consequence/owner; and user-owned follow-ups.

## Appearance Anchor Instead Of Parameters

The file must not declare a visual style, an aspect ratio or orientation, or a resolution or quality parameter anywhere: not in section 1, not in any image, reference-video, or H3 prompt, not in the segment plan, edit notes, or QC report. Those settings are applied once in the operator's generation platform, or inherited from one approved appearance reference, so restating them per prompt adds no control and can contradict the tool.

- Never write: style, medium, genre-style, art-style, artist/studio/engine labels, or rendering-style vocabulary; ratio values, orientation or screen-format wording; resolution values, pixel dimensions, `DPI`, or “high definition” phrasing; quality padding such as `masterpiece`, `best quality`, `ultra detailed`.
- Never write those words in explanatory prose either. When the delivery must refer to them, write “按平台侧统一参数生成”.
- Exempt: verbatim dialogue and lyrics inside `<d>...</d>` or quotation marks, because user-owned lines are never rewritten to satisfy a wording rule; and `style_and_emotion` inside a `minimax_h3_music` prompt, because musical genre and emotion are the substance of that cue.
- Required instead: one `- 外观基准: ...` line in section 1 naming who applies these settings, for example “由生成平台统一设置，或由一张已确认参考图承担”. It states the mechanism, not the values.
- Carry the look with concrete, gradeable content: silhouette, proportion, costume construction, material surface response, color relationships, light direction and contrast, and atmosphere carried by weather, dust, and air.

Derive the composition from the aspect ratio and visual direction locked in the internal brief, then write only the resulting frame geometry. The brief keeps those values; the delivered file does not repeat them.

## Audio Asset

Define the source song once:

```markdown
#### AUD-MUSIC-001 原始歌曲母版
- 类型: MP3 主音轨
- 路径: ...
- 时长: 213.472s
- 探测方法: ffprobe ...
- 来源/权利状态: 待确认
- 使用范围: 全片；各片段仅引用其声明的源音频区间
- 编辑规则: 作为最终母版音轨，不重制、不变速、不循环、不截短
```

The master is supplied audio: it never receives a generated prompt, and no segment may ask H3 to compose or reinterpret it. Additional generated instrumental cues are separate `AUD-MUSIC-0NN` assets; supplied cues use the not-applicable status from `asset-prompt-contract.md`.

## Image Asset Definitions

Define every referenced still once with a level-four heading inside section 6. Every generated still uses the dual prompt structure:

````markdown
#### IMG-CHAR-001 主角主形象
- 类型: 角色参考图
- 生成方式: 文生图
- 来源/权利状态: 待确认
- 固定特征: ...
- 可变特征: ...
- 使用范围: SEG-MV-001, SEG-MV-004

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
可直接复制到唯一提示词框的完整提示词，包含目标约束与必要排除要求，不写“同上”。
```
````

State-changing props and effects define before/after states. Character packages carry identity, face, and only those expression/action sheets the segments need. Scene assets carry clean plates and spatial anchors. A user-supplied still used without regeneration declares `- 图像提示词状态: 不适用（用户提供且不重绘）` plus a reason.

Every generated still declares `- 生成方式:`. A base form uses `文生图`; another state of the same character, costume set, prop, or place uses `图生图（源：IMG-…）` pointing to an asset defined earlier in the file and earlier in the generation order, and its prompt carries only the visible delta: the source image owns identity and construction, `- 固定特征:` records them for reviewers, and the negative prompt rejects drift. Full rules: `asset-prompt-contract.md`.

## Reference Video Plates

Every `VID-MOTION-*` asset carries one discrete action in one continuous take. Define it with type, rights, `- 生成模型: MiniMax H3`, mode, duration, `- 单一动作:`, input assets and resolved mappings, usage, risk/fallback, and `- 完整视频生成提示词:` followed by a mode-correct `text` block. The prompt holds one `[Shot 1]` and no later shot marker, and it never defers to a `SEG-*` block. A segment that needs several actions maps one `<Video N>` label per action. A user-supplied plate used as-is declares `- 视频提示词状态: 不适用（用户提供且不重生成）` plus a reason.

## Generated Music Cues

A generated non-diegetic instrumental cue is an `AUD-MUSIC-0NN` asset with `- 类型: 无人声配乐`, `- 生成模型: minimax_h3_music`, duration, usage, entry/exit/reuse behavior, and `- 完整文生音乐提示词:` followed by one English `text` block with these exact fields in order: `narrative_function`, `style_and_emotion`, `tempo_and_rhythm`, `instrumentation`, `timeline`, `mix_and_ending`, `exclusions`. The exclusions explicitly prohibit vocals, spoken word/dialogue, and chanting. Supplied music uses the not-applicable status plus a reason.

## Segment Block

Use this metadata immediately under every segment heading:

```markdown
### SEG-MV-001
- 成片区间: 00:00:00.000 --> 00:00:06.000
- 成片时长: 6.000s
- 生成时长: 6.583s
- 源音频区间: 00:00:00.000 --> 00:00:06.000
- 模型: MiniMax H3
- 模式: Ref2VA
- 覆盖分镜: SH-MV-001, SH-MV-002
- 图片映射: <Picture 1> = IMG-SCENE-001
- 视频映射: <Video 1> = VID-MOTION-001
- 音频映射: <Audio 1> = AUD-MUSIC-001 [00:00:00.000 --> 00:00:12.000]
- 主体映射: <Subject 1> = IMG-CHAR-001; <Subject 2> = IMG-SCENE-001
- 生成风险: ...
- 失败降级: ...
```

Omit only unused mapping categories. Include `- 配乐策略:` whenever a segment uses a generated `AUD-MUSIC-*` cue, choosing one path: `引用已生成配乐` or `H3 不生成配乐，后期混入 AUD-MUSIC-0NN @ HH:MM:SS.mmm`. Then place the exact model-ready prompt in a `text` code block. Local Picture, Video, Audio, and Subject numbering restarts at 1 in each segment and is contiguous.

`成片区间` is the authoritative trimmed slot on the master timeline. `生成时长` may be longer for handles but cannot exceed the locked model ceiling. Transitions and handles do not add to the final runtime.

## Reconciliation Rules

- Song sections, storyboard shots, and editorial segment slots each cover `00:00:00.000` through the exact audio duration without gaps or overlaps.
- Every editorial segment's declared duration equals out-point minus in-point. Its source-audio interval equals the same master interval unless an explicit user-authorized remix changes the contract.
- The sum of editorial segment durations and the final out-point equal the audio duration within the locked tolerance.
- Every covered shot exists, is covered once, and fits inside its segment. Every prompt reference resolves through a local mapping to one global asset.
- Every generated still declares `- 生成方式:`. Each `图生图（源：IMG-…）` asset names an earlier, non-self source and carries a delta prompt plus preserved anchors. A state that cannot hold in image-to-image is declared as its own `文生图` base with a stated reason.
- Every `VID-MOTION-*` asset has a complete MiniMax H3 prompt and resolved inputs before any segment maps it; each carries exactly one action, one take, and one `[Shot 1]`, so a segment needing k actions maps k distinct plates as `<Video 1>` through `<Video k>`.
- Every generated `AUD-MUSIC-*` cue has a complete `minimax_h3_music` prompt, and every segment that uses it declares exactly one score path. H3-native music never competes with a separately mixed cue, and the master MP3 replaces all generated music in final editing.
- Adjacent end/start states agree or the edit notes name the motivated transition that hides the change inside the existing slots.
- The file contains no style, aspect-ratio, orientation, resolution, or quality-padding parameter anywhere, and section 1 carries exactly one `- 外观基准:` line naming the mechanism that supplies those settings.
- The QC report distinguishes blocking `FAIL`, accepted `WARNING`, and verified `PASS` and records the check date for model/platform constraints.
