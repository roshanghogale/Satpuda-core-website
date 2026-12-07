#!/usr/bin/env python
"""Make a PDF printable by flattening it to a lossless 300 dpi image.

Letters produced from HTML by headless Chrome carry soft masks, semi-transparent
fills and shading patterns. Screen viewers handle all of that; many printer
drivers and print-shop RIPs do not, and the job fails or comes out blank. This
rewrites the page as one lossless image with no fonts, no transparency and no
patterns, which every printer can handle.

    python tools/letters/flatten_pdf.py "letter.pdf"
    python tools/letters/flatten_pdf.py "letter.pdf" "letter (print-safe).pdf" --dpi 300

The text stops being selectable and searchable - that is the trade. Use the
normal PDF for e-mail and this one for printing.
"""

import argparse
import io
import os
import sys


def flatten(src, dst, dpi=300):
    import pypdfium2 as pdfium
    import img2pdf

    doc = pdfium.PdfDocument(src)
    pages = []
    for i in range(len(doc)):
        page = doc[i]
        w_pt, h_pt = page.get_size()
        img = page.render(scale=dpi / 72.0).to_pil().convert("RGB")
        buf = io.BytesIO()
        img.save(buf, "PNG", optimize=True)        # PNG keeps it lossless
        pages.append((buf.getvalue(), w_pt, h_pt))
        print("  page %d: %dx%d px" % (i + 1, img.size[0], img.size[1]))

    # img2pdf wants the page box in points, as a (width, height) pair
    layout = img2pdf.get_layout_fun((pages[0][1], pages[0][2]))
    with open(dst, "wb") as fh:
        fh.write(img2pdf.convert([p[0] for p in pages], layout_fun=layout))
    print("  %s  (%.2f MB)" % (dst, os.path.getsize(dst) / 1048576))


def main():
    p = argparse.ArgumentParser(description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("src")
    p.add_argument("dst", nargs="?")
    p.add_argument("--dpi", type=int, default=300)
    a = p.parse_args()

    if not os.path.exists(a.src):
        sys.exit("No such file: %s" % a.src)
    dst = a.dst or os.path.splitext(a.src)[0] + " (print-safe).pdf"
    print("Flattening at %d dpi" % a.dpi)
    flatten(a.src, dst, a.dpi)


if __name__ == "__main__":
    main()
