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
    "We also provide SaaS products: SatpudaCore Medical Management for medical stores and "
    "pharmacies at ₹12,999 one-time, Satpuda Core Health hospital management software for "
    "hospitals, nursing homes and clinics on six monthly plans from ₹399 to ₹4,499 before "
    "GST with Windows and Android apps for receptionists and doctors on tablets and phones, "
    "and more SaaS including hotel management coming soon."
)

WEBSITE_DESCRIPTION = (
    "Official website of Satpuda Core Private Limited — custom websites, Android, iOS, Mac "
    "and desktop software development, SatpudaCore Medical Management, Satpuda Core Health "
    "hospital management software, and upcoming SaaS products. Billing | Management | Simplified."
)

HEALTH_PLANS = [
    ("Clinic", "399", "Single-doctor OPD clinic. No beds, 2 GB file storage. "
     "₹3,990 per year. One-time setup ₹1,999."),
    ("Day-care centre", "599", "Dialysis, physiotherapy or chemotherapy centre. 10 beds, 5 GB "
     "file storage. ₹5,990 per year. One-time setup ₹2,999."),
    ("Clinic Plus", "749", "Polyclinic with several doctors and a laboratory. No beds, 5 GB file "
     "storage. ₹7,490 per year. One-time setup ₹2,999."),
    ("Hospital", "1499", "Up to 20 beds, with operation theatre, IPD, obstetrics and scheme "
     "claims. 15 GB file storage. ₹14,990 per year. One-time setup ₹4,999. Technician visits included."),
    ("Hospital Plus", "2499", "20 to 50 beds with radiology, casualty, newborn and charity "
     "modules. 30 GB file storage. ₹24,990 per year. One-time setup ₹9,999. Technician visits included."),
    ("Multi-specialty", "4499", "50 to 150 beds with every module including online booking and "
     "the voice assistant. 60 GB file storage. ₹44,990 per year. One-time setup ₹19,999. Technician visits included."),
]

HEALTH_MODULES = [
    "Core: patient registration (UHID), staff and doctor logins, fee list, bills, receipts, "
    "certificates, cash closing, reports",
    "OPD: appointments, token queue, TV token display, vitals, consultation, prescription, follow-up",
    "ABDM (ABHA): create and verify ABHA, Scan and Share QR, link and request records (M1-M3)",
    "Laboratory: test list with normal ranges, orders, sample labels, results, doctor approval, reports",
    "IPD and wards: bed board, admission, case paper, medicine round, automatic charges, discharge",
    "Operation theatre: booking, pre-op checklist, anaesthesia record, operation notes, implants",
    "Obstetrics: pregnancy register, ANC visits, partograph, delivery, postnatal care",
    "Radiology and imaging: X-ray, sonography, CT and ECG orders, report templates, sign-off",
    "Insurance, TPA and schemes: MJPJAY, PM-JAY and CGHS packages, pre-authorisation, claims",
    "Casualty and emergency: triage, unknown patients, MLC register, police intimation",
    "Newborn and NICU, day-care sessions, vaccination, hospital stock, charity and IPF",
    "Online OPD booking, SMS and WhatsApp reminders, medical store link, voice assistant",
    "Works without internet and syncs by itself, nightly backup, Windows and Android apps",
]

HOSPITAL_DESCRIPTION = (
    "Satpuda Core Health is hospital management software for Indian hospitals, nursing homes and "
    "clinics, with Windows and Android apps for receptionists and doctors on tablets and phones. It "
    "is sold on six monthly plans, prices before 18% GST: Clinic ₹399 per month, Day-care centre "
    "₹599, Clinic Plus ₹749, Hospital (up to 20 beds, with operation theatre) ₹1,499, Hospital Plus "
    "(20 to 50 beds) ₹2,499, and Multi-specialty (50 to 150 beds, every module) ₹4,499. Paying for "
    "a year costs ten months, so two months are free. A one-time setup fee of ₹1,999 to ₹19,999 "
    "applies depending on the plan. Modules not in a plan can be added on their own from ₹75 per "
    "month. Extra beds cost ₹75 per month for every 10 beds and extra file storage ₹149 per month "
    "for every 10 GB. ABDM (ABHA) is free on every plan. Visits by a technician are included on the Hospital, Hospital Plus and Multi-specialty plans; on the Clinic, Day-care centre and Clinic Plus plans a visit is charged by the distance and the work, told to you before the visit."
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
        "@id": f"{SITE}/products.html#medical-pc",
        "name": "SatpudaCore Medical Management - Offline PC",
        "applicationCategory": "BusinessApplication",
        "applicationSubCategory": "Medical Management Software",
        "operatingSystem": "Windows",
        "url": f"{SITE}/products.html",
        "publisher": dict(ORG_REF),
        "author": dict(ORG_REF),
        "description": "SatpudaCore Medical Management is offline medical store and pharmacy billing and management SaaS for Windows from Satpuda Core Private Limited. First-time licence ₹8,000. AMC ₹1,000 per year.",
        "offers": [
            {
                "@type": "Offer",
                "name": "First-time PC licence",
                "price": "8000",
                "priceCurrency": "INR",
                "availability": "https://schema.org/InStock",
                "url": f"{SITE}/products.html",
                "seller": dict(ORG_REF),
            },
            {
                "@type": "Offer",
                "name": "Annual Maintenance Contract (AMC)",
                "price": "1000",
                "priceCurrency": "INR",
                "availability": "https://schema.org/InStock",
                "url": f"{SITE}/products.html",
                "seller": dict(ORG_REF),
            },
        ],
    },
    {
        "@type": "SoftwareApplication",
        "@id": f"{SITE}/products.html#medical-pc-android",
        "name": "SatpudaCore Medical Management - PC + Android",
        "applicationCategory": "BusinessApplication",
        "applicationSubCategory": "Medical Management Software",
        "operatingSystem": "Windows, Android",
        "url": f"{SITE}/products.html",
        "publisher": dict(ORG_REF),
        "author": dict(ORG_REF),
        "description": "SatpudaCore Medical Management with PC and Android is medical store and pharmacy management SaaS from Satpuda Core Private Limited. First-time payment ₹10,000. AMC ₹1,000 per year.",
        "offers": [
            {
                "@type": "Offer",
                "name": "First-time PC + Android licence",
                "price": "10000",
                "priceCurrency": "INR",
                "availability": "https://schema.org/InStock",
                "url": f"{SITE}/products.html",
                "seller": dict(ORG_REF),
            },
            {
                "@type": "Offer",
                "name": "Annual Maintenance Contract (AMC)",
                "price": "1000",
                "priceCurrency": "INR",
                "availability": "https://schema.org/InStock",
                "url": f"{SITE}/products.html",
                "seller": dict(ORG_REF),
            },
        ],
    },
    {
        "@type": "SoftwareApplication",
        "@id": f"{SITE}/products.html#hospital",
        "name": "Satpuda Core Health - Hospital Management Software",
        "alternateName": "SatpudaCore Hospital Management",
        "applicationCategory": "BusinessApplication",
        "applicationSubCategory": "Hospital Management Software",
        "operatingSystem": "Windows, Android",
        "url": f"{SITE}/health.html",
        "publisher": dict(ORG_REF),
        "author": dict(ORG_REF),
        "description": HOSPITAL_DESCRIPTION,
        "featureList": HEALTH_MODULES,
        "offers": {
            "@type": "AggregateOffer",
            "priceCurrency": "INR",
            "lowPrice": "399",
            "highPrice": "4499",
            "offerCount": 6,
            "availability": "https://schema.org/InStock",
            "url": f"{SITE}/health.html#pricing",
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
                    "url": f"{SITE}/health.html#pricing",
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
        "name": "Satpuda Core Health - Hospital Management Software",
        "serviceType": "Hospital Management Software",
        "provider": dict(ORG_REF),
        "areaServed": "IN",
        "url": f"{SITE}/health.html",
        "description": HOSPITAL_DESCRIPTION,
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
                "text": "Satpuda Core Private Limited builds custom websites, Android applications, iOS and Mac applications, Windows desktop software, and other technology products for businesses. We also provide and update SaaS products: SatpudaCore Medical Management for medical stores and pharmacies (offline PC ₹8,000 or PC+Android ₹10,000 first-time, AMC ₹1,000 per year), Satpuda Core Health hospital management software for hospitals, nursing homes and clinics (six monthly plans from ₹399 to ₹4,499 per month before GST) with Windows and Android apps for receptionists and doctors on tablets and phones, and hotel management SaaS plus other SaaS products coming soon. Custom websites: ₹6,000 to ₹1,00,000. Custom Android, desktop, iOS and Mac apps: ₹40,000 to ₹5,00,000.",
            },
        },
        {
            "@type": "Question",
            "name": "What is SatpudaCore Medical Management?",
            "acceptedAnswer": {
                "@type": "Answer",
                "text": "SatpudaCore Medical Management is medical store and pharmacy billing and management SaaS from Satpuda Core Private Limited. Offline PC: ₹8,000 first-time. PC + Android: ₹10,000 first-time. AMC: ₹1,000 per year.",
            },
        },
        {
            "@type": "Question",
            "name": "What is Satpuda Core Health?",
            "acceptedAnswer": {
                "@type": "Answer",
                "text": "Satpuda Core Health is hospital management software for Indian hospitals, nursing homes and clinics from Satpuda Core Private Limited. It covers OPD, IPD, laboratory, operation theatre, obstetrics, radiology, casualty, ABDM (ABHA) and MJPJAY, PM-JAY and CGHS scheme claims, with Windows and Android apps for receptionists and doctors on tablets and phones. Satpuda Core Health hospital management software is sold on six monthly plans, prices before 18% GST: Clinic ₹399, Day-care centre ₹599, Clinic Plus ₹749, Hospital ₹1,499, Hospital Plus ₹2,499 and Multi-specialty ₹4,499 per month. Paying for a year costs ten months, so two are free, and a one-time setup fee of ₹1,999 to ₹19,999 applies depending on the plan.",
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
                "text": "SatpudaCore Medical Management PC: ₹8,000 first-time. PC + Android: ₹10,000 first-time. AMC: ₹1,000 per year. Satpuda Core Health hospital management software: six monthly plans, Clinic ₹399, Day-care centre ₹599, Clinic Plus ₹749, Hospital ₹1,499, Hospital Plus ₹2,499, Multi-specialty ₹4,499 per month before GST, plus a one-time setup of ₹1,999 to ₹19,999. Custom websites: ₹6,000 to ₹1,00,000. Custom Android, desktop, iOS and Mac applications: ₹40,000 to ₹5,00,000.",
            },
        },
        {
            "@type": "Question",
            "name": "What is the price of SatpudaCore Medical Management software?",
            "acceptedAnswer": {
                "@type": "Answer",
                "text": "PC first-time payment is ₹8,000. PC + Android first-time payment is ₹10,000. Annual maintenance (AMC) is ₹1,000 per year.",
            },
        },
        {
            "@type": "Question",
            "name": "How much does Satpuda Core Health hospital management software cost?",
            "acceptedAnswer": {
                "@type": "Answer",
                "text": "Satpuda Core Health hospital management software is sold on six monthly plans, prices before 18% GST: Clinic ₹399, Day-care centre ₹599, Clinic Plus ₹749, Hospital ₹1,499, Hospital Plus ₹2,499 and Multi-specialty ₹4,499 per month. Paying for a year costs ten months, so two are free, and a one-time setup fee of ₹1,999 to ₹19,999 applies depending on the plan. A module that is not in your plan can be added on its own from ₹75 per month. Extra beds are ₹75 per month for every 10 beds and extra file storage ₹149 per month for every 10 GB. ABDM (ABHA) is free on every plan. Visits by a technician are included on the Hospital, Hospital Plus and Multi-specialty plans; on the Clinic, Day-care centre and Clinic Plus plans a visit is charged by the distance and the work, told to you before the visit.",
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
            "name": "Satpuda Core Health | Hospital Management Software & Pricing",
            "description": HOSPITAL_DESCRIPTION,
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
        print(f"Updated {filename} with 16 standalone Schema.org scripts")
    write_asset_files()
    print("Updated assets/schema-primary.jsonld.html and schema-catalog.jsonld.html")


if __name__ == "__main__":
    main()
