# Cinematic Storyboard Skill

**Storyboard Director v2.3.1** turns an idea into a storyboard you can time, revise shot by shot, and preview offline.

[Skill instructions](SKILL.md) · [12-second brand film](examples/pulse/README.md) · [8-second vertical loop](examples/loop/board.json) · [Data format](schemas/board.md) · [Release notes](CHANGELOG.md) · [GPL-3.0-only](LICENSE)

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

Download the `storyboard-director-v2.3.1.zip` asset from the [v2.3.1 release](https://github.com/chaoka-wooji/cinematic-storyboard-skill/releases/tag/v2.3.1). Extract the `storyboard-director` folder into a skill directory your host recognizes. When upgrading a manual installation, move any personal work to a separate location and replace the old folder to avoid leaving obsolete instructions behind.

Only the [latest stable release](https://github.com/chaoka-wooji/cinematic-storyboard-skill/releases/latest) receives updates. Earlier releases and tags remain available for reference. For the full source tree, clone this repository. For hosts supporting project-level `.agents/skills`, run this from your project root.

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

Run these commands from the repository root using Python 3.9 or later. These commands use only the standard library. Internal exports overwrite existing files with the same names.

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

## Client preview

Ordinary HTML embeds the full project, including extra fields, plus the original bytes of any embedded images. To send a limited preview, choose a new filename and list only approved shots.

```sh
mkdir -p outputs
python3 scripts/board.py examples/key/board.json --share --share-shots S01,S03 --html outputs/client.html
```

The client file keeps shot IDs, timing, aspect ratio, camera descriptions, first and last frame descriptions, and action beats. It uses a generic title, rebuilds the timeline in story order and calculates a new report. It omits the original transitions, prompts, sound notes, asset descriptions, continuity data, review history and custom fields. Omitting `--share-shots` includes all shots.

- Add `--share-dialogue` only for approved speaker names and lines.
- Add `--frames DIRECTORY` only for approved stills. This option in sharing mode requires Pillow. Install it in your Python environment with `python3 -m pip install Pillow`. Selected stills are rebuilt as PNG, with transparency flattened onto white and original metadata discarded. The limit is 16 megapixels per image and 64 MiB total before and after rebuilding.
- The command refuses recognized sensitive patterns in included text, mixed internal exports, and existing output paths. Review the final text, IDs and pixels manually. See [SECURITY.md](SECURITY.md) for limitations.

## Migrating from v1.4

The original six modules map to M03, M05, M06, M04, M08, and M09 respectively. Art direction now precedes shot design. M01 adds the brief, M02 creative direction, and M07 continuity. The six historical module references are available in the source tree and excluded from the installable ZIP. The [v2.3.0 archive](https://github.com/chaoka-wooji/cinematic-storyboard-skill/tree/v2.3.0/versions) preserves the five earlier skill entry files. Follow the v2 workflow in [SKILL.md](SKILL.md) for new work.

[Tennis Girl](examples/tennis-girl/README.md) retains its original numbering and runs for 180 seconds across 58 shots. Its prompt excerpts cover 16 image shots and 11 video shots.

## License

Copyright (c) 2026 storyboard-director

Starting with v2.2.0, Storyboard Director, including its skill instructions, code, viewer, documentation, and bundled examples, is distributed under the [GNU General Public License version 3 only](LICENSE) (`GPL-3.0-only`), without warranty. Keep the [historical copyright and permission notice](NOTICE) with the distribution. The previously published [v2.1.0](https://github.com/chaoka-wooji/cinematic-storyboard-skill/releases/tag/v2.1.0) and [v1.4.0](https://github.com/chaoka-wooji/cinematic-storyboard-skill/releases/tag/v1.4.0) retain their MIT terms.

You can use the skill commercially. Running the skill alone does not put original stories or storyboards under the GPL. An exported HTML preview includes a copy of the viewer. Consider the viewer's GPL terms when distributing that code.

## Contributing and protecting private work

Use original or appropriately licensed examples cleared for publication. Keep private work outside this repository. For local experiments, use `projects/` and `outputs/`. HTML previews can contain a full script, review notes, and embedded images. The [ignore rules](.gitignore) exclude common exports, archives, local credentials, and personal data. Only the three bundled JSON boards and the HTML template have explicit exceptions for those formats. Review any new public example before adding a narrow exception. Keep the root `.env.example` free of real values.

From a Git clone, inspect the index before committing.

```sh
git diff --cached --stat
python3 scripts/check_privacy.py
git diff --cached
```

The Python check reads the staged ignore rules and indexed blobs, including unchanged files. It reports excluded paths and common credential patterns without printing matched lines. Exit codes are 0 for no findings, 1 for findings, and 2 for a failed check. No network access is needed.

The optional hook now runs `python3 scripts/check_privacy.py --identity` and requires GitHub noreply addresses for both author and committer. Follow the [setup and release checklist](SECURITY.md) before enabling the hook. For new public files, update the reviewed `release-files.txt` manifest.

Ignore rules only affect untracked files. The check cannot identify every private detail, decode archives, inspect past commits, or prevent direct uploads. Review the diff locally. If a real credential was exposed, revoke or rotate it immediately and check previous revisions and published copies.
