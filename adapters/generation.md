# Adapting to generation tools

Write the core prompt without vendor parameters, then organize inputs for the available tool. Record the tool, verified capabilities, missing assets, and postproduction work. When the user specifies a platform, check its current interface or official documentation. Use plain text where capabilities are unknown. Never guess version numbers, seeds, weights, duration limits, or supported controls.

| Input | How to describe it | Fallback |
|---|---|---|
| Text | Subject, environment, ordered action, camera, final state, and constraints | Make keyframes first |
| One image | Name the first frame and emphasize motion and areas that remain fixed | Describe the composition in words |
| First and last images | Align proportions and identity at both ends and specify the path between them | Animate from one image and match the cut in post |
| Reference images | Assign a purpose and priority to each for identity, composition, or material | Repeat visible identifying traits |
| Multiple shots | Global constraints plus shot-specific descriptions and cuts | Generate separately and retain each outgoing frame as a reference |
| Video reference | Mark editable layers, movements to preserve, and time ranges | Extract permitted frames and work shot by shot |

In parameter-based interfaces such as Midjourney, put the verified aspect ratio parameter last. In natural-language image tools, use available size settings for aspect ratio and keep composition constraints in the prompt. Separate exclusions in diffusion workflows that offer a negative input. Where image-to-video tools lack audio or precise timing controls, put these requirements in edit notes. Keep exact text and logos on editable layers in post.
