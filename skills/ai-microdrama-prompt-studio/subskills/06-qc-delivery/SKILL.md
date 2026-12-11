---
name: ai-microdrama-qc-delivery
description: Internal stage for the ai-microdrama-prompt-studio router; reconcile, validate, and deliver the complete production document. Do not invoke directly.
---

# Stage 6: QC And Delivery

## Input

Use every approved internal upstream artifact for validation, then render only the exact prompt-only structure in `references/prompt-deliverable-contract.md`.

## Work

Audit in this order:

1. Intent: genre, audience, style, platform rationale, episode promise, and user constraints remain intact.
2. Story: season spine, cross-episode causality, character motivation, OOC boundaries, world rules, setup/payoff, episode endings, climax, aftermath, and finale closure.
3. Professional screenplay: every writer-design card agrees with the actual scenes; protagonists remain active, opposition stays competent, tactics escalate, choices carry cost, reversals are seeded, scene exit states change, dialogue has tactics/subtext/distinct voices, and the five rewrite passes in `script-writing-contract.md` report material repairs or concrete validation evidence.
4. Coverage and timing: every declared episode appears in beats, exact scripts, storyboards, segment plans, H3 blocks, and edit order; episode, scene, shot, dialogue, cut, segment, audio, and transition durations reconcile, including timed table-read results.
5. Continuity: identity, costume, hair, injuries, environment, light, position, screen direction, props, knowledge, and emotional state match adjacent units.
6. Assets: definitions are unique, usage lists are accurate, rights/status are visible, every reference resolves, and every generated image asset has both complete prompt forms. Semantically review image prompts for deliverable purpose, subject count, hard identity/state locks, allowed reference transformation, stageable spatial geometry, coherent material/light/environment response, enumerated grid cells or state variants, exact visible text plus fallback, absence of any style, medium, artist, engine, ratio, orientation, resolution, or quality term, opening with visible content instead of a generation verb or sheet label, prompt economy, and cross-mode equivalence. Check that every generated image asset declares `- 生成方式:`, that each derived state is `图生图（源：IMG-…）` against an earlier defined asset, never itself, and that its prompt is a delta with preserved anchors rather than a second full description. Every generated instrumental cue has a complete `minimax_h3_music` prompt; no `VID-MOTION-*` asset or `<Video N>` mapping may survive anywhere in the document; user-supplied/no-regeneration exceptions have reasons.
7. Parameter hygiene: the rendered file declares no style, aspect ratio, orientation, resolution, or quality parameter in any section, including the specification, index, execution notes, and validation summary; `## 1. 生成规格与范围` carries one `- 外观基准:` line that names how the operator supplies those settings; and every prompt stands on concrete observable content. Flag and remove any smuggled synonym such as “高级感”, “大片质感”, “极致清晰”, or “写实光影”.
8. H3: mode, local mappings, section order, timestamps, speakers, dialogue tags, sound categories, duration, fallback, and each segment's single final-audio strategy are valid.
9. Edit: asset generation precedes its downstream use; assembly order, handles, transition logic, subtitles/safe area, loudness intent, music/SFX continuity, cue entry/exit, native-versus-post score handling, and final hold are actionable.
10. Release: current platform/model rule date, AI labeling, filing/licensing, rights, and required human review are explicit.

After the internal audit passes, exclude the story bible, season spine, setup/payoff ledger, beat sheets, writer-design cards, exact screenplay, full storyboard, continuity ledger, and detailed rewrite report from the final file. Preserve their decisions inside asset definitions, mappings, dialogue, timelines, continuity states, fallbacks, and H3 prompts. Run `scripts/validate_prompt_delivery.py` on the stripped final file with the ceiling from the brief. Fix every error. Keep a warning only when it affects generation or depends on user-owned input, and state the consequence and owner concisely.

## Output

Return one prompt-only Markdown delivery, not internal planning notes or a bundle of drafts. It contains generation specifications, complete image and music asset prompts, a segment/reference index, complete H3 episode blocks, execution order, and a concise validation summary. For `完整剧集`, every episode from E01 through `大结局集` must have final segment/H3 coverage. Report only totals, generation validation, unresolved generation warnings, and user-owned inputs; omit detailed story and screenplay audit prose.

## Acceptance Gate

The job is complete only when the internal story/script/storyboard/continuity audits have no failures, every required final prompt section exists, every declared episode has segment and H3 coverage, all references reconcile, no section or prompt carries a style, aspect ratio, orientation, resolution, or quality parameter, no reference-video asset or `<Video N>` mapping survives, instrumental-music prompts are directly executable, and the prompt-only package can be handed directly to image generation, video generation, `minimax_h3_music`, other audio generation, and editing without consulting omitted planning documents. Otherwise route the issue back to the earliest responsible stage and rerun downstream work.
