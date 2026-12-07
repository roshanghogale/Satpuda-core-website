"""Replace the QR code on an already-rendered Satpuda Core offer letter PDF.

    python tools/letters/swap_qr.py <letter.pdf> <qr.png> <out.pdf>

The measurements below match the December 2026 offer letter layout. If the
letter template changes, re-measure the dark-module extent of the old QR on a
3x render of the page and update ox0/oy0/ox1/oy1.

Afterwards, rewrite the result with qpdf so the merged file is clean:

    import pikepdf
    with pikepdf.open("out.pdf") as pdf:
        pdf.save("out-clean.pdf", linearize=True)
"""
import io, os, sys
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
from pypdf import PdfReader, PdfWriter
from PIL import Image

SRC = sys.argv[1]
QR  = sys.argv[2]
DST = sys.argv[3]

PAGE_W, PAGE_H = 595.0, 842.0
SCALE = 3.0  # the measurements below were taken from a 3x render

# dark-module extent of the OLD qr, in pixels of that render
ox0, oy0, ox1, oy1 = 159, 2002, 402, 2245
mod_left   = ox0 / SCALE
mod_top    = oy0 / SCALE
mod_side   = (ox1 - ox0 + 1) / SCALE

# the new QR image carries a 3-module quiet zone; work out the full image size
qr_img = Image.open(QR)
px = qr_img.size[0]
BORDER_MODULES = 3
# box size: image is (modules + 2*border) * box
for modules in range(21, 178, 4):
    total = modules + 2 * BORDER_MODULES
    if px % total == 0:
        box = px // total
        break
else:
    raise SystemExit("could not work out the module size of %s" % QR)

full_side = mod_side * (total / float(modules))
inset = full_side * (BORDER_MODULES / float(total))
img_left = mod_left - inset
img_top = mod_top - inset
img_bottom_pdf = PAGE_H - (img_top + full_side)

overlay = io.BytesIO()
c = canvas.Canvas(overlay, pagesize=(PAGE_W, PAGE_H))
# paint out the old QR (the card behind it is plain white)
c.setFillColorRGB(1, 1, 1)
pad = 4
c.rect(img_left - pad, img_bottom_pdf - pad,
       full_side + pad * 2, full_side + pad * 2, stroke=0, fill=1)
c.drawImage(ImageReader(QR), img_left, img_bottom_pdf,
            width=full_side, height=full_side, mask=None)
c.save()
overlay.seek(0)

w = PdfWriter(clone_from=SRC)
# Keep the source PDF's version. pypdf writes %PDF-1.3 by default, and this page
# uses an ICCBased colour space and a soft mask - both PDF 1.4 features. A file
# that declares 1.3 while using them is invalid, and print drivers reject it even
# though on-screen viewers render it happily.
src_header = open(SRC, "rb").read(8).decode("latin-1")
if src_header.startswith("%PDF-"):
    w.pdf_header = src_header
w.pages[0].merge_page(PdfReader(overlay).pages[0])
w.add_metadata({
    "/Title": "Internship Offer Letter - Vaibhav Sudhakar Ingle - Satpuda Core Private Limited",
    "/Producer": "Satpuda Core Private Limited",
})
with open(DST, "wb") as fh:
    w.write(fh)
print("modules=%d box=%d  qr %.2fpt at (%.2f, %.2f)" % (modules, box, full_side, img_left, img_bottom_pdf))
print("written:", DST)
