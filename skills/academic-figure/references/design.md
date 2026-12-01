# Design

## Contents
1. What kind of figure · 2. Archetypes · 3. Draw this, not a box · 4. Text · 5. Colour · 6. Lines · 7. Space · 8. By field · 9. Looks amateur

## 1. What kind of figure
Figure 1 is the paper's pitch, not automatically its architecture diagram. Decide what would convince a reviewer:

| The contribution is | Figure 1 should be |
|---|---|
| a new module or mechanism | overview, with that module enlarged |
| an insight, or a failure of prior work | contrast: prior vs ours on the same input |
| a training or inference procedure | state-by-state transformation or loop |
| a new representation or matching | the object itself, large, with its parts named |
| a task, dataset or benchmark | concrete examples plus coverage structure |
| a theoretical result | geometry: sets, surfaces, distributions, partitions |

## 2. Archetypes
Match structure, never topic.

- **Visible pipeline.** 3 to 5 states of the *same object*, left to right, same footprint so the change is obvious. Widest space goes to the new step.
- **Central object.** A matrix, graph, memory, codebook or latent space dominates (45 to 60% of area); inputs and outputs orbit it.
- **Overview plus zoom.** Quiet standard pipeline on one side; dotted zoom lines (`zoom`) to an enlarged novel block. Draw the two at clearly different scale.
- **Contrast.** Two aligned rows or columns with identical layout; only the difference is coloured. Prior work in grey, ours in colour. Needs an honest label for each.
- **Dual stream.** Parallel lanes that meet at one operator. Make the meeting point the hero.
- **Loop.** Circular or rectangular cycle with explicit entry and exit. Only for real iteration.
- **Train / inference.** Two zones; shared parts in the same place and colour, joined by `tie`. Losses exist only in training.
- **Hierarchy / multiscale.** Stacked scales, sizes drawn proportional; skip links between equal sizes.
- **Time.** Horizontal time axis; frames, events and state aligned in columns.
- **Scene.** A 3D or spatial scene (cameras, rays, points, maps) with method steps attached to places in it.
- **Single-column anatomy.** 8 cm wide: one mechanism, at most about 8 objects.

Proportions: full-width figures 2.2:1 to 4:1; single-column 1:1 to 2:1. Keep height under about a third of the page.

## 3. Draw this, not a box
For every noun in the contract ask: would a person sketch this as a box with its name in it, or as the thing?

| Concept | Draw |
|---|---|
| image, video, scan | `photo`, `frames`, `film`, or the paper's real images |
| text, prompt, document | `bubble` with a real short example, `doc` with highlighted lines |
| tokens, patches, masking | `tokens`/`patches` with `mask=` and `hl=` |
| embedding, feature map, tensor | `vector`, `planes`, `tensor` |
| attention, similarity, kernel, adjacency | `matrix` (`causal`, `diag`, `block`) |
| low rank, factorisation, projection | matrices whose drawn shapes show the dimensions |
| sampling, uncertainty, shift, alignment | two `density` curves; change of shape is the story |
| diffusion, corruption, denoising | the same `photo` at `level=` 1, .6, .3, 0 |
| graph, message passing | `graph`, with neighbours recoloured |
| search, reasoning, planning | `tree` with a highlighted path; `grid` with a route |
| mixture of experts, routing, gating | `router` with active paths lit |
| optimisation | `contours` with a path |
| clustering, contrastive learning | `clusters` mixed to separated |
| pruning, sparsity, selection | the same object with faded or removed parts |
| memory, retrieval, replay | `database` + `lens` + highlighted `doc` |
| agent, tool, environment | `robot`, `codebox`, `lens`, `grid` |
| add / concat / multiply / gate | `op` node with $+$, $\|$, $\times$, $\sigma$ on the wire |
| frozen / trainable | `frozen` style or `lock`; `flame` |
| repeated N times | `stack`, with $\times N$ |
| standard block (ResNet, ViT, LLM) | one compact `enc`/`block`; do not expand it |

Before drawing, delete test: remove an element in your mind. If the message survives, leave it out.

## 4. Text
- Labels are names, 1 to 3 words, in the paper's own terms. No verbs explaining why; that is caption text.
- Aim under 60 words on the canvas. Over 90 fails.
- At most one multi-term equation, only if it *is* the contribution. Softmax, cross-entropy, KL, InfoNCE, updates: use the name.
- A symbol in the figure must match the symbol in the paper exactly.
- Real content examples (a question, a caption) may be longer; keep to two short lines.
- No title, no "Figure 1", no takeaway or results box, no metrics, no legend that direct labels could replace.

## 5. Colour
Choose a palette from the paper's subject, not by habit; not every ML paper is blue.

| Palette | Suits |
|---|---|
| `lagoon` teal | signals, audio, vision, physics |
| `orchid` violet | language, multimodal, generative |
| `ember` terracotta | agents, robotics, RL |
| `forest` green | biology, medicine, graphs, climate |
| `indigo` | geometry, 3D, systems, efficiency |
| `rose` magenta | attention, saliency, fairness, human-centred |
| `slate` near-mono | theory, optimisation, statistics |

Or derive from the paper's other figures with `\afsetpalette{A}{B}{C}{D}{H}` (hex). Roles: A main stream, B second stream, C warm counterpoint, D third, H hero. Use only those you need: two or three hues plus grey usually beat five.

Pale for grouping, mid tint for objects, full strength only for the hero. Text is dark on light, white on full. Never rely on red versus green, or on hue alone: also vary shape, position or dash. Pale zones are optional; use one only when the grouping means something.

## 6. Lines
- `flow` data, `main flow` the central path, `aux`/`grad` dashed for losses and gradients, `tie` dotted for sharing. Never one style for two meanings.
- Route horizontally and vertically (`-|`, `|-`). Curves only for loops and fan-out.
- Each arrow starts and ends on a named object. Leave 0.35 cm or more of visible shaft.
- No crossings; if one is unavoidable, break the lower line with a white gap (draw the upper line first with a wide white stroke).
- Long returns run on a rail outside the content.

## 7. Space
- One focal point: the hero has the most area, the strongest stroke, and the most air around it.
- Align by shared coordinates. Same kind, same size, same gap.
- Labels of siblings sit on one baseline.
- Gaps: 0.3 to 0.5 cm between objects, 0.5 to 0.8 between groups. Fill the bounding box; no dead corner larger than about 12% of the canvas.
- Crowded? Remove things. Empty? Enlarge the hero. Never shrink the text.

## 8. By field
- **LLM / agents:** concrete prompt and response, documents, a friendly character, loop.
- **Vision / 3D / video:** real or thumbnail images lead; cameras, rays, points; text minimal.
- **Generative / diffusion:** trajectory from noise to sample; conditioning enters from above or below.
- **Medical:** scans with overlays, anatomy; calm palette; keep orientation; never fabricate a finding.
- **Graphs / science:** the structure itself (molecule, mesh, network) as the main object.
- **RL / robotics:** state, action, reward cycle placed in an actual scene.
- **Theory:** geometry, one accent, no icons.
- **Systems / efficiency:** timelines, memory layouts, stacked hardware; lengths proportional.

## 9. Looks amateur
Rows of identical rounded boxes; every box a different colour; black outlines on default blue; drop shadows; gradients for decoration; clip-art unrelated to the method; emoji; mixed fonts; serif module names; equations pasted into boxes; 2D and 3D mixed without reason; arrows touching text; tiny grey captions inside boxes; a legend explaining arrow types nobody asked about.
