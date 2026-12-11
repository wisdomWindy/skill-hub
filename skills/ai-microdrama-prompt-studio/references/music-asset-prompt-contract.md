# Music Asset Prompt Contract

Use this contract for generated `AUD-MUSIC-*` instrumental assets. Asset prompts are first-class generation prompts, not notes that point to an episode prompt.

This package generates no reference video: there is no `VID-MOTION-*` asset family and no `<Video N>` label. Motion, camera, and timing are written inside the H3 episode prompt that plays them. If the operator chooses to supply an outside video, it is handled outside this contract and gets no prompt block here.

## Instrumental Music Assets

Every generated non-diegetic instrumental cue uses `minimax_h3_music` and this structure:

````markdown
#### AUD-MUSIC-001 配乐名称
- 类型: 无人声配乐
- 来源/权利状态: 待确认
- 生成模型: minimax_h3_music
- 时长: 30.000s
- 使用范围: SEG-E01-001, SEG-E01-002
- 入点/出点与复用: 00:00.000 入，00:28.000 收束，尾部 2.000s 淡出；不可循环
- 完整文生音乐提示词:
```text
narrative_function: ...
style_and_emotion: ...
tempo_and_rhythm: ...
instrumentation: ...
timeline: 00:00.000-00:06.000 ...; 00:06.000-00:18.000 ...; 00:18.000-00:30.000 ...
mix_and_ending: ...
exclusions: Instrumental only. No vocals, no spoken word, no dialogue, no chanting, ...
```
````

The single prompt must be copy-ready and self-contained. Specify narrative purpose, emotional arc, genre/era, tempo or BPM range, meter/groove, tonal character, lead and support instruments, density, section-level timeline, transition points, climax or restraint, ending/loop behavior, stereo/mix priorities, and explicit exclusions. Match the cue duration and dramatic turns to its segment usage. “史诗感”, “紧张配乐”, a keyword list, or a pointer to the H3 video prompt is not complete.

`style_and_emotion` stays: musical genre and emotion are the substance of a music prompt, not a redundant visual parameter, so this field is exempt from the delivery-wide style ban. Everything else is still content-only. A cue must not carry visual-style vocabulary, an aspect ratio or orientation, a resolution, or quality padding, because none of it changes what the music model produces.

An `AUD-MUSIC-*` item that is user-supplied and will not be regenerated, or is a vocal song handled by a different workflow, may declare `- 音乐提示词状态: 不适用（...）` plus `- 不适用原因:`. Every generated instrumental score must use the exact model name `minimax_h3_music`; do not silently substitute another music model.

## Music And Episode Coordination

For each episode segment choose one explicit score path:

- `引用已生成配乐`: generate `AUD-MUSIC-*` first, map it as `<Audio N>`, and tell H3 how it aligns.
- `H3 不生成配乐，后期混入`: keep the H3 `non_diegetic_music` field silent and name the `AUD-MUSIC-*` cue and edit time in execution notes.

Do not let H3 generate an untracked score while also adding a separate music asset in post. Episode-video prompts, music prompts, mappings, and edit notes must agree on duration, entry/exit, emotional turn, and whether the final music is native or replaced.
