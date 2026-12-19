# Obstacle-avoiding car | New Mansoura University
# Copyright (c) 2026 Marrwan Gamal Danewar. All rights reserved.
# Supervised by Dr. Mohamed Eleraky.
"""Build GUIDE_cover.pdf: an A4 front cover for the printed guide, then check the PDF itself.
The numbers on the cover (chapters, steps, wires, sketches) are counted from GUIDE.md and code/.
usage: python tools/make_cover.py        (run from anywhere)"""
import base64, glob, io, os, re
import cv2, numpy as np, pymupdf, qrcode
from qrcode.image.svg import SvgPathImage
from weasyprint import HTML

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "GUIDE_cover.pdf")
PHOTO = os.path.join(ROOT, "photos", "my_car.jpg")
LOGO = os.path.join(os.path.dirname(ROOT), "Report", "source", "figures", "nmu_logo.png")
URL = "https://github.com/marrwan2005-coder/obstacle-avoiding-car"
AUTHOR = "Marrwan Gamal Danewar"


def facts():
    md = open(os.path.join(ROOT, "GUIDE.md"), encoding="utf-8").read()
    chapters = re.findall(r"^## (\d+)\. ", md, re.M)
    build = md.split("## 4. ", 1)[1].split("\n## ", 1)[0]
    wires = re.search(r"^## \d+\. Full wire table \(all (\d+) wires\)", md, re.M)
    sketches = glob.glob(os.path.join(ROOT, "code", "*", "*.ino"))
    assert chapters and wires and sketches, "GUIDE.md headings changed: update facts()"
    return [(len(chapters), "chapters"), (len(re.findall(r"^### Step \d+", build, re.M)), "build steps"),
            (int(wires.group(1)), "wires, all listed"), (len(sketches), "Arduino sketches")]


def data_uri(path, mime):
    return f"data:{mime};base64," + base64.b64encode(open(path, "rb").read()).decode()


def qr_svg():
    q = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_Q, border=4, box_size=10)
    q.add_data(URL); q.make(fit=True)
    buf = io.BytesIO(); q.make_image(image_factory=SvgPathImage).save(buf)
    return "data:image/svg+xml;base64," + base64.b64encode(buf.getvalue()).decode()


def page():
    stats = "".join(f'<div class="fact"><b>{n}</b><span>{label}</span></div>' for n, label in facts())
    return f"""<!DOCTYPE html>
<!-- Guide cover. (c) 2026 Marrwan Gamal Danewar. All rights reserved. New Mansoura University. -->
<html lang="en"><head><meta charset="utf-8">
<title>Obstacle-Avoiding Car: Full Build Guide (cover)</title>
<meta name="author" content="{AUTHOR}">
<meta name="description" content="New Mansoura University. Supervised by Dr. Mohamed Eleraky. (c) 2026 {AUTHOR}. All rights reserved.">
<meta name="keywords" content="A4 cover, build guide, Arduino, obstacle-avoiding car">
<style>
  @page {{ size: A4; margin: 0; }}
  html, body {{ margin: 0; }}
  body {{ background: #16191D; color: #fff; font-family: 'Segoe UI', sans-serif; }}
  .page {{ position: relative; width: 210mm; height: 297mm; overflow: hidden; }}
  .top {{ padding: 17mm 18mm 0; }}
  .brand {{ display: flex; align-items: center; }}
  .brand img {{ width: 15mm; height: 15mm; margin-right: 4.5mm; }}
  .kick {{ font-weight: 600; font-size: 8.4pt; letter-spacing: .24em; text-transform: uppercase; color: #C8102E; }}
  .brand small {{ display: block; margin-top: 1.2mm; font-weight: 600; font-size: 6.8pt; letter-spacing: .24em; text-transform: uppercase; color: #C8CDD2; }}
  .label {{ margin-top: 13mm; }}
  h1 {{ margin: 3.5mm 0 0; font: 400 56pt/1.0 Georgia, serif; letter-spacing: -.01em; }}
  .sub {{ margin: 5mm 0 0; font-weight: 300; font-size: 14pt; color: #C8CDD2; }}
  .photo {{ display: block; width: 210mm; height: 100mm; margin-top: 10mm; object-fit: cover; object-position: 50% 45%; }}
  .facts {{ display: flex; margin: 9mm 18mm 0; border-top: .5pt solid #3A4048; }}
  .fact {{ flex: 1; padding-top: 4.5mm; }}
  .fact b {{ display: block; font: 400 25pt/1 Georgia, serif; }}
  .fact span {{ display: block; margin-top: 1.6mm; font-size: 8pt; color: #8A929B; }}
  .foot {{ position: absolute; left: 18mm; right: 18mm; bottom: 14mm; display: flex; align-items: flex-end; }}
  .by {{ flex: 1; }}
  .by .name, .by .dr {{ font-weight: 600; font-size: 12.5pt; color: #fff; }}
  .by p {{ margin: 0; }}
  .by .sup {{ margin-top: 1.6mm; font-size: 9.5pt; color: #8A929B; white-space: nowrap; }}
  .by code {{ display: block; margin-top: 4.5mm; font: 7pt Consolas, monospace; color: #C8CDD2; }}
  .by .copy {{ margin-top: 1.4mm; font-size: 6.8pt; color: #8A929B; }}
  .qr {{ margin-left: 6mm; text-align: right; }}
  .qr .kick {{ display: block; margin-bottom: 2.2mm; font-size: 6.8pt; }}
  .qr img {{ display: block; margin-left: auto; width: 27mm; height: 27mm; background: #fff; border-radius: 1.6mm; }}
</style></head><body><div class="page">
  <div class="top">
    <div class="brand"><img src="{data_uri(LOGO, 'image/png')}" alt="New Mansoura University logo">
      <div class="kick">New Mansoura University &middot; 2026<small>Arduino robotics project</small></div></div>
    <div class="kick label">The full build guide</div>
    <h1>Obstacle-<br>Avoiding Car</h1>
    <p class="sub">From a box of parts to a car that drives around obstacles by itself.</p>
  </div>
  <img class="photo" src="{data_uri(PHOTO, 'image/jpeg')}" alt="The finished car: a red plate with the ultrasonic sensor on a servo at the front">
  <div class="facts">{stats}</div>
  <div class="foot">
    <div class="by">
      <p class="name">By {AUTHOR}</p>
      <p class="sup">Supervised by <span class="dr">Dr. Mohamed Eleraky</span></p>
      <code>github.com/marrwan2005-coder/obstacle-avoiding-car</code>
      <p class="copy">&copy; 2026 {AUTHOR}. All rights reserved.</p>
    </div>
    <div class="qr"><span class="kick">Scan for the files</span>
      <img src="{qr_svg()}" alt="QR code to the project on GitHub"></div>
  </div>
</div></body></html>"""


def check():
    d = pymupdf.open(OUT); pg = d[0]
    mm = 72 / 25.4
    assert d.page_count == 1, f"{d.page_count} pages: something overflowed"
    assert abs(pg.rect.width / mm - 210) < .2 and abs(pg.rect.height / mm - 297) < .2, pg.rect
    fonts = sorted({f[3].split("+")[-1] for f in pg.get_fonts()})
    assert any("Georgia" in f for f in fonts) and any("Segoe" in f for f in fonts) and not any("Times" in f for f in fonts), fonts
    txt = " ".join(pg.get_text().split())
    for need in (AUTHOR, "Dr. Mohamed Eleraky", "Avoiding Car"):
        assert need in txt, need
    for n, label in facts():
        assert f"{n} {label}" in txt, (n, label)
    spans = {s["text"].strip(): s for b in pg.get_text("dict")["blocks"] for l in b.get("lines", []) for s in l["spans"]}
    assert "Supervised by Dr. Mohamed Eleraky" in [" ".join(" ".join(s["text"] for s in l["spans"]).split())
            for b in pg.get_text("dict")["blocks"] for l in b.get("lines", [])], "supervisor line wraps"
    assert round(spans["Dr. Mohamed Eleraky"]["size"], 1) == round(spans["By " + AUTHOR]["size"], 1), "doctor's name must match the author's size"
    pix = pg.get_pixmap(dpi=150)
    img = cv2.cvtColor(np.frombuffer(pix.samples, np.uint8).reshape(pix.h, pix.w, pix.n)[:, :, :3], cv2.COLOR_RGB2BGR)
    assert cv2.QRCodeDetector().detectAndDecode(img)[0] == URL, "QR does not decode"
    assert d.metadata["author"] == AUTHOR, d.metadata
    print("COVER CHECK PASSED", {"size_mm": (round(pg.rect.width / mm), round(pg.rect.height / mm)), "fonts": fonts,
                                 "facts": facts(), "MB": round(os.path.getsize(OUT) / 1e6, 2)})


if __name__ == "__main__":
    HTML(string=page(), base_url=ROOT).write_pdf(OUT)
    check()
