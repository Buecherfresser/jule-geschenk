"""Baut die QR-Karten (schwarz-weiß, A4) als HTML. Braucht: pip install segno

python3 karten/make_karten.py  ->  karten/karten.html
Das PDF entsteht danach mit Chrome headless (siehe README-Kommentar unten).
"""
import io
from pathlib import Path

import segno

BASE = "https://buecherfresser.github.io/jule-geschenk/"

# Einfache Strich-Icons, nur Schwarz
ICONS = {
    "ball": '''<svg viewBox="0 0 64 64" fill="none" stroke="#000" stroke-width="3">
      <circle cx="32" cy="32" r="28"/>
      <path d="M8 18c12 6 12 22 0 28"/><path d="M56 18c-12 6-12 22 0 28"/></svg>''',
    "tea": '''<svg viewBox="0 0 64 64" fill="none" stroke="#000" stroke-width="3" stroke-linejoin="round">
      <path d="M10 26h36v10c0 10-8 18-18 18S10 46 10 36z"/>
      <path d="M46 30h4a6 6 0 0 1 0 12h-5"/>
      <path d="M22 8c-3 4 3 6 0 10M32 8c-3 4 3 6 0 10"/><path d="M6 58h44"/></svg>''',
    "coin": '''<svg viewBox="0 0 64 64" fill="none" stroke="#000" stroke-width="3">
      <circle cx="32" cy="32" r="28"/><circle cx="32" cy="32" r="21" stroke-dasharray="2 4"/>
      <path d="M40 22a12 12 0 1 0 0 20M18 29h16M18 35h16"/></svg>''',
}

CARDS = [
    dict(path="", name="Jule", icon="ball",
         title="Für Jule", line1="Hier startet deine Schnitzeljagd.",
         line2="Scan mich mit der Handykamera."),
    dict(path="mama/", name="Mama", icon="tea",
         title="For Mama", line1="Your treasure hunt starts here.",
         line2="Scan me with your phone camera."),
    dict(path="papa/", name="Papa", icon="coin",
         title="Für Papa", line1="Hier startet deine Schnitzeljagd.",
         line2="Scan mich mit der Handykamera."),
]


def qr_svg(url: str) -> str:
    buf = io.BytesIO()
    segno.make(url, error="q").save(buf, kind="svg", border=0, dark="#000",
                                     xmldecl=False, svgns=True, omitsize=True)
    return buf.getvalue().decode()


def card(c) -> str:
    url = BASE + c["path"]
    return f'''
  <section class="card">
    <div class="hole"></div>
    <div class="qr">{qr_svg(url)}</div>
    <div class="text">
      <div class="icon">{ICONS[c["icon"]]}</div>
      <h2>{c["title"]}</h2>
      <p class="l1">{c["line1"]}</p>
      <p class="l2">{c["line2"]}</p>
      <p class="url">{url.replace("https://", "")}</p>
    </div>
  </section>'''


HTML = '''<!doctype html>
<html lang="de"><head><meta charset="utf-8"><title>Schnitzeljagd-Karten</title>
<style>
  @page { size: A4; margin: 0; }
  * { box-sizing: border-box; margin: 0; padding: 0; }
  html, body { background: #fff; color: #000; }
  body {
    width: 210mm; height: 297mm;
    font-family: ui-rounded, "SF Pro Rounded", system-ui, -apple-system, sans-serif;
    padding: 12mm 15mm; display: flex; flex-direction: column; justify-content: space-between;
    -webkit-print-color-adjust: exact; print-color-adjust: exact;
  }
  .card {
    position: relative; height: 85mm;
    border: 0.4mm dashed #000; border-radius: 4mm;
    display: flex; align-items: center; gap: 10mm; padding: 0 12mm 0 14mm;
  }
  .card::before {           /* Schere auf der Schnittlinie */
    content: "\\2702"; position: absolute; top: -3.2mm; left: 8mm;
    font-size: 5mm; line-height: 1; background: #fff; padding: 0 1mm;
  }
  .hole { position: absolute; top: 5mm; right: 5mm; width: 4mm; height: 4mm;
          border: 0.3mm solid #000; border-radius: 50%; }
  .qr { width: 58mm; height: 58mm; flex: none; }
  .qr svg { width: 100%; height: 100%; display: block; }
  .text { flex: 1; }
  .icon { width: 14mm; height: 14mm; margin-bottom: 3mm; }
  .icon svg { width: 100%; height: 100%; }
  h2 { font-size: 13mm; font-weight: 900; letter-spacing: -0.3mm; line-height: 1; margin-bottom: 4mm; }
  .l1 { font-size: 4.6mm; font-weight: 700; line-height: 1.3; }
  .l2 { font-size: 4.2mm; line-height: 1.3; margin-top: 1mm; }
  .url { font-size: 2.8mm; margin-top: 4mm; color: #000; opacity: .7; word-break: break-all; }
</style></head>
<body>%CARDS%
</body></html>'''

out = Path(__file__).with_name("karten.html")
out.write_text(HTML.replace("%CARDS%", "".join(card(c) for c in CARDS)), encoding="utf-8")
print(out)

# PDF:
# "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless \
#   --no-pdf-header-footer --print-to-pdf=karten/Schnitzeljagd-Karten.pdf karten/karten.html
