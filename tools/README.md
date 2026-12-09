# Credential tools

Every offer letter, internship certificate and experience letter we issue carries
a **Credential ID** and a **QR code**. The QR code opens

    https://satpudacore.in/verify/<CREDENTIAL-ID>

That page is `verify.html`. It reads the ID from the address and looks it up in
`assets/data/verify/<CREDENTIAL-ID>.json`, then shows a Verified / Withdrawn /
No record found card.

## Issue a new document

```
python tools/new_credential.py --code AWS \
  --name "Student Name" \
  --role "AWS Cloud Engineer (Intern)" \
  --document "Internship Offer Letter" \
  --reference "SCPL/HR/OL/2026/1210" \
  --domain "Cloud Computing (AWS)" \
  --institution "College name" \
  --university "University name" \
  --start 2026-12-15 --end 2027-02-15 \
  --duration "2 months" --mode "Remote" \
  --focus "Amazon EC2" --focus "Amazon S3" \
  --style gradient
```

It prints the Credential ID, writes the JSON record and saves the QR image under
`tools/qr/`. Put both on the letter, then commit and push — the verification page
is live as soon as Cloudflare finishes the deploy.

`--style gradient` draws the QR in the company violet-to-cyan; leave it out for
plain dark navy. Either way the QR is error-correction level H, so the logo in
the middle does not stop it scanning.

## QR for a document that already exists

```
python tools/new_credential.py --qr-only --id SCPL-AWS26-Z7A6E2 --style gradient
```

## Withdraw a document

```
python tools/new_credential.py --revoke SCPL-AWS26-Z7A6E2 --reason "Internship not taken up"
```

The page then shows the document as **withdrawn** instead of valid. Never delete
the JSON file — a deleted file reads as "no record found", which makes a document
we really did issue look like a fake.

## What goes in a record

Only what someone needs to confirm the document: name, role, institution,
university, dates, status. **Never** roll numbers, enrolment numbers, phone
numbers, addresses, e-mail addresses or marks — these files are public.

# Internship documents

`tools/letters/` holds the HTML templates for the two documents a college asks
for alongside the offer letter:

- `profile.html` — Satpuda Core company profile (nothing student-specific in it,
  so the same PDF goes to every college)
- `jd.html` — internship job description, AWS Cloud Engineer (Intern)

Render both to A4 PDF with headless Edge or Chrome:

```
python tools/letters/render_docs.py --candidate "Student Name" --ref-jd "SCPL/HR/JD/2026/1210"
```

The PDFs land in your Downloads folder. `--profile-only` / `--jd-only` render
one of them; `--out` chooses a different folder.

Edit the HTML directly to change the wording — `common.css` styles both, and the
`{{DATE}}`, `{{REF_CP}}`, `{{REF_JD}}` and `{{CANDIDATE}}` tokens are filled by
the script. For a different role, copy `jd.html` and rewrite sections 1 to 6.

## Putting a verification QR on a letter that is already a PDF

`tools/letters/swap_qr.py` paints out the QR square on a rendered offer letter
and drops a new one in its place, leaving the rest of the page untouched:

```
python tools/letters/swap_qr.py "letter.pdf" "tools/qr/SCPL-AWS26-Z7A6E2-gradient.png" "letter-new.pdf"
```

Two things matter for the result to print:

- **Keep the source PDF's version.** pypdf writes `%PDF-1.3` by default. These
  letters use an ICCBased colour space and a soft mask, which are PDF 1.4
  features — a file that claims 1.3 while using them is invalid. Viewers show it
  anyway; print drivers reject it. The script now copies the source header.
- **Rewrite the merged file with qpdf** (`pikepdf.open(...).save(..., linearize=True)`).
  It normalises everything the merge left behind, and comes out smaller.

## When a letter will not print

Letters built from HTML by headless Chrome come out full of soft masks,
semi-transparent fills and shading patterns. The December 2026 offer letter has
three luminosity soft masks, seven different alpha levels and twenty-six
patterns on one page. Screen viewers render all of it; printer drivers and
print-shop RIPs often refuse the job or print a blank sheet, because PostScript
has no native transparency and the driver has to flatten it first.

Flatten it yourself instead:

```
python tools/letters/flatten_pdf.py "letter.pdf"
```

That writes `letter (print-safe).pdf` — one lossless 300 dpi image per page, no
fonts, no transparency, no patterns, same A4 size. The QR code still scans. The
text is no longer selectable, so send the normal PDF by e-mail and print this one.

## Issue a letter end to end

`tools/letters/people/*.json` holds one file per person. One command does
everything — Credential ID, verification record, QR code, PDF and a print-safe
copy:

```
python tools/letters/issue_letter.py tools/letters/people/prasad.json
```

Copy an existing JSON for the next person and edit it. Leave `id` out and a new
Credential ID is generated; keep the `id` that the first run printed and the
letter can be re-issued without the QR changing.

A field left empty prints as a dotted line on the letter and is hidden on the
verification page, so a letter can be drafted before the start date is settled.

**The QR opens "No record found" until the website is pushed.** Commit and push
after issuing.

## A student-founder doing the internship in their own company

The policy allows it — Priority IV covers start-ups, and "encourage
entrepreneurship" is one of its stated objectives. Two things have to be right:

- The student **declares the relationship to the Department up front**.
  `disclosure.html` is that letter. Render it with
  `python tools/letters/render_request.py tools/letters/people/roshan.json`.
- The **Industry Mentor is somebody else**. The mentor submits the monthly
  evaluations that carry 30% of the marks; a student who mentors himself is
  marking his own work, and the internship can be cancelled when that surfaces.

The engagement letter from the company must likewise be signed by a director
other than the student.

## Certificates

`certificate.html` prints on the company letterhead
(`tools/letters/assets/letterhead.png`, the A4 render of
`Satpuda_Core_Letterhead_Updated.pdf`). Its own header ends at 47 mm and its
footer starts at 267 mm, so the content sits between 52 mm and 259 mm.

Issue one exactly like a letter — add `"template": "certificate.html"` and
`"chip_class": "cchip"` to the person's JSON, then:

```
python tools/letters/issue_letter.py tools/letters/people/<name>-certificate.json
```

A certificate needs its **own** Credential ID, separate from the offer letter —
leave `id` out of the certificate JSON so a new one is generated.

**A certificate states a period that has actually been worked.** Fill `body`
with the real start and end dates; never issue one before the internship ends,
and never let the student sign it as the company.

---

The whole letterhead pipeline — geometry, house style, the issue command, the
checks to run before delivering, and the rules about what a record may contain —
is written up as a skill in `.claude/skills/satpuda-documents/SKILL.md`.
