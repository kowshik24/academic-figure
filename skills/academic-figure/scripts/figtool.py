#!/usr/bin/env python3
"""figtool: measure / build+lint / context-preview for LaTeX paper figures.

  figtool.py env
  figtool.py measure paper/main.tex          # real \\textwidth, \\columnwidth, fonts of the draft
  figtool.py build figure1.tex --width 5.5in # compile, lint, render previews
  figtool.py context figure1.pdf --width 5.5in [--column 3.25in] [--caption "..."]

Needs a TeX engine (latexmk, pdflatex, lualatex, xelatex or tectonic) and PyMuPDF
(pip install pymupdf). Exit code of build: 0 pass, 1 warnings only, 2 hard errors.
"""
import argparse, os, re, shutil, subprocess, sys, tempfile
from pathlib import Path

try:
    import pymupdf
except ImportError:
    try:
        import fitz as pymupdf
    except ImportError:
        pymupdf = None

ENGINES = ["latexmk", "pdflatex", "lualatex", "xelatex", "tectonic"]
UNITS = {"in": 72.0, "cm": 28.3465, "mm": 2.83465, "pt": 72 / 72.27, "bp": 1.0}


def to_bp(s):
    m = re.fullmatch(r"\s*([\d.]+)\s*(in|cm|mm|pt|bp)\s*", s)
    if not m:
        sys.exit(f"bad length {s!r}; use e.g. 5.5in, 13.97cm, 397.5pt")
    return float(m[1]) * UNITS[m[2]]


def engine():
    for e in ENGINES:
        if shutil.which(e):
            return e
    sys.exit("No TeX engine found. Install Tectonic (single binary) or TeX Live.")


def compile_tex(tex, cwd, tolerant=False):
    """Compile tex (a filename) inside cwd. Returns (ok, log text)."""
    e, stem = engine(), Path(tex).stem
    if e == "latexmk":
        cmd = ["latexmk", "-pdf", "-interaction=nonstopmode", "-halt-on-error", tex]
    elif e == "tectonic":
        cmd = ["tectonic", "-X", "compile", "--untrusted", "--keep-logs", tex]
    else:
        cmd = [e, "-no-shell-escape", "-interaction=nonstopmode", "-halt-on-error", tex]
    if tolerant:  # the size probe only needs to reach \begin{document}
        cmd = [c for c in cmd if c != "-halt-on-error"]
        if e == "tectonic":
            cmd[3:3] = ["--print", "-Z", "continue-on-errors"]  # --print: the log file is not always kept
    pdf = Path(cwd) / f"{stem}.pdf"
    pdf.unlink(missing_ok=True)   # a stale PDF must never pass as a fresh build
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, errors="replace", timeout=300)
    if e == "tectonic" and r.returncode and "panicked" in r.stderr:
        bundle = tectonic_local_bundle()  # sandboxes (Codex) crash Tectonic's network code
        if bundle:
            print("note: Tectonic crashed reaching the network; rebuilding from its local cache", file=sys.stderr)
            r = subprocess.run(cmd[:3] + ["--bundle", str(bundle), "--only-cached"] + cmd[3:], cwd=cwd,
                               capture_output=True, text=True, errors="replace", timeout=300)
            shutil.rmtree(bundle, ignore_errors=True)
    logf = Path(cwd) / f"{stem}.log"
    log = (logf.read_text(errors="replace") if logf.exists() else "") + "\n" + r.stdout + r.stderr
    return r.returncode == 0 and pdf.exists(), log


def tectonic_local_bundle():
    """Wrap Tectonic's download cache as a bundle directory it can use offline, or None."""
    bases = [Path.home() / "Library/Caches/Tectonic",
             Path(os.environ.get("XDG_CACHE_HOME", Path.home() / ".cache")) / "Tectonic"]
    dirs = [d for b in bases for d in (b / "bundles/data").glob("*") if d.is_dir()]
    if not dirs:
        return None
    src = max(dirs, key=lambda d: d.stat().st_mtime)
    tmp = Path(tempfile.mkdtemp(prefix="af_bundle_"))
    for f in src.iterdir():
        (tmp / f.name).symlink_to(f)
    (tmp / "SHA256SUM").write_text(src.name + "\n")  # a directory bundle must name its digest
    return tmp


# ------------------------------------------------------------------ measure
def cmd_measure(a):
    src = Path(a.tex).resolve()
    text = src.read_text(errors="replace")
    if r"\begin{document}" not in text:
        sys.exit(r"not a main file (no \begin{document}); pass the root .tex")
    probe = (r"\makeatletter\typeout{AFM textwidth=\the\textwidth}\typeout{AFM columnwidth=\the\columnwidth}"
             r"\typeout{AFM columnsep=\the\columnsep}\typeout{AFM textheight=\the\textheight}"
             r"\typeout{AFM bodysize=\f@size pt}\typeout{AFM bodyfont=\f@family}\makeatother x\end{document}")
    head = text.split(r"\begin{document}", 1)
    if engine() in ("tectonic", "xelatex"):  # pdfTeX-only bits that do not affect page geometry
        head[0] = (r"\providecommand\pdfinfo[1]{}\providecommand\pdfglyphtounicode[2]{}"
                   r"\ifdefined\pdfgentounicode\else\newcount\pdfgentounicode\fi ") + re.sub(r"(?m)^[^%\n]*\\usepackage(\[[^\]]*\])?\{axessibility\}", "", head[0])
    with tempfile.TemporaryDirectory() as td:
        shutil.copytree(src.parent, td, dirs_exist_ok=True,
                        ignore=shutil.ignore_patterns(".git", "*.pdf.bak", "node_modules"))
        (Path(td) / "af_probe.tex").write_text(head[0] + r"\begin{document}" + probe)
        ok, log = compile_tex("af_probe.tex", td, tolerant=True)
    vals = dict(re.findall(r"AFM (\w+)=(\S+)", log))
    if not vals:
        print(log[-1500:])
        sys.exit("probe failed; use the table in references/venues.md")
    pts = {k: float(v[:-2]) for k, v in vals.items() if v.endswith("pt")}
    body = head[1]
    # ICML calls \twocolumn[...] in the body; two-column acmart formats do it inside \maketitle
    late = (re.search(r"^[^%\n]*\\twocolumn\s*\[", body, re.M)
            or re.search(r"^[^%\n]*\\documentclass\s*\[[^\]]*(sigconf|sigplan|sigchi|siggraph|acmtog|acmengage)[^\]]*\]\s*\{acmart\}", text, re.M))
    if pts["columnwidth"] >= pts["textwidth"] - 1 and late:
        pts["columnwidth"] = (pts["textwidth"] - pts["columnsep"]) / 2
    two = pts["columnwidth"] < pts["textwidth"] - 1
    print(f"layout     : {'two-column' if two else 'one-column'}")
    for k in ("textwidth", "columnwidth", "textheight"):
        print(f"{k:11}: {pts[k] / 72.27:.3f}in = {pts[k] / 28.4528:.2f}cm")
    fam = vals.get("bodyfont", "?")
    cm = fam.startswith(("cmr", "lmr"))
    print(f"body font  : {fam} {vals.get('bodysize')}  -> \\usepackage[{'cm' if cm else 'times'}]{{acadfig}}")
    print(f"float      : {'figure*' if two else 'figure'} at \\textwidth" + ("  (or figure at \\columnwidth)" if two else ""))


# --------------------------------------------------------------------- lint
def overlap(a, b):
    x = min(a.x1, b.x1) - max(a.x0, b.x0)
    y = min(a.y1, b.y1) - max(a.y0, b.y0)
    return (x, y) if x > 0 and y > 0 else (0, 0)


def seg_in_rect(p, q, r):
    """Length of segment p-q inside rect r (Liang-Barsky)."""
    dx, dy = q.x - p.x, q.y - p.y
    t0, t1 = 0.0, 1.0
    for d, lo, hi, o in ((dx, r.x0, r.x1, p.x), (dy, r.y0, r.y1, p.y)):
        if abs(d) < 1e-9:
            if o < lo or o > hi:
                return 0.0
        else:
            a, b = sorted(((lo - o) / d, (hi - o) / d))
            t0, t1 = max(t0, a), min(t1, b)
    return max(0.0, t1 - t0) * (dx * dx + dy * dy) ** 0.5


def is_math(font):
    return bool(re.search(r"math|cmmi|cmsy|cmex|msam|msbm|txmi|txsy|ntx|rsfs|eufm|bmi|stix|rtx|zplm", font, re.I))


def lint(pdf, width_bp):
    doc = pymupdf.open(pdf)
    hard, warn, info = [], [], []
    if doc.page_count != 1:
        hard.append(f"{doc.page_count} pages; a figure must be exactly one")
    page = doc[0]
    W, H = page.rect.width, page.rect.height
    info.append(f"size {W / 72:.3f}in x {H / 72:.3f}in  (aspect {W / H:.2f}:1)")
    if width_bp:
        r = W / width_bp
        if r > 1.003:
            hard.append(f"width {W / 72:.3f}in exceeds target {width_bp / 72:.3f}in: inclusion would shrink all text to {1 / r:.0%}. Re-lay out; do not scale.")
        elif r < 0.97:
            warn.append(f"width is only {r:.0%} of target; widen layout or include at natural size")

    spans = []
    for b in page.get_text("dict", flags=pymupdf.TEXTFLAGS_DICT & ~pymupdf.TEXT_MEDIABOX_CLIP)["blocks"]:
        for ln in b.get("lines", []):
            for s in ln["spans"]:
                if s["text"].strip():
                    rect = pymupdf.Rect(s["bbox"])
                    # shrink the font bbox to roughly the inked glyph box
                    if abs(ln["dir"][0]) > 0.9:
                        base = s["origin"][1]
                        rect = pymupdf.Rect(rect.x0, base - 0.70 * s["size"], rect.x1, base + 0.16 * s["size"])
                    spans.append((rect, s["text"].strip(), s["size"], s["font"], id(ln)))
    words = [w for _, t, _, f, _ in spans if not is_math(f) for w in re.findall(r"[A-Za-z]{2,}", t)]
    info.append(f"{len(words)} words, {len(spans)} text spans, fonts: {sorted({f.split('+')[-1] for *_, f, _ in spans})}")
    if len(words) > 90:
        warn.append(f"{len(words)} words on canvas (aim < 60, limit 90): move explanation to the caption or draw it")

    for rect, t, size, font, _ in spans:
        alpha = len(re.findall(r"[A-Za-z]", t))
        if not is_math(font) and alpha >= 2 and size < 6.45:
            hard.append(f"{size:.1f}pt text {t!r} (< 6.5pt at print size)")
        elif size < 4.8:
            hard.append(f"{size:.1f}pt glyph {t!r}")
        if re.search(r"LMRoman|CMR\d|Nimbus ?Rom|Termes", font) and alpha >= 4:
            warn.append(f"serif label {t!r} ({font}): set text labels in the sans face, only math in serif")
        if not is_math(font) and len(t.split()) > 7:
            warn.append(f"sentence-like label ({len(t.split())} words): {t!r}")
        if rect.x0 < -0.5 or rect.y0 < -0.5 or rect.x1 > W + 0.5 or rect.y1 > H + 0.5:
            hard.append(f"text clipped by the page edge: {t!r}")

    for i in range(len(spans)):
        for j in range(i + 1, len(spans)):
            if spans[i][4] == spans[j][4]:
                continue
            x, y = overlap(spans[i][0], spans[j][0])
            if x > 1.0 and y > 1.6 and not (is_math(spans[i][3]) and is_math(spans[j][3])):
                hard.append(f"text overlaps text: {spans[i][1]!r} / {spans[j][1]!r}")

    # text order vs strokes: a filled shape drawn between a line and its text (halo, box) hides the line
    draws = page.get_drawings()
    trace = [(pymupdf.Rect(t["bbox"]), t["seqno"]) for t in page.get_texttrace()]

    def text_seq(rect):
        best = max(trace, key=lambda t: overlap(t[0], rect)[0] * overlap(t[0], rect)[1], default=None)
        return best[1] if best else 0

    lines = {}
    for rect, t, _, font, lid in spans:
        r0, t0 = lines.get(lid, (pymupdf.Rect(rect), ""))
        lines[lid] = (r0 | rect, f"{t0} {t}".strip())
    for rect, t in lines.values():
        seq = text_seq(rect)
        core = pymupdf.Rect(rect.x0 + 0.5, rect.y0 + 0.8, rect.x1 - 0.5, rect.y1 - 0.8)
        if core.is_empty:
            continue
        for d in draws:
            if d["type"] not in ("s", "fs") or not d["items"] or (d.get("color") is not None and min(d["color"]) > 0.97):
                continue
            hit = 0.0
            for it in d["items"]:
                if it[0] == "l":
                    hit = max(hit, seg_in_rect(it[1], it[2], core))
                elif it[0] == "c":
                    p = it[1:5]
                    pts = []
                    for k in range(13):
                        u = k / 12
                        pts.append(p[0] * (1 - u) ** 3 + p[1] * 3 * u * (1 - u) ** 2 + p[2] * 3 * u * u * (1 - u) + p[3] * u ** 3)
                    hit = max(hit, sum(seg_in_rect(pts[k], pts[k + 1], core) for k in range(12)))
                elif it[0] == "re":
                    r = it[1]
                    c = [r.tl, r.tr, r.br, r.bl]
                    hit = max([hit] + [seg_in_rect(c[k], c[(k + 1) % 4], core) for k in range(4)])
            if hit > 1.5:
                masked = any(f["type"] in ("f", "fs") and f["seqno"] > d["seqno"] and (f.get("fill_opacity") or 1) > 0.8
                             and f["rect"].contains(pymupdf.Rect(core.x0 + 1, core.y0, core.x1 - 1, core.y1))
                             for f in draws)
                if not masked:
                    kind = hard if d["seqno"] > seq or hit > 4 else warn
                    kind.append(f"line crosses text {t!r} at ({rect.x0 / 28.35:.1f},{(H - rect.y1) / 28.35:.1f})cm from bottom-left")
                    break

    # boxes that hold text must not partially overlap each other
    boxes = [d["rect"] for d in draws if d["type"] == "fs" and min(d["rect"].width, d["rect"].height) > 9
             and any(d["rect"].contains(r) for r, _ in lines.values())]
    for i, a in enumerate(boxes):
        for b in boxes[i + 1:]:
            x, y = overlap(a, b)
            if x > 1.2 and y > 1.2 and not a.contains(b) and not b.contains(a):
                warn.append(f"labelled shapes overlap near ({max(a.x0, b.x0) / 28.35:.1f},{(H - max(a.y0, b.y0)) / 28.35:.1f})cm")

    # almost-straight connectors
    for d in draws:
        if d["type"] != "s" or (d.get("width") or 0) < 0.6:
            continue
        for it in d["items"]:
            if it[0] == "l":
                dx, dy = abs(it[1].x - it[2].x), abs(it[1].y - it[2].y)
                if max(dx, dy) > 14 and 0.25 < min(dx, dy) < 2.2:
                    warn.append(f"nearly-straight connector ({dx:.0f}x{dy:.1f}pt) at ({it[1].x / 28.35:.1f},{(H - it[1].y) / 28.35:.1f})cm: snap with -| or a shared coordinate")

    # largest empty rectangle on a coarse grid
    pix = page.get_pixmap(dpi=36, colorspace=pymupdf.csGRAY)
    cols, rows = pix.width, pix.height
    s = pix.samples
    heights, best = [0] * cols, (0, 0, 0)
    for y in range(rows):
        for x in range(cols):
            heights[x] = heights[x] + 1 if s[y * pix.stride + x] > 250 else 0
        st = []
        for x in range(cols + 1):
            hgt = heights[x] if x < cols else 0
            start = x
            while st and st[-1][1] >= hgt:
                start, h0 = st.pop()
                w0 = x - start
                # ignore thin strips: only blocky voids look unfinished
                if min(w0, h0) >= 0.16 * min(cols, rows) and w0 * h0 > best[0]:
                    best = (w0 * h0, w0, h0)
            st.append((start, hgt))
    frac = best[0] / (cols * rows)
    info.append(f"largest empty block {frac:.0%} of canvas ({best[1] * 2 / 28.35:.1f}x{best[2] * 2 / 28.35:.1f}cm)")
    if frac > 0.14:
        warn.append("large unused white block: rebalance or crop")

    for f in doc.get_page_fonts(0):
        if f[1] in ("n/a", ""):
            hard.append(f"font not embedded: {f[3]}")
    if page.get_images():
        warn.append("raster image present: check it is a real research asset with >= 300 ppi at print size")
    return hard, warn, info


# ------------------------------------------------------------------ previews
def previews(pdf):
    """PNG (1200 dpi), and a strip with colour / grayscale / deuteranopia."""
    doc = pymupdf.open(pdf)
    page = doc[0]
    stem = Path(pdf).with_suffix("")
    page.get_pixmap(dpi=1200).save(f"{stem}.png")
    page.get_pixmap(dpi=200).save(f"{stem}-preview.png")
    pm = page.get_pixmap(dpi=110, alpha=False)
    src, n = pm.samples, pm.n
    out = bytearray(pm.width * 3 * pm.height * 3)
    row = pm.width * 3
    for y in range(pm.height):
        for x in range(pm.width):
            o = y * pm.stride + x * n
            r, g, b = src[o], src[o + 1], src[o + 2]
            gray = int(.299 * r + .587 * g + .114 * b)
            # Machado et al. deuteranopia, severity 1.0
            cr = min(255, max(0, int(.367 * r + .861 * g - .228 * b)))
            cg = min(255, max(0, int(.280 * r + .673 * g + .047 * b)))
            cb = min(255, max(0, int(-.012 * r + .043 * g + .969 * b)))
            for k, px in enumerate(((r, g, b), (gray,) * 3, (cr, cg, cb))):
                p = (k * pm.height + y) * row + x * 3
                out[p:p + 3] = bytes(px)
    pymupdf.Pixmap(pymupdf.csRGB, pm.width, pm.height * 3, bytes(out), False).save(f"{stem}-cvd.png")
    return [f"{stem}.png", f"{stem}-preview.png", f"{stem}-cvd.png"]


def cmd_build(a):
    tex = Path(a.tex).resolve()
    sty = Path(__file__).resolve().parent.parent / "assets" / "acadfig.sty"
    if "{acadfig}" in tex.read_text(errors="replace") and not (tex.parent / "acadfig.sty").exists():
        shutil.copy(sty, tex.parent)
    ok, log = compile_tex(tex.name, tex.parent)
    if not ok:
        errs = re.findall(r"^(?:! .*|error: .*|l\.\d+ .*)$", log, re.M)
        print("STATUS: FAIL (compile)\n" + "\n".join(errs[:12] or [log[-1200:]]))
        sys.exit(2)
    for ext in (".log", ".aux", ".fls", ".fdb_latexmk"):
        tex.with_suffix(ext).unlink(missing_ok=True)
    pdf = tex.with_suffix(".pdf")
    if pymupdf is None:
        print("STATUS: UNCHECKED  built", pdf, "but PyMuPDF is missing (pip install pymupdf): lint and previews skipped")
        sys.exit(1)
    hard, warn, info = lint(pdf, to_bp(a.width) if a.width else None)
    miss = sorted(set(re.findall(r"Missing character: There is no (.+?) in font", log)))
    if miss:
        hard.append(f"missing glyphs: {miss}")
    over = re.findall(r"Overfull \\hbox \(([\d.]+)pt", log)
    if any(float(x) > 2 for x in over):
        warn.append(f"overfull boxes: {over}")
    outs = previews(pdf)
    hard, warn = list(dict.fromkeys(hard)), list(dict.fromkeys(warn))
    print(f"STATUS: {'FAIL' if hard else 'WARN' if warn else 'PASS'}  hard={len(hard)} warn={len(warn)}")
    for tag, items in (("HARD", hard), ("WARN", warn), ("info", info)):
        for i in items:
            print(f"  {tag}: {i}")
    print("  look at:", *outs[1:])
    sys.exit(2 if hard else 1 if warn else 0)


# ------------------------------------------------------------------- context
def cmd_context(a):
    pdf = Path(a.pdf).resolve()
    tw, cw = to_bp(a.width), to_bp(a.column) if a.column else None
    single = a.single and cw
    cap = a.caption or "Overview. Caption placeholder at body size to judge relative text scale."
    filler = ("Body text set at ten points to judge whether figure labels remain comfortable to read next to the "
              "running prose of a paper. ") * 14
    fig = "figure" if (single or not cw) else "figure*"
    tex = (r"\documentclass[10pt" + (",twocolumn" if cw else "") + r"]{article}\usepackage[T1]{fontenc}\usepackage{newtxtext,graphicx}"
           rf"\usepackage[paperwidth=8.5in,paperheight=11in,textwidth={tw:.2f}bp,textheight=9in"
           + (f",columnsep={tw - 2 * cw:.2f}bp" if cw else "") + r"]{geometry}\begin{document}"
           rf"\begin{{{fig}}}[t]\centering\includegraphics{{fig.pdf}}\caption{{{cap}}}\end{{{fig}}}"
           r"\section{Introduction}" + "\n\n".join([filler] * (4 if cw else 2)) + r"\end{document}")
    with tempfile.TemporaryDirectory() as td:
        shutil.copy(pdf, Path(td) / "fig.pdf")
        (Path(td) / "ctx.tex").write_text(tex)
        ok, log = compile_tex("ctx.tex", td)
        if not ok:
            sys.exit(log[-1200:])
        out = pdf.with_name(pdf.stem + "-context.png")
        doc = pymupdf.open(str(Path(td) / "ctx.pdf"))  # figure* may float past page 1
        next((p for p in doc if p.search_for("Figure 1:")), doc[0]).get_pixmap(dpi=110).save(str(out))
    print("look at:", out)


def cmd_env(_):
    print("TeX engine:", engine())
    print("PyMuPDF   :", getattr(pymupdf, "VersionBind", None) or "MISSING  (pip install pymupdf)")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = p.add_subparsers(required=True)
    sp.add_parser("env").set_defaults(f=cmd_env)
    q = sp.add_parser("measure"); q.add_argument("tex"); q.set_defaults(f=cmd_measure)
    q = sp.add_parser("build"); q.add_argument("tex"); q.add_argument("--width"); q.set_defaults(f=cmd_build)
    q = sp.add_parser("context"); q.add_argument("pdf"); q.add_argument("--width", required=True)
    q.add_argument("--column"); q.add_argument("--single", action="store_true", help="place in one column")
    q.add_argument("--caption"); q.set_defaults(f=cmd_context)
    a = p.parse_args()
    a.f(a)


if __name__ == "__main__":
    main()
