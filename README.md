# Cinematic Storyboard Skill

**Storyboard Director v2.1.0** turns an idea into a storyboard you can time, revise shot by shot, and preview offline.

[Skill instructions](SKILL.md) · [12-second brand film](examples/pulse/README.md) · [8-second vertical loop](examples/loop/board.json) · [Data format](schemas/board.md) · [Release notes](CHANGELOG.md) · [MIT license](LICENSE)

## Try a continuity edit across two scenes

> Storyboard a 60-minute film. Set the pacing by scene, track what each character knows and who holds each prop, and show where earlier clues pay off. Give me a navigable text preview. Keep long takes that serve the performance. No images needed.

The four shots in [Covering the Shift](examples/key/board.json) demonstrate the checks. Xiao Cen takes the key in S02 and arrives alone at the shop the next morning in S03. In a copy, change the value of `Key` under S03's `expect` to `"With the master"`. The validator will flag a conflict at the start of the shot. Restore `"With Xiao Cen"`, then try these steps in the viewer.

- Filter by **Review pacing** to inspect a possible cut four seconds into S02. S03 holds as Xiao Cen looks back down the empty alley.
- Open **Setups and payoffs** to jump from the empty hook to the door opening. Check whether the ending answers the question.
- Open **Continuity** to follow the key and see when Xiao Cen learns she will open the shop alone.
- Jump between scenes, search dialogue, change playback speed, and export review marks. All work offline without images.

See the [continuity fields and review rules](schemas/continuity.md).

## Try a motion graphics brief

> Use storyboard-director for a 12-second brand film. A blue dot lands and sets off a relay of twelve dots before becoming the period after the wordmark. Use 16:9 with no voice-over. Deliver a full production package, editable project JSON, and an offline preview.

| Time | Picture and sound | Why cut here? |
|---|---|---|
| 0–2.4 s | A blue dot hovers, falls, and flattens | Cut at maximum compression. Let the impact ring into the next shot. |
| 2.4–3.9 s | The dot rebounds and spreads into a ring | Keep the center fixed as radial movement becomes a clockwise relay. |
| 3.9–8.2 s | Twelve wooden taps travel around the ring. Only the top dot remains. | Pause before repeating the opening action. |
| 8.2–12 s | The dot lands as a period and the wordmark appears | Leave 2.3 seconds to read the complete wordmark. |

[See all four shots and their keyframe and video instructions](examples/pulse/board.json). Try asking “Tighten the rhythm of S03 only. Keep its in and out points and the total runtime.” Keep the same ID, check both transitions, and save a new revision.

## Install

Place the entire repository in a skill directory your host recognizes. Name its folder `storyboard-director`. For hosts supporting project-level `.agents/skills`, run this from your project root.

```sh
git clone https://github.com/chaoka-wooji/cinematic-storyboard-skill.git .agents/skills/storyboard-director
```

Adapt the path for other hosts, such as `~/.claude/skills/storyboard-director` or `~/.qoder/skills/storyboard-director`. For an existing clone, save local changes first and run `git pull --ff-only` inside the repository. When downloading manually, preserve the directory structure. The entry file depends on modules, templates, and scripts.

## Choose a workflow

| Workflow | Example request |
|---|---|
| A · Direct delivery (default) | “Storyboard a 30-second narrative with sound and cut points.” Only a full production package requires every module. |
| B · Step-by-step approval | “Wait for approval at each step. Start with the brief.” |
| C · Creative exploration | “Give me three distinct directions. Hold off on shot design.” |
| D · Targeted work | “Use this board and add video instructions only for shots 5–8.” |

The [nine steps](SKILL.md) cover the brief, concept, story, art direction, scene rhythm, shot design, continuity, keyframes, and video direction. Choose from [seven profiles or combine them](modes/profiles.md). The references cover narrative, cinematography, art, editing, motion, and sound, including [25 visual presets](knowledge/art.md). [Tool adaptation](adapters/generation.md) separates visual descriptions, platform parameters, and postproduction work. You can use the instructions in other tools. The repository makes no paid generation API calls.

## Validate and preview locally

Run these commands from the repository root using Python 3.9 or later. Only the standard library is required. Existing exports with the same names will be overwritten.

```sh
mkdir -p outputs
python3 scripts/board.py examples/key/board.json --html outputs/key.html --report outputs/key-review.json
python3 scripts/board.py examples/pulse/board.json --html outputs/pulse.html --csv outputs/pulse.csv
python3 scripts/board.py examples/loop/board.json --html outputs/loop.html
python3 -m unittest discover -s tests -v
```

Open an exported HTML file to play the board. Scrub the timeline, jump to a shot, compare its first and last frames, copy prompts, switch themes, and export review marks. With no images, the viewer displays action text. Sound cues appear as timed notes in a silent preview.

You can load local PNG, JPEG, or WebP files named by shot ID, such as `S01.png` and `S01-end.png`, for the current tab. Add `--frames DIRECTORY` when exporting to embed existing images in the HTML. Rebuild from the exported review JSON to restore your marks.

The validator rejects duplicate shot IDs, gaps, overlaps, incorrect durations, broken references, missing transitions, and missing prompts in full packages. Review keyframes and actual audio before editing. Motion, performance, and rhythm still require human judgment.

## Migrating from v1.4

The original six modules map to M03, M05, M06, M04, M08, and M09 respectively. Art direction now precedes shot design. M01 adds the brief, M02 creative direction, and M07 continuity. The legacy paths preserve historical rules. Follow the v2 workflow in [SKILL.md](SKILL.md) for new work.

[Tennis Girl](examples/tennis-girl/README.md) retains its original numbering and runs for 180 seconds across 58 shots. Its prompt excerpts cover 16 image shots and 11 video shots.

## Contributing

Use original or properly licensed material that you can share publicly. Keep private projects in `projects/` and exports in `outputs/` locally. Inspect staged changes and diffs before committing. Ignore rules cannot protect tracked files or detect secrets embedded in text.
