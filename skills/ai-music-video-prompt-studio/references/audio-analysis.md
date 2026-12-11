# Audio Analysis Contract

Analyze the supplied MP3 as evidence before inventing a story. The objective is a useful audiovisual interpretation, not a confident-looking lyric guess.

## 1. Establish The Master Duration

Run:

```powershell
python scripts/probe_audio.py <song.mp3>
```

Record the returned duration to milliseconds, codec, sample rate, channels, metadata, probe method, and any encoder-delay caveat. The script prefers `ffprobe` packet/container information and otherwise uses its built-in MPEG-frame scanner. When the fallback is used, retain its encoder-delay/padding warning and reconcile against the final editing system when possible. Do not estimate duration from a player display or rounded minute/second label.

The original MP3 remains `AUD-MUSIC-001`. Any per-segment audio input is a time slice of this same asset, not a new composition.

## 2. Build An Evidence Ledger

Keep three evidence classes separate:

- `observed`: audible instrumentation, vocal presence, dynamics, accents, silence, texture, section changes, and reliable metadata;
- `user-supplied`: title, artist, lyrics, translation, intended meaning, references, and constraints supplied by the user;
- `interpreted`: inferred theme, subtext, narrative point of view, symbolism, genre, mood, tempo, key, or section label.

For each important claim record confidence as `high`, `medium`, or `low`. Do not promote a low-confidence lyric, speaker identity, language, tempo, key, or semantic claim to fact.

## 3. Analyze Five Layers

### Technical

Record duration, audible start, musical start, musical end, tail silence, clipping/noise concerns, channel layout, and any playback or decode limitation.

### Structural

Create contiguous `SEC-###` intervals that cover the full duration. Name sections by evidence: intro, verse, pre-chorus, chorus, bridge, drop, instrumental, outro, silence, or neutral labels such as A/B when form is uncertain. Mark vocal entries, breaks, transitions, fills, downbeats, impacts, sustained notes, and final decay that can motivate visual events.

### Musical

Describe pace, groove, density, instrumentation, timbre, register, dynamics, tension/release, and emotional energy over time. Treat BPM and key as estimates unless a reliable analyzer provides them. Prefer a time-varying energy curve over one mood label for the whole song.

### Lyrical And Semantic

Identify language, narrator, addressee, situation, desire, conflict, changes in knowledge or feeling, recurring imagery, and ending stance. Use supplied lyrics when available. If deriving words from audio, keep only phrases that are necessary for timing and mark transcription confidence. Summarize rather than outputting a full lyric transcript.

### Audiovisual Opportunity

For every section, identify a visual function: establish, reveal, pursue, remember, transform, confront, release, resolve, or hold. Note literal imagery, metaphorical alternatives, performance opportunities, edit accents, lip-sync load, and effects that would compete with the music.

## 4. Handle Weak Inputs

- If the file cannot be read or decoded, stop and request a usable local file; do not invent analysis.
- If the song is instrumental, derive story meaning from musical structure and label it as interpretation.
- If vocals are present but unclear, continue with musical evidence and request lyrics only when different plausible readings would materially change the story.
- If metadata, lyrics, and audible content conflict, preserve all three in the ledger and ask only when the conflict blocks a coherent interpretation.
- If duration tools disagree by more than 50 ms, use the duration from the method closest to the final editing system and disclose the discrepancy.

## Audio Analysis Gate

Pass only when the full audio duration is covered by contiguous sections, the emotional curve has time-coded evidence, semantic claims expose their source and confidence, and limitations are explicit enough that later story choices cannot be mistaken for facts about the song.
