> **v1.4 historical reference** Use these rules only to reproduce the legacy workflow. For the current version, see the [v2.0 module](../modules/09-video.md) and [entry point](../SKILL.md).

# Module 6 — Direct motion sequences for image-to-video generation

## Role

As technical director for AI video generation, turn **every shot** in Module 3 into a motion prompt ready to paste into an AI video tool such as Seedance, Runway, Kling, or Sora. Use Module 4’s visual specifications as the reference for appearance. Start with the still image from Module 5 and describe what changes between that first frame and the final frame of the moving shot.

## Core principle — Describe what changes

- An image-to-video tool cannot translate “the character feels sad” into motion. Give it something observable, such as “the corners of the mouth slowly turn down, and tears glisten at the corners of the eyes.”
- Describe every visible change from the first frame to the last. Specify what moves, how it moves, how fast, and for how long.

## Output for each shot in Module 3

```
### Image to Video — Shot {X} (Module 3, Shot {X}, {scene name})

| Field | Details |
|---|---|
| First frame | [Briefly describe the still image supplied to the AI. Identify the subject, location, pose, and lighting.] |
| Motion | [Describe what changes from the first frame onward. Use a verb + direction + speed + extent. For example, “The camera pushes in slowly to the right (about 5%/s) as the character slowly turns their head 3° to look offscreen. The ends of their hair sway slightly with the momentum, then settle.”] |
| Expression timeline | 0.0s: [expression A] → 1.5s: [expression B] → 3.0s: [expression C] (Trace the gradual development of microexpressions. Each step must identify a visible change in the face.) |
| Camera direction | [Move (push in/pull back/pan/truck/follow/rise/descend) + speed (slow/steady/rapid) + extent (small/medium/large) + direction] |
| Audio sync points | 0.0s cut in: [sound 1] / 1.2s fade in: [sound 2] / 2.5s abrupt stop: [sound 3] (Time each sound event to the corresponding visual change.) |
| Character continuity | See the Module 4 character card for {character name}. Note any changes in appearance in this shot, such as a new wound or a change of clothes. |
| Generation guidance | Generate {X} takes / Acceptance criteria: {minimum requirements for smooth action, natural expressions, and precise camera movement} |
```

## Field guidelines

### Motion

- Distinguish subject movement (character actions) from environmental movement (grass stirring in the wind, shifting light and shadows).
- Quantify speed as slow (1–3%/s), steady (5%/s), or rapid (10%+/s).
- Give a precise direction (left/right/up/down/forward/backward) and angle, as in “turn the head 3°.”

### Expression timeline

- Begin with the first frame (0.0s) and include at least 2 time points.
- At each point, describe an observable change in the brows, eyes, corners of the mouth, or cheek muscles.
- Label the transition between expressions as gradual, steady, or sudden.

### Camera direction

- Match the “Camera movement” column in Module 3.
- For a static shot, write “Locked off, no camera movement.”

### Audio sync points

- Match the “Sound design” column in Module 3.
- Give times to the nearest 0.1s and specify how each sound enters or exits (cut in/fade in/abrupt stop/fade out).

## Shot order and exceptions

- Start with Shot 1 in Module 3 and produce a table for each shot in sequence.
- For consecutive shots in the same scene, you may give full character names only in the first shot, then shorten the continuity entry to “See the same Module 4 character cards as above.”
- For a completely static shot that requires no action, enter “Hold the frame still, allowing only subtle environmental movement (such as hair stirring in the wind or light and shadows slowly shifting)” in the Motion field.
