# MiniMax H3 Reference-To-Video Contract

Use this contract when MiniMax H3 is the target or when the user has not named another video model. Confirm current duration and reference limits when execution depends on them.

## Segment Design

Choose one mode per segment: `T2VA`, `I2VA`, `FL2VA`, `L2VA`, or `Ref2VA`. Prefer `Ref2VA` when reusable character, scene, prop, motion, frame, or source-audio references materially constrain the result.

Every segment declares:

- final-edit in/out points and editorial duration;
- generation duration, including handles if any;
- the exact `AUD-MUSIC-001` source interval used as synchronization reference;
- covered shot IDs, global-to-local mappings, generation risk, and fallback;
- a score path whenever it uses a generated `AUD-MUSIC-0NN` cue.

Do not ask H3 to compose or reinterpret the song. `<Audio 1>` represents only the declared slice of `AUD-MUSIC-001`. The final editor replaces generated music with the original master MP3.

## Local Labels

Each segment owns independent, contiguous sequences beginning at 1:

- `<Subject N>` for reusable visible identities, places, props, costumes, poses, actions, or effects;
- `<Picture N>` for concrete first, last, key-frame, or storyboard anchors;
- `<Video N>` for one single-action `VID-MOTION-*` plate, used either as motion reference or as whole-video temporal structure;
- `<Audio N>` for the source-song slice or another declared audio signal.

Map every used label to one globally defined asset immediately before the prompt. An image that only defines identity belongs inside a Subject definition; do not also make it a Picture unless its exact composition anchors a frame.

One `<Video N>` covers exactly one action. A segment that needs several actions maps several labels, `<Video 1>` through `<Video k>`, and keeps the numbering contiguous. Never bundle an action sequence, a second character's response, or a camera cut into one reference plate: the segment adopts the plate's whole temporal structure, so a packed reference replays as unwanted footage.

## Generation Duration Ceiling

A generation clip may not exceed **10.000 s**, including handles. The editorial slot may be shorter than the clip — handles are trimmed in the edit — but the clip itself is capped, so an editorial slot longer than 10.000 s must be cut into two or more segments rather than generated as one.

H3 emits frame counts on a `17k + 5` grid at 24 fps, so the ceiling has a practical step below it: 226 frames is 9.417 s and is the longest exactly representable value under ten seconds, while 243 frames is 10.125 s and already breaks the ceiling. Write each `- 生成时长:` as a value on that grid, and keep the editorial in/out points on the song timeline exact.

## Ref2VA Exact Order

Write all six sections in English and in this order. Lyrics and visible text retain their intended language.

```text
subject_definitions:
...

summary:
[reference generation] ...

retention_analysis:
...

detailed_description:
The target video ...
[Shot 1] ...
[Shot 2] At 00:03.000, ...

overall_soundscape:
...

non_diegetic_music:
Use <Audio 1> only as timing and performance reference. Preserve the original master song in final editing; do not compose replacement music.
```

Allowed visible retention markers are `fully_preserved`, `partially_preserved`, `attribute_transfer`, and `weak_reference`. Allowed audio markers are `fully_copy`, `partially_copy`, `reference`, and `weak_reference`.

Shot 1 has no timestamp. Later timestamps are strictly increasing generation-clip times and remain below the generation duration. When handles shift the editorial in-point, state both generation time and master-song cue explicitly.

Give each mapped `<Video N>` a line in `retention_analysis` naming its action and the window in which it applies. If one plate drives two shots of the same action, say which part is reused rather than leaving the reader to guess.

## Base Modes

After any mode-specific frame alignment instruction, use exactly:

```text
integrated_multimodal_description: [Shot 1] ...

overall_soundscape: ...

non_diegetic_music: Use the declared AUD-MUSIC-001 slice as timing reference; retain the original master song in final editing.
```

## Music Strategy

For each segment choose one path and let prompts, mappings, and edit notes agree:

- `引用已生成配乐`: when a generated `AUD-MUSIC-0NN` cue is required, generate it first, map it as `<Audio N>` alongside the song slice, and describe how its sections align with the action.
- `H3 不生成配乐，后期混入`: keep `non_diegetic_music` silent, name the cue and edit time in the execution notes, and let the master song carry the segment.

Never let H3 invent an untracked score while a separate cue is also mixed in post, and never let a generated cue displace the master song during final editing.

## Prompt Standard

Describe observable audiovisual events, not plot summaries. For each shot specify composition, subject identity and position, environment/light, action and state change, camera behavior, synchronization to a named musical or lyric cue, and reference activation. Avoid unresolved labels, incompatible simultaneous actions, decorative camera keyword piles, full-song lyric reproduction, and timing that cannot fit.

Write content only. The prompt must not carry a style or medium label, an artist or engine name, an aspect ratio or orientation, a resolution, or quality padding: the appearance is fixed by the mapped pictures and by the platform's global setting, and a text restatement either duplicates or contradicts them. State what is visible and gradeable — silhouette, proportion, construction, material surface response, color relationships, light direction, contact, weight, atmosphere from weather and air — so the prompt works even for a reader who never sees the storyboard. Verbatim dialogue and lyrics inside `<d>...</d>` are exempt, because exact user-owned lines are not rewritten to satisfy a wording rule.

An H3 prompt always begins with its required field name (`subject_definitions:` for Ref2VA, `integrated_multimodal_description:` for the base modes). The content-first opening rule applies to image asset prompts only, so never strip or reorder the H3 field header to make the text start with a noun phrase.

When exact lip sync, complex choreography, visible text, crowds, fluids, or multiple state changes create high risk, split the segment or provide a simpler fallback.
