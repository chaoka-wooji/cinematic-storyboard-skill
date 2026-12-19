# Board JSON · v2

Start with the [12-second example](../examples/pulse/board.json). Use UTF-8 and integer milliseconds. Each interval includes its start and excludes its end. Objects may contain additional creative fields.

| Project field | Convention |
|---|---|
| title, ratio | Nonempty title and aspect ratio such as 9:16 |
| duration_ms | Positive integer giving the final runtime |
| coverage | `full` requires nonempty `image` and `video` prompts for every shot. Use `board` for a storyboard or partial coverage and describe the scope separately. |
| assets | Object mapping stable IDs to nonempty descriptions. An empty object is valid. |
| shots | Nonempty array of shots in playback order |
| loop | Optional boolean. A looping project's final shot must transition to the first shot. |
| state | Optional handoff object. Suggested fields are revision, locked, changed, review, and next. Save each revision separately. |

| Shot field | Convention |
|---|---|
| id | Unique, stable string starting with an ASCII letter, followed by ASCII letters, digits, underscores, or hyphens. Array position determines order. |
| start_ms, end_ms | Absolute times in the final edit. Start at zero, align adjacent boundaries, and end at the project duration. |
| assets | Array of unique asset IDs. Use `[]` if none apply. |
| purpose, camera, first, last, sound | Intent, camera position or framing, first frame, last frame, and timed sound cues. Mark silence explicitly. |
| beats | Nonempty array of `[local end in ms, action description]` pairs. Beats run continuously from local zero through the full shot duration. |
| transition | Outgoing transition object. `to` identifies the next shot. `anchor` names a shared reference or a rule deliberately broken. `cut` describes the cut point and motivation. Omit or set to `null` on the final shot of a non-looping project. |
| image, video | Ready-to-copy prompts checked according to `coverage`. For paired frames, identify each separately in `image`. |

The validator checks structure, references, timing boundaries, and coverage. The director reviews cinematography, meaning, speech rate, decisions in `state`, and visual legibility. The viewer accepts local images named by ID, such as `S01.png` and `S01-end.png`.

v2.1 adds optional [scene, dialogue, story thread, and state fields](continuity.md). Earlier projects without those fields can be checked directly. If existing custom fields share their names, compare meanings and types first. Rename custom fields where needed to preserve them.
