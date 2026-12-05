#!/usr/bin/env python
"""Create a Satpuda Core credential record and its verification QR code.

Every offer letter / internship certificate / experience letter carries a
Credential ID and a QR code. The QR code opens

    https://satpudacore.in/verify/<ID>

which the website's verify.html resolves against
assets/data/verify/<ID>.json.

Usage (from the repository root):

    python tools/new_credential.py --name "Vaibhav Sudhakar Ingle" \
        --role "AWS Cloud Engineer (Intern)" --code AWS \
        --document "Internship Offer Letter" \
        --reference "SCPL/HR/OL/2026/1205" \
        --domain "Cloud Computing (AWS)" \
        --institution "Saraswati College, Shegaon" \
        --university "SGBAU, Amravati" \
        --start 2026-12-15 --end 2027-02-15 \
        --duration "2 months" --mode "Remote" \
        --focus "Amazon EC2" --focus "Amazon S3"

    # QR only, for a credential that already exists
    python tools/new_credential.py --qr-only --id SCPL-AWS26-Z7A6E2

    # Withdraw a credential
    python tools/new_credential.py --revoke SCPL-AWS26-Z7A6E2 --reason "Internship not taken up"

The JSON files are public once pushed, so they carry only what is needed to
confirm a document. Never put roll numbers, enrolment numbers, phone numbers,
addresses or e-mail addresses in them.
"""

import argparse
import datetime
import io
import json
import os
import secrets
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(ROOT, "assets", "data", "verify")
QR_DIR = os.path.join(ROOT, "tools", "qr")
LOGO = os.path.join(ROOT, "assets", "logo_icon.png")
BASE_URL = "https://satpudacore.in/verify/"

# No 0/O/1/I/L - they are misread when someone types the ID by hand.
ALPHABET = "23456789ABCDEFGHJKMNPQRSTUVWXYZ"


def make_id(code, year=None):
    code = "".join(ch for ch in code.upper() if ch.isalnum())[:5] or "GEN"
    year = year or datetime.date.today().year
    tail = "".join(secrets.choice(ALPHABET) for _ in range(6))
    return "SCPL-%s%02d-%s" % (code, year % 100, tail)


def record_path(cid):
    return os.path.join(DATA_DIR, cid + ".json")


def write_json(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with io.open(path, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(data, fh, indent=2, ensure_ascii=False)
        fh.write("\n")


def make_qr(cid, out_path=None, box_size=14, with_logo=True, style="plain"):
    import qrcode
    from qrcode.constants import ERROR_CORRECT_H
    from PIL import Image

    url = BASE_URL + cid
    qr = qrcode.QRCode(error_correction=ERROR_CORRECT_H, box_size=box_size, border=3)
    qr.add_data(url)
    qr.make(fit=True)
    img = qr.make_image(fill_color="#1E1B4B", back_color="white").convert("RGBA")

    if style == "gradient":
        # Company colours, kept dark enough that phone cameras still read it.
        w, h = img.size
        grad = Image.new("RGBA", (w, h))
        c1, c2 = (109, 40, 217), (7, 89, 133)   # violet -> deep cyan
        px = grad.load()
        for y in range(h):
            for x in range(w):
                t = (x + y) / float(w + h)
                px[x, y] = (
                    int(c1[0] + (c2[0] - c1[0]) * t),
                    int(c1[1] + (c2[1] - c1[1]) * t),
                    int(c1[2] + (c2[2] - c1[2]) * t),
                    255,
                )
        mask = img.convert("L").point(lambda v: 255 if v < 128 else 0)
        base = Image.new("RGBA", (w, h), (255, 255, 255, 255))
        base.paste(grad, (0, 0), mask)
        img = base

    if with_logo and os.path.exists(LOGO):
        logo = Image.open(LOGO).convert("RGBA")
        side = int(img.size[0] * 0.19)
        ratio = min(side / float(logo.size[0]), side / float(logo.size[1]))
        logo = logo.resize((max(1, int(logo.size[0] * ratio)),
                            max(1, int(logo.size[1] * ratio))), Image.LANCZOS)
        pad = int(side * 0.16)
        plate = Image.new("RGBA", (side + pad * 2, side + pad * 2), (255, 255, 255, 255))
        plate.paste(logo, ((plate.size[0] - logo.size[0]) // 2,
                           (plate.size[1] - logo.size[1]) // 2), logo)
        pos = ((img.size[0] - plate.size[0]) // 2, (img.size[1] - plate.size[1]) // 2)
        img.paste(plate, pos, plate)

    suffix = "-gradient" if style == "gradient" else ""
    out_path = out_path or os.path.join(QR_DIR, cid + suffix + ".png")
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    img.save(out_path)
    return url, out_path


def main(argv=None):
    p = argparse.ArgumentParser(description="Create a Satpuda Core credential and its QR code.")
    p.add_argument("--name")
    p.add_argument("--role")
    p.add_argument("--document", default="Internship Offer Letter")
    p.add_argument("--reference", default="")
    p.add_argument("--domain", default="")
    p.add_argument("--institution", default="")
    p.add_argument("--university", default="")
    p.add_argument("--issued", default=datetime.date.today().isoformat(), help="YYYY-MM-DD")
    p.add_argument("--start", default="", help="YYYY-MM-DD")
    p.add_argument("--end", default="", help="YYYY-MM-DD")
    p.add_argument("--duration", default="")
    p.add_argument("--mode", default="", help="Remote / On-site / Hybrid")
    p.add_argument("--focus", action="append", default=[], help="repeatable")
    p.add_argument("--note", default="")
    p.add_argument("--code", default="GEN", help="short domain code used in the ID, e.g. AWS, WEB, AND")
    p.add_argument("--id", default="", help="use this Credential ID instead of generating one")
    p.add_argument("--qr-only", action="store_true", help="only draw the QR for an existing ID")
    p.add_argument("--no-logo", action="store_true")
    p.add_argument("--style", choices=["plain", "gradient"], default="plain",
                   help="plain = dark navy modules; gradient = company violet-to-cyan")
    p.add_argument("--revoke", default="", help="Credential ID to withdraw")
    p.add_argument("--reason", default="", help="reason shown for a withdrawn document")
    args = p.parse_args(argv)

    if args.revoke:
        cid = args.revoke.strip().upper()
        path = record_path(cid)
        if not os.path.exists(path):
            sys.exit("No record for %s" % cid)
        data = json.load(io.open(path, encoding="utf-8"))
        data["status"] = "revoked"
        data["revokedOn"] = datetime.date.today().isoformat()
        data["revokedReason"] = args.reason
        write_json(path, data)
        print("Withdrawn: %s" % cid)
        print("  %s" % path)
        return

    if args.qr_only:
        cid = (args.id or "").strip().upper()
        if not cid:
            sys.exit("--qr-only needs --id")
        url, out = make_qr(cid, with_logo=not args.no_logo, style=args.style)
        print("QR for %s\n  %s\n  %s" % (cid, url, out))
        return

    if not args.name or not args.role:
        sys.exit("--name and --role are required")

    cid = (args.id or "").strip().upper() or make_id(args.code)
    path = record_path(cid)
    if os.path.exists(path):
        sys.exit("A record for %s already exists: %s" % (cid, path))

    data = {
        "id": cid,
        "status": "active",
        "document": args.document,
        "reference": args.reference,
        "name": args.name,
        "role": args.role,
        "domain": args.domain,
        "institution": args.institution,
        "university": args.university,
        "issued": args.issued,
        "start": args.start,
        "end": args.end,
        "duration": args.duration,
        "mode": args.mode,
        "focus": args.focus,
        "note": args.note,
    }
    write_json(path, data)
    url, out = make_qr(cid, with_logo=not args.no_logo, style=args.style)

    print("Credential ID : %s" % cid)
    print("Record        : %s" % path)
    print("QR image      : %s" % out)
    print("Verify URL    : %s" % url)
    print("")
    print("Put the Credential ID and this QR image on the document, then commit")
    print("and push the website so the page goes live.")


if __name__ == "__main__":
    main()
