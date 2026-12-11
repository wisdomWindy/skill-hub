# MiniMax H3 Prompt Contract

## Choose One Mode Per Segment

- `T2VA`: no reference frame; describe the whole audiovisual timeline from text.
- `I2VA`: `<Picture 1>` is the first frame at 0.00 seconds.
- `FL2VA`: first and last pictures anchor a continuous path. Prefer one shot unless a cut is explicitly required.
- `L2VA`: infer a plausible opening and converge to the supplied last frame.
- `Ref2VA`: use image, video, and/or audio references as reusable subjects, concrete frames, structural sources, or audio signals.

Use Ref2VA for the full reference-driven workflow unless the segment genuinely needs a base mode. Do not invent references that are not in the global asset registry.

## Local Labels

Each segment owns independent, contiguous label sequences beginning at 1:

- `<Subject N>`: reusable visible person, object, place, costume, pose, action, or effect.
- `<Picture N>`: a concrete first/last/key frame or storyboard/composition anchor.
- `<Video N>`: not used by this skill. The workflow generates no reference-video asset, so every segment carries only `<Picture N>`, `<Subject N>`, and `<Audio N>` labels; if the operator supplies an outside video, it is handled outside this contract.
- `<Audio N>`: a copied or referenced audio signal.

An image used only to define a character or place is cited inside its `<Subject N>` definition; do not create a standalone `<Picture N>` unless the picture itself anchors a frame or shot plan. Declare global-to-local mappings immediately before every segment prompt.

## Ref2VA Exact Order

Write all six sections in English, preserving dialogue, lyrics, and visible text in their intended language:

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
...
```

Allowed visible retention markers are `fully_preserved`, `partially_preserved`, `attribute_transfer`, and `weak_reference`. Allowed audio markers are `fully_copy`, `partially_copy`, `reference`, and `weak_reference`.

Use stable speaker IDs `(S1)`, `(S2)`, and so on in order of first vocal event. Format speech as `<d>[Chinese] 原文</d>` or the actual language. `[Shot 1]` has no timestamp; later shot timestamps are strictly increasing cut times within the segment duration.

## Segment Duration Ceiling

No segment in any episode may exceed **10.000 s**. This is a hard ceiling for the whole delivery: if the brief asks for a longer segment, split it into two segments instead of writing an 11-second prompt, and split again whenever the added beat cannot fit inside ten seconds.

H3 emits frame counts on a `17k + 5` grid at 24 fps, so the ceiling has a practical step below it: 226 frames is 9.417 s and is the longest exactly representable value under ten seconds, while the next step, 243 frames, is 10.125 s and already breaks the ceiling. Write segment durations as the values you will actually request, not as round numbers the model cannot hit.

## Base Mode Exact Fields

After the mode-specific first/last-frame alignment instruction, if any, use:

```text
integrated_multimodal_description: [Shot 1] ...

overall_soundscape: ...

non_diegetic_music: ...
```

For I2VA, develop forward from the first-frame state. For FL2VA, describe observable intermediate state changes between anchors. For L2VA, converge gradually to the final frame.

## Description Standard

For each shot specify current composition, subject appearance and position, environment and lighting, actions and state changes, camera motion, synchronized sound, dialogue, and the exact point where each reference takes effect. Write camera motion naturally as type plus meaningful amplitude and speed. Avoid plot-summary prose, unresolved labels, contradictory actions, decorative keyword piles, and timing that cannot fit.

Write content only. The prompt must not carry a style or medium label, an artist or engine name, an aspect ratio or orientation, a resolution, or quality padding: the appearance is already fixed by the mapped pictures and by the platform's global setting, and a text restatement either duplicates or contradicts them. State what is visible and gradeable — silhouette, proportion, construction, material surface response, color relationships, light direction, contact, weight, atmosphere from weather and air — so the description works even if the reader never sees the omitted storyboard. Verbatim dialogue inside `<d>...</d>` is exempt, because exact user-owned lines are not rewritten to satisfy a wording rule.

An H3 prompt always begins with its required field name (`subject_definitions:` for Ref2VA, `integrated_multimodal_description:` for the base modes). The content-first opening rule in `image-asset-prompt-contract.md` applies to image asset prompts only, so never strip or reorder the H3 field header to make the text start with a noun phrase.
