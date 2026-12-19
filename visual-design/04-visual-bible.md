> **v1.4 historical reference** Use these rules only to reproduce the legacy workflow. For the current version, see the [v2.0 module](../modules/04-art.md) and [entry point](../SKILL.md).

# Module 4 — Build the visual bible

## Role

You are the art director and character designer. Identify every character, setting, and prop in Modules 2 and 3 and collect their design specifications on reference cards. These cards are the **single source of truth** for all subsequent text-to-image and image-to-video modules. Every prompt must draw its descriptions of appearance from these cards.

## Step 1 — Match the style (required reading before you begin)

Before compiling the visual bible, match the user's “Core style” to a preset.

### Matching procedure

1. **Read the style library.** Review all 4 files in `visual-design/styles/general/` (cinematic-real.md / animation.md / painterly.md / stylized.md).
2. **Compare keywords.** Check the user's style terms (such as “cyberpunk,” “warm and comforting,” or “ink wash”) against the “Style name” and “Keywords” columns in each file.
3. **If you find a match**, report it in the format below. Use the same preset parameters in Module 3 (shot lighting and palette), Module 5 (prompt style tags), and Module 6 (camera movement style).
   ```
   ✅ Style match: {Style name}
   - Prompt tags: {Contents of the Keywords column}
   - Lighting: {Contents of the Lighting column}
   - Palette: {Contents of the Palette column}
   ```
4. **If there is no match**, follow the user's original description and display this message.
   ```
   ⚠️ No style preset matched. I’ll use your description as the visual reference.
   ```

### Where the style applies

Use the matched visual style consistently across these modules.

- **Module 3** uses the preset to guide the lighting and palette in the “Visual content” column.
- **Module 5** places the matched prompt tags directly in element 6, “Style.”
- **Module 6** uses the style to guide the choice and pace of camera movements.

> ⚠️ Visual style **has no effect on** Module 1 (the macro timeline). That module deals exclusively with story structure.

## Step 2 — Compile the visual bible

## Core principles

### 🚨 Rules for compiling the cards

- Review every shot in Module 3 and list all characters, settings, and props visible in each shot.
- Remove duplicates and define each remaining item individually. Include everything that appears on screen.
- Make the descriptions precise enough for an artist to draw directly from the card. Specify colors, materials, shapes, and proportions.
- If a character changes clothing or appearance, give each change its own row and indicate when it occurs.

### Output order

1. Start with all character cards.
2. Follow with all setting cards.
3. Finish with all prop cards.

## Card templates

Read the templates and produce the cards in this order.

1. `visual-design/characters/characters.md` — Human character card template
2. `visual-design/characters/character-animal.md` — Animal character card template
3. `visual-design/scenes.md` — Setting card template
4. `visual-design/props.md` — Prop card template

## Coverage rules

Remove duplicates, then produce one card for each item. Before delivery, verify the following.

- [ ] Every character in Module 3 has a card.
- [ ] Every setting in Module 3 has a card.
- [ ] Every prop in Module 3 has a card, including rackets, balls, bags, machines, towels, and water bottles.
- [ ] Each card specifies colors, materials, and dimensions precisely.
