#!/usr/bin/env python
"""Issue an offer letter: credential record, QR code, PDF and print-safe copy.

One command does the whole job for one person:

    python tools/letters/issue_letter.py tools/letters/people/prasad.json

It will
  1. make a Credential ID (unless the JSON already carries one),
  2. write assets/data/verify/<ID>.json so satpudacore.in/verify/<ID> works,
  3. draw the QR code for that URL,
  4. fill letter.html and print it to A4 PDF,
  5. write a flattened copy that printers accept.

Commit and push the website afterwards, or the QR will open "No record found".

Fields left empty in the JSON print as a dotted line on the letter and are
hidden on the verification page, so a letter can be issued before, say, the
start date is settled - but fill them in before the student submits it.
"""

import argparse
import datetime
import io
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))          # so new_credential can be imported

from new_credential import make_id, make_qr, record_path, write_json, BASE_URL  # noqa: E402
from flatten_pdf import flatten                                                  # noqa: E402

DOTTED = '<span class="fill">&nbsp;</span>'
BROWSERS = [
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
]


def browser():
    for b in BROWSERS:
        if os.path.exists(b):
            return b
    sys.exit("Could not find Edge or Chrome to print the PDF.")


def fmt_date(iso):
    if not iso:
        return ""
    try:
        return datetime.date.fromisoformat(iso).strftime("%d %B %Y")
    except ValueError:
        return iso


def main():
    p = argparse.ArgumentParser(description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("person", help="JSON file describing the person and the internship")
    p.add_argument("--out", default=os.path.join(os.path.expanduser("~"), "Downloads"))
    p.add_argument("--style", choices=["plain", "gradient"], default="gradient")
    p.add_argument("--no-flatten", action="store_true")
    p.add_argument("--sign", action="store_true",
                   help="stamp and sign the document using tools/letters/signature/")
    a = p.parse_args()

    d = json.load(io.open(a.person, encoding="utf-8"))
    cid = (d.get("id") or "").strip().upper() or make_id(d.get("code", "GEN"))

    # Pin a freshly minted ID back into the person file straight away. Without this
    # every re-run mints another one, leaving orphan verification records behind and
    # changing the QR on a letter that may already have been sent.
    if d.get("id") != cid:
        d["id"] = cid
        d = {k: d[k] for k in ["id"] + [k for k in d if k != "id"]}
        io.open(a.person, "w", encoding="utf-8", newline="\n").write(
            json.dumps(d, indent=2, ensure_ascii=False) + "\n")
        print("Credential ID %s pinned into %s" % (cid, os.path.basename(a.person)))

    # 1. the verification record - only what confirms the document, never roll numbers
    rec = {
        "id": cid,
        "status": "active",
        "document": d.get("document", "Internship Offer Letter"),
        "reference": d.get("reference", ""),
        "name": d["name"],
        "role": d.get("role", ""),
        "domain": d.get("domain", ""),
        "institution": d.get("institution", ""),
        "university": d.get("university", ""),
        "issued": d.get("issued", datetime.date.today().isoformat()),
        "start": d.get("start", ""),
        "end": d.get("end", ""),
        "duration": d.get("duration", ""),
        "mode": d.get("mode", ""),
        "focus": d.get("focus", []),
        "note": d.get("note", ""),
    }
    path = record_path(cid)
    write_json(path, rec)
    print("Credential ID : %s" % cid)
    print("Record        : %s" % path)

    # 2. the QR code
    url, qr_path = make_qr(cid, style=a.style)
    print("QR image      : %s" % qr_path)
    print("Verify URL    : %s" % url)

    # 3. fill the letter
    # The scanned signature and stamp live in tools/letters/signature/, which is
    # git-ignored. They are only applied when --sign is passed, so a document is
    # never signed by accident.
    # The scanned signature and stamp live in tools/letters/signature/, which is
    # git-ignored. They are only applied when --sign is passed, so a document is
    # never signed by accident. Each token carries its own wrapper so the stamp
    # can sit outside the flow while the signature takes a slot under the label.
    sign_html = seal_html = ""
    if a.sign:
        sigdir = os.path.join(HERE, "signature")
        sp = os.path.join(sigdir, "signature.png")
        tp = os.path.join(sigdir, "stamp.png")
        if os.path.exists(tp):
            seal_html = ('<div class="stampslot"><img src="%s"></div>'
                         % os.path.abspath(tp).replace("\\", "/"))
        if os.path.exists(sp):
            sign_html = ('<div class="signslot"><img src="%s"></div>'
                         % os.path.abspath(sp).replace("\\", "/"))
        if not sign_html and not seal_html:
            print("  --sign given but tools/letters/signature/ holds neither file")
    if not seal_html:
        seal_html = '<div class="sealslot"><div class="seal">COMPANY<br>SEAL</div></div>'
    if not sign_html:
        sign_html = '<div class="signslot"></div>'

    chip_cls = d.get("chip_class", "chip")
    # the chips cycle through four colours, as on the first letter
    chips = "".join('<span class="%s c%d">%s</span>' % (chip_cls, i % 4, f)
                    for i, f in enumerate(d.get("focus", [])))
    first = d.get("first_name") or d["name"].split()[0]
    tokens = {
        "DOCTITLE": d.get("doctitle", "Internship Offer Letter"),
        "REF": d.get("reference", ""),
        "DATE": fmt_date(rec["issued"]),
        "ROLE": d.get("role", ""),
        "ROLE_SHORT": d.get("role_short") or d.get("role", ""),
        "CANDIDATE": d["name"],
        "FIRST_NAME": first,
        "DOMAIN": d.get("domain", ""),
        "INSTITUTION": d.get("institution", ""),
        "UNIVERSITY": d.get("university", ""),
        "ROLL_COLLEGE": d.get("roll_college", ""),
        "ROLL_UNIVERSITY": d.get("roll_university", ""),
        "ENROLLMENT": d.get("enrollment", ""),
        "START": fmt_date(d.get("start", "")),
        "DURATION": d.get("duration", ""),
        "MODE": d.get("mode", ""),
        "HOURS": d.get("hours", ""),
        "FOCUS_CHIPS": chips,
        "CREDENTIAL_ID": cid,
        "QR": qr_path.replace("\\", "/"),
        "INTRO": d.get("intro", ""),
        "BODY": d.get("body", ""),
        "SIGNATORY": d.get("signatory", ""),
        "SIGNATORY_ROLE": d.get("signatory_role", ""),
        "SEAL": seal_html,
        "SIGN_IMG": sign_html,
    }
    never_dotted = {"FOCUS_CHIPS", "INTRO", "BODY", "QR", "SEAL", "SIGN_IMG"}
    template = d.get("template", "letter.html")
    src = io.open(os.path.join(HERE, template), encoding="utf-8").read()
    for k, v in tokens.items():
        if not v and k not in never_dotted:
            v = DOTTED
        src = src.replace("{{%s}}" % k, v)

    tmp = os.path.join(HERE, "_filled_" + template)
    io.open(tmp, "w", encoding="utf-8", newline="\n").write(src)

    os.makedirs(a.out, exist_ok=True)
    base = "Satpuda Core %s - %s" % (tokens["DOCTITLE"], d["name"])
    pdf = os.path.join(a.out, base + ".pdf")
    try:
        subprocess.run([
            browser(), "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
            "--user-data-dir=" + tempfile.mkdtemp(prefix="scpl-letter-"),
            "--print-to-pdf=" + pdf, "file:///" + tmp.replace("\\", "/"),
        ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    finally:
        if os.path.exists(tmp):
            os.remove(tmp)
    print("Letter        : %s" % pdf)

    if not a.no_flatten:
        flat = os.path.join(a.out, base + " (print-safe).pdf")
        flatten(pdf, flat)

    print("")
    print("Now commit and push the website so %s goes live." % url)


if __name__ == "__main__":
    main()
