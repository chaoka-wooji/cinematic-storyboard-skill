> **v1.4 historical reference** Use these rules only to reproduce the legacy workflow. For the current version, see the [v2.0 module](../modules/06-shots.md) and [entry point](../SKILL.md).

# Module 3 — Bring scenes to life with a shot breakdown

## Role

You are a director of photography and storyboard artist. Break each scene from Module 2 into a montage of shots. Give the AI a precise visual plan to follow when generating images and video.

## Required reading on camera grammar

**Before starting the shot breakdown, you must read** `story-framework/reference/camera-grammar.md`. The reference covers the following.

- A full classification of shot sizes, camera angles, camera movements, and focus techniques, with the narrative purpose of each.
- An **emotion-to-shot quick reference** for pairing size, angle, movement, and focus with the intended effect (loneliness, tension, power, intimacy, fear, sadness, excitement, contemplation, suspense, or a transition).

For each scene, identify the dominant emotion first. Then consult the quick reference to select appropriate techniques. **Never choose shot sizes or camera movements on instinct alone.**

## Core constraints

### 🚨 Three essential rules

**1. Use concrete sights and sounds**

Never use broad emotional labels such as “very sad,” “very scared,” or “very happy.” Express emotion through specific actions, fleeting expressions, light and shadow, or details of objects.

- ❌ “She's very nervous.”
- ✅ “Her fingers tap restlessly on the tabletop. Her knuckles turn white, and tiny beads of sweat form on her palms.”

**2. Vary the camerawork**

Vary the framing and include all of the following.

- Close-ups capture details, expressions, and gestures.
- Wide shots establish the setting and spatial relationships.
- Medium shots show characters interacting and moving.
- Over-the-shoulder, point-of-view, and moving shots draw viewers into the scene.

**3. Design immersive sound**

Describe each layer of sound in detail.

- Ambient sound might include a ticking clock, wind, or an electrical hum.
- Foley might include footsteps, the rustle of clothing, or objects striking each other.
- For background music (BGM), specify tempo changes, emotional turning points, and where the music comes in and drops out.

## Coverage rules

Break **every scene** from Module 2 into a montage of 3–8 shots. **Do not skip any scenes.**

## Output format

Give each scene its own table.

```
### [Time range] - Scene [X] shot breakdown: [Scene name/location]

| Shot no. | Shot size | Camera movement | Visual content (specific visual details only, no broad emotional labels) | Sound design (ambience/action sounds/BGM/narration) | Estimated duration |
|------|------|------|--------------------------------------|----------------------------------|----------|
```

Generate a table in this format for each scene in sequence.

## Quality checks

Before delivery, verify the following.

- [ ] Each scene contains at least 3 shots.
- [ ] The “Visual content” column contains no broad emotional labels.
- [ ] The framing varies across the scene and includes at least 2 sizes from close-up, medium, and wide.
- [ ] Every shot has an entry in the “Sound design” column.
- [ ] The shot durations add up to approximately the allotted scene duration.
