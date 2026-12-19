# Obstacle-avoiding car | New Mansoura University
# Copyright (c) 2026 Marrwan Gamal Danewar. All rights reserved.
# Supervised by Dr. Mohamed Eleraky.
"""Build GUIDE.pdf from GUIDE.md + the 4 sketches in code/, with the cover from make_cover.py as page 1, then check the PDF itself.
usage: python tools/build_pdf.py        (run from anywhere)"""
import html, os, re, subprocess, sys, glob
import markdown
from weasyprint import HTML

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MD, PDF = os.path.join(ROOT, "GUIDE.md"), os.path.join(ROOT, "GUIDE.pdf")
COVER = os.path.join(ROOT, "GUIDE_cover.pdf")
SKETCHES = sorted(glob.glob(os.path.join(ROOT, "code", "*", "*.ino")))

CSS = """
@page { size: A4; margin: 17mm 16mm 19mm 16mm;
  @bottom-center { content: "page " counter(page) " of " counter(pages); font: 8pt 'Segoe UI', sans-serif; color: #888; }
  @top-right { content: "Obstacle-Avoiding Car: Build Guide"; font: 8pt 'Segoe UI', sans-serif; color: #aaa; } }
@page :first { @top-right { content: none; } }
html { font: 10pt/1.45 'Segoe UI', sans-serif; color: #1d1d1f; }
h1 { font-size: 22pt; line-height: 1.15; margin: 0 0 4pt; letter-spacing: -0.3pt; }
h1 + p { color: #555; margin-top: 0; }
h2 { font-size: 15pt; margin: 18pt 0 6pt; padding-bottom: 3pt; border-bottom: 1.5pt solid #c8102e; break-after: avoid; }
h3 { font-size: 11.5pt; margin: 13pt 0 4pt; break-after: avoid; }
p, li { orphans: 2; widows: 2; }
ul, ol { padding-left: 16pt; margin: 4pt 0; }
li { margin: 1.5pt 0; }
a { color: inherit; text-decoration: none; }
hr { border: 0; margin: 4pt 0; }
code { font: 8.8pt 'Consolas', monospace; background: #f1f1f3; padding: 0 2pt; border-radius: 2pt; }
pre { background: #f6f6f8; border: 0.6pt solid #e2e2e6; border-radius: 3pt; padding: 6pt 8pt; margin: 6pt 0;
      white-space: pre-wrap; overflow-wrap: anywhere; }
pre code { background: none; padding: 0; font-size: 8.2pt; line-height: 1.35; }
table { border-collapse: collapse; width: 100%; margin: 6pt 0 8pt; font-size: 9pt; }
thead { display: table-header-group; }
tr { break-inside: avoid; }
th { text-align: left; background: #efeff2; font-weight: 600; }
th, td { border: 0.6pt solid #d6d6db; padding: 3pt 5pt; vertical-align: top; }
blockquote { margin: 8pt 0; padding: 6pt 10pt; background: #fff4f4; border-left: 3pt solid #c8102e; break-inside: avoid; }
blockquote p { margin: 2pt 0; }
img { display: block; margin: 6pt auto; max-width: 100%; }
img[alt="My car"] { max-height: 84mm; border-radius: 3pt; }
img[alt="Wiring diagram"] { width: 100%; }
img[alt^="GitHub QR"] { width: 30mm; margin-left: 0; }
img[alt^="Top view"] { max-height: 150mm; }
.newpage { break-before: page; }
.sketch pre { font-size: 7.8pt; }
"""

# start these sections on a new page (matched on the heading text)
NEW_PAGE = ("3. The wiring diagram", "Step 12: Tidy the wires", "6. Full wire table", "Appendix A", "Appendix C")


def build():
    body = markdown.markdown(open(MD, encoding="utf-8").read(), extensions=["tables", "fenced_code", "sane_lists"])
    for t in NEW_PAGE:
        body, n = re.subn(rf"<(h[23])>({re.escape(t)}[^<]*)</\1>", r'<\1 class="newpage">\2</\1>', body)
        assert n == 1, f"heading not found once: {t}"
    code = ['<h2 class="newpage">Appendix D: The code</h2>',
            "<p>The 4 sketches from the <code>code/</code> folder, in the order you upload them.</p>"]
    for path in SKETCHES:
        rel = os.path.relpath(path, ROOT).replace("\\", "/")
        code.append(f'<div class="sketch"><h3>{html.escape(rel)}</h3><pre><code>'
                    f'{html.escape(open(path, encoding="utf-8").read())}</code></pre></div>')
    meta = ('<title>Obstacle-Avoiding Car: Build Guide</title><meta name="author" content="Marrwan Gamal Danewar">'
            '<meta name="description" content="Build guide, New Mansoura University. Supervised by Dr. Mohamed Eleraky. '
            '(c) 2026 Marrwan Gamal Danewar. All rights reserved.">')
    doc = f'<html lang="en"><head><meta charset="utf-8">{meta}<style>{CSS}</style></head><body>{body}{"".join(code)}</body></html>'
    guide = HTML(string=doc, base_url=ROOT + "/").write_pdf()
    r = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "make_cover.py")], capture_output=True, text=True)
    assert r.returncode == 0 and "COVER CHECK PASSED" in r.stdout, "cover:\n" + r.stdout[-600:] + r.stderr[-600:]
    import pymupdf
    d = pymupdf.open(stream=guide, filetype="pdf")
    toc = d.get_toc()
    d.insert_pdf(pymupdf.open(COVER), start_at=0)  # the cover has no page number: the guide's "page 1 of N" starts after it
    d.set_toc([[1, "Cover", 1]] + [[lvl, title, page + 1] for lvl, title, page in toc])
    d.save(PDF, garbage=3, deflate=True)
    return body


def norm(s):  # compare without any whitespace: extraction adds spaces at span gaps and line wraps
    return re.sub(r"\s+", "", s)


def check(body):
    """The PDF itself must contain what GUIDE.md and the sketches contain."""
    import pymupdf
    d = pymupdf.open(PDF)
    problems = []
    cover = norm(d[0].get_text()).lower()
    if "thefullbuildguide" not in cover or "marrwangamaldanewar" not in cover:
        problems.append("page 1 is not the cover")
    if d.get_toc()[:2] != [[1, "Cover", 1], [1, "Obstacle-Avoiding Car: Full Build Guide", 2]]:
        problems.append(f"bookmarks: {d.get_toc()[:2]}")
    pages = [d[i] for i in range(1, d.page_count)]  # the guide itself, without the cover
    text = norm("".join(p.get_text() for p in pages))
    md = open(MD, encoding="utf-8").read()
    # the diagram's connections must match the pins in every sketch
    r = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "check_nets.py"),
                        os.path.join(ROOT, "wiring", "obstacle_car_wiring.fzz"), *SKETCHES], capture_output=True, text=True)
    if r.returncode or "ALL CHECKS PASSED" not in r.stdout:
        problems.append("wiring diagram vs sketches:\n" + r.stdout[-600:] + r.stderr[-600:])
    for h in re.findall(r"^#{1,3} (.+)$", md, re.M):
        if norm(re.sub(r"[*`]", "", h)) not in text:
            problems.append(f"heading missing: {h}")
    sec6 = md.split("## 6.")[1].split("## 7.")[0]
    rows = re.findall(r"^\| (\d+) \| (.+?) \| (.+?) \| (.+?) \|$", sec6, re.M)
    # the wire table, its heading and the Fritzing file must agree on the number of wires
    import zipfile
    z = zipfile.ZipFile(os.path.join(ROOT, "wiring", "obstacle_car_wiring.fzz"))
    fz = z.read(next(n for n in z.namelist() if n.endswith(".fz"))).decode("utf-8")
    # a bent wire is several straight pieces with the same title: count titles, not pieces
    n_fzz = len(set(re.findall(r'moduleIdRef="WireModuleID"[^>]*><title>([^<]*)</title>', fz)))
    n_head = int(re.search(r"^## 6\. Full wire table \(all (\d+) wires\)", md, re.M).group(1))
    if not (len(rows) == n_fzz == n_head) or [int(r[0]) for r in rows] != list(range(1, n_fzz + 1)):
        problems.append(f"wire count: table={len(rows)} heading={n_head} fzz={n_fzz}")
    for num, a, b, color in rows:
        for cell in (a, b):
            if norm(re.sub(r"[*`]", "", cell)) not in text:
                problems.append(f"wire {num}: cell missing: {cell}")
    for path in SKETCHES:
        for i, line in enumerate(open(path, encoding="utf-8"), 1):
            if line.strip() and norm(line) not in text:
                problems.append(f"{os.path.basename(path)}:{i} missing: {line.strip()}")
    imgs = len({im[0] for p in pages for im in p.get_images()})  # unique: WeasyPrint lists every image on every page
    n_img = len(set(re.findall(r"!\[[^\]]*\]\(([^)]+)\)", md)))
    if imgs != n_img:
        problems.append(f"expected {n_img} images (one per picture in GUIDE.md), found {imgs}")
    # a wrong indent turns a nested list into plain text: every list line in GUIDE.md must become an <li>
    prose = re.sub(r"^```.*?^```", "", md, flags=re.M | re.S)
    n_md_li = len(re.findall(r"^\s*(?:[-*]|\d+\.) ", prose, re.M))
    if n_md_li != body.count("<li>"):
        problems.append(f"list items: {n_md_li} in GUIDE.md, {body.count('<li>')} in the PDF")
    pdf_lines = [norm("".join(s["text"] for s in l["spans"])) for p in pages
                 for b in p.get_text("dict")["blocks"] for l in b.get("lines", [])]
    for path in SKETCHES:  # a wrapped code line is hard to copy: each sketch line must be one PDF line
        for i, line in enumerate(open(path, encoding="utf-8"), 1):
            if line.strip() and not any(norm(line) in pl for pl in pdf_lines):
                problems.append(f"{os.path.basename(path)}:{i} wraps in the PDF")
    fonts = {f[3] for p in d for f in p.get_fonts()}
    if not any("Segoe" in f for f in fonts) or not any("Consolas" in f for f in fonts):
        problems.append(f"unexpected fonts (fallback?): {sorted(fonts)}")
    for p in d:  # nothing may run into the right margin
        for b in p.get_text("dict")["blocks"]:
            for l in b.get("lines", []):
                for s in l["spans"]:
                    if s["text"].strip() and s["bbox"][2] > p.rect.width - 16 * 72 / 25.4 + 2:
                        problems.append(f"page {p.number + 1}: text past the margin: {s['text'][:40]!r}")
    print(f"pages={d.page_count} images={imgs} wire_rows={len(rows)} fzz_wires={n_fzz} sketches={len(SKETCHES)} fonts={sorted(fonts)}")
    assert not problems, "\n".join(problems[:40])
    print("PDF CHECK PASSED")


if __name__ == "__main__":
    check(build())
