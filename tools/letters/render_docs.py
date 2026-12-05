#!/usr/bin/env python
"""Fill the internship document templates and print them to PDF.

The templates in this folder are the company profile and the internship job
description. They are plain HTML with {{TOKENS}}; this script fills the tokens
and prints each one to A4 PDF using headless Edge (or Chrome).

    python tools/letters/render_docs.py ^
        --candidate "Vaibhav Sudhakar Ingle" ^
        --ref-jd "SCPL/HR/JD/2026/1205" ^
        --out "C:/Users/win10/Downloads"

Add --profile-only or --jd-only to render just one of them. The company profile
has nothing student-specific in it, so the same PDF can be sent to every college.
"""

import argparse
import datetime
import io
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))

BROWSERS = [
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
]


def find_browser():
    for b in BROWSERS:
        if os.path.exists(b):
            return b
    found = shutil.which("msedge") or shutil.which("chrome")
    if found:
        return found
    sys.exit("Could not find Edge or Chrome to print the PDF.")


def render(template, out_pdf, tokens):
    src = io.open(os.path.join(HERE, template), encoding="utf-8").read()
    for k, v in tokens.items():
        src = src.replace("{{%s}}" % k, v)
    left = [t for t in ("DATE", "REF_CP", "REF_JD", "CANDIDATE") if "{{%s}}" % t in src]
    if left:
        print("  warning: unfilled tokens %s" % ", ".join(left))

    # write the filled copy beside the template so common.css and the logo resolve
    tmp = os.path.join(HERE, "_filled_" + template)
    io.open(tmp, "w", encoding="utf-8", newline="\n").write(src)
    try:
        subprocess.run([
            find_browser(), "--headless=new", "--disable-gpu",
            "--no-pdf-header-footer",
            "--user-data-dir=" + tempfile.mkdtemp(prefix="scpl-pdf-"),
            "--print-to-pdf=" + out_pdf,
            "file:///" + tmp.replace("\\", "/"),
        ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    finally:
        if os.path.exists(tmp):
            os.remove(tmp)
    print("  %s" % out_pdf)


def main():
    today = datetime.date.today()
    p = argparse.ArgumentParser(description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--candidate", default="", help="student's full name (job description only)")
    p.add_argument("--ref-jd", default="SCPL/HR/JD/%d/%s" % (today.year, today.strftime("%m%d")))
    p.add_argument("--ref-cp", default="SCPL/HR/CP/%d" % today.year)
    p.add_argument("--date", default=today.strftime("%d %B %Y"))
    p.add_argument("--out", default=os.path.join(os.path.expanduser("~"), "Downloads"))
    p.add_argument("--profile-only", action="store_true")
    p.add_argument("--jd-only", action="store_true")
    a = p.parse_args()

    os.makedirs(a.out, exist_ok=True)
    tokens = {"DATE": a.date, "REF_CP": a.ref_cp, "REF_JD": a.ref_jd,
              "CANDIDATE": a.candidate or "_______________________"}

    if not a.jd_only:
        print("Company profile")
        render("profile.html", os.path.join(a.out, "Satpuda Core - Company Profile.pdf"), tokens)

    if not a.profile_only:
        if not a.candidate:
            print("Job description (no --candidate given, leaving the name blank)")
        else:
            print("Job description")
        name = "Satpuda Core - Internship Job Description - AWS Cloud Engineer"
        if a.candidate:
            name += " - " + a.candidate
        render("jd.html", os.path.join(a.out, name + ".pdf"), tokens)


if __name__ == "__main__":
    main()
