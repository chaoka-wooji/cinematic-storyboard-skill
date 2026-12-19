---
name: storyboard-director
license: GPL-3.0-only
description: Plan cinematic storyboards, shot lists, transitions, audiovisual pacing, animatics, and shot-specific image and video prompts for narrative shorts and features, animation, commercials, brand films, motion graphics, music videos, and documentaries. Use for shot revisions, project handoffs, setups and payoffs, character state, and continuity checks. Exclude standalone stills and general writing.
---

# Storyboard Director · v2.3.0

Respond in the user's language. Prioritize material a crew can shoot and an editor can cut. Respect the specified runtime, aspect ratio, brand guidelines, and approved decisions. Resolve paths relative to this file. Load only the modules the task calls for.

## Choose a workflow

- **A · Direct delivery (default).** Compare directions internally, then give the recommendation and requested work. For a full production package, complete M01–09 and supply both kinds of prompt for each shot. For a storyboard alone, finish at M07 and validate.
- **B · Step-by-step approval.** Complete one required module at a time. Show the options and pending decisions, then wait for approval. Address feedback in the current module first. Deliver as soon as the last requested step is complete.
- **C · Creative exploration.** Run M01–02. Offer three distinct directions, their trade-offs, and a recommendation, then stop. Honor a different number if specified.
- **D · Targeted work.** For an existing board, specific shots, a continuation, or a single deliverable, read the project state and go straight to the relevant module. Preserve locked decisions. Do not require the user to select a mode again.

## Workflow

| Step | Read as needed | What to verify |
|---|---|---|
| M01 | [Brief](modules/01-brief.md) · [Profiles](modes/profiles.md) | Objective, constraints, assumptions, primary format |
| M02 | [Creative direction](modules/02-direction.md) | Premise, visual motif, opening, payoff |
| M03 | [Story arc](modules/03-arc.md) · [Structure](knowledge/narrative.md) | Timed sections and emotional turns |
| M04 | [Art direction](modules/04-art.md) · [Visual references](knowledge/art.md) | Visual rules and assets established before shot design |
| M05 | [Scenes and rhythm](modules/05-rhythm.md) · [Sound](knowledge/sound.md) | Staging, pacing, and sound cues for cuts |
| M06 | [Shot design](modules/06-shots.md) · [Cinematography](story-framework/reference/camera-grammar.md) or [Motion design](knowledge/motion.md) | IDs, opening and closing states, action, sound, and timecodes |
| M07 | [Continuity](modules/07-continuity.md) · [Editing](knowledge/editing.md) | An explicit transition for each adjacent pair |
| M08 | [Keyframes](modules/08-images.md) · [Tool adaptation](adapters/generation.md) | Self-contained image prompts |
| M09 | [Video direction](modules/09-video.md) · [Tool adaptation](adapters/generation.md) | Motion and sound instructions for each shot |

## Multi-scene stories, features, and revisions

For changes across scenes, story threads, or long-form previews, read the [continuity fields](schemas/continuity.md) and [two-scene example](examples/key/board.json). Add only relevant fields to an existing project.

1. In M03, track what each character knows and what each scene sets up. In M04, separate stable traits from appearance, props, memory, and relationships.
2. In M05, set a target range for shot length in each scene. In M06, time the dialogue and explain deliberate long takes. Review suggested cuts before splitting shots.
3. In M07, match setups to payoffs and state changes to subsequent appearances. Identify deliberately open questions. Use `--report review.json` for scene statistics and changes by shot. Fix structural errors first, then review individual pacing flags.
4. Use text and the timeline to navigate, check dialogue, and review continuity. Pass `--frames` only to embed available local assets. For a storyboard alone, set `coverage` to `board` and skip M08–09. No images are required.

## Delivery and handoff

Use the [delivery template](templates/delivery.md). In a writable environment, create [project JSON](schemas/board.md) for full packages, previews, and projects that will resume later. See the [complete example](examples/pulse/board.json). Keep user projects in their own workspace outside the skill directory. Do not place private briefs, profiles, research, credentials, or client exports in public examples. When preparing a public sample, use fictional or explicitly cleared material. Keep ordinary HTML, project JSON, review data and production exports internal. In chat alone, supply tables and a brief handoff. For long projects, work in scene batches. Report the current and cumulative shot IDs, the number remaining, and the next step. Label excerpts clearly.

- For external review, confirm which shots may be shared. Use `--share --share-shots S01,S03 --html client.html` with the approved IDs and a new filename. Omit the selection only when every shot is cleared. Include `--share-dialogue` and `--frames` only with explicit clearance. If filtering fails, revise the source copy or omit the affected material. Never substitute the internal export. Inspect the final file, including text, IDs, and visible image content. See [sharing limits](SECURITY.md).
- Check facts, creative assumptions, and asset sources. Verify timing, shot IDs, references, state changes, adjacent cuts, sound sync, and prompt coverage. When JSON is available, run `python3 scripts/board.py project.json` from this directory with absolute project paths. Add `--html preview.html` for a preview and `--csv shots.csv` for a table. If you cannot run the checks, state what you verified manually.
- Do a separate director's review. Explain why one specific cut works, what could go wrong, and how to recut it. Fix issues and check again. Report only files actually created and checks actually run. Distinguish instructions from rendered assets.
- Preserve stable IDs and unaffected content. Start with the shots immediately before and after the edit and any shared assets. Follow actual dependencies when updating timecodes, transitions, and prompts. Identify locked decisions that conflict with the request. Recalculate only affected material, retain the original version, and record approvals, open reviews, and next steps in the [handoff](templates/delivery.md).
