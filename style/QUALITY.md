# Art quality standards (sculpted storybook kit)

The bar is fixed: improve the asset until it meets these, never lower them to fit what was made.
A render that runs is not proof of quality: look at it, compare it with the references, list what differs.

## The look in one line
Handcrafted, stylized miniature architecture with sculpted geometry, slightly exaggerated proportions and soft, organic imperfections. Storybook, not childish. Not generic low poly, voxel, plastic toy or photoreal.

## Shape first
The charm comes from geometry, not textures. Judge every asset as a plain grey clay render first.

## Geometry checklist (every asset)
- [ ] Softly rounded and bevelled edges (no hard box corners on wood or stone)
- [ ] Subtly irregular silhouettes; controlled asymmetry, no perfect mathematical symmetry unless the building needs it
- [ ] Exaggerated but believable proportions: oversized roofs, chunky beams, thick walls
- [ ] Gentle curves in roofs, beams and ridges; rooflines not ruler-straight
- [ ] Shingles, stones, boards and beams modeled one by one (not painted on)
- [ ] Windows and doors deeply recessed, with layered frames
- [ ] Clear primary, secondary and tertiary shapes (mass, then parts, then small details)
- [ ] Visible structural thickness; overlaps that make sense (a shingle over the one below)
- [ ] Built like in real life: nothing floats, nothing pokes through (scenes/build_check.py says 0; scenes/eave_check.py corners clean)
- [ ] Strong silhouette at the game camera distance (low, behind the villager) and from above
- [ ] Controlled variation: no two shingles or stones identical, but the same family

## Avoid / aim for
| Avoid | Aim for |
| --- | --- |
| Perfect rectangular blocks | Slightly irregular sculpted shapes |
| Straight rooflines | Gently curved or uneven rooflines |
| Flat wall details | Dimensional details |
| Sharp corners | Soft bevelled edges |
| Identical repeats | Handcrafted variation |
| Realistic proportions | Deliberately exaggerated proportions |
| Excess decoration | Purposeful, believable details |
| Generic low poly | Rich stylized miniature |

## Then colour and texture
Only after the shape is approved: painted look with a bit of dirt (STYLE.md, Storybook v4 direction).

## Budgets (the game runs on phones)
- Reuse one part many times (one shingle mesh, many copies) wherever possible.
- Keep a building's exported file under about 2 MB; say so when a design needs more.
