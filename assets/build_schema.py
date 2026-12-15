"""
Build Schema.org JSON-LD for Satpuda Core site.

Follows schema.org guidance:
- JSON-LD format (https://schema.org/docs/gs.html)
- One top-level entity per <script> for validator visibility
- Full Organization + WebSite each get their own @id in dedicated scripts
- Other entities use embedded name/url refs (no @id) so the validator lists Org/WebSite separately
- ISO 8601 dates, schema.org enumeration URLs for availability
- FAQPage always last script block
"""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://satpudacore.in"
ORG_ID = f"{SITE}/#organization"
WEBSITE_ID = f"{SITE}/#website"
FAQ_ID = f"{SITE}/#faq"

# Embedded refs for secondary blocks — avoids validator merging Org/WebSite away.
ORG_REF = {
    "@type": "Organization",
    "name": "Satpuda Core Private Limited",
    "url": SITE,
}
WEBSITE_REF = {
    "@type": "WebSite",
    "name": "Satpuda Core Private Limited",
    "url": SITE,
}

COMPANY_DESCRIPTION = (
    "Satpuda Core Private Limited builds custom websites, Android applications, iOS and Mac "
    "applications, Windows desktop software, and other technology products for businesses. "
    "We also provide three software products. SatpudaCore Medical Management runs medical "
    "stores and pharmacies: ₹12,999 paid once for PC, Android and web together, with no "
    "yearly renewal and an optional ₹1,200 AMC. Satpuda Core Health is hospital management software "
    "for hospitals, nursing homes and clinics bought once at ₹14,999 before GST, with free "
    "lifetime updates and an optional ₹1,200 AMC. Satpuda Core Health Plus is the plan-based "
    "hospital build, on seven monthly plans from ₹499 to ₹5,999 before GST. All of them have "
    "Windows and Android apps for receptionists and doctors on tablets and phones. More SaaS, "
    "including hotel management, is coming soon."
)

WEBSITE_DESCRIPTION = (
    "Official website of Satpuda Core Private Limited — custom websites, Android, iOS, Mac "
    "and desktop software development, and three software products: SatpudaCore Medical "
    "Management, Satpuda Core Health and Satpuda Core Health Plus hospital management "
    "software. Billing | Management | Simplified."
)

HEALTH_PLANS = [
    ("Clinic", "499", "Single-doctor OPD clinic. No beds, 2 GB file storage. "
     "\u20b94,999 per year. One-time setup \u20b92,999."),
    ("Clinic Plus", "999", "Polyclinic with several doctors and a laboratory. No beds, 5 GB file "
     "storage. \u20b99,999 per year. One-time setup \u20b94,999."),
    ("Day-care centre", "799", "Dialysis, physiotherapy or chemotherapy centre. 10 beds, 5 GB "
     "file storage. \u20b97,999 per year. One-time setup \u20b94,999."),
    ("Hospital", "1999", "Up to 20 beds, with IPD wards, hospital stock, obstetrics, vaccination "
     "and insurance or scheme claims. 15 GB file storage. \u20b919,999 per year. One-time setup "
     "\u20b99,999. Up to four technician visits a year included."),
    ("Hospital Plus", "3499", "20 to 50 beds, adding the operation theatre, radiology, casualty, "
     "newborn or NICU, day-care sessions and charity modules. 30 GB file storage. \u20b934,999 "
     "per year. One-time setup \u20b919,999. Up to four technician visits a year included."),
    ("Hospital Plus X-ray", "3999", "Hospital Plus with X-ray and sonography and 100 GB of file "
     "storage for films. 50 beds. \u20b939,999 per year. One-time setup \u20b919,999. "
     "Up to four technician visits a year included."),
    ("Multi-specialty", "5999", "50 to 150 beds with every module switched on, including online "
     "booking and the voice assistant. 60 GB file storage. \u20b959,999 per year. One-time setup "
     "\u20b934,999. Up to four technician visits a year included."),
]

HEALTH_ONETIME_FEATURES = [
    "Patient registration: UHID, photo, mobile, address, ABHA number and ABHA QR, duplicate "
    "check, family linking",
    "Appointments and doctor-wise tokens: walk-in, advance and review visits",
    "Live OPD queue with a TV calling display for the waiting hall, nurse vitals entry, and fee "
    "status before the doctor starts",
    "Consultation: complaints, history, examination, diagnosis quick picks, advice, follow-up",
    "Voice on the doctor's PC: dictate the consultation and give commands by voice",
    "Unlimited prescription formats: A4, A5 or the doctor's own pad, letterhead or pre-printed, "
    "with dose words in Marathi or Hindi",
    "Allergy and duplicate-medicine warnings, with chronic conditions shown on every visit",
    "OPD billing with your own fee list, discounts and receipt numbering, and a day-end "
    "collection summary by cash, UPI and card",
    "Certificates and letters: fitness, sickness and medical, on your letterhead with numbering",
    "Offline-first: registration, queue, consultation and billing keep working without internet "
    "and sync when it returns",
    "Windows app, Android app and any web browser, with the same data on each",
    "Not included, and in Satpuda Core Health Plus instead: IPD and wards, laboratory, "
    "radiology, operation theatre, casualty, maternity, day-care, insurance and government "
    "scheme claims, and stock",
]

HEALTH_MODULES = [
    "Core, always included: patient registration (UHID), patient documents, staff and doctor "
    "logins with permissions, fee list, bills, receipts, certificates, cash closing, reports",
    "OPD, \u20b9100 per month: appointments, token queue, TV token display, vitals, consultation, "
    "prescription with dose words in Marathi or Hindi, follow-up",
    "ABDM (ABHA), free on every plan: create and verify ABHA, Scan and Share QR, link records to "
    "ABHA, request records from other hospitals (M1-M3)",
    "Laboratory, \u20b9250 per month: test list with normal ranges, orders, sample labels, "
    "results with out-of-range in red, doctor approval, report print or link",
    "Vaccination, \u20b9100 per month: IAP and UIP schedule, doses with batch and expiry, due and "
    "overdue lists, vaccination card",
    "Medical store link, \u20b9100 per month: prescriptions and IPD indents go straight to the "
    "medical store and store bills come onto the hospital bill",
    "SMS and WhatsApp, \u20b9100 per month: reminders for follow-ups, appointments, vaccines, lab "
    "reports and dues; share prescriptions and bills on WhatsApp",
    "IPD and wards, \u20b9600 per month: bed board, admission, advance, case paper, doctor notes, "
    "medicine round, automatic daily charges, packages, discharge card, final bill",
    "Hospital stock, \u20b9200 per month: consumables and operation theatre items, purchases, "
    "issues to ward, theatre or patient, low stock and expiry",
    "Obstetrics, \u20b9150 per month: pregnancy register, ANC visits, EDD, high-risk list, labour "
    "partograph, delivery, postnatal care to day 42",
    "Insurance, TPA and schemes, \u20b9300 per month: pre-authorisation, claims, settlement, "
    "MJPJAY, PM-JAY and CGHS packages, cashless guard, credit statements",
    "Operation theatre, \u20b9400 per month: booking, pre-op checklist, anaesthesia record, "
    "operation note templates, implants, charges posted to the bill",
    "Radiology and imaging, \u20b9250 per month: X-ray, sonography, CT and ECG orders, report "
    "templates, radiologist sign-off, image or PDF upload",
    "Casualty and emergency, \u20b9150 per month: triage, unknown patients, MLC register, police "
    "intimation letter, admit or refer",
    "Charity and IPF, \u20b9150 per month: for charitable trust hospitals, indigent and weaker "
    "section cases, concessions, monthly IPF report",
    "Day-care sessions, \u20b9200 per month: dialysis, physiotherapy and chemotherapy plans, "
    "every session recorded, per-session or package charges",
    "Newborn and NICU, \u20b9200 per month: birth record, APGAR, birth vaccines, NICU chart with "
    "warnings, newborn print",
    "Online booking and links, \u20b9150 per month: online OPD booking by QR poster, report and "
    "prescription links, patient feedback",
    "Voice assistant, \u20b9150 per month: dictate prescriptions on the doctor's PC in Marathi, "
    "Hindi or English",
    "Free with every plan: Windows and Android apps, works without internet and syncs by itself, "
    "one set of data across many PCs and phones, nightly backup, software updates, ABDM",
]

HOSPITAL_DESCRIPTION = (
    "Satpuda Core Health Plus is hospital management software for Indian hospitals, nursing "
    "homes and clinics, with Windows and Android apps for receptionists and doctors on tablets "
    "and phones. It is the plan-based build, billed monthly or yearly; the separate one-time "
    "product, Satpuda Core Health, is \u20b914,999 paid once. Health Plus is sold on seven "
    "monthly plans, prices before 18% GST: Clinic \u20b9499 per month, "
    "Day-care centre \u20b9799, Clinic Plus \u20b9999, Hospital (up to 20 beds) \u20b91,999, "
    "Hospital Plus (20 to 50 beds, with operation theatre, radiology and casualty) \u20b93,499, "
    "Hospital Plus X-ray (the same with X-ray, sonography and 100 GB for films) \u20b93,999, and "
    "Multi-specialty (50 to 150 beds, every module) \u20b95,999. Paying for a year costs ten "
    "months, so two months are free. A one-time setup fee of \u20b92,999 to \u20b934,999 applies "
    "depending on the plan. Modules not in a plan can be added on their own from \u20b9100 per "
    "month. A custom plan is Core \u20b9399 plus the modules you pick, with 10 beds and 5 GB "
    "included, minimum \u20b9499 per month. Extra beds cost \u20b9100 per month for every 10 "
    "beds and extra file storage \u20b9199 per month for every 10 GB. ABDM (ABHA) is free on "
    "every plan. Up to four visits by a technician a year are included on the Hospital "
    "plan and above; further visits, and any visit on the Clinic, Clinic Plus and Day-care "
    "centre plans, are charged by the distance and the work, told to you before the visit."
)

MEDICAL_DESCRIPTION = (
    "SatpudaCore Medical Management is billing and management software for medical stores, "
    "pharmacies and veterinary shops from Satpuda Core Private Limited. It covers GST billing, "
    "batch and expiry stock, udhari (credit) accounts, GST returns and the Schedule H register, "
    "and runs on Windows PC, Android and the web, syncing across all three and working offline. "
    "The price is \u20b912,999 paid once. There is no yearly renewal and no AMC is required: "
    "updates are free for life, and calls, WhatsApp and online help are free at all times. "
    "Visits by a technician are free for 2 years from installation; after that a visit is charged "
    "by the distance and the work, quoted before we come, or an optional AMC of \u20b91,200 per "
    "year covers visits instead. A 3-day free demo is available before you pay."
)

HEALTH_ONETIME_DESCRIPTION = (
    "Satpuda Core Health is OPD software for a single doctor \u2014 a clinic, a consulting room "
    "or a doctor's own cabin \u2014 bought once rather than by subscription, with Windows and "
    "Android apps and a web client. It covers patient registration with ABHA, appointments and "
    "doctor-wise tokens, the live OPD queue with a TV calling display, the consultation, voice "
    "dictation on the doctor's PC, prescriptions in Marathi or Hindi dose words, OPD billing and "
    "day-end collection, certificates and letters, and reports. It runs offline-first so the "
    "clinic keeps working without internet. It does not cover IPD or wards, laboratory, "
    "radiology, operation theatre, casualty, maternity, day-care, insurance and government "
    "scheme claims, or stock; those are in Satpuda Core Health Plus. The price is "
    "\u20b914,999 one time \u2014 under \u20b915,000 \u2014 before 18% GST, which is "
    "\u20b917,699 paid once. There is no monthly "
    "fee, no renewal, no per-user charge and no charge for updates: lifetime updates, phone, "
    "WhatsApp and online support are free for as long as you use it. Service in person is free for "
    "the first two years from installation. After that an Annual Maintenance Contract is optional "
    "at \u20b91,200 per year, which covers technician visits whatever the distance; without it "
    "nothing is payable and only a visit in person is charged, quoted before the visit. The "
    "bigger, plan-based hospital build, Satpuda Core Health Plus, is billed monthly from "
    "\u20b9499 instead."
)

ORGANIZATION = {
    "@type": "Organization",
    "@id": ORG_ID,
    "name": "Satpuda Core Private Limited",
    "legalName": "Satpuda Core Private Limited",
    "alternateName": "Satpuda Core",
    "url": SITE,
    "logo": f"{SITE}/assets/logo_icon.png",
    "image": f"{SITE}/assets/logo_icon.png",
    "description": COMPANY_DESCRIPTION,
    "slogan": "Billing | Management | Simplified",
    "foundingDate": "2026-07-28",
    "telephone": "+91-93254-85954",
    "email": "satpudacoreprivatelimited@gmail.com",
    "areaServed": {"@type": "Country", "name": "India"},
    "identifier": {
        "@type": "PropertyValue",
        "propertyID": "CIN",
        "value": "U62013ME2026PTC475941",
    },
    "address": {
        "@type": "PostalAddress",
        "streetAddress": "783 Jalgaon Jamod, Wadshingi",
        "addressLocality": "Jalgaon",
        "addressRegion": "Maharashtra",
        "postalCode": "443402",
        "addressCountry": "IN",
    },
    "contactPoint": [
        {
            "@type": "ContactPoint",
            "telephone": "+91-93254-85954",
            "contactType": "customer service",
            "email": "satpudacoreprivatelimited@gmail.com",
            "areaServed": "IN",
            "availableLanguage": ["English", "Hindi", "Marathi"],
        },
        {
            "@type": "ContactPoint",
            "telephone": "+91-70588-74807",
            "contactType": "sales",
            "email": "satpudacoreprivatelimited@gmail.com",
            "areaServed": "IN",
            "availableLanguage": ["English", "Hindi", "Marathi"],
        },
    ],
    "knowsAbout": [
        "Custom website development",
        "Android application development",
        "iOS application development",
        "Mac application development",
        "Desktop software development",
        "SatpudaCore Medical Management",
        "Medical store management SaaS",
        "SatpudaCore Hospital Management",
        "Hospital management SaaS",
        "Hotel management SaaS",
        "Business management SaaS",
        "Custom software development",
    ],
}

WEBSITE = {
    "@type": "WebSite",
    "@id": WEBSITE_ID,
    "url": SITE,
    "name": "Satpuda Core Private Limited",
    "alternateName": "Satpuda Core",
    "description": WEBSITE_DESCRIPTION,
    "inLanguage": ["en-IN", "hi-IN", "mr-IN"],
    "publisher": dict(ORG_REF),
    "copyrightHolder": dict(ORG_REF),
}

APPS = [
    {
        "@type": "SoftwareApplication",
        "@id": f"{SITE}/products.html#medical",
        "name": "SatpudaCore Medical Management",
        "alternateName": "SatpudaCore Medical Store Software",
        "applicationCategory": "BusinessApplication",
        "applicationSubCategory": "Medical Store and Pharmacy Management Software",
        "operatingSystem": "Windows, Android",
        "url": f"{SITE}/medical.html",
        "publisher": dict(ORG_REF),
        "author": dict(ORG_REF),
        "description": MEDICAL_DESCRIPTION,
        "offers": [
            {
                "@type": "Offer",
                "name": "One-time licence",
                "description": "SatpudaCore Medical Management bought once: billing, batch and expiry stock, udhari, GST returns and the Schedule H register, on Windows PC, Android and the web, syncing across all three and working offline. \u20b912,999 paid once, with no yearly renewal and free lifetime updates. A 3-day free demo is available before you pay.",
                "price": "12999",
                "priceCurrency": "INR",
                "priceSpecification": {
                    "@type": "PriceSpecification",
                    "price": "12999",
                    "priceCurrency": "INR",
                    "valueAddedTaxIncluded": False,
                },
                "availability": "https://schema.org/InStock",
                "url": f"{SITE}/medical.html#pricing",
                "seller": dict(ORG_REF),
            },
            {
                "@type": "Offer",
                "name": "Annual Maintenance Contract (AMC) \u2014 optional",
                "description": "Optional. Covers technician visits to your shop for the year at no further charge, whatever the distance. Without it nothing is payable: calls, WhatsApp and online help are free at all times, visits are free for 2 years from installation, and after that only a visit in person is charged, quoted before we come.",
                "price": "1200",
                "priceCurrency": "INR",
                "priceSpecification": {
                    "@type": "UnitPriceSpecification",
                    "price": "1200",
                    "priceCurrency": "INR",
                    "unitText": "ANN",
                    "billingDuration": 1,
                    "valueAddedTaxIncluded": False,
                },
                "availability": "https://schema.org/InStock",
                "url": f"{SITE}/medical.html#pricing",
                "seller": dict(ORG_REF),
            },
        ],
    },
    {
        "@type": "SoftwareApplication",
        "@id": f"{SITE}/products.html#health",
        "name": "Satpuda Core Health - OPD Software for One Doctor",
        "alternateName": [
            "Satpuda Core Health One-Time",
            "SatpudaCore OPD Software",
            "SatpudaCore Clinic Management",
        ],
        "applicationCategory": "BusinessApplication",
        "applicationSubCategory": "Clinic Management Software",
        "operatingSystem": "Windows, Android",
        "url": f"{SITE}/health.html",
        "publisher": dict(ORG_REF),
        "author": dict(ORG_REF),
        "description": HEALTH_ONETIME_DESCRIPTION,
        "featureList": HEALTH_ONETIME_FEATURES,
        "isSimilarTo": {
            "@type": "SoftwareApplication",
            "@id": f"{SITE}/products.html#health-plus",
            "name": "Satpuda Core Health Plus - Hospital Management Software",
        },
        "offers": [
            {
                "@type": "Offer",
                "name": "One-time licence",
                "description": "Satpuda Core Health bought once: OPD software for one doctor on Windows, Android and web \u2014 registration with ABHA, appointments and tokens, the OPD queue, the consultation, prescriptions, OPD billing and certificates \u2014 with setup and training, free lifetime updates, and free phone, WhatsApp and online support. \u20b914,999 before 18% GST, under \u20b915,000, with nothing payable after.",
                "price": "14999",
                "priceCurrency": "INR",
                "priceSpecification": {
                    "@type": "PriceSpecification",
                    "price": "14999",
                    "priceCurrency": "INR",
                    "valueAddedTaxIncluded": False,
                },
                "availability": "https://schema.org/InStock",
                "url": f"{SITE}/health.html#pricing",
                "seller": dict(ORG_REF),
            },
            {
                "@type": "Offer",
                "name": "Annual Maintenance Contract (AMC) \u2014 optional",
                "description": "Optional. Covers technician visits to the hospital for the year, whatever the distance. Without it nothing is payable: service in person is free for the first two years from installation, and after that only a visit is charged, quoted before we come.",
                "price": "1200",
                "priceCurrency": "INR",
                "priceSpecification": {
                    "@type": "UnitPriceSpecification",
                    "price": "1200",
                    "priceCurrency": "INR",
                    "unitText": "ANN",
                    "billingDuration": 1,
                    "valueAddedTaxIncluded": False,
                },
                "availability": "https://schema.org/InStock",
                "url": f"{SITE}/health.html#pricing",
                "seller": dict(ORG_REF),
            },
        ],
    },
    {
        "@type": "SoftwareApplication",
        "@id": f"{SITE}/products.html#health-plus",
        "name": "Satpuda Core Health Plus - Hospital Management Software",
        "alternateName": [
            "Satpuda Core Health Plans",
            "SatpudaCore Hospital Management Plus",
        ],
        "applicationCategory": "BusinessApplication",
        "applicationSubCategory": "Hospital Management Software",
        "operatingSystem": "Windows, Android",
        "url": f"{SITE}/health-plus.html",
        "publisher": dict(ORG_REF),
        "author": dict(ORG_REF),
        "description": HOSPITAL_DESCRIPTION,
        "featureList": HEALTH_MODULES,
        "isSimilarTo": {
            "@type": "SoftwareApplication",
            "@id": f"{SITE}/products.html#health",
            "name": "Satpuda Core Health - OPD Software for One Doctor",
        },
        "offers": {
            "@type": "AggregateOffer",
            "priceCurrency": "INR",
            "lowPrice": "499",
            "highPrice": "5999",
            "offerCount": 7,
            "availability": "https://schema.org/InStock",
            "url": f"{SITE}/health-plus.html#pricing",
            "seller": dict(ORG_REF),
            "offers": [
                {
                    "@type": "Offer",
                    "name": name,
                    "description": desc,
                    "priceCurrency": "INR",
                    "price": price,
                    "priceSpecification": {
                        "@type": "UnitPriceSpecification",
                        "price": price,
                        "priceCurrency": "INR",
                        "unitText": "MONTH",
                        "billingDuration": 1,
                        "billingIncrement": 1,
                        "valueAddedTaxIncluded": False,
                    },
                    "availability": "https://schema.org/InStock",
                    "url": f"{SITE}/health-plus.html#pricing",
                    "seller": dict(ORG_REF),
                }
                for name, price, desc in HEALTH_PLANS
            ],
        },
    },
]

SERVICES = [
    {
        "@type": "Service",
        "@id": f"{SITE}/products.html#medical-management",
        "name": "SatpudaCore Medical Management Software",
        "serviceType": "Medical Store Management Software",
        "provider": dict(ORG_REF),
        "areaServed": "IN",
        "url": f"{SITE}/products.html",
        "description": "SatpudaCore Medical Management SaaS for medical stores and pharmacies. PC ₹8,000 first-time, PC+Android ₹10,000 first-time, AMC ₹1,000 per year.",
    },
    {
        "@type": "Service",
        "@id": f"{SITE}/products.html#hospital-management",
        "name": "Satpuda Core Health - OPD Software for One Doctor",
        "serviceType": "Clinic Management Software",
        "provider": dict(ORG_REF),
        "areaServed": "IN",
        "url": f"{SITE}/health.html",
        "description": HEALTH_ONETIME_DESCRIPTION,
    },
    {
        "@type": "Service",
        "@id": f"{SITE}/products.html#hotel-management",
        "name": "SatpudaCore Hotel Management SaaS",
        "serviceType": "Hotel Management SaaS",
        "provider": dict(ORG_REF),
        "areaServed": "IN",
        "url": f"{SITE}/products.html",
        "description": "Hotel management SaaS from Satpuda Core Private Limited. Coming soon.",
    },
    {
        "@type": "Service",
        "@id": f"{SITE}/services.html#websites",
        "name": "Website Development",
        "serviceType": "Website Development",
        "provider": dict(ORG_REF),
        "areaServed": "IN",
        "url": f"{SITE}/services.html",
        "description": "Custom website development by Satpuda Core Private Limited. ₹6,000 to ₹1,00,000.",
        "offers": {
            "@type": "AggregateOffer",
            "priceCurrency": "INR",
            "lowPrice": "6000",
            "highPrice": "100000",
            "offerCount": "1",
            "url": f"{SITE}/services.html",
            "seller": dict(ORG_REF),
        },
    },
    {
        "@type": "Service",
        "@id": f"{SITE}/services.html#android",
        "name": "Android Application Development",
        "serviceType": "Android Application Development",
        "provider": dict(ORG_REF),
        "areaServed": "IN",
        "url": f"{SITE}/services.html",
        "description": "Custom Android application development by Satpuda Core Private Limited. ₹40,000 to ₹5,00,000.",
        "offers": {
            "@type": "AggregateOffer",
            "priceCurrency": "INR",
            "lowPrice": "40000",
            "highPrice": "500000",
            "offerCount": "1",
            "url": f"{SITE}/services.html",
            "seller": dict(ORG_REF),
        },
    },
    {
        "@type": "Service",
        "@id": f"{SITE}/services.html#desktop",
        "name": "Desktop Application Development",
        "serviceType": "Desktop Application Development",
        "provider": dict(ORG_REF),
        "areaServed": "IN",
        "url": f"{SITE}/services.html",
        "description": "Custom Windows desktop software development by Satpuda Core Private Limited. ₹40,000 to ₹5,00,000.",
        "offers": {
            "@type": "AggregateOffer",
            "priceCurrency": "INR",
            "lowPrice": "40000",
            "highPrice": "500000",
            "offerCount": "1",
            "url": f"{SITE}/services.html",
            "seller": dict(ORG_REF),
        },
    },
    {
        "@type": "Service",
        "@id": f"{SITE}/services.html#ios-mac",
        "name": "iOS and Mac Application Development",
        "serviceType": "iOS and Mac Application Development",
        "provider": dict(ORG_REF),
        "areaServed": "IN",
        "url": f"{SITE}/services.html",
        "description": "Custom iOS and Mac application development by Satpuda Core Private Limited. ₹40,000 to ₹5,00,000.",
        "offers": {
            "@type": "AggregateOffer",
            "priceCurrency": "INR",
            "lowPrice": "40000",
            "highPrice": "500000",
            "offerCount": "1",
            "url": f"{SITE}/services.html",
            "seller": dict(ORG_REF),
        },
    },
    {
        "@type": "Service",
        "@id": f"{SITE}/services.html#billing-management",
        "name": "Billing and Management Software Solutions",
        "serviceType": "Billing and Management Software Solutions",
        "provider": dict(ORG_REF),
        "areaServed": "IN",
        "url": f"{SITE}/services.html",
        "description": "Custom billing and business management software solutions for small and medium businesses.",
    },
]

FAQ = {
    "@type": "FAQPage",
    "@id": FAQ_ID,
    "url": SITE,
    "mainEntity": [
        {
            "@type": "Question",
            "name": "Is Satpuda Core a legal Private Limited company?",
            "acceptedAnswer": {
                "@type": "Answer",
                "text": "Yes. Satpuda Core Private Limited is registered under the Companies Act, 2013 with CIN U62013ME2026PTC475941. Incorporated on 28 July 2026. Registered office: 783 Jalgaon Jamod, Wadshingi, Jalgaon, Buldhana - 443402, Maharashtra, India.",
            },
        },
        {
            "@type": "Question",
            "name": "What does Satpuda Core Private Limited do?",
            "acceptedAnswer": {
                "@type": "Answer",
                "text": "Satpuda Core Private Limited builds custom websites, Android applications, iOS and Mac applications, Windows desktop software, and other technology products for businesses. We also build and update three software products of our own. SatpudaCore Medical Management runs medical stores and pharmacies: ₹12,999 paid once for PC, Android and web together, with no renewal and an optional ₹1,200 AMC. Satpuda Core Health is OPD software for a single doctor, bought once at ₹14,999 before GST, with free lifetime updates and an optional ₹1,200 AMC. Satpuda Core Health Plus is the plan-based hospital build, on seven monthly plans from ₹499 to ₹5,999 per month before GST. All three have Windows and Android apps for receptionists and doctors on tablets and phones, and hotel management SaaS is coming. Custom websites: ₹6,000 to ₹1,00,000. Custom Android, desktop, iOS and Mac apps: ₹40,000 to ₹5,00,000.",
            },
        },
        {
            "@type": "Question",
            "name": "What is SatpudaCore Medical Management?",
            "acceptedAnswer": {
                "@type": "Answer",
                "text": "SatpudaCore Medical Management is billing and management software for medical stores, pharmacies and veterinary shops from Satpuda Core Private Limited. It covers GST billing, batch and expiry stock, udhari accounts, GST returns and the Schedule H register, on Windows PC, Android and the web, syncing across all three and working offline. It is ₹12,999 paid once, with no yearly renewal and free lifetime updates. No AMC is required; an optional AMC of ₹1,200 per year covers technician visits, which are free for the first 2 years anyway. A 3-day free demo is available before you pay.",
            },
        },
        {
            "@type": "Question",
            "name": "What is Satpuda Core Health?",
            "acceptedAnswer": {
                "@type": "Answer",
                "text": "Satpuda Core Health is OPD software for a single doctor from Satpuda Core Private Limited, bought once rather than by subscription. It suits a clinic, a consulting room or a doctor's own cabin, and covers patient registration with ABHA number and QR, appointments and doctor-wise tokens, the live OPD queue with a TV calling display, the consultation, voice dictation on the doctor's PC, prescriptions with dose words in Marathi or Hindi, OPD billing and the day-end collection, certificates and letters, and reports. It has Windows and Android apps and a web client, and runs offline-first so the clinic keeps working without internet. It does not cover IPD or wards, laboratory, radiology, operation theatre, casualty, maternity, day-care, insurance and government scheme claims, or stock — a hospital that needs those wants Satpuda Core Health Plus instead. The price is ₹14,999 one time, under ₹15,000, before 18% GST. Updates and phone, WhatsApp and online support are free for life, service in person is free for the first two years, and an Annual Maintenance Contract covering technician visits is optional at ₹1,200 per year.",
            },
        },
        {
            "@type": "Question",
            "name": "What is Satpuda Core Health Plus, and how is it different from Satpuda Core Health?",
            "acceptedAnswer": {
                "@type": "Answer",
                "text": "They are two different products from Satpuda Core Private Limited, and the difference is size before it is price. Satpuda Core Health is OPD software for one doctor: registration, appointments and tokens, the queue, the consultation, prescriptions, OPD billing and certificates, bought once at ₹14,999 before GST with free lifetime updates and an optional ₹1,200 AMC. It has no IPD, laboratory, radiology, operation theatre or scheme claims. Satpuda Core Health Plus is the plan-based build, billed monthly or yearly on seven plans sized by beds and modules: Clinic ₹499 per month, Day-care centre ₹799, Clinic Plus ₹999, Hospital ₹1,999, Hospital Plus ₹3,499, Hospital Plus X-ray ₹3,999 and Multi-specialty ₹5,999, all before 18% GST, with a one-time setup of ₹2,999 to ₹34,999. Paying for a year costs ten months, so two are free. Choose Satpuda Core Health if one doctor runs an OPD and you would rather pay once and own it; choose Health Plus if you admit patients, run a laboratory or an operation theatre, or handle government scheme claims.",
            },
        },
        {
            "@type": "Question",
            "name": "What SaaS products are coming soon from Satpuda Core?",
            "acceptedAnswer": {
                "@type": "Answer",
                "text": "Satpuda Core Private Limited is developing SatpudaCore Hotel Management SaaS and additional SaaS products for businesses. Contact satpudacoreprivatelimited@gmail.com for updates.",
            },
        },
        {
            "@type": "Question",
            "name": "What are all Satpuda Core service and SaaS prices?",
            "acceptedAnswer": {
                "@type": "Answer",
                "text": "Three products. SatpudaCore Medical Management — ₹12,999 paid once for PC, Android and web, no renewal, optional AMC ₹1,200 per year. Satpuda Core Health, OPD software for one doctor — ₹14,999 one time before GST, free lifetime updates, optional AMC ₹1,200 per year. Satpuda Core Health Plus — seven monthly plans, Clinic ₹499, Day-care centre ₹799, Clinic Plus ₹999, Hospital ₹1,999, Hospital Plus ₹3,499, Hospital Plus X-ray ₹3,999 and Multi-specialty ₹5,999 per month before GST, plus a one-time setup of ₹2,999 to ₹34,999. Services: custom websites ₹6,000 to ₹1,00,000; custom Android, desktop, iOS and Mac applications ₹40,000 to ₹5,00,000. All prices are before 18% GST.",
            },
        },
        {
            "@type": "Question",
            "name": "What is the price of SatpudaCore Medical Management software?",
            "acceptedAnswer": {
                "@type": "Answer",
                "text": "₹12,999, paid once, covering Windows PC, Android and the web. There is no yearly renewal and updates are free for life. An AMC is optional at ₹1,200 per year and covers technician visits; without it, calls and online help are still free at all times and visits are free for the first 2 years from installation.",
            },
        },
        {
            "@type": "Question",
            "name": "How much does Satpuda Core Health Plus hospital management software cost?",
            "acceptedAnswer": {
                "@type": "Answer",
                "text": "Satpuda Core Health Plus is sold on seven monthly plans, prices before 18% GST: Clinic ₹499, Day-care centre ₹799, Clinic Plus ₹999, Hospital ₹1,999, Hospital Plus ₹3,499, Hospital Plus X-ray ₹3,999 and Multi-specialty ₹5,999 per month. Paying for a year costs ten months, so two are free, and a one-time setup fee of ₹2,999 to ₹34,999 applies depending on the plan. A module that is not in your plan can be added on its own from ₹100 per month. A custom plan is Core ₹399 plus the modules you pick, with 10 beds and 5 GB included, minimum ₹499 per month. Extra beds are ₹100 per month for every 10 beds and extra file storage ₹199 per month for every 10 GB. ABDM (ABHA) is free on every plan. Up to four technician visits a year are included on the Hospital plan and above. The other product, Satpuda Core Health, is OPD software for a single doctor and is bought once at ₹14,999 before GST instead.",
            },
        },
        {
            "@type": "Question",
            "name": "Is there hospital or clinic software for a doctor under ₹15,000?",
            "acceptedAnswer": {
                "@type": "Answer",
                "text": "Yes, two ways, and which one depends on whether you run a clinic or a hospital. For a single doctor, Satpuda Core Health is OPD software bought once for ₹14,999 before GST — under ₹15,000 — covering registration with ABHA, appointments and doctor-wise tokens, the OPD queue, the consultation, prescriptions, OPD billing and certificates, with free lifetime updates, free phone and online support, and free service in person for the first two years. Nothing is payable after that; an AMC covering technician visits is optional at ₹1,200 a year. It does not cover IPD, laboratory, radiology, operation theatre or scheme claims. For a hospital that needs those, the plan-based Satpuda Core Health Plus starts at ₹499 per month for a single-doctor clinic: ₹4,999 for a year plus a one-time setup of ₹2,999, which is a complete first year of ₹7,998, or ₹9,438 with 18% GST, and ₹5,899 a year with GST after that — also under ₹15,000 for that first year. Satpuda Core Private Limited is registered in Buldhana, Maharashtra, and publishes the hospital price list in both Marathi and English.",
            },
        },
        {
            "@type": "Question",
            "name": "What are website and app development prices?",
            "acceptedAnswer": {
                "@type": "Answer",
                "text": "Custom website development ranges from ₹6,000 to ₹1,00,000. Custom Android, desktop, iOS and Mac application development typically ranges from ₹40,000 to ₹5,00,000.",
            },
        },
        {
            "@type": "Question",
            "name": "How can I contact Satpuda Core Private Limited?",
            "acceptedAnswer": {
                "@type": "Answer",
                "text": "Email satpudacoreprivatelimited@gmail.com or call +91-93254 85954 / +91-70588 74807. Website: https://satpudacore.in",
            },
        },
    ],
}

PAGES = {
    "index.html": {
        "page": {
            "@type": "WebPage",
            "@id": f"{SITE}/#webpage",
            "url": f"{SITE}/",
            "name": "Satpuda Core Private Limited | Custom Software & SaaS",
            "description": COMPANY_DESCRIPTION,
            "isPartOf": dict(WEBSITE_REF),
            "about": dict(ORG_REF),
            "publisher": dict(ORG_REF),
            "inLanguage": "en-IN",
        },
        "breadcrumb": [("Home", f"{SITE}/")],
    },
    "about.html": {
        "page": {
            "@type": "AboutPage",
            "@id": f"{SITE}/about.html#webpage",
            "url": f"{SITE}/about.html",
            "name": "About Us - Satpuda Core Private Limited",
            "isPartOf": dict(WEBSITE_REF),
            "about": dict(ORG_REF),
            "mainEntity": dict(ORG_REF),
            "publisher": dict(ORG_REF),
            "inLanguage": "en-IN",
        },
        "breadcrumb": [("Home", f"{SITE}/"), ("About", f"{SITE}/about.html")],
    },
    "contact.html": {
        "page": {
            "@type": "ContactPage",
            "@id": f"{SITE}/contact.html#webpage",
            "url": f"{SITE}/contact.html",
            "name": "Contact Satpuda Core Private Limited",
            "isPartOf": dict(WEBSITE_REF),
            "about": dict(ORG_REF),
            "publisher": dict(ORG_REF),
            "inLanguage": "en-IN",
        },
        "breadcrumb": [("Home", f"{SITE}/"), ("Contact", f"{SITE}/contact.html")],
    },
    "products.html": {
        "page": {
            "@type": "WebPage",
            "@id": f"{SITE}/products.html#webpage",
            "url": f"{SITE}/products.html",
            "name": "Products - Satpuda Core Private Limited",
            "description": "Medical and hospital management SaaS plus custom software products from Satpuda Core Private Limited.",
            "isPartOf": dict(WEBSITE_REF),
            "about": dict(ORG_REF),
            "publisher": dict(ORG_REF),
            "inLanguage": "en-IN",
        },
        "breadcrumb": [("Home", f"{SITE}/"), ("Products", f"{SITE}/products.html")],
    },
    "services.html": {
        "page": {
            "@type": "WebPage",
            "@id": f"{SITE}/services.html#webpage",
            "url": f"{SITE}/services.html",
            "name": "Services and Pricing - Satpuda Core Private Limited",
            "description": "Software products and custom development services from Satpuda Core Private Limited with published pricing.",
            "isPartOf": dict(WEBSITE_REF),
            "about": dict(ORG_REF),
            "publisher": dict(ORG_REF),
            "inLanguage": "en-IN",
        },
        "breadcrumb": [("Home", f"{SITE}/"), ("Services", f"{SITE}/services.html")],
    },
    "health.html": {
        "page": {
            "@type": "WebPage",
            "@id": f"{SITE}/health.html#webpage",
            "url": f"{SITE}/health.html",
            "name": "Satpuda Core Health | OPD Software for One Doctor, \u20b914,999 One-Time",
            "description": HEALTH_ONETIME_DESCRIPTION,
            "isPartOf": dict(WEBSITE_REF),
            "about": dict(ORG_REF),
            "publisher": dict(ORG_REF),
            "inLanguage": "en-IN",
        },
        "breadcrumb": [
            ("Home", f"{SITE}/"),
            ("Products", f"{SITE}/products.html"),
            ("Satpuda Core Health", f"{SITE}/health.html"),
        ],
    },
    "health-plus.html": {
        "page": {
            "@type": "WebPage",
            "@id": f"{SITE}/health-plus.html#webpage",
            "url": f"{SITE}/health-plus.html",
            "name": "Satpuda Core Health Plus | Hospital Software on Monthly Plans",
            "description": HOSPITAL_DESCRIPTION,
            "isPartOf": dict(WEBSITE_REF),
            "about": dict(ORG_REF),
            "publisher": dict(ORG_REF),
            "inLanguage": "en-IN",
        },
        "breadcrumb": [
            ("Home", f"{SITE}/"),
            ("Products", f"{SITE}/products.html"),
            ("Satpuda Core Health Plus", f"{SITE}/health-plus.html"),
        ],
    },
    "medical.html": {
        "page": {
            "@type": "WebPage",
            "@id": f"{SITE}/medical.html#webpage",
            "url": f"{SITE}/medical.html",
            "name": "SatpudaCore Medical Management | Medical Store Software",
            "description": "SatpudaCore Medical Management is billing and stock software for medical stores and pharmacies from Satpuda Core Private Limited, for Windows PC and Android. ₹12,999 one-time, with no yearly renewal.",
            "isPartOf": dict(WEBSITE_REF),
            "about": dict(ORG_REF),
            "publisher": dict(ORG_REF),
            "inLanguage": "en-IN",
        },
        "breadcrumb": [
            ("Home", f"{SITE}/"),
            ("Products", f"{SITE}/products.html"),
            ("SatpudaCore Medical Management", f"{SITE}/medical.html"),
        ],
    },
    "download.html": {
        "page": {
            "@type": "WebPage",
            "@id": f"{SITE}/download.html#webpage",
            "url": f"{SITE}/download.html",
            "name": "Downloads - Satpuda Core Private Limited",
            "description": "Download SatpudaCore installers from Satpuda Core Private Limited.",
            "isPartOf": dict(WEBSITE_REF),
            "about": dict(ORG_REF),
            "publisher": dict(ORG_REF),
            "inLanguage": "en-IN",
        },
        "breadcrumb": [("Home", f"{SITE}/"), ("Downloads", f"{SITE}/download.html")],
    },
}


def script_block(node: dict) -> str:
    payload = {"@context": "https://schema.org", **node}
    return (
        '<script type="application/ld+json">\n'
        + json.dumps(payload, indent=2, ensure_ascii=False)
        + "\n</script>"
    )


def breadcrumb_node(items: list[tuple[str, str]]) -> dict:
    page_url = items[-1][1]
    return {
        "@type": "BreadcrumbList",
        "@id": f"{page_url}#breadcrumb",
        "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": name, "item": url}
            for i, (name, url) in enumerate(items)
        ],
    }


def build_schema_section(page_cfg: dict) -> str:
    blocks = [
        ORGANIZATION,
        WEBSITE,
        page_cfg["page"],
        *APPS,
        *SERVICES,
        breadcrumb_node(page_cfg["breadcrumb"]),
        FAQ,
    ]
    return "\n".join(script_block(node) for node in blocks)


def rebuild_page(filename: str, page_cfg: dict) -> None:
    path = ROOT / filename
    text = path.read_text(encoding="utf-8")
    start = text.index('<script type="application/ld+json">')
    end = text.index("</head>", start)
    schema = build_schema_section(page_cfg)
    path.write_text(text[:start] + schema + "\n" + text[end:], encoding="utf-8")


def write_asset_files() -> None:
    assets = ROOT / "assets"
    primary = "\n".join([script_block(ORGANIZATION), script_block(WEBSITE)])
    (assets / "schema-primary.jsonld.html").write_text(
        "<!-- Schema.org primary entities: paste first in every page head -->\n" + primary + "\n",
        encoding="utf-8",
    )
    catalog_nodes = [*APPS, *SERVICES, FAQ]
    catalog = "\n".join(script_block(node) for node in catalog_nodes)
    (assets / "schema-catalog.jsonld.html").write_text(
        "<!-- Schema.org catalog entities: paste after page schema; FAQ must stay last -->\n" + catalog + "\n",
        encoding="utf-8",
    )
    (assets / "schema-organization.jsonld.html").write_text(
        script_block(ORGANIZATION) + "\n",
        encoding="utf-8",
    )
    # One machine-readable graph of everything, for crawlers and AI agents that fetch
    # a file rather than parse the pages. Generated here so it cannot drift out of
    # step with the JSON-LD in the pages.
    graph = {
        "@context": "https://schema.org",
        "@graph": [ORGANIZATION, WEBSITE, *APPS, *SERVICES, FAQ],
    }
    (assets / "schema-core.json").write_text(
        json.dumps(graph, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    # These two were hand-written copies that drifted and kept serving old prices.
    # They are generated from the same nodes now so that cannot happen again.
    (assets / "schema-home-scripts.html").write_text(
        "<!-- Schema.org scripts for the home page: generated by assets/build_schema.py -->\n"
        + build_schema_section(PAGES["index.html"])
        + "\n",
        encoding="utf-8",
    )
    (assets / "schema-organization.json").write_text(
        json.dumps({"@context": "https://schema.org", **ORGANIZATION}, indent=2, ensure_ascii=False)
        + "\n",
        encoding="utf-8",
    )


def main() -> None:
    for filename, cfg in PAGES.items():
        rebuild_page(filename, cfg)
        print(f"Updated {filename} with {len(APPS) + 13} standalone Schema.org scripts")
    write_asset_files()
    print("Updated assets/schema-primary.jsonld.html and schema-catalog.jsonld.html")


if __name__ == "__main__":
    main()
