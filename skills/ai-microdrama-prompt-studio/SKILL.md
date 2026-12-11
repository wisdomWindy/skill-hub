---
name: ai-microdrama-prompt-studio
description: Create a production-ready AI 漫剧/动态漫 prompt package from opening through a naturally earned finale. Internally derive and validate story, scripts, storyboards, continuity, and episode count, but deliver only copy-ready image asset prompts, minimax_h3_music instrumental prompts, MiniMax H3 episode-video prompts, mappings, and execution order. Use a pilot or selected-episode scope only when explicitly requested; do not trigger for an isolated image or video prompt unless the user asks to expand it into a full production package.
---

# AI Microdrama Prompt Studio

This is the only public entrypoint. The files under `subskills/` are internal stages: load them only through this router, never present them as alternative entrypoints, and never let a stage declare the whole job complete.

## Outcome

Turn the user's brief and any supplied script, storyboard, or assets into one internally consistent, prompt-only Markdown delivery. Unless the user explicitly limits the scope, the internal production process covers the complete story from opening through final resolution and makes every episode production-ready. Story bible, beat sheets, writer-design cards, exact scripts, full storyboards, continuity ledgers, and rewrite reports are internal working state: use them to produce and verify the prompts, but omit them from the final delivery. The final file contains only concise generation specifications, copy-ready image, voice, SFX, and music asset prompts, segment/reference mappings, MiniMax H3 episode-video prompts, execution order, and a short delivery-validation summary. Planning metadata is Chinese. MiniMax H3 video prompts and `minimax_h3_music` prompts are English, while dialogue, lyrics, and visible text retain their intended language. Every prompt carries content only: no visual style, medium, artist, engine, aspect ratio, orientation, resolution, or quality language. Those settings are applied once in the operator's generation platform or inherited from one approved appearance reference, and the delivery names that mechanism in a single `- 外观基准:` line instead of restating the values.

Read [references/prompt-deliverable-contract.md](references/prompt-deliverable-contract.md) for every final delivery. Read [references/script-writing-contract.md](references/script-writing-contract.md) whenever scripts are created, normalized, revised, or audited. Read [references/image-asset-prompt-contract.md](references/image-asset-prompt-contract.md) whenever image assets are created or regenerated. Read [references/music-asset-prompt-contract.md](references/music-asset-prompt-contract.md) whenever music assets are created or regenerated. Read [references/h3-contract.md](references/h3-contract.md) whenever video prompts are requested. Read [references/production-rules.md](references/production-rules.md) when deciding platform, pacing, continuity, assets, sound, or compliance. Read [references/research-basis.md](references/research-basis.md) only when the user asks why a rule exists or when updating this skill.

Read [references/image-prompt-framework-adapter.md](references/image-prompt-framework-adapter.md) once before Stage 4 drafts its first image asset. Image prompts are drafted by the external `ai-image-prompt-framework` as complete seven-layer prompts — ratio, quality, and style included — and Stage 4 then strips every parameter this studio's image contract prohibits, translating style into observable content rather than deleting it. The framework authors; `references/image-asset-prompt-contract.md` still decides the delivered form. The adapter is optional and carries an inline fallback.

## Route The Work

Classify the starting state, then run the smallest complete route:

| Starting state | Required route |
| --- | --- |
| Idea, genre, or style only | Stages 1 through 6 |
| Existing outline or script | Stage 1; Stage 2 normalization; Stages 3 through 6 |
| Existing storyboard | Stage 1; Stage 3 audit; Stages 4 through 6 |
| Existing assets plus shots | Stage 1 lite; Stage 4 audit; Stages 5 and 6 |
| Revision request | Changed stage plus every downstream stage whose IDs, timing, assets, or prompts are affected |
| H3 prompts only | Stage 1 lite; Stage 4 reference mapping; Stages 5 and 6 |

Run stages in dependency order:

1. Read [subskills/01-intake-strategy/SKILL.md](subskills/01-intake-strategy/SKILL.md) to lock the production brief and constraints.
2. Read [subskills/02-story-bible/SKILL.md](subskills/02-story-bible/SKILL.md) to establish story logic, characters, episode beats, and continuity rules.
3. Read [subskills/03-script-storyboard/SKILL.md](subskills/03-script-storyboard/SKILL.md) to create or audit timed scripts, shots, transitions, and sound cues.
4. Read [subskills/04-assets-continuity/SKILL.md](subskills/04-assets-continuity/SKILL.md) to define global assets, complete image/music prompts, and state ledgers.
5. Read [subskills/05-h3-packaging/SKILL.md](subskills/05-h3-packaging/SKILL.md) to group shots into generation segments and write model-ready prompts.
6. Read [subskills/06-qc-delivery/SKILL.md](subskills/06-qc-delivery/SKILL.md) to perform cross-document validation and produce the final delivery.

Do not advance past a stage with a failed gate. Repair the current stage first, then rerun affected downstream stages.

## Shared Invariants

- Preserve user-supplied facts, dialogue, names, style choices, and constraints unless they conflict; call out conflicts instead of silently rewriting them.
- Ask only questions whose answers materially change the result. Otherwise state assumptions and proceed. When the user supplies only an idea, genre, or style, default to a complete story, not a preset episode count. First design the central conflict, protagonist arc, causal turning points, setup/payoff chain, climax, and aftermath; then derive the finite episode count from those story units and the locked per-episode duration. Apply no skill-level minimum, default, target, or maximum episode count. Never silently reduce a full-series request to one pilot or pad it to a conventional count.
- Record `集数推导依据`: which indispensable story units require separate episodes, how much dramatic change one episode can carry, why adjacent units cannot be merged without overload, and why no episode can be removed without breaking causality or payoff. The final production brief must contain the resulting concrete `总集数` and `大结局集` before scripting begins.
- A complete-season delivery expands every episode through beat sheet, exact script, storyboard, asset/continuity usage, generation-segment plan, H3 prompts, and edit order. An episode synopsis or future-arc row is not a substitute for any of these layers.
- The finale must resolve the season's central conflict, the protagonist's governing internal/external arc, and every mystery or promise framed as season-critical. A sequel hook may follow that resolution but cannot replace it.
- Apply senior writer-director craft through observable decisions, not a role-play claim. Before storyboarding, every episode script must pass the dramatic-engine, scene-turn, character-opposition, dialogue/subtext, visual staging, timing, and rewrite gates in `references/script-writing-contract.md`. Do not let polished prose conceal a passive protagonist, weak opposition, repeated exposition, an unearned reversal, or an arbitrary cliffhanger.
- Keep internal reasoning artifacts separate from user deliverables. The final prompt package must not contain the story bible, season spine, setup/payoff ledger, episode beat sheets, writer-design cards, exact screenplay, full storyboard table, continuity ledger, or detailed rewrite report unless the user explicitly asks for one of them.
- Use a limited scope only when the user explicitly requests a pilot, single episode, selected episodes, storyboard-only, assets-only, or prompts-only deliverable. Record the user's limiting instruction in the brief; do not infer it from output length or convenience.
- Treat `episode -> scene -> beat -> shot -> generation segment` as distinct layers. A shot is an editorial unit; a generation segment may contain one or more shots when continuity and the model time limit allow it.
- Use stable global IDs: `E{NN+}`, `SC-E{NN+}-S{NN+}`, `SH-E{NN+}-S{NN+}-{NNN+}`, `SEG-E{NN+}-{NNN+}`, `IMG-CHAR-###`, `IMG-SCENE-###`, `IMG-PROP-###`, `IMG-FX-###`, `AUD-VOICE-###`, `AUD-SFX-###`, and `AUD-MUSIC-###`. Episode and scene numbers use at least two digits and expand naturally beyond 99; shot and segment numbers use at least three digits and expand when needed.
- Never reuse a global asset ID for a different asset. Inside each generation segment, restart each local H3 label category at 1 and declare its mapping to global IDs.
- For every image asset that must be generated, provide two complete, copy-ready prompt forms: separate positive and negative prompts for tools with a negative-prompt field, and one self-contained prompt for tools with only a single prompt field. Do not leave the user to assemble fragments or reinterpret an exclusion list.
- Build image prompts from hard locks to expressive treatment: lock purpose, references, identity/state, subject count, spatial geometry, camera/crop, and continuity before light, color relationships, material response, and atmosphere. Open every prompt with the visible content itself, never with a generation verb or an asset-label header such as “生成原创…角色身份表：”; the heading and `- 类型:` already declare the sheet type. For reference transformations enumerate preserved versus changed traits; for sheets enumerate each cell. A character reference sheet (三视图) is one paragraph of character prose followed by one fixed layout sentence — `在一张图片上绘制人物面部特写、正视图、侧视图、后视图` — never a cell-by-cell plan: no 左格/中格/右格, no per-cell width, height, or camera split, and the face must be described concretely because it is what every later close-up reads. A fifth angle, an expression set, or an action view is a separate asset. For critical visible text specify the exact typography and a post-typesetting fallback. Translate the intended look into concrete observable content and reject vague quality padding, style labels, ratio or resolution wording, and contradictory rendering claims; the shared medium is set once by the platform, never restated per prompt. Character and prop state sheets share one plain `纯白背景`; scene clean plates keep their own environment; FX sheets stay on a transparent background.
- When the same character, costume set, prop, or place appears in several continuity states, generate one base form by text-to-image and derive every other state by image-to-image from it: declare `- 生成方式: 图生图（源：IMG-…）`, let the source image carry identity, and write the prompt as the visible state delta only. Never restate continuity inside a prompt with `同一名`, `同一张脸`, or `保持同一`; `- 固定特征:` is registry metadata and the negative prompt owns drift. A second full text-to-image prompt per state re-rolls the face, proportions, and costume construction. Promote a state to its own base asset only when image-to-image cannot hold it, and record why. State sequences drawn inside one image stay one text-to-image asset. Group image assets by generation mode: all `文生图` bases first, then `图生图` derived states in dependency order, so one prompt family never interrupts another.
- This skill does not produce reference-video assets and does not map `<Video N>` labels. Motion comes from the H3 prompt's own description plus the mapped `<Picture N>` keyframes; an external video supplied by the operator is outside this contract and must not be invented as an asset.
- For every generated non-diegetic instrumental `AUD-MUSIC-*` cue, provide one complete English text-to-music prompt for the exact model `minimax_h3_music`. Lock duration, dramatic function, emotional arc, tempo/rhythm, instrumentation, timeline, mix/ending, and no-vocal/no-dialogue exclusions. `style_and_emotion` is musical content and stays; visual-style, ratio, orientation, resolution, and quality wording still may not enter the cue.
- Keep the delivered file parameter-free. No section, prompt, mapping, execution note, or validation summary may declare a visual style, medium, artist, engine, aspect ratio, orientation, resolution, or quality parameter, and no synonym may hide one. `- 外观基准:` is the only line that refers to those settings, and it states who applies them.
- Make action, camera, dialogue, environment, physical sound, and music agree on one timeline. Do not leave sound as a post-production afterthought.
- Separate facts from heuristics. Episode duration and platform fit are creative/distribution choices, not universal rules. Treat legal, platform, and model constraints as versioned and recheckable.
- Flag rights and compliance dependencies for scripts, adaptations, character likenesses, reference media, voices, music, fonts, trademarks, AI labeling, filing, and distribution. Do not claim legal approval.

## Stage Gates

Each internal stage contains its own acceptance gate. At the router level, require all of these before delivery:

- Brief: audience, format, per-episode duration, naturally derived total episode count, episode-count rationale, finale episode, language, asset status, target platform, model mode, and assumptions are explicit. The brief records aspect ratio and visual style internally for platform setup only; the delivered specification instead carries the `- 外观基准:` mechanism.
- Story: causality, character motivation, world rules, episode hook/escalation/payoff, season escalation, and finale closure are coherent without OOC behavior.
- Script craft and timeline: every episode has an active dramatic engine, professional writer-director design card, complete playable scenes, distinct character voices, earned turns/payoffs, and scenes, shots, lines, actions, transitions, and sound cues that fit its episode and segment durations; no promised episode is represented only by a synopsis.
- Assets: every referenced character, scene, prop, effect, voice, SFX, and music item has one global definition and usage list; every generated image asset includes both required prompt forms and passes semantic composition/continuity/conflict review; every generated image asset declares `- 生成方式:` and every derived state resolves to an earlier `图生图` source; no prompt carries a style, medium, artist, engine, ratio, orientation, resolution, or quality parameter, and no image prompt opens with a generation verb or asset label; every generated instrumental cue has a complete `minimax_h3_music` prompt.
- H3: every shot in every episode within the delivery scope belongs to a valid segment within the current ceiling; mappings are local and contiguous; the chosen mode uses the exact required field order; all references resolve.
- Delivery: internal production layers cover all declared episodes and pass their gates; the final prompt-only package contains all required image and music prompts, mappings, H3 episode blocks, execution instructions, concise validation status, reconciled totals, and fallbacks without exposing unrelated planning material; the file is free of style, aspect-ratio, orientation, resolution, and quality parameters and carries one `- 外观基准:` line instead.

## Final Validation

Write the output using the exact prompt-only contract in `references/prompt-deliverable-contract.md`. Then run:

```powershell
python scripts/validate_prompt_delivery.py <delivery.md> --max-segment-seconds 10
```

Use the ceiling locked in the brief instead of `10` when it is stricter. No segment in any episode may exceed 10.000 s, so a brief that locks a longer ceiling is rejected: split the segment instead. Fix all `ERROR` results. `WARNING` results may remain only when the final QC section explains the accepted risk or missing user-owned input. The validator fails the delivery on any style, aspect-ratio, orientation, resolution, or quality parameter, on an image prompt that opens with a generation verb or an asset label, and on a missing `- 外观基准:` line; verbatim dialogue inside `<d>...</d>` is exempt from that scan.

When the session's file policy blocks overwriting an existing delivery file and no approval channel is available, write the corrected version to a new path or ask the user to change the policy. Do not retry sandbox escalation blindly.
