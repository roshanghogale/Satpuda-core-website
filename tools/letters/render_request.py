#!/usr/bin/env python
"""Render the internship approval request (the letter a student-founder sends
to the Department, disclosing that they are a director of the organisation).

    python tools/letters/render_request.py tools/letters/people/roshan.json

Fields left empty print as a dotted line, so the letter can be printed and the
remaining details filled in by hand.
"""
import argparse, io, os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
DOTTED = '<span class="fill">&nbsp;</span>'
FIELDS = ["REF", "DATE", "CANDIDATE", "INSTITUTION", "ROLL_COLLEGE", "ROLL_UNIVERSITY",
          "ENROLLMENT", "ROLE", "PROJECT", "MENTOR", "START", "MODE", "SIGNATORY"]
BROWSERS = [r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
            r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
            r"C:\Program Files\Google\Chrome\Application\chrome.exe"]


def main():
    import json
    p = argparse.ArgumentParser(description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("person")
    p.add_argument("--out", default=os.path.join(os.path.expanduser("~"), "Downloads"))
    a = p.parse_args()

    d = json.load(io.open(a.person, encoding="utf-8"))
    s = io.open(os.path.join(HERE, "disclosure.html"), encoding="utf-8").read()
    for k in FIELDS:
        s = s.replace("{{%s}}" % k, d.get(k.lower()) or DOTTED)

    tmp = os.path.join(HERE, "_filled_request.html")
    io.open(tmp, "w", encoding="utf-8", newline="\n").write(s)
    browser = next((b for b in BROWSERS if os.path.exists(b)), None)
    if not browser:
        sys.exit("Could not find Edge or Chrome to print the PDF.")
    os.makedirs(a.out, exist_ok=True)
    out = os.path.join(a.out, "Satpuda Core - Internship Approval Request - %s.pdf" % d["candidate"])
    try:
        subprocess.run([browser, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                        "--user-data-dir=" + tempfile.mkdtemp(prefix="scpl-req-"),
                        "--print-to-pdf=" + out, "file:///" + tmp.replace("\\", "/")],
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    finally:
        os.path.exists(tmp) and os.remove(tmp)
    print(out)


if __name__ == "__main__":
    main()
