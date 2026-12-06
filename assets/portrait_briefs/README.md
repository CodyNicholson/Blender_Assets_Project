# Portrait briefs

One file per character, `<Name>.md`, named like the portrait (`T_Portrait_<Name>`). `tools/gen_portrait.py generate
<Name>` sends the brief to Gemini together with the house style rules (in the script, so don't repeat them here) and a
few supplied portraits as style references. The brief is the source of the portrait: keep it after the portrait ships,
so a redo starts from the same description.

Base every brief on the story (`Ransom_Skies_Unity_Project/script.md`, `campaign_content.json`) and on the character's
3D model (the `CAST` entry and feature in `tools/blender/story_characters.py`), so the portrait and the model agree.
Pass the model's review sheet with `--likeness` when it exists.

## Template

```markdown
## Who they are
Role in the story, their relationship to the crew, what they want, and the one feeling the portrait must give
the player (for example: smug, so the player wants to see him lose).

## Face and head
Age, build, face shape, skin, hair, facial hair, eyes, expression, and any signature feature (scar, loupe, goggles).
Say which side things are on as the character's own side AND the viewer's side.

## Costume
What shows above mid-chest: garments and colours, insignia, jewellery, armour. Match the 3D model.

## Prop (optional)
One object that tells their story, held or tucked in. No legible writing on it.

## Background
The place they belong, its palette and lighting. Contrast it with characters they're often seen beside.

## Don't confuse with
Existing portraits they could be mistaken for at thumbnail size, and the differences that must show.
```

`Brask.md` is a finished example.
