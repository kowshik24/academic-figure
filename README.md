# academic-figure

An agent skill that turns a paper draft into a publication-quality, editable **Figure 1 in LaTeX/TikZ**, sized for NeurIPS, ICML, ICLR, AAAI, IJCAI, ACL, EMNLP, NAACL, CVPR, ICCV, ECCV, WACV, MICCAI and similar venues.

You type one prompt:

> Here is my draft paper. I want you to generate the figure 1 for this paper and make the figure in LaTeX.

![Example: Figure 1 drawn for Mixture-of-Depths](skills/academic-figure/examples/contrast_mod.png)

## 1. Requirements

| Need | macOS | Linux | Windows |
|---|---|---|---|
| TeX engine (any one) | `brew install tectonic` | TeX Live, or [Tectonic](https://tectonic-typesetting.github.io) | MiKTeX, TeX Live, or Tectonic |
| Python 3.9+ with PyMuPDF | `python3 -m pip install pymupdf` | same | `py -m pip install pymupdf` |

No API key. The skill's scripts make no network requests of their own; your TeX engine may download packages, and your assistant sends the draft to its own model as usual.

## 2. Install

### Option A: one command

Needs Node.js 22.20 or later. Run it from this folder:

```bash
npx skills add . --skill academic-figure -g -a claude-code   # Claude Code
npx skills add . --skill academic-figure -g -a codex         # Codex
npx skills add . --skill academic-figure -g -a cursor        # Cursor
npx skills add . --skill academic-figure -g -a gemini-cli    # Gemini CLI
npx skills add . --skill academic-figure -g -a github-copilot
npx skills add . --skill academic-figure -g -a opencode
```

`-g` installs for all your projects; leave it out to install into the current project only. Without cloning, replace `.` with `kowshik24/academic-figure` (after the repository is pushed).

### Option B: copy the folder

Copy `skills/academic-figure` (the whole folder, not only `SKILL.md`) into your assistant's skills folder:

| Assistant | All projects | One project |
|---|---|---|
| Claude Code | `~/.claude/skills/` | `.claude/skills/` |
| Codex | `~/.agents/skills/` | `.agents/skills/` |
| Cursor | `~/.cursor/skills/` | `.agents/skills/` |
| Gemini CLI | `~/.gemini/skills/` | `.agents/skills/` |
| GitHub Copilot | `~/.copilot/skills/` | `.agents/skills/` |
| OpenCode | `~/.config/opencode/skills/` | `.agents/skills/` |
| Cline | `~/.agents/skills/` | `.agents/skills/` |
| Windsurf | `~/.codeium/windsurf/skills/` | `.windsurf/skills/` |
| Antigravity | `~/.gemini/config/skills/` | `.agents/skills/` |

```bash
mkdir -p ~/.claude/skills && cp -r skills/academic-figure ~/.claude/skills/   # example: Claude Code
```

Folders are from the [`skills` CLI agent table](https://github.com/vercel-labs/skills/blob/main/docs/agents.md), checked December 2026.

### Check it

Start a new session and ask: *"Which skills do you have? Is academic-figure one of them?"*

## 3. Use

Open your assistant in the folder that holds your paper:

| Assistant | What to type |
|---|---|
| Claude Code | `/academic-figure here is my draft: main.tex`, or the plain prompt above |
| Codex | `$academic-figure here is my draft: main.tex`, or the plain prompt |
| Cursor, Gemini CLI, Copilot, OpenCode, Cline, Windsurf, Antigravity | *Use the academic-figure skill. Here is my draft paper: main.tex. Generate figure 1 in LaTeX.* |
| Any assistant without skills | *Read skills/academic-figure/SKILL.md and follow it. Here is my draft paper: main.tex.* |

The draft can be `.tex` (best: the real page width is measured), PDF, Word, Markdown or pasted text. The assistant must be able to run commands and view images, otherwise it cannot check its own drawing.

Tested so far (December 2026, macOS):

| Assistant | Install | Real run |
|---|---|---|
| Claude Code | yes | yes, several papers |
| Codex | yes | yes, one short draft; lint passes, assumptions flagged; Tectonic needs its local cache inside the sandbox, see Troubleshooting |
| Cursor, Gemini CLI, Copilot, OpenCode, Cline, Windsurf, Antigravity | yes | not yet |

Useful additions to the prompt: *"for CVPR"*, *"single column"*, *"use these brand colours"*, *"focus on the routing module"*. Then refine in plain words: *"make the encoder smaller"*, *"less text"*.

## 4. What you get

In `figures/` next to your paper:

| File | Use |
|---|---|
| `figure1.tex`, `acadfig.sty` | editable source; compiles by itself |
| `figure1.pdf` | vector figure for the paper |
| `figure1.png` | 1200 dpi raster copy, for slides, posters or venues that ask for PNG (the PDF is vector; use it in the paper) |
| `figure1-include.tex` | figure environment with caption and label |

Add `\input{figures/figure1-include}` where the figure belongs. On Overleaf, upload the `figures/` folder and keep the default pdfLaTeX compiler. Tested with pdfLaTeX, LuaLaTeX and XeLaTeX (TeX Live 2026) and Tectonic.

## 5. Troubleshooting

| Problem | Fix |
|---|---|
| Skill does not start | name it explicitly (section 3); restart the session after installing |
| Another figure skill starts instead | name this one, or disable the other |
| `No TeX engine found` | install Tectonic or TeX Live |
| `PyMuPDF is missing` | `python3 -m pip install pymupdf` |
| Tectonic crashes in Codex (`event loop thread panicked` or `Attempted to create a NULL object`) | Codex's macOS sandbox blocks Tectonic's network code. `figtool.py` now retries from Tectonic's local cache, which works once Tectonic has downloaded the packages outside the sandbox (run any build there once). Otherwise let Codex run the build outside the sandbox |
| `probe failed` while measuring | harmless; the size comes from `references/venues.md` |

## 6. How it works

Read draft → measure template → write a figure contract → pick one of three concepts → draw with a library of scientific objects ([gallery](skills/academic-figure/assets/gallery.png)) → compile → check the PDF (font size, overlaps, struck or clipped text, width) → look at the render and fix → deliver.

## 7. Credits

Written from scratch; no code, images or text copied from these projects.

| Project | Idea adopted |
|---|---|
| PaperBanana / PaperVizAgent (Google) | plan, style, draw, critique loop; faithfulness-first veto rubric; match references by structure |
| AutoIllustrate (Sakana AI) | one-equation budget; labels are names; palette from subject; visual primitive before formula |
| thesis-figure-skill | figure contract; geometric lint on the compiled PDF; print-size font floor |
| academic-diagram-skill | meaning-bearing stacks and tokens; trace every line; must look at the render |
| auto-figures | layout pattern catalogue |
| academic-diagrams | archetype matching |
| paper-figure-skill, ai-research-skills | venue-exact sizing |
