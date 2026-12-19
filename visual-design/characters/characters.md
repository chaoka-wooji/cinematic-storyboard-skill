# Human character card template

## Scope

Use this template for all human characters, regardless of gender or age. If a character changes clothing or appearance, divide the relevant attribute into time segments and indicate when each change occurs.

## Output format

```
### Character card: {Character name}

| Attribute | Design |
|------|------|
| Name/age | [e.g., Xiao Lin, age 13] |
| Height/build | [e.g., 155 cm tall, slender, with long limbs and shoulders about 35 cm across] |
| Hairstyle/color | [e.g., Black hair reaching the shoulder blades, worn in a high ponytail. Wispy bangs skim the eyebrows, with loose strands about 3 cm long at the temples.] |
| Face shape | [e.g., Oval face with a soft jawline, slightly prominent jaw muscles, and a full forehead] |
| Eyebrows | [e.g., Natural dark brown brows with a gentle arch and neatly defined tails] |
| Eyes | [e.g., Almond-shaped, with pointed inner corners and rounded outer corners. The irises are dark brown, almost black, with a sliver of white visible beneath them.] |
| Nose | [e.g., Straight bridge, small tip, and narrow nostrils] |
| Lips | [e.g., Pale pink, with a thin upper lip and a slightly fuller lower lip. The lips part by about 0.5 cm at rest.] |
| Skin tone | [e.g., Naturally fair skin tanned to a warm golden brown, with faint sunspots across the bridge of the nose and cheekbones] |
| Distinctive marks | [e.g., Small black mole on the left wrist and an old scar about 2 cm long on the outside of the left knee] |
| Clothing (time segment 1) | [e.g., White sleeveless tennis dress with a round neckline, gathered waist, and A-line skirt about 40 cm long. The quick-drying polyester is slightly translucent, with the lining visible underneath.] |
| Clothing (time segment 2) | [If changed, e.g., Same dress, now with large, spreading sweat patches across the chest and underarms that leave the fabric semitransparent.] |
| Clothing (time segment 3) | [e.g., A clean, pale blue version of the same tennis dress with no sweat marks] |
| Shoes/socks | [e.g., Blue ASICS tennis shoes with white accents and short white athletic socks that end about 5 cm above the ankle] |
| Accessories | [e.g., Black fitness band on the left wrist, no jewelry on the right hand. Optional items include glasses, hats, scarves, and gloves.] |
| Core palette | [e.g., White + blue + warm tan skin for a bright, fresh look] |
| Shot appearances | [e.g., Shots 1–17, 21–24, 28–30, 34–54] |
```

## Instructions

- **Face shape, eyebrows, eyes, nose, and lips** must be precise enough to keep the character recognizable in image-to-video generation. Module 5 (text-to-image) and Module 6 (image-to-video) both use these features to maintain identity across shots.
- **List clothing by time segment.** If the story spans multiple periods, such as Day 1 and Day 2, use a separate row for each.
- **Distinctive marks** such as moles, scars, birthmarks, and tattoos help the AI recognize the character.
- **Core palette** summarizes the character's dominant colors to keep them consistent across shots.
