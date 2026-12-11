---
name: ai-music-video-prompt-studio
description: Analyze a user-supplied MP3 song, interpret its lyrical and musical meaning, create a short visual story, and deliver a production-ready storyboard, reference assets, single-action motion plates, and reference-to-video AI prompts whose final edit matches the song duration. Use for narrative music videos, song visualizers with a story arc, or revisions to an existing song-driven video plan; do not use for unrelated audio transcription or a single isolated video prompt.
---

# AI Music Video Prompt Studio

## Outcome

Turn one user-supplied MP3 and any optional lyrics, story, visual references, or platform constraints into one internally consistent Markdown production document. The document must contain the evidence-based song interpretation, a short story, a time-aligned storyboard, reference-asset prompts, model-ready reference-to-video prompts, an edit plan, and QC results.

Use Chinese for planning prose. Write model prompt bodies in English unless the target model performs better in another language. Preserve quoted lyrics and visible text in their intended language. Never reproduce a full copyrighted lyric transcript unless the user supplied it and the task requires it; summarize meaning and quote only the minimum needed for synchronization.

The document is also parameter-free at prompt level. No prompt, mapping, segment block, asset definition, or planning sentence declares a visual style, medium, artist, engine, aspect ratio, orientation, resolution, or quality parameter, and no synonym smuggles one in. Those settings are applied once in the operator's generation platform or inherited from one approved appearance reference; section 1 names that mechanism in a single `- 外观基准:` line instead of restating the values. A song-driven document keeps its evidence, story, and storyboard sections because they are the reasoning behind the edit; what changes is that every prompt stands on observable content alone.

Read [references/audio-analysis.md](references/audio-analysis.md) before interpreting any song. Read [references/deliverable-contract.md](references/deliverable-contract.md) for every full delivery. Read [references/asset-prompt-contract.md](references/asset-prompt-contract.md) whenever image assets, reference-video assets, or generated music cues are created or regenerated. Read [references/h3-contract.md](references/h3-contract.md) when MiniMax H3 is the target or when no target model is specified. If the user names another model, use its current documented contract and retain this skill's timing, evidence, prompt, asset, and continuity invariants.

Read [references/image-prompt-framework-adapter.md](references/image-prompt-framework-adapter.md) once before Step 5 drafts its first asset. Image prompts are drafted by the external `ai-image-prompt-framework` as complete seven-layer prompts — ratio, quality, and style included — and Step 5 then strips every parameter this studio's asset contract prohibits, translating style into observable content rather than deleting it. The framework authors; `references/asset-prompt-contract.md` still decides the delivered form. The adapter is optional and carries an inline fallback.

## Required Workflow

Run these stages in order. Repair a failed stage before continuing.

1. **Lock the brief.** Confirm the MP3 path is readable. Record audience, platform, content boundary, target model/mode, available lyrics and references, maximum generation length, and rights status. Record the aspect ratio and visual direction as internal platform setup only: they shape composition and are never restated in a prompt or elsewhere in the delivered file, which carries the `- 外观基准:` mechanism instead. Ask only about choices that would materially change the story or delivery; otherwise state assumptions.
2. **Probe and understand the audio.** Run `scripts/probe_audio.py <song.mp3>`. It uses `ffprobe` when available and otherwise scans MPEG frames with the Python standard library. Treat its duration as the master timeline and disclose fallback precision warnings. Listen to or inspect the audio with available media capabilities, then build a time-coded structure and meaning analysis according to `references/audio-analysis.md`. Never infer inaudible lyrics as fact.
3. **Create the story.** Convert the song's perspective, conflict, emotional curve, imagery, and musical dynamics into a concise visual story with setup, desire, obstacle, escalation, choice, climax, and resolution. The story may be literal, metaphorical, or performance-led, but every major turn must be motivated by the song evidence.
4. **Map story to music.** Align beats and shots to actual song sections, vocal entries, rests, accents, transitions, and emotional peaks. Build a contiguous final-edit timeline from `00:00.000` to the probed audio duration. Intro, instrumental passages, and tail silence all receive intentional visuals.
5. **Design assets and continuity.** Define stable global assets with copy-ready prompts, usage, rights status, and state changes. Give every generated still two prompt forms and a `- 生成方式:` derivation; derive every continuity state by image-to-image from its base form. Track identity, costume, hair, props, position/screen direction, location, weather/light, and emotional intensity across adjacent shots and segments. Draft each prompt complete with `ai-image-prompt-framework`, then normalize it per `references/image-prompt-framework-adapter.md`: lift ratio, quality, and style into the `- 外观基准:` line, translate every style label into observable content, downgrade quality padding to structural constraints, and reshape into the two prompt forms. Verify that retained anchors — identity, framing, screen direction, occupied-frame size, light and color relationship — survived the strip.
6. **Package generation segments.** Group compatible editorial shots under the target model's generation ceiling. Give each segment a final-edit interval, generation duration, exact source-audio interval, reference mappings, risk, fallback, and one model-ready prompt. Generation clips may include handles, but their trimmed final-edit slots must remain contiguous and must not overlap or create extra runtime. Map one single-action motion plate per required action.
7. **Validate and deliver.** Run `scripts/validate_delivery.py <delivery.md> --audio-duration-seconds <seconds> --max-generation-seconds 10`. Fix every `ERROR`. A `WARNING` may remain only when the QC section names the consequence and owner.

When the user leaves production choices open, plan a provisional vertical master for composition, infer a coherent visual direction from the song, target MiniMax H3 Ref2VA, and use a 10-second generation ceiling: a generation clip may not exceed 10.000 s, and the longest exactly representable value on H3's 17k+5 frame grid is 226 frames (9.417 s). Record those choices in the brief and the platform setup, and represent them in the delivery only through the `- 外观基准:` mechanism; mark them as assumptions and verify current model/platform limits before generation. The song's measured duration is never a default.

## Timing Invariants

- The original MP3 is the master soundtrack. Do not regenerate, time-stretch, truncate, loop, or replace it unless the user explicitly requests that change.
- Use one timebase, `HH:MM:SS.mmm`, starting at `00:00.000`. The final video begins with the first audio sample and ends at the declared audio duration.
- Distinguish **editorial duration** from **generation duration**. Editorial segment intervals partition the master timeline exactly. Extra generated handles are source material only and are trimmed during editing.
- Adjacent editorial intervals must be gapless and non-overlapping. Transitions occur inside those intervals; they do not add runtime.
- The sum of editorial segment durations and the last editorial out-point must match the audio duration within 50 ms, unless the brief locks a stricter tolerance.
- A prompt duration is not proof of final duration. The edit timeline and validation result are authoritative.

## Evidence And Creative Invariants

- Label song claims as `observed`, `user-supplied`, or `interpreted`, and attach confidence to uncertain lyrics, section boundaries, tempo, and meaning.
- If vocals cannot be understood reliably, ask for lyrics only when lyrical meaning is essential. Otherwise continue from musical structure and clearly mark the limitation.
- Preserve user-supplied lyrics, story facts, characters, style, and references unless they conflict. Surface conflicts instead of silently rewriting them.
- Treat `song section -> story beat -> shot -> generation segment -> editorial slot` as distinct layers.
- Use stable IDs: `SEC-###`, `BEAT-###`, `SH-MV-###`, `SEG-MV-###`, `IMG-CHAR-###`, `IMG-SCENE-###`, `IMG-PROP-###`, `IMG-FX-###`, `VID-MOTION-###`, and `AUD-MUSIC-001` for the master song.
- Never reuse an asset ID for a different asset. Restart each local `<Picture N>`, `<Video N>`, `<Audio N>`, and `<Subject N>` sequence at 1 inside every segment.
- Keep action, camera, visible performance, source-audio cues, and editorial cuts on one timeline. Do not add unrelated sound design over important lyric or musical events without an explicit mix rationale.
- Flag music, lyrics, adaptation, likeness, voice, image/video reference, font, trademark, AI-labeling, and distribution rights as confirmed, pending, assumed, or blocked. Do not claim legal approval.

## Prompt And Asset Invariants

- Every image asset that must be generated carries two complete, copy-ready forms: separate positive and negative prompts for tools that have a negative field, and one self-contained prompt for tools with a single field. Never leave fragments, keyword piles, “同上”, or an exclusion list the reader must merge manually.
- Build image prompts from hard locks to expressive treatment: purpose and layout, identity or geometry, subject count, spatial relations, camera/crop, and continuity anchors before light, color relationships, material response, and atmosphere. Open with the visible content itself, never with a generation verb or a label such as “生成…角色身份表：”; the asset heading and `- 类型:` already declare the sheet type. Carry the intended look through silhouette, proportion, construction, surface response, color, and light rather than style adjectives.
- Prompts describe the frame, not its consistency with other frames. Never write `同一名`, `同一张脸`, `保持同一`, or `只呈现同一名…` inside a prompt: the `- 生成方式:` chain and its source image own identity, the negative prompt owns drift, and the opening layout sentence owns shared sheet traits. State subject count inside the noun phrase, keep `- 固定特征:` as registry metadata, and for image-to-image write only the visible delta.
- A character reference sheet (三视图) is one paragraph of character prose followed by one fixed layout sentence — `在一张图片上绘制人物面部特写、正视图、侧视图、后视图` — never a cell-by-cell plan: no 左格/中格/右格, no per-cell width, height, or camera split, and the face must be described concretely because it is what every later close-up reads. A fifth angle, an expression set, or an action view is a separate asset.
- A base form is `- 生成方式: 文生图`. Any other continuity state of the same character, costume set, prop, or place is `图生图（源：IMG-…）` with the preserved identity anchors and a delta prompt; the source is defined earlier in the file and in the generation order. Promote a state to its own base asset only when image-to-image cannot hold it, and state why. A state sequence drawn inside one image stays one text-to-image asset.
- Every `VID-MOTION-*` asset is one discrete action in one continuous take: one `[Shot 1]`, no later shot marker, one camera setup, one settled end state, and its own `- 单一动作:` line. A second character's response, a prop-state beat, or a cut is a separate asset. The prompt may be adapted from a segment prompt but must be independently executable and never defer to `SEG-*`.
- Generated non-diegetic instrumental cues use the exact model `minimax_h3_music` with one complete English prompt locking narrative function, emotional arc, tempo/rhythm, instrumentation, timeline, mix/ending, and explicit no-vocal/no-dialogue exclusions. A supplied song or cue is declared not applicable with a reason; `AUD-MUSIC-001` is always the user's MP3 and is never regenerated or given a fabricated prompt.
- Keep the delivered file parameter-free: no style, medium, artist, engine, aspect ratio, orientation, resolution, or quality parameter in any section, prompt, mapping, note, or QC line. `- 外观基准:` is the only line that refers to those settings and it names who applies them. Verbatim dialogue and lyrics inside `<d>...</d>` or quotation marks are exempt, because user-owned lines are never rewritten to satisfy a wording rule; `style_and_emotion` inside a `minimax_h3_music` prompt is exempt because musical genre and emotion are its substance.

## Completion Gates

Deliver only when:

- the exact audio duration, probe method, song evidence, uncertainties, and assumptions are visible;
- the short story has coherent causality and its major turns map to song events;
- every shot and segment fits a contiguous master timeline with no uncovered audio;
- all referenced assets resolve, adjacent continuity states agree, and every generated image asset carries both prompt forms plus a `- 生成方式:` derivation whose source resolves earlier;
- every `VID-MOTION-*` asset names exactly one action, keeps a single continuous take, and resolves its inputs without borrowing an episode prompt; every generated cue has a complete `minimax_h3_music` prompt;
- every model prompt has valid local mappings, executable visual detail, synchronization cues, risk, and fallback;
- the file carries exactly one `- 外观基准:` line and no style, aspect-ratio, orientation, resolution, or quality parameter anywhere outside the exempt spans;
- validation reports no errors and the QC section contains no active `FAIL`.
