# Pose library brief

**Creator rule (14 Dec 2026):** never reuse the same picture of a character. Expression, stance and gaze direction change with the words. Wild expressions are welcome when the joke wants them.

The post renderer ([post_art.py](../codes/post_art.py)) reads each line and caption, picks an expression ("?" → confused, "finally" → melting, Chaos → panicked, Dry → deadpan…) and uses a matching pose from the library. It turns the character to face the text and avoids any look used in that character's last 8 appearances. Until a character has poses, it varies the approved poster with five layouts, four crops and mirroring. That is better than one circle, but still the same drawing, so the library is the real fix.

## File rules

- Folder: `02_Characters/<Name>/poses/`
- Name: `<expression>_R.png`, with the character looking toward **R** (viewer's right). The renderer mirrors it when it needs the character looking left. Add `_2`, `_3` for alternate takes, e.g. `panicked_R_2.png`.
- Expressions (exact words): `smug shocked panicked deadpan side_eye laughing crying cringe scheming sleepy proud confused delighted wistful facepalm furious melting soft_smile`
- Image: transparent PNG, at least 1024 × 1024. Character only: no background, no text, no logo, no speech bubbles. Full body or knees-up, with a little margin on every side.
- Look: identical to the approved art (`02_Characters/<Name>/Original_<Name>.png`): same colours, thick chocolate outlines, markings and outfit (Frankie's olive hoodie, Pablo's red scarf, Leo's crown doodle).

## Prompt for ChatGPT (attach the character's Original_ PNG every time)

> Using the attached character exactly as drawn (same species, colours, thick chocolate outlines, markings, outfit and art style), draw **[NAME]** in a new pose: **[POSE]**. Expression: **[EXPRESSION]**, exaggerated and readable at phone size. The character is turned three-quarters toward the viewer's right and looking right. Full body, centred, transparent background, no text, no props unless listed, no logo. 1024 × 1024 PNG.

Save it as `[expression]_R.png` in that character's `poses` folder. Twelve per character covers the account well. Add more over time.

## Shot list (12 each)

| Character | Expression → pose |
| --- | --- |
| **Leo** | smug: arms crossed, chin up, crown tilted · proud: fist on hip, chest out · shocked: mane puffed out, jaw dropped · furious: mane flared, teeth bared · facepalm: paw dragged down his face · side_eye: slow sideways glare · deadpan: flat stare, arms folded · laughing: head thrown back · confused: one brow up, scratching his mane · scheming: fingertips together · melting: slumped down a chair · soft_smile: small secret smile |
| **Frankie** | panicked: hands on cheeks, eyes huge, sweat drops · cringe: shoulders to his ears, teeth clenched · shocked: eyes popping · confused: spiral eyes, finger on chin · wistful: staring out, cheek on hand · soft_smile: tiny shy smile · crying: tears streaming, clutching hoodie strings · laughing: snort laugh, hand over mouth · sleepy: hood up, half-lidded · delighted: arms up, strings bouncing · side_eye: suspicious glance · melting: sliding off a chair |
| **Rocky** | scheming: rubbing paws together · laughing: rolling on the floor · smug: finger guns, wink · panicked: caught holding a stolen snack · shocked: mask eyes wide · delighted: mid-jump · proud: thumbs up, chest out · cringe: grimace, one eye shut · confused: head tilt, ears askew · side_eye: shifty look over his shoulder · furious: tiny stomping tantrum · deadpan: unimpressed, paws in pockets |
| **Ginger** | deadpan: flat stare · side_eye: slow judgemental glance · furious: fur on end, tail puffed · facepalm: paw over eyes · smug: half-lidded smirk · sleepy: curled up, one eye open · shocked: ears back, fur spiked · laughing: rare laugh hidden behind a paw · cringe: ears flat, recoiling · melting: puddle on the window seat · soft_smile: secret smile while nobody looks · confused: one ear cocked |
| **Pablo** | confused: looking up, question marks over his head · wistful: gazing into the distance, scarf blowing · delighted: flippers up · sleepy: dozing on a book · shocked: beak open, scarf flying · soft_smile: gentle smile holding a mug · crying: single tear · deadpan: blank stare · laughing: wheezing · panicked: flapping · proud: holding up a book · side_eye: glance over the top of a book |
| **Coco** | sleepy: yawning, holding a pillow · melting: sprawled flat · delighted: hugging a sandwich · soft_smile: content, eyes closed · shocked: snack dropping out of his paws · crying: staring at an empty plate · laughing: belly laugh · smug: patting a full belly · confused: holding a fork, puzzled · deadpan: chewing slowly · proud: holding up a giant sandwich · panicked: searching an empty snack bag |

## Checks before saving

The silhouette and markings match the original. Paws and limbs are complete, with no extra fingers. The background is transparent with no stray shapes. The expression reads at the size of a phone thumbnail. If one fails, regenerate it rather than fixing it by hand.
