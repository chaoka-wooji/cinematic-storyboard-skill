# Long-form storyboards and continuity · v2.1

Use these extensions independently as needed. See the [base format](board.md) and [four-shot, two-scene example](../examples/key/board.json). All times are integer milliseconds. The `shots` array determines order, so you can insert an ID such as `S02B`.

## Scenes and pacing

- When supplied, the project's `scenes` array must contain at least one scene. Each scene needs a unique positive integer `n`, a nonempty `title`, absolute `start_ms` and `end_ms`, and an ordered array of shot `ids`. Set each shot's `scene` to its scene number. Scenes cover the entire edit in order, aligned to their first and last shots.
- Set `pace_ms` to a pair of positive integers giving the suggested minimum and maximum shot length. A scene setting overrides the project range. Without a range the report provides statistics only. A specific reason in a shot's `hold` field exempts it from the long-shot warning only.
- Each shot's `dialogue` contains rows of `[local start, local end, speaker, line]`. Start may be zero. End must be within the shot. Overlapping voices are allowed. Check descriptions separately against the recording.
- For long shots, candidate cuts come from beat boundaries and speaker changes. Discard points inside any line or with too little time on either side. Minimize the larger excess over the upper limit, then prefer the point closest to the midpoint. Both parts could still be long. Short shots and shots without a viable cut receive advice only. This review preserves the timeline.
- The `--report` output includes counts, mean, median, shortest and longest shot durations, `flags`, and `holds` under `overall` and `scenes`. The `frames` object uses shot IDs as keys. Under `pace`, `offset_ms` gives the candidate's local time and `at_ms` its absolute time. In the example, S02 starts at 4 seconds and the speaker changes 4 seconds into the shot, at 8 seconds in the edit.

## Story threads

Key `threads` by short descriptive names. Each entry contains a `question`, a `plant` shot ID, and an optional array of `clues`. For a resolved thread, supply `payoff` and `answer`. For a deliberately unresolved question, supply `open_reason` instead. Referenced shots must exist and follow strictly increasing playback order. Describe multiple developments within a single shot through its action beats. The report includes all threads at project level and related names per shot. The viewer initially collapses the answers for internal review.

## Characters and state

- Key `characters` by asset ID. Include `name` and `identity`. An optional `ref` points to a shot that references this character. Separate stable traits from temporary appearance.
- Key `tracks` by readable names. Each track needs `kind`, `owners`, `initial`, and `changes`. Choose `look` for appearance, `prop` for objects, `memory` for what a character knows, or `relationship` for interpersonal changes. Use a nonempty array of asset IDs for `owners` and text for the initial state.
- List changes in playback order. Each entry includes a shot ID in `at`, plus `before`, `after`, and `why`. The `before` value must match the accumulated state exactly. Changes take effect at the end of the shot, at most once per track per shot. A looping project's appearance and prop tracks must reset by the end of its final shot.
- Each shot's `expect` maps track names to their required **entry** states. For example, after the key changes hands at the end of S02, S03 specifies `{"Key":"With Xiao Cen"}`. A failure identifies the shot and conflicting item. In the report, `entry` covers states relevant to the shot's assets, changes, or assertions. The `changes` object lists changes in that shot, and `references` lists character reference shots. Unannotated story contradictions require human review.

## Export and review

Use `--html` for a text preview. Jump by scene or search by shot ID, character, dialogue, track, or thread name. Append `#S03` to the URL to open a specific shot. Export review JSON before refreshing. Rebuild the HTML from that file to retain review marks.

The optional `--plan` export lists references by shot, missing references, first-frame text, and changes at the end of the shot. It automatically adds only stable character traits and entry states for appearance and props. Original prompt text stays intact. Check that text against the state log yourself.

If you have local assets, combine `--frames DIRECTORY` with `--html` or `--plan`. Match the case of each shot ID, as in `S01.png` and `S01-end.webp`. Supported formats are PNG, JPEG, and WebP. Matching files may total up to 64 MiB. The script checks file headers only. First-frame status tells you whether a matching file exists. HTML includes embedded images and the entire project, so check permissions and spoilers before sharing. Images selected through the viewer stay in the current tab. All steps work offline.

## External review

Use [client preview](../README.md#client-preview) for a reduced HTML copy. The selected shots retain their local beat times and IDs. The new timeline starts at zero, with no gaps between selections. Only a complete loop keeps its loop flag. The report is recalculated without scene targets, holds, tracks or story threads. Keep the original project for continuity checks and edits.
