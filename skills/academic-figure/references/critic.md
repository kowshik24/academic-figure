# Critic

Look at the rendered PNG as a tired reviewer who has not read the paper. Order matters: a pretty figure that is wrong is worthless.

## Vetoes (any one fails the figure)
- **Invented:** a module, arrow, number, symbol or result that is not in the draft.
- **Contradicts:** reversed direction, skipped required step, training-only part shown at inference, shared shown as separate.
- **Standard shown as new:** the hero colour on something the paper did not contribute, or the real contribution not marked.
- **Garbled:** wrong notation, broken maths, misspelling, label unrelated to its object, example that is factually wrong (e.g. an image labelled as something else).
- **Illegible:** any word under 6.5 pt at print size; text on text; line through text; clipping.
- **Box-ified prose:** the figure is the method section's headings with arrows.

## Five-second test
Cover the caption. Can you say (1) what goes in, (2) what is done differently, (3) what comes out? If (2) is not the first thing the eye lands on, enlarge it and quieten the rest.

## Text-removal test
Imagine every label gone. Is there still a story in the shapes? If not, replace boxes with objects (design.md section 3).

## Arrow trace
Put a finger on each arrow. Source right? Target right? Touches both objects? Direction right? Passes through anything? Does its style mean what it means elsewhere? Any object with no arrow in or out that should have one?

## Finish
- Siblings same size, spacing equal, baselines shared, main axis straight.
- Visual weight balanced; no lonely corner, no cramped corner.
- Arrow shafts visible; heads clear of borders.
- Labels clearly belong to one object, with consistent placement.
- Colours: same thing same colour; under six hues; hero unique. In the `-cvd` image the distinctions survive.
- In the `-context` image labels read about as easily as the caption.

## Repairs
| Symptom | Do |
|---|---|
| looks like a flowchart | replace the two or three most important boxes by drawn objects |
| nothing stands out | hero 2x area; grey out standard parts; drop a hue |
| crowded | cut a stage, merge standard modules, move text to the caption; only then add height |
| empty side | enlarge hero, or narrow the canvas to single column |
| long arrows everywhere | reorder objects along the flow; wrap into two rows |
| arrows cross | swap the two streams, or move the shared object between them |
| label does not fit | shorten; put it under the object; never reduce the font |
| too many colours | one hue per stream, not per module |
| dull | real content in inputs and outputs (image, sentence, graph), stronger state change |
