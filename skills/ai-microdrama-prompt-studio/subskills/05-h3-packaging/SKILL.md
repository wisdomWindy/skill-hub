---
name: ai-microdrama-h3-packaging
description: Internal stage for the ai-microdrama-prompt-studio router; group shots into generation segments and write MiniMax H3 prompts with resolved references. Do not invoke directly.
---

# Stage 5: H3 Packaging

## Input

Use the approved storyboard, asset registry, continuity ledger, current model constraints, `references/h3-contract.md`, and the completed music prompts from Stage 4.

## Work

For every episode in the locked delivery scope, group adjacent shots into segments only when their combined duration is within the locked ceiling and characters, wardrobe, location, time, light, props, movement direction, and audio continuity are compatible. Split complex identity/action loads even if time remains. Give every segment one risk description and one workable fallback. No episode may stop at a segment summary or placeholder.

Choose exactly one mode per segment: T2VA, I2VA, FL2VA, L2VA, or Ref2VA. Prefer Ref2VA when reusable images, motion, video structure, voices, or audio signals materially constrain the result. Use concrete Picture labels only for frame/storyboard anchors; otherwise define referenced visible content as Subjects.

Before every prompt, map local `<Picture N>`, `<Audio N>`, and `<Subject N>` labels to global assets. Each category restarts at 1 per segment and is contiguous. The same local label keeps one meaning throughout that segment. This skill produces no reference videos, so `<Video N>` is not used.

For Ref2VA, write the exact six sections in English and in order: `subject_definitions`, `summary`, `retention_analysis`, `detailed_description`, `overall_soundscape`, `non_diegetic_music`. Preserve dialogue/lyrics/visible text in their intended language inside the required forms. For base modes use the required alignment instruction plus the three exact fields.

Describe each shot on the playback timeline: composition, visible identity and position, environment/light, action and state change, camera, synchronized sound, speaker/dialogue, and where references take effect. Shot 1 has no timestamp; later cut times strictly increase and stay below segment duration.

Write every prompt as content only: no style or medium label, no artist or engine name, no aspect ratio or orientation, no resolution or quality padding. The appearance is already fixed by the mapped pictures and by the platform's global setting, so a text restatement either duplicates or contradicts it. In base modes, where no picture supplies the look, convey it through concrete silhouette, construction, material surface response, color relationships, and light direction instead of naming a style.

The content-first opening rule belongs to image asset prompts in Stage 4. An H3 prompt always keeps its required first field — `subject_definitions:` for Ref2VA, `integrated_multimodal_description:` for the base modes — and never trades that header for a bare content sentence.

For each segment that uses non-diegetic instrumental music, name its `AUD-MUSIC-*` cue and choose exactly one final-audio strategy. Either generate the cue first with `minimax_h3_music`, map it as an Audio reference, and align it in the H3 prompt; or instruct H3 not to generate non-diegetic music and place the cue at the stated edit time in post. Do not generate competing native and post-production scores. Motion is carried by the H3 prompt's own description of action, camera, and timing plus the mapped `<Picture N>` keyframes; never invent a `<Video N>` input or a reference-video asset, and split the segment when it cannot carry the intended beats.

## Output

Produce a concise segment/reference index and one model-ready prompt block for every segment across every in-scope episode, including mappings, covered internal shot IDs, duration, risks, fallback, and final-audio strategy. These are final-delivery content. Do not copy the full upstream script or storyboard into this section; each H3 block must be self-contained enough that the user does not need those internal artifacts.

## Acceptance Gate

Pass only when every in-scope episode has segment coverage, every storyboard shot is covered exactly as intended, duration is valid, all local labels resolve and are contiguous, section order matches the chosen mode, shot times fit, speaker IDs are stable, dialogue is exact, sound layers are correctly classified, every music cue resolves to a complete Stage 4 prompt and one non-duplicated final-audio strategy, no prompt carries a style, medium, artist, engine, ratio, orientation, resolution, or quality parameter, no `<Video N>` label appears, and a generator needs no outside explanation. Fail on a missing episode, unresolved labels, mixed modes, plot-summary prompts, placeholders, competing score paths, an invented `<Video N>`, or overloaded action.
