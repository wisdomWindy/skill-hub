# Production Rules

## Corrections To The Source Workflow

1. A 1-2 minute episode is a useful default, not a platform law. The brief controls actual duration. Under the 2026 Chinese rule cited in `research-basis.md`, a microdrama is legally described more broadly as a serialized work with each episode under 20 minutes.
2. Do not map platforms to "beginner" or "expert." Choose distribution from audience, content fit, monetization, aspect ratio, moderation rules, and current platform capabilities.
3. Do not equate one storyboard shot with one model generation. Shots are editorial units; generation segments are model calls and may contain several compatible shots.
4. Build sound, dialogue, music, and physical effects on the same timeline as visuals. H3 is audiovisual and can use text, image, video, and audio context.
5. Asset generation needs a global registry, usage matrix, and continuity ledger. Prompts alone do not prevent identity, costume, prop, time-of-day, or screen-direction drift.
6. Add pre-production and pre-release compliance gates. Rights, AI labeling, filing/licensing, and platform checks cannot be deferred to final editing.
7. Add generation-risk fallbacks. Complex crowd action, long choreography, state-changing props, precise lip sync, tiny text, and multiple simultaneous actions should be simplified or split. Since no reference video is produced, an overloaded beat is split into separate segments rather than packed into one prompt.

## Story And Pacing

- Open with a consequential image, conflict, question, or disrupted expectation; do not spend the opening on neutral exposition.
- Give the protagonist a visible goal, obstacle, choice, and consequence. Every beat must change knowledge, power, emotion, location, or risk.
- For serial episodes, end with either a resolved mini-payoff plus a new question, or a fair cliffhanger caused by prior actions. Avoid arbitrary interruption.
- For a complete season, escalate the same governing conflict across episodes rather than chaining unrelated incidents. Track setup and payoff, make the final climax depend on earlier choices, and show aftermath after the decisive resolution.
- Derive episode count from the completed causal story spine and the locked per-episode carrying capacity. Do not begin from a platform-fashion count, a conventional season length, a minimum/maximum range, or a desire to make the document shorter. Split only where dramatic load or a real state transition requires it; merge repeated-function beats; stop when the locked completion criteria are satisfied.
- Do not label a pilot plus future-episode synopses as a complete series. Every episode in a full-season delivery needs exact production content through the same downstream layer.
- Estimate dialogue against performed delivery, pauses, reactions, and breaths. Read it aloud or use a timing estimate, then reserve visual reaction time.
- Prefer one clear dramatic function per shot. Add a cut only when it contributes new information, a stronger reaction, a spatial reset, or a rhythmic purpose.

## Visual Continuity

- Establish axis, eye line, screen direction, positions, and prop ownership before coverage. Cross the 180-degree axis only with a motivated bridge or re-establishing shot.
- Track state before and after every segment: costume, hair, wounds, dirt/wetness, held objects, doors, lighting, weather, crowd placement, and emotional intensity.
- Match skin, hair, fabric, breath, and object behavior to the environment. Environmental interaction is an action requirement, not decorative wording.
- Use camera and lighting for story function. Avoid stacking every cinematic technique into every shot.

## Segment Design

Group adjacent shots only when characters, wardrobe, place, time, lighting, props, action direction, and sound continuity are compatible. Split when any of these changes sharply, when the prompt asks for too many simultaneous actions, or when identity consistency is more important than a continuous move.

For each risky segment provide one fallback, such as fewer subjects, a static camera, a separate reaction shot, an insert for a prop change, pre-rendered visible text, or sound added in editing.

## Action Granularity Inside A Segment

A physical action lives inside the H3 episode prompt that plays it: one verb, one physical goal, one continuous take, one camera setup, and one settled end state. A second verb, a second character's response, a prop-state beat, or a camera cut is another beat in the segment or another segment — never a separate reference asset, because this skill produces no reference video and maps no `<Video N>`. Phases of the same action — approach, contact, follow-through, settle — stay together inside that one take.

## Sound

- Dialogue/narration: speaker, stable voice ID, language, exact line, delivery, pace, and on/off-screen status.
- Diegetic sound: ambience, movement, impacts, cloth, breath, weather, doors, crowds, devices, and source music.
- Non-diegetic music: instrumentation, tempo, rhythm, entry/exit, and dynamic curve.
- Generated non-diegetic instrumental music: use `minimax_h3_music` with a standalone prompt that also locks narrative function, emotion curve, duration, timecoded development, tonal character, mix, ending/loop behavior, and no-vocal/no-dialogue exclusions. Decide whether H3 consumes it as an audio reference or the editor adds it in post; never keep both competing score paths.
- Preserve intentional audio continuity across cuts. Do not duplicate dialogue in the soundscape summary.

## Compliance And Rights

Run a concept gate before scripting and a release gate after packaging. Record the status of adaptation rights, reference-image/video/audio rights, likeness and voice consent, music/SFX/font licenses, trademark handling, current AI-content labeling, platform rules, and any required filing or distribution license. Escalate special or uncertain subject matter for qualified human review.
