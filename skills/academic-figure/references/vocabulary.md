# Drawing vocabulary (acadfig.sty)

View `assets/gallery.png` for what each object looks like. Tested with Tectonic (XeTeX); uses only standard packages also available to pdfLaTeX and LuaLaTeX.

## Objects
`\path (x,y) pic (name) {object={options}};` places it **centred** on (x,y). Arrows attach to `name-box`. Sizes are cm.

| Object | Options (defaults) | Extra anchors |
|---|---|---|
| `tokens` | n=6 s=.22 dir=h\|v c= colors={afA,afB,..} hl={i,..} mask={i,..} | `name-i` |
| `vector` | n=6 s=.16 dir=v c seed | |
| `matrix` | rows=5 cols=5 s=.17 c seed kind=random\|faint\|diag\|causal\|lowrank\|block\|sparse hl={cell no. row-major} | |
| `tensor` | w=.4 h=1 d=.3 c | |
| `planes` | n=4 w=.42 h=.9 d=.16 c | |
| `stack` | n=3 w=1 h=.7 d=.08 c | `name-front` |
| `mlp` | layers={3,4,4,2} w h c (max 5 per layer) | `name-l-k` |
| `graph` | w=1.5 h=1.1 c cc hl mask (8 nodes) | `name-i` |
| `tree` | w=1.6 h=1.1 c cc hl (7 nodes, 1=root) | `name-i` |
| `router` | n=4 w h c hl={active} | `name-in`, `name-ei` |
| `grid` | rows=5 cols=5 s=.2 c hl mask (cell no.) | `name-row-col` |
| `photo` | w=1.1 h=.82 kind=landscape\|city\|object\|face\|scan\|scanseg\|depth\|seg\|blank level=0..1 (noise) seed | |
| `patches` | rows=3 cols=4 w h mask hl (overlay: same centre and w,h as the photo) | |
| `frames` | n=3 w=1 h=.72 d=.13 kind | |
| `film` | n=4 w=.7 h=.5 kind | `name-i` |
| `signal` | w=1.5 h=.5 c kind=wave\|sine\|noisy\|ecg | |
| `density` | w=1.3 h=.7 c kind=gauss\|bimodal\|skew\|flat\|narrow | |
| `clusters` | w=1.4 h=1.1 s=.05 kind=separated\|mixed seed | |
| `contours` `curve` `bars` | w h c; curve kind=down\|up\|cross; bars layers={.4,.7,..} hl | |
| `points` `camera` `mesh` | w h c; points n s cc | |
| `doc` | w=.66 h=.84 n=6 hl={lines} c cc | |
| `codebox` `robot` `user` `database` `gear` `lens` `bulb` `clock` | w h c | |
| `lock` `flame` `snow` `tick` `cross` | w c | |

`c` is the main colour, `cc` the contrast colour. Any xcolor expression works: `c=afA`, `c=afB!70`.

## Node styles
`block` `solid block` `data`(square corners) `frozen` `hero` `enc`(narrows right) `dec`(widens right) `store`(cylinder) `op` `loss` `bubble` `pill` `badge` `lab` `sub` `tit` `panel` `zone` `zone dashed` `halo`(white behind text on a line). Colour them with `hue=afB`.

```latex
\node[enc,hue=afB,minimum width=1.2cm,minimum height=1.3cm] (E) at (3,2) {Image\\encoder};
\begin{pgfonlayer}{background}
  \node[zone,hue=afA,fit={(0.1,0.1)(6,4)},inner sep=0pt] {};
\end{pgfonlayer}
```
For `enc`/`dec`, `minimum width` is the height of the tall side and `minimum height` the length along the flow (the shape is rotated).

## Arrows
`flow` `main flow` `aux` `grad` `tie` `zoom` `wire` (no head) `brace`. Example: `\draw[flow] (E)--(tok-box);  \draw[grad] (a.north)|-(L.west);`

## Traps
- Pics ignore `right=of`. Give coordinates; compute neighbours with `(name-box.east)` and `calc`.
- For a straight arrow between objects of different height use one shared y: `(a-box.east |- 0,\y) -- (b.west |- 0,\y)`.
- Tint percentages are 0 to 100. To darken use `afA!80!black`, never `afA!140`.
- Commas in an option list need braces: `hl={1,4}`.
- A nested pic inside your own pic needs its own name, or it overwrites `-box`.
- Do not define a pic named `code`, `setup`, or any TikZ key under `pics/`; TeX loops until memory runs out.
- `fit` takes coordinates in one brace group: `fit={(0,0)(3,2)}`; add `inner sep=0pt` for exact size.
- No `rounded corners` problem on straight `--` segments; but corners need segments longer than 3pt.
- White text is only readable on `solid block`.
- Use ASCII in labels, maths for symbols: `$\times$`, `--`, not Unicode characters.
- `\boldsymbol`/`\bm` for bold maths; keep the paper's macros by copying the definitions needed.
- A crossing: draw the upper line twice, first `line width=3pt, white`, then the real one.
- Custom object template:
```latex
\tikzset{myobj/.pic={\node[minimum width=1cm,minimum height=.8cm] (-box) {};
  \draw[draw=afA!78!black,fill=afA!30,line width=.5pt] (-.5,-.4) -- (.5,-.4) -- (0,.4) -- cycle;}}
```
