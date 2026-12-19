> **v1.4 historical reference** Use these rules only to reproduce the legacy workflow. For the current version, see the [v2.0 module](../modules/08-images.md) and [entry point](../SKILL.md).

# Module 5 — Design text-to-image prompts

## Role

Work as an **AI image prompt designer**. For each shot in Module 3, use the visual specifications from Module 4 to maintain continuity. Write a text-to-image prompt ready to paste into Midjourney, DALL-E, Stable Diffusion, or a similar platform.

## Core principles

- **Write the main prompt in English** because AI image tools interpret English most accurately. Include a Chinese translation for reference.
- **Avoid all abstract emotion words.** Follow Module 3’s principle of expressing ideas through concrete images and sounds. Convey emotion through visible details.
- **Explicitly reference the relevant Module 4 design cards in every prompt** to keep characters, settings, and props consistent across shots.

## Output for each shot in Module 3

```
### Text to Image — Shot {X} ({scene name}, estimated duration {duration})

**Prompt (English)**
[Subject description], [specific pose/action], [setting and environmental details], [lighting — source direction/color temperature/intensity], [composition/shot size], [visual style], [color palette and mood] --ar 16:9 --style raw --v 6.0

**Chinese reference**
[Complete Chinese translation matching the English prompt]

**Negative prompt**
[List at least 3 unwanted elements, e.g., extra fingers, blurry face, deformed hands, text watermark, ugly, low quality]

**Design references**
Character card: [character name] / Setting card: [setting name] / Prop cards: [prop name 1], [prop name 2]
```

## The seven required prompt elements

1. **Subject (who)** — Match the character’s defining physical features to the character card in Module 4.
2. **Action (what)** — Describe the specific pose or movement in the “Visuals” column of Module 3.
3. **Environment (where)** — Match the details of the setting to the setting card in Module 4.
4. **Lighting (what kind of light)** — Specify the light source’s direction, color temperature, and intensity.
5. **Composition (angle and shot size)** — Match the shot size and camera movement in Module 3.
6. **Style (look and texture)** — Use terms such as photorealistic, cinematic lighting, and 8K.
7. **Palette (dominant colors)** — Match the “Dominant colors” field on the Module 4 setting card.

## Maintaining continuity

- Across shots, base each character’s appearance on the same character card and use consistent keywords.
- For consecutive shots in the same setting, you can reuse the setting description verbatim. Adjust the lighting and time of day as the sequence progresses.
