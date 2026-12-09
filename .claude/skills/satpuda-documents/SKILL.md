---
name: satpuda-documents
description: Issue a Satpuda Core offer letter, internship certificate or other document on the company letterhead, with a Credential ID, a verification QR and a one-page print-safe PDF. Use whenever a letter or certificate is being created, restyled or re-issued for a student, intern or employee.
---

# Satpuda Core letterhead documents

Every document the company issues is produced from a template in `tools/letters/`,
printed on the real letterhead, and carries a Credential ID whose QR resolves to
`https://satpudacore.in/verify/<ID>`. Do not hand-build a one-off PDF — go through
the issuer so the record, the QR and the PDF stay in step.

## Issue a document

```
python tools/letters/issue_letter.py tools/letters/people/<name>.json
```

That single command creates the verification record, draws the QR, fills the
template, prints the PDF to the user's Downloads folder and writes a flattened
`(print-safe)` copy beside it. Print the `(print-safe)` one — the regular PDF
keeps live text but some printer drivers choke on its gradients.

### The person file

```json
{
  "id": "SCPL-SDE26-DGRT9R",          // omit on a first issue; pin it afterwards
  "code": "SDE",                       // 3 letters, used in the generated ID
  "template": "letter.html",           // or "certificate.html"
  "chip_class": "chip",                // "cchip" for certificate.html
  "document": "Internship Offer Letter",
  "doctitle": "Internship Offer Letter",
  "reference": "SCPL/HR/OL/2026/1210",
  "issued": "2026-12-09",
  "name": "...", "first_name": "...",
  "role": "Software Engineer (Intern)", "role_short": "Software Engineer",
  "domain": "Software Development",
  "roll_college": "", "roll_university": "", "enrollment": "",
  "institution": "Sadhana Shikshan Mandal's Saraswati College, Shegaon",
  "university": "Sant Gadge Baba Amravati University (SGBAU), Amravati",
  "start": "", "duration": "Six months (24 weeks)",
  "hours": "Approximately 30 hours per week", "mode": "",
  "focus": ["..."],                    // chips; they cycle through four colours
  "intro": "<p>...</p>",               // letter only
  "body":  "<p>...</p>",               // certificate only
  "signatory": "", "signatory_role": "Authorized Signatory"
}
```

Any empty field becomes a dotted line to be filled in by hand — except
`focus`, `intro`, `body` and `qr`. **Pin the generated `id` back into the file**
after the first issue, or re-issuing mints a second ID and the printed QR dies.

A certificate needs its **own** Credential ID, separate from the offer letter —
an offer and a completion are two different claims.

## The letterhead, measured

`tools/letters/assets/letterhead.png` is the A4 render of the company
letterhead. Its own rules were measured off the artwork and the templates are
built to them — do not guess these numbers:

| | |
|---|---|
| Header navy rule | 49.10 – 49.87 mm |
| Footer rule | 267.11 – 267.96 mm |
| Both rules span | 11.01 mm → 200.26 mm |

So every template uses:

```css
.inner { position: absolute; left: 11mm; right: 9.8mm; top: 54mm; bottom: 34mm; }
```

Content is flush with the rules left and right, with 4 mm of air above and below.
**That leaves 209 mm of height.** Anything that does not fit must be tightened,
not allowed to run over — the footer block is anchored to the bottom and silently
overlaps whatever grows into it.

## The house style

Both templates share it; keep any new one consistent.

- **Fonts** — Inter for everything, Playfair Display for the document title,
  Great Vibes for the recipient's name.
- **Colours** — purple `#6d28d9`, blue `#1d4ed8`, magenta `#a21caf`,
  green `#047857`, navy text `#141c3a`, muted `#767f99`.
- **Ref. No. / Date of Issue** as rounded pills at the top, purple left, blue right.
- **Title** centred in Playfair, with a gradient rule and a rotated diamond under it.
- **Recipient's name** in Great Vibes with a purple→blue gradient.
- **Focus chips** cycling `c0`–`c3` through the four colours.
- **Verify block** — QR, green shield icon, "SCAN TO VERIFY", Credential ID in
  magenta, globe icon and `www.satpudacore.in`.
- **Signature area** — dashed "COMPANY SEAL" circle above the signature rules.

### Great Vibes clips if you let it

The name's gradient is painted with `background-clip: text`, which clips to the
**line box**. A tight `line-height` cuts the ascenders and descenders clean off.
Use `line-height: 1.55`–`1.75` and pull the block back with negative margins so
the tall box costs no extra page height.

## Check before delivering

Never deliver a document without running these:

```
python - <<'PY'
import glob, numpy as np, cv2, pypdfium2 as pdfium
for f in glob.glob(r"C:/Users/win10/Downloads/Satpuda Core*.pdf"):
    if "print-safe" in f: continue
    d = pdfium.PdfDocument(f)
    img = d[0].render(scale=4).to_pil().convert("RGB"); W, H = img.size
    ink = (255 - np.array(img).astype(int)).max(axis=2) > 25
    rows = ink[:, int(12/210*W):int(199/210*W)].sum(axis=1)
    mm = lambda v: int(v/297*H)
    b = np.nonzero(rows[mm(51):mm(266)] > 3)[0]
    g = np.array(d[0].render(scale=3).to_pil().convert("L")); qr = ""
    for t in (235, 215, 195, 175, 155):
        _, bw = cv2.threshold(g, t, 255, cv2.THRESH_BINARY)
        qr, _, _ = cv2.QRCodeDetector().detectAndDecode(bw)
        if qr: break
    print(f.split(" - ")[-1], "pages", len(d),
          "content %.1f..%.1fmm" % (51+b[0]/H*297, 51+b[-1]/H*297), "qr", qr or "FAIL")
PY
```

- **one page**, always
- **content between 54.0 mm and 263.0 mm** — outside that it is overlapping the
  letterhead or the footer block
- **the QR decodes** to the right Credential ID

## Signing and stamping

The director's scanned signature and the round company stamp live in
`tools/letters/signature/` as `signature.png` and `stamp.png` — transparent PNGs,
deskewed, with the paper matted out. **That folder is git-ignored and must stay
that way.** Anyone holding those two files can sign anything as the company.

They are applied only when `--sign` is passed:

```
python tools/letters/issue_letter.py tools/letters/people/<name>.json --sign
```

Without the flag the document prints with blank signature rules and a dashed
"COMPANY SEAL" placeholder, which is the default — a document is never signed by
accident. The stamp straddles the rule on the left, the signature sits over it on
the right, and `signatory` / `signatory_role` print underneath.

**Never sign a document with the signature of the person receiving it.** Roshan's
own offer letter is issued without `--sign`; another director signs it by hand.

### If the marks ever need re-scanning

The flatbed is reachable through WIA from PowerShell (`WIA.DeviceManager`,
property 6146 = colour intent, 6147/6148 = DPI, 6151/6152 = extent). 300 DPI
colour is enough. Then:

1. **Look at the whole scan before processing it.** Anything on the glass gets
   scanned — ID cards, other people's documents. Crop to the marks and delete the
   raw file immediately.
2. Flatten the paper by dividing the grey channel by a `medianBlur(101)` of itself,
   threshold around 195, and take the alpha from the stroke density.
3. Deskew a signature with PCA on its ink. **Deskew a round stamp by searching
   rotations for the one that maximises the row-projection variance of the centre
   text only** (inner 0.47 of the radius, so the ring is excluded) — PCA picks up
   the ring and lands ~30 degrees out. Then check both that angle and +180, since
   neither method knows which way is up.

## Signing and stamping

The director's scanned signature and the round company stamp live in
`tools/letters/signature/` as `signature.png` and `stamp.png` — transparent PNGs,
deskewed, cropped to their ink and matted off the paper. **That folder is
git-ignored and must stay that way.** Anyone holding those two files can sign
anything as the company.

They are applied only when `--sign` is passed:

```
python tools/letters/issue_letter.py tools/letters/people/<name>.json --sign
```

Without the flag the document prints with blank rules and a dashed
"COMPANY SEAL" placeholder — a document is never signed by accident.

### Sizes and placement

**The stamp prints at the diameter it was impressed at: 36 mm.** Crop the PNG to
its ink bounds first — rotation leaves transparent padding, and a `width: 36mm`
on a padded canvas shrinks the actual circle to about 25 mm, which is the mistake
that made it look wrong. The signature prints 46 mm wide.

The company column is 60 mm and stacks top to bottom: **stamp, rule,
`Authorized Signatory`, `For Satpuda Core Private Limited`, then the signature
underneath.** There is no Date row on either side and no personal name on the
company side — whoever signs is identified by the signature itself.

**The stamp is outside the flow.** `.stampslot` is `height: 0` with the image
absolutely positioned above the rule, so adding a stamp never pushes the content
above it up the page — a real stamp is pressed down on top of what is already
printed, and overlapping the chips or body text is correct, not a bug. The dashed
placeholder is positioned the same way so signed and unsigned documents lay out
identically.

The signature's slot must be at least as tall as the signature renders or it
overflows into the stamp: at 30 mm wide the 786x415 scan is about 16 mm tall, so
the slot is 15 mm with 1.5 mm of padding.

**Never sign a document with the signature of the person receiving it.** Roshan's
own offer letter is issued without `--sign`; another director signs it by hand.

### If the marks ever need re-scanning

The flatbed is reachable through WIA from PowerShell (`WIA.DeviceManager`,
property 6146 = colour intent, 6147/6148 = DPI, 6151/6152 = extent). 300 DPI
colour is enough. Then:

1. **Look at the whole scan before processing it.** Anything on the glass gets
   scanned — ID cards, other people's documents. Crop to the marks and delete the
   raw file immediately.
2. Flatten the paper by dividing the grey channel by a `medianBlur(101)` of itself,
   threshold around 195, and take the alpha from the stroke density.
3. Deskew a signature with PCA on its ink. **Deskew a round stamp by searching
   rotations for the one that maximises the row-projection variance of the centre
   text only** (inner 0.47 of the radius, so the ring is excluded) — PCA picks up
   the ring and lands ~30 degrees out. Then check both that angle and +180, since
   neither method knows which way is up.

## Signing and stamping

The director's scanned signature and the round company stamp live in
`tools/letters/signature/` as `signature.png` and `stamp.png` — transparent PNGs,
deskewed, cropped to their ink and matted off the paper. **That folder is
git-ignored and must stay that way.** Anyone holding those two files can sign
anything as the company.

They are applied only when `--sign` is passed:

```
python tools/letters/issue_letter.py tools/letters/people/<name>.json --sign
```

Without the flag the document prints with blank rules and a dashed
"COMPANY SEAL" placeholder — a document is never signed by accident.

### Sizes and placement

**The stamp prints at the diameter it was impressed at: 36 mm.** Crop the PNG to
its ink bounds first — rotation leaves transparent padding, and a `width: 36mm`
on a padded canvas shrinks the actual circle to about 25 mm, which is the mistake
that made it look wrong. The signature prints 46 mm wide.

The company column is 60 mm and stacks top to bottom: **stamp space, then the
signature below it, then the rule, then `Authorized Signatory` /
`For Satpuda Core Private Limited`.** The label stays generic — no personal name
and no designation on the company side. The stamp is free to ride up over the
chips and body text above it; that is what a real one does, and it is not a bug.

The signature's slot must be at least as tall as the signature renders, or it
overflows upward and collides with the stamp: at 32 mm wide the 786x415 scan is
about 17 mm tall, so the slot is 18 mm.

**Never sign a document with the signature of the person receiving it.** Roshan's
own offer letter is issued without `--sign`; another director signs it by hand.

### If the marks ever need re-scanning

The flatbed is reachable through WIA from PowerShell (`WIA.DeviceManager`,
property 6146 = colour intent, 6147/6148 = DPI, 6151/6152 = extent). 300 DPI
colour is enough — at that resolution 1 px is 1/300 inch, which is how the real
sizes above were measured. Then:

1. **Look at the whole scan before processing it.** Anything left on the glass
   gets scanned — ID cards, other people's documents. Crop to the marks and
   delete the raw file immediately.
2. Flatten the paper by dividing the grey channel by a `medianBlur(101)` of
   itself, threshold around 195, take the alpha from stroke density, and colour
   the strokes with the median of the darkest ones.
3. Deskew a signature with PCA on its ink. **Deskew a round stamp by searching
   rotations for the one that maximises the row-projection variance of the centre
   text only** (inner 0.47 of the radius, so the ring is excluded) — PCA picks up
   the ring and lands about 30 degrees out. Then check that angle and +180, since
   neither method knows which way is up.
4. Crop the result to its ink bounds before saving.

## Rules that are not style

- A verification record holds name, role, institution, university, dates and
  status **only**. Never roll numbers, enrolment numbers, phone numbers,
  addresses, emails or marks — the record is public to anyone who scans.
- **A certificate states a period that has actually been worked.** Never issue
  one before the internship ends, and never invent the dates.
- A student who is also a director of the company does not sign their own
  document. Another director signs, and the Industry Mentor is somebody else —
  that mentor files the monthly evaluations worth 30% of the student's marks.
  See `tools/letters/disclosure.html` for the declaration that goes to the college.
- `/tools` is kept off the public site by a rule in `_redirects`, so the blank
  letterhead is not downloadable.
