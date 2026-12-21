(function () {
    var page = document.body.dataset.page;
    var prefetchedPages = {};
    var THEME_KEY = 'satpuda-theme';

    if (page) {
        document.querySelectorAll('.nav-link[data-page]').forEach(function (el) {
            el.classList.remove('active');
        });
        document.querySelectorAll('.nav-link[data-page="' + page + '"]').forEach(function (el) {
            el.classList.add('active');
        });
    }

    var RELEASE_API = 'https://api.github.com/repos/roshanghogale/exes-for-satpuda-core/releases/latest';
    var RELEASE_BASE = 'https://github.com/roshanghogale/exes-for-satpuda-core/releases/download/';
    var FALLBACK_VERSION = 'v1.0.0';

    function formatSize(bytes) {
        if (!bytes) return '~90 MB';
        return '~' + Math.round(bytes / (1024 * 1024)) + ' MB';
    }

    function setText(id, text) {
        var el = document.getElementById(id);
        if (el) el.textContent = text;
    }

    function getPreferredTheme() {
        try {
            var saved = localStorage.getItem(THEME_KEY);
            if (saved === 'light' || saved === 'dark') return saved;
        } catch (e) {}
        return window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches
            ? 'dark'
            : 'light';
    }

    function applyTheme(theme) {
        document.documentElement.setAttribute('data-theme', theme);
        try {
            localStorage.setItem(THEME_KEY, theme);
        } catch (e) {}

        var toggles = document.querySelectorAll('[data-theme-toggle]');
        toggles.forEach(function (btn) {
            btn.setAttribute('aria-label', theme === 'light' ? 'Switch to dark theme' : 'Switch to light theme');
            btn.setAttribute('title', theme === 'light' ? 'Dark theme' : 'Light theme');
        });
    }

    function initThemeToggle() {
        applyTheme(getPreferredTheme());

        document.querySelectorAll('[data-theme-toggle]').forEach(function (btn) {
            btn.addEventListener('click', function () {
                var current = document.documentElement.getAttribute('data-theme') || 'light';
                applyTheme(current === 'light' ? 'dark' : 'light');
            });
        });
    }

    function isPrefetchableLink(link) {
        if (!link || !link.href) return false;
        if (link.target && link.target !== '_self') return false;
        if (link.hasAttribute('download')) return false;
        if (link.href.indexOf('mailto:') === 0 || link.href.indexOf('tel:') === 0) return false;

        var url = new URL(link.href, window.location.href);
        if (url.origin !== window.location.origin) return false;
        if (url.pathname === window.location.pathname && !url.search && !url.hash) return false;

        // Clean URLs have no extension (/about); keep .html working for old links,
        // and never prefetch real files such as the download .zip.
        return !/\.[a-z0-9]+$/i.test(url.pathname) || /\.html$/i.test(url.pathname);
    }

    function prefetchPage(url) {
        if (!url || prefetchedPages[url]) return;
        prefetchedPages[url] = true;

        var hint = document.createElement('link');
        hint.rel = 'prefetch';
        hint.href = url;
        hint.as = 'document';
        document.head.appendChild(hint);

        fetch(url, { credentials: 'same-origin' }).catch(function () {
            delete prefetchedPages[url];
        });
    }

    function initPagePrefetch() {
        var links = document.querySelectorAll('a[href]');
        var urls = [];

        links.forEach(function (link) {
            if (!isPrefetchableLink(link)) return;

            var url = new URL(link.href, window.location.href).href;
            urls.push(url);

            link.addEventListener('mouseenter', function () {
                prefetchPage(url);
            }, { passive: true });

            link.addEventListener('focus', function () {
                prefetchPage(url);
            }, { passive: true });

            link.addEventListener('touchstart', function () {
                prefetchPage(url);
            }, { passive: true, once: true });
        });

        var uniqueUrls = Array.from(new Set(urls));
        var warmPages = function () {
            uniqueUrls.slice(0, 4).forEach(prefetchPage);
        };

        if ('requestIdleCallback' in window) {
            window.requestIdleCallback(warmPages, { timeout: 1200 });
        } else {
            window.setTimeout(warmPages, 600);
        }
    }

    /* Each file published in the GitHub release, with the link and size
       element it fills on the downloads page. */
    var RELEASE_FILES = [
        { name: 'SatpudaCoreInstaller.exe', link: 'download-installer', size: 'installer-size', fallback: 'Small download' },
        { name: 'SatpudaCore-Android.apk', link: 'download-android', size: 'android-size', fallback: '~40 MB' },
        { name: 'SatpudaLoader.apk', link: 'download-loader', size: 'loader-size', fallback: '~14 MB' }
    ];

    function initDownloads() {
        var versionEl = document.getElementById('release-version');
        if (!versionEl) return;

        fetch(RELEASE_API)
            .then(function (res) {
                if (!res.ok) throw new Error('fetch failed');
                return res.json();
            })
            .then(function (data) {
                var version = data.tag_name || FALLBACK_VERSION;
                setText('release-version', version);

                if (data.assets) {
                    data.assets.forEach(function (asset) {
                        RELEASE_FILES.forEach(function (file) {
                            if (asset.name !== file.name) return;
                            var link = document.getElementById(file.link);
                            if (link) link.href = RELEASE_BASE + version + '/' + asset.name;
                            setText(file.size, formatSize(asset.size));
                        });
                    });
                }
            })
            .catch(function () {
                setText('release-version', FALLBACK_VERSION);
                RELEASE_FILES.forEach(function (file) {
                    setText(file.size, file.fallback);
                });
            });
    }

    /* ---------------------------------------------------------------
       ENQUIRY FORMS
       Both forms post to our own Cloudflare Pages Function at
       /api/enquiry, which sends the mail through Resend from an
       address on satpudacore.in. Because the mail is then signed by
       our own domain, Gmail stops treating it as spam.

       This replaced FormSubmit, which went down on 21 December 2026:
       it answered one submission with a 500 and then stopped
       answering at all. It also sent from a shared address with no
       connection to this domain, so leads landed in spam.

       If the Function is not configured yet it answers 503 and both
       forms fall back to WhatsApp, so no lead is lost.
    --------------------------------------------------------------- */
    var ENQUIRY_EMAIL = 'satpudacoreprivatelimited@gmail.com';
    var ENQUIRY_ENDPOINT = '/api/enquiry';
    var WA_NUMBER = '919325485954';

    function fieldOf(input) {
        return input.closest('.field');
    }

    function showFieldError(input, message) {
        var field = fieldOf(input);
        if (!field) return;
        field.classList.add('has-error');
        var msgEl = field.querySelector('.field-error');
        if (msgEl) msgEl.textContent = message;
        input.setAttribute('aria-invalid', 'true');
    }

    function clearFieldError(input) {
        var field = fieldOf(input);
        if (!field) return;
        field.classList.remove('has-error');
        input.removeAttribute('aria-invalid');
    }

    function digitsOnly(value) {
        return (value || '').replace(/\D/g, '');
    }

    // Accepts 9325485954, 093254 85954, +91 93254-85954 and similar.
    function normalisePhone(value) {
        var digits = digitsOnly(value);
        if (digits.length === 12 && digits.indexOf('91') === 0) digits = digits.slice(2);
        else if (digits.length === 11 && digits.charAt(0) === '0') digits = digits.slice(1);
        return digits;
    }

    function validateField(input) {
        var value = (input.value || '').trim();
        var name = input.name;

        if (name === 'name') {
            if (!value) return 'Please enter your full name.';
            if (value.length < 2) return 'Please enter your full name.';
            return '';
        }

        if (name === 'phone') {
            if (!value) return 'Please enter your phone number.';
            var phone = normalisePhone(value);
            if (phone.length !== 10) return 'Enter a 10-digit mobile number.';
            if (!/^[6-9]/.test(phone)) return 'Enter a valid 10-digit Indian mobile number.';
            return '';
        }

        if (name === 'email') {
            if (!value) return '';
            if (!/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(value)) return 'Enter a valid email address, or leave this blank.';
            return '';
        }

        if (name === 'city') {
            if (!value) return 'Please enter your city or district.';
            return '';
        }

        if (name === 'service') {
            if (!value) return 'Please choose the service you need.';
            return '';
        }

        if (name === 'location') {
            if (!value) return 'Please enter your village, town or area.';
            return '';
        }

        if (name === 'district') {
            if (!value) return 'Please enter your district.';
            return '';
        }

        if (name === 'business') {
            if (!value) return 'Please enter the name of your clinic, hospital or shop.';
            return '';
        }

        if (name === 'software') {
            if (!value) return 'Please choose which software you are asking about.';
            return '';
        }

        if (name === 'requirements') {
            if (!value) return 'Please describe what you need.';
            if (value.length < 20) return 'Please add a little more detail (at least 20 characters).';
            return '';
        }

        return '';
    }

    function setStatus(statusEl, type, html) {
        if (!statusEl) return;
        statusEl.className = 'form-status is-visible is-' + type;
        statusEl.innerHTML = html;
        statusEl.setAttribute('role', type === 'error' ? 'alert' : 'status');
    }

    function initEnquiryForm() {
        var form = document.getElementById('enquiry-form');
        if (!form) return;

        var statusEl = document.getElementById('form-status');
        var submitBtn = form.querySelector('[type="submit"]');
        var submitLabel = submitBtn ? submitBtn.innerHTML : '';
        var inputs = Array.prototype.slice.call(
            form.querySelectorAll('input[name], select[name], textarea[name]')
        ).filter(function (el) {
            return el.name.charAt(0) !== '_';
        });
        var attempted = false;

        inputs.forEach(function (input) {
            var revalidate = function () {
                if (!attempted) return;
                var error = validateField(input);
                if (error) showFieldError(input, error);
                else clearFieldError(input);
            };
            input.addEventListener('input', revalidate);
            input.addEventListener('change', revalidate);
            input.addEventListener('blur', function () {
                var error = validateField(input);
                if (error) showFieldError(input, error);
                else clearFieldError(input);
            });
        });

        form.addEventListener('submit', function (event) {
            event.preventDefault();
            attempted = true;

            var firstInvalid = null;
            inputs.forEach(function (input) {
                var error = validateField(input);
                if (error) {
                    showFieldError(input, error);
                    if (!firstInvalid) firstInvalid = input;
                } else {
                    clearFieldError(input);
                }
            });

            // Validation failed: keep every value the visitor typed.
            if (firstInvalid) {
                setStatus(statusEl, 'error', '<strong>Please check the highlighted fields</strong>Your details are still here \u2013 fix the marked fields and send again.');
                firstInvalid.focus();
                if (firstInvalid.scrollIntoView) {
                    firstInvalid.scrollIntoView({ block: 'center', behavior: 'smooth' });
                }
                return;
            }

            var payload = {};
            inputs.forEach(function (input) {
                var value = (input.value || '').trim();
                // Skip blank optionals so the enquiry email has no empty rows.
                if (value) payload[input.name] = value;
            });

            var honey = form.querySelector('input[name="_honey"]');
            if (honey && honey.value) return; // bot

            payload._subject = 'Website enquiry: ' + (payload.service || 'General') + ' - ' + payload.name;
            payload._template = 'table';
            payload._captcha = 'false';

            if (submitBtn) {
                submitBtn.disabled = true;
                submitBtn.innerHTML = '<i class="bi bi-arrow-repeat"></i> Sending\u2026';
            }
            setStatus(statusEl, 'success', 'Sending your enquiry...');

            fetch(ENQUIRY_ENDPOINT, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    Accept: 'application/json'
                },
                body: JSON.stringify(payload)
            })
                .then(function (res) {
                    if (!res.ok) throw new Error('submit failed');
                    return res.json().catch(function () { return {}; });
                })
                .then(function () {
                    setStatus(
                        statusEl,
                        'success',
                        '<strong>Thank you \u2013 your enquiry has been sent.</strong>' +
                        'We have received your requirements and will get back to you on the number you gave us, usually within one working day. ' +
                        'For anything urgent, message us on <a href="https://wa.me/919325485954" target="_blank" rel="noopener">WhatsApp</a> or call +91-93254 85954.'
                    );
                    form.reset();
                    attempted = false;
                    inputs.forEach(clearFieldError);
                    if (statusEl && statusEl.scrollIntoView) {
                        statusEl.scrollIntoView({ block: 'center', behavior: 'smooth' });
                    }
                })
                .catch(function () {
                    var body = [
                        'Name: ' + payload.name,
                        'Phone: ' + payload.phone,
                        'Email: ' + (payload.email || '-'),
                        'City / District: ' + payload.city,
                        'Service needed: ' + payload.service,
                        'Budget: ' + (payload.budget || 'Not specified'),
                        'Timeline: ' + (payload.timeline || 'Not specified'),
                        '',
                        'Requirements:',
                        payload.requirements
                    ].join('\n');

                    var mailto = 'mailto:' + ENQUIRY_EMAIL +
                        '?subject=' + encodeURIComponent(payload._subject) +
                        '&body=' + encodeURIComponent(body);

                    setStatus(
                        statusEl,
                        'error',
                        '<strong>We could not send that automatically.</strong>' +
                        'Nothing you typed has been lost. Please ' +
                        '<a href="' + mailto + '">send it by email instead</a> ' +
                        '(opens with your details filled in), or message us on ' +
                        '<a href="https://wa.me/919325485954" target="_blank" rel="noopener">WhatsApp</a>.'
                    );
                })
                .then(function () {
                    if (submitBtn) {
                        submitBtn.disabled = false;
                        submitBtn.innerHTML = submitLabel;
                    }
                });
        });
    }

    /* Every WhatsApp button opens a short list of topics first, so the message
       that arrives says what the person actually wants. The link's own href is
       left intact and still works if this never runs. */
    /* ---------------------------------------------------------------
       LEAD FORM (/enquiry)
       The short form behind the link shared in Instagram DMs. It posts
       to the same provider as the contact form, then offers the same
       details as a pre-filled WhatsApp message so the conversation can
       start at once. If the post fails, WhatsApp becomes the main way
       out, so a lead is never lost to a network error.
    --------------------------------------------------------------- */
    function initLeadForm() {
        var form = document.getElementById('lead-form');
        if (!form) return;

        var statusEl = document.getElementById('lead-status');
        var submitBtn = form.querySelector('[type="submit"]');
        var submitLabel = submitBtn ? submitBtn.innerHTML : '';
        var attempted = false;

        var inputs = [].slice.call(form.querySelectorAll('input, select')).filter(function (el) {
            return el.name && el.name.charAt(0) !== '_';
        });

        inputs.forEach(function (input) {
            var check = function () {
                var error = validateField(input);
                if (error) showFieldError(input, error); else clearFieldError(input);
            };
            input.addEventListener('input', function () { if (attempted) check(); });
            input.addEventListener('change', function () { if (attempted) check(); });
            input.addEventListener('blur', check);
        });

        var donePanel = document.getElementById('lead-done');

        /* The receipt is built with innerHTML from what the person typed, so a
           shop called "A < B" must not be able to rewrite the markup. */
        function escapeHtml(s) {
            return String(s).replace(/[&<>"']/g, function (c) {
                return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
            });
        }

        /* Everything the person typed, in the order the email shows it, so the
           receipt on screen and the message we receive say the same thing. */
        function receiptRows(data) {
            return [
                ['Name', data.name],
                ['WhatsApp', data.phone],
                ['Location', data.location],
                ['District', data.district],
                ['Clinic / hospital / shop', data.business],
                ['Software', data.software]
            ].filter(function (r) { return r[1]; })
                .map(function (r) {
                    return '<dt>' + escapeHtml(r[0]) + '</dt><dd>' + escapeHtml(r[1]) + '</dd>';
                }).join('');
        }

        /* The form has done its job, so it goes; what replaces it is a record
           of what was sent and the one thing left to press. */
        function showBooked(data, wa) {
            if (!donePanel) return false;
            donePanel.innerHTML =
                '<div class="lead-done-head">' +
                '<i class="bi bi-check2-circle" aria-hidden="true"></i>' +
                '<div><strong>Booked \u2013 we have your details.</strong>' +
                '<span>We will call you on ' + escapeHtml(data.phone) +
                ', usually within one working day.</span></div></div>' +
                '<div class="lead-bubble"><p class="lead-bubble-title">What you sent us</p>' +
                '<dl>' + receiptRows(data) + '</dl></div>' +
                '<a class="btn-whatsapp" href="' + wa + '" target="_blank" rel="noopener">' +
                '<i class="bi bi-whatsapp"></i> Connect on WhatsApp</a>' +
                '<p class="lead-again">Need to send another one? ' +
                '<button type="button">Book a second demo</button></p>';

            var again = donePanel.querySelector('.lead-again button');
            if (again) {
                again.addEventListener('click', function () {
                    donePanel.hidden = true;
                    donePanel.innerHTML = '';
                    form.hidden = false;
                    setStatus(statusEl, '', '');
                    form.scrollIntoView({ block: 'start', behavior: 'smooth' });
                });
            }

            form.hidden = true;
            donePanel.hidden = false;
            donePanel.scrollIntoView({ block: 'center', behavior: 'smooth' });
            return true;
        }

        function waLinkFor(data) {
            var text = [
                'Hi Satpuda Core, I filled in the enquiry form on your website.',
                '',
                'Name: ' + data.name,
                'Mobile: ' + data.phone,
                'Location: ' + data.location,
                'District: ' + data.district,
                'Clinic / hospital / shop: ' + data.business,
                'Software: ' + data.software
            ].join('\n');
            return 'https://wa.me/' + WA_NUMBER + '?text=' + encodeURIComponent(text);
        }

        form.addEventListener('submit', function (event) {
            event.preventDefault();
            attempted = true;

            var firstBad = null;
            inputs.forEach(function (input) {
                var error = validateField(input);
                if (error) {
                    showFieldError(input, error);
                    if (!firstBad) firstBad = input;
                } else {
                    clearFieldError(input);
                }
            });

            if (firstBad) {
                setStatus(statusEl, 'error', '<strong>Please check the highlighted fields</strong>Nothing you typed is lost \u2013 fix the marked fields and send again.');
                firstBad.focus();
                return;
            }

            var payload = {};
            inputs.forEach(function (input) { payload[input.name] = (input.value || '').trim(); });

            var honey = form.querySelector('[name="_honey"]');
            if (honey && honey.value) return; // bot

            payload.phone = normalisePhone(payload.phone);
            var wa = waLinkFor(payload);

            payload._subject = 'Enquiry: ' + payload.software + ' \u2013 ' + payload.name +
                ' (' + payload.location + ', ' + payload.district + ')';
            payload._template = 'table';
            payload._captcha = 'false';

            if (submitBtn) {
                submitBtn.disabled = true;
                submitBtn.innerHTML = '<i class="bi bi-arrow-repeat"></i> Sending\u2026';
            }
            setStatus(statusEl, 'success', 'Sending your details\u2026');

            fetch(ENQUIRY_ENDPOINT, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json', Accept: 'application/json' },
                body: JSON.stringify(payload)
            })
                .then(function (res) {
                    if (!res.ok) throw new Error('submit failed');
                    return res.json().catch(function () { return {}; });
                })
                .then(function () {
                    attempted = false;
                    inputs.forEach(clearFieldError);
                    setStatus(statusEl, '', '');
                    form.reset();
                    if (!showBooked(payload, wa)) {
                        /* No panel on the page (the contact form has none), so
                           fall back to saying it in place. */
                        setStatus(statusEl, 'success',
                            '<strong>Booked \u2013 we have your details.</strong>' +
                            'We will call you on ' + payload.phone + ', usually within one working day.' +
                            '<a class="btn-whatsapp" href="' + wa + '" target="_blank" rel="noopener"><i class="bi bi-whatsapp"></i> Connect on WhatsApp</a>');
                    }
                })
                .catch(function () {
                    setStatus(statusEl, 'error',
                        '<strong>We could not send that automatically.</strong>' +
                        'Nothing you typed is lost. Send it on WhatsApp instead and it reaches us straight away:' +
                        '<a class="btn-whatsapp" href="' + wa + '" target="_blank" rel="noopener"><i class="bi bi-whatsapp"></i> Connect on WhatsApp</a>');
                })
                .then(function () {
                    if (submitBtn) {
                        submitBtn.disabled = false;
                        submitBtn.innerHTML = submitLabel;
                    }
                });
        });
    }

    function initWhatsAppMenu() {
        var PHONE = '919325485954';
        var TOPICS = [
            { id: 'health', label: 'OPD software for one doctor', hint: 'Satpuda Core Health, \u20b914,999 once',
              msg: 'Hi, I want to enquire about Satpuda Core Health, your one-time OPD software for a single doctor' },
            { id: 'healthplus', label: 'Full hospital software \u2014 monthly', hint: 'Satpuda Core Health Plus, from \u20b9499 a month',
              msg: 'Hi, I want to enquire about Satpuda Core Health Plus, your hospital software on monthly plans' },
            { id: 'medical', label: 'Medical store software', hint: 'SatpudaCore Medical Management',
              msg: 'Hi, I want to enquire about SatpudaCore Medical Management, your medical store software' },
            { id: 'build', label: 'Website, app or custom software', hint: 'Built for your business',
              msg: 'Hi, I want to enquire about getting a website, app or custom software built' },
            { id: 'price', label: 'Prices and plans', hint: 'What it costs, before GST',
              msg: 'Hi, I want to know the prices and plans' },
            { id: 'support', label: 'Help with software I already use', hint: 'Support for an install you have',
              msg: 'Hi, I need help with Satpuda Core software I already use' },
            { id: 'other', label: 'Something else', hint: '',
              msg: 'Hi, I want to enquire about Satpuda Core' }
        ];
        var SUGGEST = {
            health: 'health', 'health-plus': 'healthplus', medical: 'medical',
            services: 'build', products: 'price', download: 'support'
        };

        var triggers = [].slice.call(document.querySelectorAll('a[href*="wa.me/"]'))
            .filter(function (a) { return !a.hasAttribute('data-wa-direct'); });
        if (!triggers.length) return;

        var slug = (location.pathname.replace(/\.html$/, '').replace(/\/$/, '').split('/').pop() || 'home');
        var suggested = SUGGEST[slug] || '';
        var menu = null, backdrop = null, openerEl = null;

        function build() {
            backdrop = document.createElement('div');
            backdrop.className = 'wa-menu-backdrop';
            backdrop.hidden = true;
            backdrop.addEventListener('click', close);

            menu = document.createElement('div');
            menu.className = 'wa-menu';
            menu.setAttribute('role', 'menu');
            menu.setAttribute('aria-label', 'What do you want to ask about?');
            menu.hidden = true;

            var head = document.createElement('p');
            head.className = 'wa-menu-head';
            head.textContent = 'What is it about?';
            menu.appendChild(head);

            TOPICS.forEach(function (t) {
                var item = document.createElement('button');
                item.type = 'button';
                item.className = 'wa-menu-item' + (t.id === suggested ? ' is-suggested' : '');
                item.setAttribute('role', 'menuitem');

                var main = document.createElement('span');
                main.className = 'wa-menu-label';
                main.textContent = t.label;
                item.appendChild(main);

                if (t.id === suggested) {
                    var tag = document.createElement('span');
                    tag.className = 'wa-menu-tag';
                    tag.textContent = 'this page';
                    main.appendChild(tag);
                }
                if (t.hint) {
                    var hint = document.createElement('span');
                    hint.className = 'wa-menu-hint';
                    hint.textContent = t.hint;
                    item.appendChild(hint);
                }
                item.addEventListener('click', function () {
                    var url = 'https://wa.me/' + PHONE + '?text=' + encodeURIComponent(t.msg);
                    close();
                    window.open(url, '_blank', 'noopener');
                });
                menu.appendChild(item);
            });

            document.body.appendChild(backdrop);
            document.body.appendChild(menu);
        }

        function place(trigger) {
            var r = trigger.getBoundingClientRect();
            var vw = window.innerWidth, vh = window.innerHeight;
            if (vw <= 520) {
                menu.style.left = '12px';
                menu.style.right = '12px';
                menu.style.width = 'auto';
                menu.style.top = 'auto';
                menu.style.bottom = '12px';
                return;
            }
            menu.style.right = 'auto';
            menu.style.bottom = 'auto';
            menu.style.width = '';
            var w = menu.offsetWidth, h = menu.offsetHeight;
            var left = Math.min(Math.max(12, r.right - w), vw - w - 12);
            var top = (r.top > vh / 2) ? r.top - h - 10 : r.bottom + 10;
            top = Math.min(Math.max(12, top), vh - h - 12);
            menu.style.left = left + 'px';
            menu.style.top = top + 'px';
        }

        function open(trigger) {
            if (!menu) build();
            openerEl = trigger;
            backdrop.hidden = false;
            menu.hidden = false;
            trigger.setAttribute('aria-expanded', 'true');
            place(trigger);
            var first = menu.querySelector('.is-suggested') || menu.querySelector('.wa-menu-item');
            if (first) first.focus();
        }

        function close() {
            if (!menu || menu.hidden) return;
            menu.hidden = true;
            backdrop.hidden = true;
            if (openerEl) {
                openerEl.setAttribute('aria-expanded', 'false');
                openerEl.focus();
                openerEl = null;
            }
        }

        document.addEventListener('keydown', function (e) {
            if (!menu || menu.hidden) return;
            if (e.key === 'Escape') { e.preventDefault(); close(); return; }
            if (e.key !== 'ArrowDown' && e.key !== 'ArrowUp') return;
            e.preventDefault();
            var items = [].slice.call(menu.querySelectorAll('.wa-menu-item'));
            var i = items.indexOf(document.activeElement);
            var next = e.key === 'ArrowDown' ? i + 1 : i - 1;
            if (next < 0) next = items.length - 1;
            if (next >= items.length) next = 0;
            items[next].focus();
        });

        function reposition() {
            if (menu && !menu.hidden && openerEl) place(openerEl);
        }
        window.addEventListener('resize', reposition);
        window.addEventListener('scroll', reposition, true);

        triggers.forEach(function (a) {
            a.setAttribute('aria-haspopup', 'true');
            a.setAttribute('aria-expanded', 'false');
            a.addEventListener('click', function (e) {
                e.preventDefault();
                if (menu && !menu.hidden && openerEl === a) { close(); return; }
                if (menu && !menu.hidden) close();
                open(a);
            });
        });
    }

    initThemeToggle();
    initPagePrefetch();
    initDownloads();
    initEnquiryForm();
    initLeadForm();
    initWhatsAppMenu();
})();
