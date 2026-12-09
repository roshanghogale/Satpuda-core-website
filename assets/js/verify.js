/* Satpuda Core - document verification (offer letters, internship and experience certificates) */
(function () {
    'use strict';

    var DATA_BASE = '/assets/data/verify/';
    var MONTHS = ['January', 'February', 'March', 'April', 'May', 'June',
        'July', 'August', 'September', 'October', 'November', 'December'];

    var out = document.getElementById('verify-result');
    if (!out) return;

    function cleanId(value) {
        return String(value || '').trim().toUpperCase().replace(/[^A-Z0-9-]/g, '').slice(0, 40);
    }

    function idFromUrl() {
        var m = window.location.pathname.match(/\/verify\/([^\/?#]+)/i);
        if (m && m[1]) {
            try { return cleanId(decodeURIComponent(m[1])); } catch (e) { return cleanId(m[1]); }
        }
        var q = window.location.search.match(/[?&](?:id|credential)=([^&]*)/i);
        if (q && q[1]) {
            try { return cleanId(decodeURIComponent(q[1].replace(/\+/g, ' '))); } catch (e) { return cleanId(q[1]); }
        }
        return '';
    }

    function fmtDate(iso) {
        if (!iso) return '';
        var m = String(iso).match(/^(\d{4})-(\d{2})-(\d{2})$/);
        if (!m) return String(iso);
        var month = MONTHS[parseInt(m[2], 10) - 1];
        if (!month) return String(iso);
        return m[3] + ' ' + month + ' ' + m[1];
    }

    function el(tag, cls, text) {
        var node = document.createElement(tag);
        if (cls) node.className = cls;
        if (text !== undefined && text !== null && text !== '') node.textContent = text;
        return node;
    }

    function card(state, iconClass, title, lead) {
        var box = el('div', 'verify-card verify-' + state);
        var head = el('div', 'verify-card-head');
        var icon = el('span', 'verify-icon');
        icon.appendChild(el('i', iconClass));
        head.appendChild(icon);
        var txt = el('div', 'verify-card-head-text');
        txt.appendChild(el('h2', null, title));
        if (lead) txt.appendChild(el('p', null, lead));
        head.appendChild(txt);
        box.appendChild(head);
        return box;
    }

    function addRows(box, rows) {
        var dl = el('dl', 'verify-grid');
        var added = 0;
        rows.forEach(function (row) {
            if (!row[1]) return;
            var wrap = el('div');
            wrap.appendChild(el('dt', null, row[0]));
            wrap.appendChild(el('dd', null, row[1]));
            dl.appendChild(wrap);
            added++;
        });
        if (added) box.appendChild(dl);
    }

    function showLoading(id) {
        out.innerHTML = '';
        out.appendChild(card('loading', 'bi bi-hourglass-split', 'Checking our records…', 'Credential ID ' + id));
    }

    function showNoId() {
        out.innerHTML = '';
        var box = card('loading', 'bi bi-qr-code-scan', 'Nothing to show yet',
            'Open this page by scanning the QR code on the document itself.');
        var p = el('p', 'verify-note');
        p.appendChild(document.createTextNode('If you cannot scan it, the document also prints a Credential ID. '));
        p.appendChild(document.createTextNode('Send that ID to '));
        var a = el('a', null, 'satpudacoreprivatelimited@gmail.com');
        a.href = 'mailto:satpudacoreprivatelimited@gmail.com?subject=' + encodeURIComponent('Document check');
        p.appendChild(a);
        p.appendChild(document.createTextNode(' and we will confirm the document for you.'));
        box.appendChild(p);
        out.appendChild(box);
    }

    function showNotFound(id) {
        out.innerHTML = '';
        var box = card('invalid', 'bi bi-x-octagon-fill', 'No record found',
            'We have no document with the Credential ID ' + id + '.');
        var p = el('p', 'verify-note');
        p.appendChild(document.createTextNode('Please check the ID again — it is printed next to the QR code on the document. '));
        p.appendChild(document.createTextNode('If the ID is correct and this message still appears, the document was not issued by us. '));
        var a = el('a', null, 'Tell us about it');
        a.href = 'mailto:satpudacoreprivatelimited@gmail.com?subject=' + encodeURIComponent('Document check - ' + id);
        p.appendChild(a);
        p.appendChild(document.createTextNode('.'));
        box.appendChild(p);
        out.appendChild(box);
    }

    function showError(id) {
        out.innerHTML = '';
        var box = card('invalid', 'bi bi-wifi-off', 'Could not check right now',
            'We could not reach our records for ' + id + '. Please check your internet connection and try again.');
        out.appendChild(box);
    }

    function showRecord(rec) {
        out.innerHTML = '';
        var revoked = String(rec.status || 'active').toLowerCase() === 'revoked';
        var box;

        if (revoked) {
            box = card('revoked', 'bi bi-exclamation-triangle-fill', 'Withdrawn document',
                'This document was issued by Satpuda Core Private Limited but is no longer valid.');
        } else {
            box = card('valid', 'bi bi-patch-check-fill', 'Verified',
                'This document was issued by Satpuda Core Private Limited and is valid.');
        }

        var who = el('div', 'verify-who');
        who.appendChild(el('span', 'verify-doctype', rec.document || 'Document'));
        who.appendChild(el('h3', null, rec.name || ''));
        if (rec.role) who.appendChild(el('p', 'verify-role', rec.role));
        box.appendChild(who);

        addRows(box, [
            ['Credential ID', rec.id || ''],
            ['Reference No.', rec.reference || ''],
            ['Domain', rec.domain || ''],
            ['Institution', rec.institution || ''],
            ['University', rec.university || ''],
            ['Start date', fmtDate(rec.start)],
            ['End date', fmtDate(rec.end)],
            ['Duration', rec.duration || ''],
            ['Work mode', rec.mode || ''],
            ['Date of issue', fmtDate(rec.issued)],
            ['Status', revoked ? 'Withdrawn' + (rec.revokedOn ? ' on ' + fmtDate(rec.revokedOn) : '') : 'Valid']
        ]);

        if (Array.isArray(rec.focus) && rec.focus.length) {
            box.appendChild(el('h4', 'verify-sub', 'Key focus areas'));
            var chips = el('div', 'verify-chips');
            rec.focus.forEach(function (f) { chips.appendChild(el('span', 'verify-chip', String(f))); });
            box.appendChild(chips);
        }

        if (revoked && rec.revokedReason) {
            box.appendChild(el('p', 'verify-note', 'Reason: ' + rec.revokedReason));
        } else if (rec.note) {
            box.appendChild(el('p', 'verify-note', rec.note));
        }

        var issuer = el('p', 'verify-issuer');
        issuer.appendChild(document.createTextNode('Issued by Satpuda Core Private Limited, CIN U62013ME2026PTC475941, Buldhana, Maharashtra, India. '));
        issuer.appendChild(document.createTextNode('Shown from our records on ' + fmtDate(new Date().toISOString().slice(0, 10)) + '.'));
        box.appendChild(issuer);

        out.appendChild(box);
    }

    function lookup(id) {
        if (!id) { showNoId(); return; }
        showLoading(id);
        fetch(DATA_BASE + encodeURIComponent(id) + '.json', { cache: 'no-store' })
            .then(function (res) {
                if (res.status === 404) { showNotFound(id); return null; }
                if (!res.ok) throw new Error('http ' + res.status);
                return res.json();
            })
            .then(function (rec) {
                if (!rec) return;
                if (!rec.id) rec.id = id;
                showRecord(rec);
            })
            .catch(function () { showError(id); });
    }

    lookup(idFromUrl());
})();
