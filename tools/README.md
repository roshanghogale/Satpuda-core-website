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
