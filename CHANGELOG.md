# Release notes

## v2.3.1

- Use `SKILL.md` as the sole entry point. The five earlier skill files remain available in the v2.3.0 tag.
- Exclude six historical v1.4 module references from the installable ZIP. Keep the current nine modules, camera and art references, examples, tests, viewer and privacy checks.
- Install the `storyboard-director-v2.3.1.zip` asset in a fresh folder to avoid leftover files. The latest stable release is the only maintained version. Older tags, downloads and license notices remain available.

## v2.3.0

- Extend ignore rules and staged checks for personal data, client files, credentials, local paths and signed links. The optional pre-commit hook now checks both Git identities for GitHub noreply addresses.
- Export a reduced client preview with `--share --html client.html`. Select shots with `--share-shots` and opt in to dialogue separately. Shared frames require Pillow and are rebuilt without source metadata. Review visible text and images before sending.
- Verify pushes and pull requests, build the installable ZIP from an explicit file list and provide a SHA-256 checksum. See SECURITY.md for setup and limitations.
- The license remains GPL-3.0-only. Existing releases and commit history are unchanged.

## v2.2.0

### License change

Starting with v2.2.0, Storyboard Director is distributed under the GNU General Public License version 3 only (GPL-3.0-only). The v1.4.0 and v2.1.0 releases retain their original MIT terms. See LICENSE for the full GPL text and NOTICE for the historical MIT notice.

### Privacy protections

- Exclude local projects, personal knowledge, user profiles, private research, credentials, and common export formats at the repository level.
- Keep the bundled JSON boards and HTML viewer template available through explicit exceptions.
- Run `python3 scripts/check_privacy.py` to review the Git index for excluded paths and common credential patterns. Findings show paths and categories without printing matching lines.
- An optional pre-commit hook runs the same check locally. See the README for setup. Existing hooks and repository settings are unchanged.

The check is a safeguard against accidental publication. Review staged changes before sharing. It does not scan Git history or detect every secret.

## v2.1.0

Storyboard Director now supports scene-by-scene pacing and continuity review for long-form projects. The skill, examples, reference tables, archived instructions, CLI, and offline viewer are available in English. The skill still responds in the user's language.

### Highlights

- Plan a storyboard in nine steps, from brief and creative direction through shot design, continuity, keyframes, and video instructions.
- Review suggested cuts at action beats and speaker changes while preserving dialogue and intentional long takes.
- Trace setups, clues, payoffs, character knowledge, wardrobe, props, and relationships across scenes.
- Search and navigate the offline viewer, follow timed dialogue, adjust playback speed, and export review marks. Existing review labels remain readable.
- Validate projects and export HTML, CSV, continuity reports, and keyframe plans with Python 3.9+ and the standard library.

### Getting started

Download the source archive and place the complete folder under `storyboard-director` in your host's skills directory. See the README for migration from v1.4 and try `examples/key/board.json` for a continuity exercise. No image generation service is required.

This release used the MIT license.

## v1.4.0

[Original release](https://github.com/chaoka-wooji/cinematic-storyboard-skill/releases/tag/v1.4.0)

The six-module workflow covered the macro timeline, scene sequence, individual shots, a visual bible for characters, settings and props, text-to-image prompts, and image-to-video motion sequences. Users could request one complete pass or approve each module separately.

The release included `SKILL.md`, `story-framework/`, `visual-design/`, `ai-generation/`, `examples/`, and `versions/`.
