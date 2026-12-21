/**
 * Enquiry delivery Worker - answers POST /api/enquiry.
 *
 * Both website forms post here. The mail goes out through Resend from an
 * address on satpudacore.in, so it is signed by our own domain (SPF/DKIM)
 * instead of arriving from a shared third-party sender. That is what keeps
 * it out of the spam folder.
 *
 * Environment variables, set on this Worker in the Cloudflare dashboard:
 *   RESEND_API_KEY  (required, secret)  - from resend.com
 *   ENQUIRY_TO      (optional)          - defaults to the company inbox
 *   ENQUIRY_FROM    (optional)          - must be on a domain verified in Resend
 *
 * Without RESEND_API_KEY this returns 503 and the page falls back to
 * WhatsApp, so a lead is never silently dropped.
 */

const DEFAULT_TO = 'satpudacoreprivatelimited@gmail.com';
const DEFAULT_FROM = 'Satpuda Core website <enquiry@satpudacore.in>';
const ALLOWED_ORIGINS = ['https://satpudacore.in', 'https://www.satpudacore.in'];

/* Field order and labels for the email. Anything not listed is ignored, so a
   bot cannot inject extra rows, and renaming a form field here is the only
   change needed. */
const FIELDS = [
    ['name', 'Name'],
    ['phone', 'Mobile'],
    ['email', 'Email'],
    ['location', 'Location'],
    ['district', 'District'],
    ['city', 'City / District'],
    ['business', 'Clinic / hospital / shop'],
    ['software', 'Software'],
    ['service', 'Service needed'],
    ['budget', 'Budget'],
    ['timeline', 'Timeline'],
    ['requirements', 'Requirements']
];

function esc(s) {
    return String(s).replace(/[&<>"']/g, function (c) {
        return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
}

function json(status, body) {
    return new Response(JSON.stringify(body), {
        status: status,
        headers: { 'Content-Type': 'application/json' }
    });
}

async function handleEnquiry(request, env) {
    const origin = request.headers.get('Origin');
    if (origin && ALLOWED_ORIGINS.indexOf(origin) === -1) {
        return json(403, { ok: false, error: 'bad origin' });
    }

    let data;
    try {
        const raw = await request.text();
        if (raw.length > 8000) return json(413, { ok: false, error: 'too large' });
        data = JSON.parse(raw);
    } catch (e) {
        return json(400, { ok: false, error: 'bad json' });
    }

    // Honeypot: a real person never fills this in.
    if (data._honey) return json(200, { ok: true });

    const name = (data.name || '').toString().trim();
    const phone = (data.phone || '').toString().trim();
    if (!name || !phone) return json(400, { ok: false, error: 'name and phone are required' });

    if (!env.RESEND_API_KEY) {
        return json(503, { ok: false, error: 'mail not configured' });
    }

    const rows = FIELDS
        .filter(function (f) { return (data[f[0]] || '').toString().trim(); })
        .map(function (f) {
            return '<tr>' +
                '<td style="padding:6px 14px 6px 0;color:#62626d;white-space:nowrap;vertical-align:top">' + esc(f[1]) + '</td>' +
                '<td style="padding:6px 0;color:#1b1b22"><strong>' + esc(data[f[0]]).replace(/\n/g, '<br>') + '</strong></td>' +
                '</tr>';
        }).join('');

    const where = [data.location, data.district, data.city]
        .filter(Boolean).join(', ');
    const subject = 'Enquiry: ' + (data.software || data.service || 'General') +
        ' \u2013 ' + name + (where ? ' (' + where + ')' : '');

    const wa = 'https://wa.me/91' + phone.replace(/\D/g, '').slice(-10);

    const html =
        '<div style="font-family:system-ui,-apple-system,Segoe UI,sans-serif;font-size:15px;line-height:1.5">' +
        '<p style="margin:0 0 14px">A new enquiry came in from the website.</p>' +
        '<table style="border-collapse:collapse;margin-bottom:18px">' + rows + '</table>' +
        '<p style="margin:0 0 18px">' +
        '<a href="tel:+91' + esc(phone) + '" style="color:#0060a0">Call ' + esc(phone) + '</a>' +
        ' &nbsp;&middot;&nbsp; ' +
        '<a href="' + esc(wa) + '" style="color:#1f8a4c">Message on WhatsApp</a>' +
        '</p>' +
        '<p style="margin:0;color:#62626d;font-size:13px">Sent by the enquiry form on satpudacore.in</p>' +
        '</div>';

    const body = {
        from: env.ENQUIRY_FROM || DEFAULT_FROM,
        to: [env.ENQUIRY_TO || DEFAULT_TO],
        subject: subject,
        html: html
    };
    // Only the contact form collects an email, so only it can be replied to.
    if (data.email && /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(data.email)) {
        body.reply_to = data.email;
    }

    let res;
    try {
        res = await fetch('https://api.resend.com/emails', {
            method: 'POST',
            headers: {
                Authorization: 'Bearer ' + env.RESEND_API_KEY,
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(body)
        });
    } catch (e) {
        return json(502, { ok: false, error: 'mail provider unreachable' });
    }

    if (!res.ok) {
        const detail = await res.text().catch(function () { return ''; });
        return json(502, { ok: false, error: 'mail provider refused', detail: detail.slice(0, 300) });
    }

    return json(200, { ok: true });
}

export default {
    async fetch(request, env) {
        const { pathname } = new URL(request.url);

        if (pathname !== '/api/enquiry') {
            return json(404, { ok: false, error: 'not found' });
        }
        if (request.method !== 'POST') {
            return json(405, { ok: false, error: 'POST only' });
        }
        return handleEnquiry(request, env);
    }
};
