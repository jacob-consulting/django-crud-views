'use strict';
// Real HTTP, cached browser/assets only. Reports are generated outside the repo.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const os = require('node:os');
const cp = require('node:child_process');
const crypto = require('node:crypto');
const {runtime, loadAssets} = require('./cancel-navigation.cjs');
const {preflight, assetFor, startOwned, cleanupServer} = require('./manage-presentation.cjs');
const root = path.resolve(__dirname, '../..');
const TREE = '[data-cv-experimental-navigation="tree"]';
const TOP = '[data-cv-experimental-navigation="top"]';
const PANEL = '[data-cv-experimental-panel]';
const TOGGLE = '[data-cv-experimental-toggle]';
const sha = data => crypto.createHash('sha256').update(data).digest('hex');
const experimentalAssets = Object.fromEntries(['tree.js', 'navigation.css'].map(name => [
    `/static/crud_views_experimental/navigation/${name}`,
    `src/crud_views_experimental/static/crud_views_experimental/navigation/${name}`,
]));
const cached = (dir, suffix) => fs.existsSync(dir) ? fs.readdirSync(dir).sort().reverse().map(name => path.join(dir, name, suffix)) : [];

function options(argv) {
    const result = {case: 'all', output: '/tmp/cv-navigation/report.json'};
    for (let i = 0; i < argv.length; i += 2) {
        assert(['--case', '--output'].includes(argv[i]) && argv[i + 1] && !argv[i + 1].startsWith('--'), 'Use --case smoke|styles|all --output PATH');
        result[argv[i].slice(2)] = argv[i + 1];
    }
    assert(['smoke', 'styles', 'all'].includes(result.case), 'Use --case smoke|styles|all');
    return result;
}
function declarations() {
    return [...fs.readFileSync(path.join(root, 'examples/bootstrap5/project/templates/project/base.html'), 'utf8')
        .matchAll(/<(?:link|script)\b[^>]*?(?:href|src)="(https:[^"]+)"[^>]*>/gs)]
        .map(([tag, url]) => ({url, integrity: tag.match(/integrity="([^"]+)"/)?.[1], css: url.endsWith('.css')}));
}
function assets(directory = path.join(os.homedir(), '.cache/django-crud-views/cancel-assets-06.7')) {
    preflight(directory); // Existing audited Bootstrap/font cache checks.
    return loadAssets(directory, declarations()); // Also require the actual example's jQuery and CSS dependencies.
}
function uiMappings() {
    const layout = ['layout-1280', 'layout-320', 'layout-reflow'];
    return {
        'E1.empty': ['empty'], 'E1.loading': ['smoke'], 'E1.error': ['errors'],
        'E1.populated': ['deep-projection'], 'E1.partial': ['one'], 'E1.overflow': ['smoke'],
        'E1.zero-one-many': ['empty', 'one', 'deep-projection'], 'E1.long-text': ['smoke', 'deep-projection'],
        'E2.empty': ['empty', 'empty-owner'], 'E2.loading': ['smoke', 'keyboard'], 'E2.error': ['errors', 'no-js', 'missing-adapter'],
        'E2.populated': ['actions', 'keyboard'], 'E2.partial': ['one', 'denied-group', 'denied-prune'],
        'E2.overflow': layout, 'E2.zero-one-many': ['empty', 'one', 'deep-projection'], 'E2.long-text': layout,
        'E3.loading': ['keyboard', 'prefix'], 'E3.error': ['no-js', 'missing-adapter', 'failed-adapter'],
        'E3.long-text': layout, 'E4.overflow': layout, 'E4.long-text': layout,
        'E5.loading': ['entry'], 'E5.error': ['destinations'], 'E5.overflow': ['entry', 'empty-entry'],
        'E5.long-text': ['entry', 'empty-entry'],
        'AC3.menu': ['menu-section-active'], 'AC3.owner': ['owner-sections'],
        'AC4.preview': ['preview-readout'], 'AC5.instances': ['help-instances'],
        'AC6.draft': ['help-draft-preservation'], 'AC3.readonly': ['readonly-owner-navigation'],
        'P06.58.AC-01': ['styles-stock'], 'P06.58.AC-02': ['styles-theme'],
        'P06.58.AC-03': ['styles-stock', 'styles-theme', 'keyboard', ...layout],
    };
}
function requiredCases(selection) {
    if (selection === 'styles') return ['styles-stock', 'styles-theme'];
    return selection === 'smoke' ? ['smoke'] : [...new Set([...Object.values(uiMappings()).flat(),
        'equal-pk', 'no-match', 'overrides', 'theme', 'reduced-motion'])];
}
function validateEvidence(report, selection, output) {
    for (const id of requiredCases(selection)) {
        const found = report.cases?.filter(item => item.id === id);
        assert(found?.length === 1 && found[0].passed && Object.keys(found[0].facts ?? {}).length, `Missing case: ${id}`);
    }
    assert.equal(report.status, 'passed');
    assert.deepEqual(report.failures, []);
    assert(report.cleanup?.stopped && report.cleanup.databaseRemoved, 'Owned cleanup incomplete');
    assert.equal(report.runtime.settingsPath, path.join(root, 'examples/bootstrap5/project/settings.py'));
    assert.equal(report.runtime.packagePath, path.join(root, 'src/crud_views/__init__.py'));
    assert.equal(report.runtime.experimentalPackagePath, path.join(root, 'src/crud_views_experimental/__init__.py'));
    for (const key of ['python', 'django', 'playwright', 'chromium', 'node']) assert(report.runtime[key], `Missing runtime ${key}`);
    for (const spec of declarations()) assert(report.network.some(item => item.url === spec.url && item.status === 200 && item.sha256), `Missing asset: ${spec.url}`);
    if (selection !== 'styles') {
        const smoke = report.cases.find(item => item.id === 'smoke');
        assert(smoke.facts.login && smoke.facts.sameOwner && smoke.facts.currentEntity && smoke.facts.hiddenDescendants > 0);
        assert.equal(smoke.facts.disclosureRequests, 0);
    }
    for (const [url, source] of Object.entries(experimentalAssets)) {
        const expected = sha(fs.readFileSync(path.join(root, source)));
        assert(report.network.some(item => new URL(item.url, 'http://localhost').pathname === url
            && item.status === 200 && item.sha256 === expected), `Missing or changed packaged asset: ${url}`);
    }
    for (const item of report.screenshots) {
        assert.equal(sha(fs.readFileSync(path.resolve(path.dirname(output), item.path))), item.sha256, 'Screenshot changed');
    }
    if (selection === 'styles' || selection === 'all') {
        assert(Number.isFinite(report.durationSeconds) && report.durationSeconds > 0, 'Missing measured duration');
        validateStyleAcceptance(report);
    }
    if (selection !== 'styles') assert(report.screenshots.some(item => item.case === 'smoke'), 'Missing smoke screenshot');
    assert.deepEqual(report.sourceHashes, sourceHashes(), 'Source changed during run');
    if (selection === 'all') {
        assert.deepEqual(report.ui, uiMappings(), 'Incomplete or unrelated UI mapping');
        for (const [criterion, ids] of Object.entries(uiMappings())) {
            for (const id of ids) {
                const item = report.cases.find(item => item.id === id);
                assert(item.criteria?.[criterion]?.length, `Missing criterion evidence: ${criterion}/${id}`);
                assert(item.criteria[criterion].every(key => Object.hasOwn(item.facts, key)), `Unknown criterion fact: ${criterion}/${id}`);
            }
        }
        for (const id of ['layout-1280', 'layout-320', 'layout-reflow', 'keyboard', 'entry', 'empty-entry',
            'menu-section-active', 'menu-section-open', 'preview-readout', 'help-draft-preservation']) {
            assert(report.screenshots.some(item => item.case === id), `Missing screenshot: ${id}`);
        }
        assert(report.cases.find(item => item.id === 'layout-reflow').facts.reflow.includes('200%'));
        validateAcceptance(report);
    }
}
function validateStyleAcceptance(report) {
    for (const id of requiredCases('styles')) {
        const matches = report.cases.filter(item => item.id === id);
        assert.equal(matches.length, 1, `Missing or duplicate style case: ${id}`);
        validateStyleFacts(id, matches[0].facts);
        for (const width of [1280, 320]) {
            assert(report.screenshots.some(item => item.case === `${id}-${width}`), `Missing style screenshot: ${id}-${width}`);
        }
    }
}
function validateStyleFacts(id, facts) {
    const themed = id === 'styles-theme';
    assert.equal(facts.login, true); assert.equal(facts.session, true);
    assert.equal(facts.anonymousFixture, false); assert.equal(facts.anonymousPath, '/login/');
    assert.equal(facts.fixture, id);
    assert.deepEqual(facts.stylesheetOrder, ['bootstrap', 'theme', 'stock']);
    assert.equal(facts.ordinarySelectors, true); assert.equal(facts.ordinaryPriority, true);
    assert.equal(facts.demoStyles, false);
    assert.deepEqual(facts.measurements.map(item => item.viewport), [1280, 320]);
    for (const item of facts.measurements) {
        assert.equal(item.rootFontSize, '16px');
        // Check the requested defect first so the old-CSS RED is unambiguous.
        for (const row of [item.group, item.link, item.ancestor]) {
            assert.equal(row.padding, themed ? '4px 8px' : '8px 16px', `${id}: earlier theme row padding`);
            assert.equal(row.minBlockSize, themed ? '32px' : '40px');
            assert.equal(row.fontSize, themed ? '14px' : '16px');
            assert.equal(row.lineHeight, themed ? '17.5px' : '24px');
            // The isolated shell has a 12px container inset, then gutter, gap and row padding.
            assert.equal(row.labelEdge, themed ? 52 : 76, `${id}: fixture label position`);
        }
        assert.equal(item.group.decoration, themed ? 'none' : 'underline', `${id}: ordinary group decoration`);
        assert.equal(item.group.fontWeight, themed ? '400' : '500');
        assert.equal(item.link.fontWeight, '400'); assert.equal(item.link.decoration, 'none');
        assert.equal(item.ancestor.decoration, 'underline'); assert.equal(item.ancestor.fontWeight, '500');
        assert.equal(item.ancestor.sectionText, 'Current section');
        assert.equal(item.wrapper.fontSize, themed ? '14px' : '16px');
        assert.equal(item.wrapper.fontWeight, themed ? '300' : '400');
        assert.equal(item.wrapper.lineHeight, themed ? '17.5px' : '24px');
        assert.equal(item.toggle.padding, themed ? '2px' : '8px');
        assert.equal(item.toggle.minInlineSize, themed ? '28px' : '40px');
        assert.equal(item.toggle.minBlockSize, themed ? '28px' : '40px');
        assert.equal(item.toggle.width, themed ? 28 : 40);
        assert.equal(item.toggle.height, themed ? 28 : 42);
        assert.equal(item.listMarginBottom, '0px'); assert.equal(item.panelIndent, '16px');
        assert.equal(item.grid.gutter, themed ? 28 : 40);
        assert.equal(item.grid.gap, themed ? '4px' : '8px');
        assert.equal(item.grid.align, themed ? 'center' : 'start');
        assert.equal(item.grid.display, 'grid');
        assert(Math.abs(item.group.labelEdge - item.link.labelEdge) < 1, 'Root leaf and group labels must align');
        assert(item.alignment.length >= 5 && item.alignment.some(row => row.leaf));
        assert.equal(new Set(item.alignment.map(row => row.id)).size, item.alignment.length);
        for (const [id, leaf, depth] of [['ordinary-group', false, 0], ['nested-group', false, 1],
            ['long-link', true, 2], ['ordinary-link', true, 0], ['current-group', false, 0]]) {
            const row = item.alignment.find(row => row.id === id);
            assert(row, `Missing aligned fixture row: ${id}`);
            assert.equal(row.leaf, leaf);
            assert.equal(row.x, item.group.labelEdge + depth * 16);
            assert.equal(row.parentX, depth ? row.x - 16 : null);
        }
        for (const row of item.alignment) {
            assert(typeof row.id === 'string' && row.id.trim().length > 0);
            assert.equal(typeof row.leaf, 'boolean');
            assert(Number.isFinite(row.x) && row.x > 0);
            if (row.parentX === null) {
                assert.equal(row.indent, null);
                assert.equal(row.x, item.group.labelEdge);
            } else {
                assert(Number.isFinite(row.parentX) && row.parentX > 0);
                assert.equal(row.indent, 16);
                assert(Math.abs(row.x - row.parentX - row.indent) < 1);
            }
        }
        assert.equal(item.pageWidth, item.viewport);
        for (const key of ['height', 'clientWidth', 'scrollWidth']) {
            assert(Number.isFinite(item.longLabel[key]) && item.longLabel[key] > 0, `Invalid long label ${key}`);
        }
        assert.equal(item.longLabel.lineHeight, themed ? '17.5px' : '24px');
        assert(item.longLabel.height > parseFloat(item.longLabel.lineHeight));
        assert(item.longLabel.clientWidth <= item.viewport);
        assert(item.longLabel.scrollWidth >= item.longLabel.clientWidth);
        assert(item.longLabel.scrollWidth <= item.longLabel.clientWidth + 1);
        assert.equal(item.longLabel.whiteSpace, 'normal'); assert.equal(item.longLabel.overflowWrap, 'anywhere');
        assert.equal(item.unsafeElements, 0);
    }
    const keyboard = facts.keyboard;
    assert(Number.isInteger(keyboard.tabPresses) && keyboard.tabPresses > 0);
    assert.equal(keyboard.activeElement, true);
    assert.equal(keyboard.focus.width, '2px'); assert.equal(keyboard.focus.style, 'solid');
    assert.equal(keyboard.focus.offset, '2px');
    assert.equal(keyboard.focus.color, 'rgb(0, 0, 0)');
    assert.deepEqual(keyboard.states, [
        {key: 'initial', visible: true, expanded: 'true'},
        {key: 'Space', visible: false, expanded: 'false'},
        {key: 'Enter', visible: true, expanded: 'true'},
    ]);
    assert.equal(keyboard.disclosureRequests, 0);
}
function validateAcceptance(report) {
    const facts = id => report.cases.find(item => item.id === id).facts;
    const text = value => assert(typeof value === 'string' && value.trim().length > 0);
    const nav = value => {
        assert.equal(value.ownerHrefs.length, 4);
        value.ownerHrefs.forEach(text);
        assert.equal(new Set(value.ownerHrefs).size, 4);
        assert.deepEqual(value.ownerHrefs, value.expectedOwnerHrefs);
        assert.equal(value.ownerActive, 0);
    };
    const menu = facts('menu-section-active');
    nav(menu); assert.equal(menu.treeCurrent, 'page');
    assert.deepEqual(menu.states.map(state => state.width), [1280, 375]);
    for (const {closed, open} of menu.states) {
        assert.equal(closed.active, true); text(closed.color);
        assert.equal(closed.color, closed.expectedColor);
        assert.equal(closed.decoration, 'none'); assert.equal(closed.current, null);
        assert.equal(closed.sectionText, 'Current section'); assert.equal(closed.expanded, 'false');
        assert.equal(open.expanded, 'true'); assert(open.entries.length > 0);
        for (const entry of open.entries) {
            assert.equal(entry.active, true); assert.equal(entry.decoration, 'none'); assert.equal(entry.current, null);
            assert.equal(entry.color, 'rgb(255, 255, 255)'); assert.equal(entry.background, 'rgb(13, 110, 253)');
            assert(entry.ratio >= 4.5);
        }
    }
    assert(menu.groups.length > 0);
    for (const group of menu.groups) {
        assert.equal(group.active, true); assert.equal(group.current, null); assert.equal(group.decoration, 'none');
        text(group.color); assert.equal(group.color, group.expectedColor); assert(group.ratio >= 4.5);
    }
    const sections = facts('owner-sections').sections;
    assert.deepEqual(sections.map(item => item.key), ['detail', 'preview', 'workflow', 'history']);
    for (const item of sections) {
        text(item.url); text(item.owner); text(item.heading);
        assert.equal(item.url, item.expectedURL); assert.equal(item.owner, item.expectedOwner);
        assert.deepEqual(item.activeHrefs, [item.url]);
        assert.equal(item.illustrative, ['workflow', 'history'].includes(item.key));
        if (item.key !== 'detail') assert.equal(item.heading, item.key[0].toUpperCase() + item.key.slice(1));
    }
    const headingScale = facts('owner-sections').headingScale;
    const combinations = ['preview', 'workflow', 'history'].flatMap(key => ['en', 'de'].flatMap(language =>
        [1280, 375].map(width => `heading-${key}-${language}-${width}`)));
    assert.deepEqual(headingScale.map(item => `heading-${item.key}-${item.language}-${item.width}`).sort(),
        [...combinations].sort(), 'Missing or duplicate heading combination');
    const heading = (item, tag) => {
        assert.equal(item.tag, tag, 'Heading outline changed');
        assert(Number.isFinite(item.fontSize) && item.fontSize > 0, 'Invalid computed heading size');
    };
    for (const item of headingScale) {
        const screenshot = `heading-${item.key}-${item.language}-${item.width}`;
        assert.equal(item.screenshot, screenshot);
        assert(report.screenshots.some(shot => shot.case === screenshot), `Missing screenshot: ${screenshot}`);
        assert.equal(item.panel.length, 1, 'Expected one panel title');
        assert.equal(item.section.length, 1, 'Expected one section title');
        heading(item.panel[0], 'H1'); heading(item.section[0], 'H2');
        assert(item.panel[0].fontSize > item.section[0].fontSize, 'Panel must be larger than section');
        assert(Array.isArray(item.pages));
        if (item.key === 'preview') assert(item.pages.length > 0, 'Missing Preview page headings');
        else assert.equal(item.pages.length, 0);
        for (const page of item.pages) {
            heading(page, 'H3');
            assert(item.section[0].fontSize > page.fontSize, 'Section must be larger than every page');
        }
    }
    const preview = facts('preview-readout');
    assert(preview.pages.length > 0); assert.deepEqual(preview.pages, preview.expectedPages);
    const answers = [];
    for (const page of preview.pages) {
        text(page.title); assert(page.questions.length > 0);
        for (const question of page.questions) {text(question.label); text(question.answer); answers.push(question.answer);}
    }
    assert(answers.includes('Not answered') && answers.some(value => value !== 'Not answered'));
    const help = facts('help-instances');
    assert.equal(help.instances.length, 3); assert.equal(new Set(help.instances.map(item => item.url)).size, 3);
    assert.equal(new Set(help.instances.map(item => item.heading)).size, 3);
    for (const item of [...help.instances, help.direct]) {
        text(item.url); text(item.heading); text(item.faq);
        assert.equal(item.url, item.expectedURL); assert.equal(item.heading, item.expectedHeading);
        assert(item.heading.startsWith('Help for ')); assert.equal(item.faq, item.expectedFAQ);
        assert.equal(item.faq, help.instances[0].faq);
    }
    for (const item of help.instances) {text(item.returnURL); assert.equal(item.returnURL, item.expectedReturnURL);}
    assert.equal(help.direct.fullPage, true);
    const rounds = facts('help-draft-preservation').rounds;
    assert.deepEqual(rounds.map(item => item.width), [1280, 375]);
    assert.deepEqual(rounds.map(item => item.close), ['button', 'Escape']);
    for (const item of rounds) {
        text(item.expectedURL); text(item.draft); text(item.helpURL); assert(item.draft.includes('\n'));
        assert.deepEqual(item.after, item.before);
        assert.equal(item.before.url, item.expectedURL); assert.equal(item.before.answer, item.draft);
        assert.equal(typeof item.savedBefore.answer, 'string'); assert.equal(typeof item.savedBefore.checked, 'boolean');
        assert.equal(item.before.checked, !item.savedBefore.checked); assert.notEqual(item.draft, item.savedBefore.answer);
        assert.deepEqual(item.savedAfter, item.savedBefore);
        assert.equal(item.hidden, true); assert.equal(item.focusReturned, true);
        assert(item.requests.length > 0);
        assert(item.requests.some(request => request.url === item.helpURL && request.method === 'GET' && request.modal === 'true'));
        for (const request of item.requests) {text(request.url); assert.equal(request.method, 'GET'); assert.equal(request.modal, 'true');}
    }
    const readonly = facts('readonly-owner-navigation');
    nav(readonly); assert.deepEqual(readonly.editHrefs, []); text(readonly.helpURL); text(readonly.helpHeading);
    assert.equal(readonly.helpURL, readonly.expectedHelpURL); assert.equal(readonly.helpHeading, readonly.expectedHelpHeading);
    assert.equal(readonly.authenticatedUser, 'readonly'); assert.equal(readonly.helpVisible, true);
    assert.deepEqual(readonly.sections, readonly.ownerHrefs);
}
function sourceHashes(sourceRoot = root) {
    const files = cp.execFileSync('git', ['ls-files', '--cached', '--others', '--exclude-standard', '-z', '--',
        'src/crud_views_experimental', 'examples/bootstrap5/navigation_demo', 'examples/bootstrap5/project',
        'tests/browser/experimental-navigation.cjs', 'tests/browser/experimental_navigation_server.py',
        'tests/browser/experimental-navigation.test.cjs', 'tests/browser/templates/experimental_navigation/styles.html',
        'src/crud_views/static/crud_views/js',
        'src/crud_views/templates/crud_views/modal'], {cwd: sourceRoot, encoding: 'utf8'}).split('\0').filter(Boolean);
    return Object.fromEntries([...new Set(files)].sort().map(file => [file, sha(fs.readFileSync(path.join(sourceRoot, file)))]));
}
async function login(page, base, user = 'browser') {
    const response = await page.goto(base + '/login/');
    assert.equal(response.status(), 200);
    await page.locator('[name="username"]').fill(user);
    await page.locator('[name="password"]').fill(['alice', 'bob'].includes(user) ? user : 'browser-only-password');
    await Promise.all([page.waitForURL(url => url.pathname !== '/login/'), page.locator('main [type="submit"]').click()]);
    assert(await page.locator('form[action="/logout/"] [name="csrfmiddlewaretoken"]').count(), 'Real login/session/CSRF missing');
}
async function makeContext(browser, loaded, report, base, contextOptions = {}) {
    const ctx = await browser.newContext({viewport: {width: 1280, height: 900}, serviceWorkers: 'block', ...contextOptions});
    ctx.setDefaultTimeout(8000);
    await ctx.route('**/*', async route => {
        const url = route.request().url();
        if (new URL(url).origin === base) return route.continue();
        try {
            const asset = assetFor(loaded, url);
            const contentType = url.endsWith('.css') ? 'text/css' : url.endsWith('.js') ? 'text/javascript' : 'font/woff2';
            await route.fulfill({status: 200, body: asset.body, contentType, headers: {'access-control-allow-origin': '*'}});
        } catch (error) {report.failures.push(error.message); await route.abort();}
    });
    return ctx;
}
async function contrast(page) {
    const measurements = await page.evaluate(() => {
        const rgba = color => {const values = color.match(/[\d.]+/g).map(Number); return [...values.slice(0, 3), values[3] ?? 1];};
        const blend = (front, back) => front.slice(0, 3).map((value, i) => value * front[3] + back[i] * (1 - front[3]));
        const background = element => {
            if (!element) return [255, 255, 255];
            const value = rgba(getComputedStyle(element).backgroundColor);
            return blend(value, background(element.parentElement));
        };
        const luminance = rgb => rgb.map(value => value / 255).map(value => value <= .04045 ? value / 12.92 : ((value + .055) / 1.055) ** 2.4)
            .reduce((sum, value, i) => sum + value * [.2126, .7152, .0722][i], 0);
        return [...document.querySelectorAll('[data-cv-experimental-navigation] a, [data-cv-experimental-navigation] button, [data-cv-experimental-navigation] .small, [data-cv-experimental-navigation] .dropdown-header')]
            .filter(el => el.getClientRects().length && el.textContent.trim()).map(el => {
                const bg = background(el), fg = blend(rgba(getComputedStyle(el).color), bg), a = luminance(bg), b = luminance(fg);
                return {text: el.textContent.trim().slice(0, 60), foreground: fg, background: bg,
                    ratio: (Math.max(a, b) + .05) / (Math.min(a, b) + .05)};
            });
    });
    assert(measurements.length > 0);
    assert(measurements.every(item => item.ratio >= 4.5), `Navigation text contrast below 4.5: ${JSON.stringify(measurements.filter(item => item.ratio < 4.5))}`);
    return measurements;
}
async function treeAlignment(page) {
    const rows = await page.locator(TREE).evaluate(tree => {
        const labelX = row => {
            const label = row.querySelector(':scope > a, :scope > span');
            return label.getBoundingClientRect().left + parseFloat(getComputedStyle(label).paddingInlineStart);
        };
        return [...tree.querySelectorAll('li')].filter(row => row.getClientRects().length).map(row => {
            const panel = row.parentElement, parent = panel.parentElement.closest('li');
            return {id: row.dataset.cvExperimentalNode, leaf: !row.querySelector(':scope > button'),
                x: labelX(row), parentX: parent ? labelX(parent) : null,
                indent: parent ? parseFloat(getComputedStyle(panel).marginInlineStart) : null};
        });
    });
    assert(rows.length > 1 && rows.some(row => row.leaf), 'Alignment fixture needs parent and leaf rows');
    for (const row of rows.filter(row => row.parentX !== null)) {
        assert(Math.abs(row.x - row.parentX - row.indent) < 1,
            `Child label must retain the disclosure gutter: ${JSON.stringify(row)}`);
    }
    return rows;
}
async function metadataPresentation(page) {
    const rows = await page.locator(TREE).evaluate(tree => [...tree.querySelectorAll('.small')]
        .filter(meta => meta.getClientRects().length).map(meta => {
            const row = meta.parentElement, decorations = [];
            for (let element = meta; element !== tree; element = element.parentElement) {
                decorations.push(getComputedStyle(element).textDecorationLine);
            }
            return {text: meta.textContent, current: row.hasAttribute('aria-current'),
                section: row.classList.contains('text-decoration-underline'),
                color: getComputedStyle(meta).color, decorations,
                captionDecoration: row.querySelector('.navigation-demo-caption')
                    ? getComputedStyle(row.querySelector('.navigation-demo-caption')).textDecorationLine : null};
        }));
    assert(rows.length, 'Metadata fixture must include visible supplied progress');
    for (const row of rows) {
        assert.equal(row.color, row.current ? 'rgb(8, 66, 152)' : 'rgba(33, 37, 41, 0.75)',
            `Metadata must be neutral unless current: ${JSON.stringify(row)}`);
        assert(row.decorations.every(value => value === 'none'), `Metadata inherits underline: ${JSON.stringify(row)}`);
        if (row.section) assert.equal(row.captionDecoration, 'underline', 'Ancestor caption must keep its underline');
    }
    return rows;
}
async function smoke(env) {
    const {page, base, ready, report, capture, requests} = env;
    await login(page, base);
    await page.goto(base + ready.urls.owner.detail);
    assert.equal(await page.locator(TOP).count(), 1);
    assert.equal(await page.locator(TREE).count(), 1);
    assert(await page.locator('[name="language"]').count());
    const questionLink = page.locator(`${TREE} a[href="${ready.urls.question.update}"]`);
    assert.equal(await questionLink.count(), 1, 'Full question descendants absent');
    const pageButton = page.locator(`${TREE} [data-cv-experimental-node="page-answer:${ready.ids.page}"] > button`);
    await pageButton.click();
    await questionLink.waitFor({state: 'visible'});
    await questionLink.click();
    await page.waitForURL(base + ready.urls.question.update);
    const json = await page.locator('#navigation-demo-questionnaire-data').textContent();
    const data = JSON.parse(json);
    assert.equal(data[0].id, `questionnaire-answer:${ready.ids.owner}`);
    const active = page.locator(`${TREE} [data-cv-experimental-node="question-answer:${ready.ids.question}"] > a`);
    assert.equal(await active.getAttribute('aria-current'), 'page');
    const hiddenDescendants = await page.locator(`${TREE} ${PANEL}:not(.show) a`).count();
    assert(hiddenDescendants > 0);
    const branch = page.locator(`${TREE} ${TOGGLE}[aria-expanded="false"]`).first();
    const before = requests.length;
    await branch.click();
    await page.waitForFunction(() => !document.querySelector('[data-cv-experimental-navigation="tree"] .collapsing'));
    assert.equal(requests.length - before, 0, 'Disclosure initiated a request');
    await capture('smoke');
    const alignment = await treeAlignment(page);
    const metadata = await metadataPresentation(page);
    // Exercise the real catalogue: the deep fixture makes every destination active,
    // which cannot reveal navbar text colors leaking into ordinary dropdown links.
    const topMenus = [], viewport = page.viewportSize();
    for (const width of [1280, 375]) {
        await page.setViewportSize({width, height: 900});
        if (width < 1200) {
            await page.locator('.navbar-toggler').click();
            await page.locator('#navbarCollapse.show').waitFor();
        }
        const menus = page.locator(`${TOP} button[data-bs-toggle="dropdown"]`);
        assert(await menus.count() > 1, 'Real catalogue must exercise multiple menu groups');
        for (const menu of await menus.all()) {
            await menu.click();
            assert.equal(await menu.getAttribute('aria-expanded'), 'true');
            const links = page.locator(`${TOP} .dropdown-menu.show a`);
            assert(await links.count() > 0);
            const placement = await menu.evaluate(toggle => {
                const item = toggle.parentElement, dropdown = item.querySelector('.dropdown-menu');
                const box = dropdown.getBoundingClientRect(), trigger = toggle.getBoundingClientRect();
                const style = getComputedStyle(dropdown), next = item.nextElementSibling;
                return {itemLeft: item.getBoundingClientRect().left, left: box.left, top: box.top, bottom: box.bottom,
                    triggerBottom: trigger.bottom, nextTop: next?.getBoundingClientRect().top,
                    position: style.position, maxHeight: style.maxHeight, overflow: style.overflowY,
                    whiteSpace: getComputedStyle(dropdown.querySelector('a')).whiteSpace};
            });
            assert(Math.abs(placement.left - placement.itemLeft) <= 1,
                `Dropdown must open beneath its own menu item: ${JSON.stringify(placement)}`);
            assert.equal(placement.position, width >= 1200 ? 'absolute' : 'static');
            assert(placement.top >= placement.triggerBottom, 'Dropdown must appear below its trigger');
            assert.equal(placement.maxHeight, 'none', 'Bootstrap owns dropdown height');
            assert.equal(placement.overflow, 'visible', 'Bootstrap menus use document scrolling');
            assert.equal(placement.whiteSpace, 'nowrap', 'Retain stock Bootstrap item wrapping');
            if (width < 1200 && placement.nextTop !== undefined) {
                assert(placement.nextTop >= placement.bottom, 'Mobile dropdown must push the next group down');
            }
            const normal = await contrast(page);
            await links.first().hover();
            const hovered = await contrast(page);
            await links.first().focus();
            const focused = await contrast(page);
            topMenus.push({width, label: await menu.innerText(), placement, normal, hovered, focused});
            await capture(`top-menu-${width}-${topMenus.length}`);
            await page.keyboard.press('Escape');
            assert.equal(await menu.getAttribute('aria-expanded'), 'false');
        }
    }
    await page.setViewportSize(viewport);
    return {login: true, sameOwner: true, currentEntity: true, hiddenDescendants, disclosureRequests: requests.length - before,
        owner: data[0].id, questionURL: page.url(), exportedNodes: json.length, alignment, metadata, topMenus};
}
async function styleCases(env, add, visit) {
    const {page, ctx, browser, loaded, ready, report, capture, requests, base} = env;
    const originalViewport = page.viewportSize();
    const waitTransitions = () => page.waitForFunction(() => !document.querySelector('[data-cv-experimental-navigation="tree"] .collapsing'));
    for (const id of requiredCases('styles')) {
        // A scenario cookie cannot bypass the actual view's login or source-data gates.
        const anonymous = await makeContext(browser, loaded, report, base);
        let anonymousFixture, anonymousPath;
        try {
            await anonymous.addCookies([{name: 'navigation_scenario', value: id, url: base}]);
            const anonymousPage = await anonymous.newPage();
            const response = await anonymousPage.goto(base + ready.urls.question.update);
            assert.equal(response.status(), 200);
            anonymousFixture = await anonymousPage.locator('[data-style-fixture]').count() !== 0;
            anonymousPath = new URL(anonymousPage.url()).pathname;
            assert.equal(response.headers()['x-navigation-fixture'], undefined);
        } finally {await anonymous.close();}
        await page.setViewportSize({width: 1280, height: 900});
        const response = await visit(id);
        assert.equal(await page.locator('[data-style-fixture]').count(), 1);
        const order = await page.evaluate(() => {
            const sheets = [...document.querySelectorAll('link[rel="stylesheet"], style')];
            const theme = document.getElementById('earlier-theme');
            return {
                stylesheetOrder: sheets.flatMap(node => node === theme ? ['theme']
                    : node.href?.includes('bootstrap.min.css') ? ['bootstrap']
                    : node.href?.includes('crud_views_experimental/navigation/navigation.css') ? ['stock'] : []),
                ordinaryPriority: [...theme.sheet.cssRules].every(rule => [...rule.style].every(name => !rule.style.getPropertyPriority(name))),
                ordinarySelectors: [...theme.sheet.cssRules].every(rule => /^\.[\w-]+$/.test(rule.selectorText)),
                demoStyles: sheets.some(node => node.href?.includes('/navigation_demo/')),
            };
        });
        const facts = {login: true, session: (await ctx.cookies()).some(cookie => cookie.name === 'sessionid'),
            anonymousFixture, anonymousPath, fixture: response.headers()['x-navigation-fixture'], ...order, measurements: []};
        // Store observations before assertions, including the failing old-CSS measurements.
        (report.styleObservations ??= {})[id] = facts;
        const button = page.locator(`${TREE} [data-cv-experimental-node="ordinary-group"] > button`);
        let tabPresses = 0;
        do {await page.keyboard.press('Tab'); tabPresses++;}
        while (!await button.evaluate(node => node === document.activeElement) && tabPresses < 30);
        const focus = await button.evaluate(node => {
            const style = getComputedStyle(node);
            return {width: style.outlineWidth, style: style.outlineStyle, color: style.outlineColor, offset: style.outlineOffset};
        });
        const panelId = await button.getAttribute('aria-controls'), panel = page.locator(`[id="${panelId}"]`);
        const state = async key => ({key, expanded: await button.getAttribute('aria-expanded'), visible: await panel.isVisible()});
        const keyboard = {tabPresses, activeElement: await button.evaluate(node => node === document.activeElement), focus,
            states: [await state('initial')]};
        const before = requests.length;
        for (const key of ['Space', 'Enter']) {
            await page.keyboard.press(key); await waitTransitions(); keyboard.states.push(await state(key));
        }
        keyboard.disclosureRequests = requests.length - before;
        facts.keyboard = keyboard;
        for (const toggle of await page.locator(`${TREE} ${TOGGLE}`).all()) {
            if (await toggle.getAttribute('aria-expanded') === 'false') {await toggle.click(); await waitTransitions();}
        }
        for (const width of [1280, 320]) {
            await page.setViewportSize({width, height: 900});
            const measured = await page.locator(TREE).evaluate(tree => {
                const row = id => tree.querySelector(`[data-cv-experimental-node="${id}"]`);
                const label = id => row(id).querySelector(':scope > a, :scope > span');
                const typography = element => {
                    const s = getComputedStyle(element);
                    return {fontSize: s.fontSize, fontWeight: s.fontWeight, lineHeight: s.lineHeight};
                };
                const styledRow = element => {
                    const s = getComputedStyle(element), box = element.getBoundingClientRect();
                    return {...typography(element), padding: s.padding, minBlockSize: s.minBlockSize,
                        decoration: s.textDecorationLine, labelEdge: box.left + parseFloat(s.paddingInlineStart)};
                };
                const button = row('ordinary-group').querySelector('button'), toggle = getComputedStyle(button);
                const box = button.getBoundingClientRect(), grid = getComputedStyle(row('ordinary-group'));
                const long = label('long-link'), longStyle = getComputedStyle(long);
                return {viewport: innerWidth, rootFontSize: getComputedStyle(document.documentElement).fontSize,
                    wrapper: typography(tree), group: styledRow(label('ordinary-group')), link: styledRow(label('ordinary-link')),
                    ancestor: {...styledRow(label('current-group')), sectionText: label('current-group').querySelector('.visually-hidden')?.textContent.trim()},
                    toggle: {padding: toggle.padding, minInlineSize: toggle.minInlineSize, minBlockSize: toggle.minBlockSize,
                        width: box.width, height: box.height},
                    listMarginBottom: getComputedStyle(tree.querySelector(':scope > ul')).marginBottom,
                    panelIndent: getComputedStyle(row('ordinary-group').querySelector(':scope > ul')).marginInlineStart,
                    grid: {gutter: parseFloat(grid.gridTemplateColumns), gap: grid.columnGap, align: grid.alignItems, display: grid.display},
                    pageWidth: document.documentElement.scrollWidth,
                    longLabel: {height: long.getBoundingClientRect().height, lineHeight: longStyle.lineHeight,
                        clientWidth: long.clientWidth, scrollWidth: long.scrollWidth, whiteSpace: longStyle.whiteSpace, overflowWrap: longStyle.overflowWrap},
                    unsafeElements: tree.querySelectorAll('img, script').length};
            });
            measured.alignment = await treeAlignment(page);
            facts.measurements.push(measured);
            await page.evaluate(() => scrollTo(0, 0));
            await capture(`${id}-${width}`);
        }
        validateStyleFacts(id, facts);
        add(id, facts);
    }
    validateStyleAcceptance(report);
    await page.setViewportSize(originalViewport);
    await ctx.addCookies([{name: 'navigation_scenario', value: 'stock', url: base}]);
}
async function runCases(env, selection) {
    const {page, ctx, ready, report, capture, requests, base} = env;
    const add = (id, facts) => {
        const criteria = Object.fromEntries(Object.entries(uiMappings()).filter(([, ids]) => ids.includes(id))
            .map(([criterion]) => [criterion, Object.keys(facts)]));
        report.cases.push({id, facts, criteria, passed: true});
    };
    async function visit(scenario = 'stock', url = ready.urls.question.update) {
        await ctx.addCookies([{name: 'navigation_scenario', value: scenario, url: base}]);
        const response = await page.goto(base + url);
        assert.equal(response.status(), 200);
        return response;
    }
    if (selection === 'styles') {
        await login(page, base);
        await styleCases(env, add, visit);
        return;
    }
    add('smoke', await smoke(env));
    if (selection === 'smoke') return;
    report.ui = uiMappings();
    await styleCases(env, add, visit);
    const treeData = () => page.locator('#navigation-demo-questionnaire-data').evaluate(node => JSON.parse(node.textContent));
    const flatten = nodes => nodes.flatMap(node => [node, ...flatten(node.children)]);
    async function waitTransitions() {await page.waitForFunction(() => !document.querySelector('[data-cv-experimental-navigation="tree"] .collapsing'));}
    async function initialState() {
        const state = await page.locator(TREE).evaluate(tree => ({
            transitioning: tree.querySelectorAll('.collapsing').length,
            panels: [...tree.querySelectorAll('[data-cv-experimental-panel]')].map(panel => ({id: panel.id,
                expected: panel.dataset.cvExperimentalInitialOpen === 'true', actual: panel.classList.contains('show')})),
            ids: [...document.querySelectorAll('[id]')].map(node => node.id),
        }));
        assert.equal(state.transitioning, 0);
        assert(state.panels.length > 1 && state.panels.every(panel => panel.actual === panel.expected));
        assert.equal(new Set(state.ids).size, state.ids.length, 'Duplicate IDs across main and tree');
        return state;
    }
    await visit();
    const actions = [];
    for (const entity of ['owner', 'page', 'question']) {
        for (const action of ['detail', 'update', 'review']) {
            await visit('stock', ready.urls[entity][action]);
            const data = await treeData(), nodes = flatten(data), active = nodes.filter(node => node.active);
            const id = `${entity === 'owner' ? 'questionnaire' : entity}-answer:${ready.ids[entity]}`;
            assert.equal(data[0].id, `questionnaire-answer:${ready.ids.owner}`);
            assert.deepEqual(active.map(node => node.id), [id]);
            const link = page.locator(`${TREE} [data-cv-experimental-node="${id}"] > a`);
            const exact = new URL(await link.getAttribute('href'), base).pathname === new URL(page.url()).pathname;
            assert.equal(await link.getAttribute('aria-current'), exact ? 'page' : 'true');
            assert.equal(await page.locator(`${TOP} a[href="${ready.urls.entry}"]`).getAttribute('aria-current'), null);
            assert.match(await page.locator(`${TOP} a[href="${ready.urls.entry}"]`).textContent(), /Current section/);
            assert(await page.locator('h1').count());
            assert.equal(await page.locator('.navigation-demo-owner .cv-navbar-identity').textContent(), data[0].label);
            assert.deepEqual(await page.locator('.navigation-demo-owner nav a').evaluateAll(links => links.map(a => a.getAttribute('href'))),
                ['detail', 'preview', 'workflow', 'history'].map(key => ready.urls.owner[key]));
            const layout = await page.evaluate(() => {
                const bounds = selector => {
                    const r = document.querySelector(selector).getBoundingClientRect();
                    return {x: r.x, y: r.y, right: r.right, bottom: r.bottom, width: r.width};
                };
                return {header: bounds('.navigation-demo-owner'), tree: bounds('.navigation-demo-sidebar'), content: bounds('.navigation-demo-content')};
            });
            assert(layout.header.bottom <= layout.tree.y && layout.header.bottom <= layout.content.y);
            assert(layout.tree.right < layout.content.x && Math.abs(layout.tree.y - layout.content.y) < 1);
            assert(layout.header.width > layout.tree.width + layout.content.width);
            const state = await initialState();
            actions.push({entity, action, current: exact ? 'page' : 'true', open: state.panels.filter(item => item.actual).length,
                layout, contrast: await contrast(page), metadata: await metadataPresentation(page)});
        }
    }
    await visit('stock', ready.urls.question.update);
    await capture('layout-a-desktop');
    await page.setViewportSize({width: 375, height: 900});
    await visit('stock', ready.urls.question.update);
    const paneToggle = page.locator('[data-navigation-demo-toggle]');
    assert.equal(await page.locator(TREE).isVisible(), false);
    assert(await page.locator('.navigation-demo-owner').isVisible());
    await capture('layout-a-mobile');
    await paneToggle.click();
    await page.locator('#navigation-demo-sidebar.show').waitFor();
    assert(await page.locator(TREE).isVisible());
    await capture('layout-a-mobile-tree');
    await Promise.all([
        page.waitForNavigation({waitUntil: 'load'}),
        page.locator(`${TREE} a[href="${ready.urls.question.update}"]`).click(),
    ]);
    assert.equal(await page.locator(TREE).isVisible(), false);
    assert.equal(await page.locator('.navigation-demo-owner .cv-navbar-identity').textContent(), (await treeData())[0].label);
    assert(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
    await page.setViewportSize({width: 1280, height: 900});
    assert(await page.locator(TREE).isVisible(), 'A collapsed phone pane must reappear on desktop');
    add('actions', {actions, sameOwner: true, sectionDistinct: true, mobile: {toggle: true, closeAfterNavigation: true, reflow: true, desktopRestored: true}});
    await acceptanceCases(env, add, visit);

    async function keyboard(scenario) {
        await visit(scenario);
        const initial = await initialState(), before = requests.length;
        const closed = page.locator(`${TREE} ${TOGGLE}[aria-expanded="false"]`).first();
        const control = await closed.getAttribute('aria-controls');
        await closed.click(); // First real Bootstrap opening click.
        await waitTransitions();
        assert(await page.locator(`[id="${control}"].show`).count());
        const rootButton = page.locator(`${TREE} ${TOGGLE}`).first();
        await rootButton.click(); // First real Bootstrap closing click for the root.
        await waitTransitions();
        assert.equal(await rootButton.getAttribute('aria-expanded'), 'false');
        await rootButton.press('Enter');
        await waitTransitions();
        assert.equal(await rootButton.getAttribute('aria-expanded'), 'true');
        await rootButton.press('Space');
        await waitTransitions();
        assert.equal(await rootButton.getAttribute('aria-expanded'), 'false');
        const rootId = await rootButton.getAttribute('aria-controls');
        // Native Tab/Shift+Tab skip the hidden descendants and return in DOM order.
        await rootButton.press('Tab');
        assert.equal(await page.evaluate(id => document.getElementById(id).contains(document.activeElement), rootId), false);
        await page.keyboard.press('Tab');
        assert.equal(await page.evaluate(id => document.getElementById(id).contains(document.activeElement), rootId), false);
        await page.keyboard.press('Shift+Tab');
        await page.keyboard.press('Shift+Tab');
        assert(await rootButton.evaluate(button => button === document.activeElement));
        const focus = await rootButton.evaluate(button => {
            const style = getComputedStyle(button); return {width: style.outlineWidth, style: style.outlineStyle, color: style.outlineColor};
        });
        assert(parseFloat(focus.width) >= 2 && focus.style !== 'none');
        const refused = await rootButton.evaluate(button => {
            button.click();
            const panel = document.getElementById(button.getAttribute('aria-controls'));
            const first = [button.getAttribute('aria-expanded'), button.getAttribute('aria-label')];
            const transitioning = panel.classList.contains('collapsing');
            button.click();
            return {first, second: [button.getAttribute('aria-expanded'), button.getAttribute('aria-label')], transitioning};
        });
        assert(refused.transitioning, 'Real Bootstrap transition was not exercised');
        assert.deepEqual(refused.first, refused.second);
        await waitTransitions();
        await rootButton.click(); await waitTransitions();
        assert.equal(await rootButton.getAttribute('aria-expanded'), 'false');
        await rootButton.press('Space'); await waitTransitions();
        const focusedChild = page.locator(`[id="${rootId}"] a`).first();
        await focusedChild.focus();
        await rootButton.evaluate(button => button.click());
        assert(await rootButton.evaluate(button => button === document.activeElement));
        await waitTransitions();
        const beforeInit = await rootButton.getAttribute('aria-expanded');
        await page.evaluate(() => {cv.experimentalNavigation.init(); cv.experimentalNavigation.init();});
        assert.equal(await rootButton.getAttribute('aria-expanded'), beforeInit);
        await rootButton.press('Enter'); await waitTransitions();
        assert.equal(await rootButton.getAttribute('aria-expanded'), 'true', 'Repeated init installed duplicate handlers');
        assert.equal(requests.length - before, 0);
        if (scenario === 'prefix') {
            assert.equal(await page.locator('#cv-config').getAttribute('data-js-namespace'), 'bootstrap');
            assert(await page.locator(`${TOP} [data-theme-toggle="dropdown"]`).count());
        } else {
            const dropdown = page.locator(`${TOP} button`).first();
            await dropdown.focus(); await dropdown.press('Enter');
            assert.equal(await dropdown.getAttribute('aria-expanded'), 'true');
            await dropdown.press('ArrowDown');
            assert(await page.evaluate(() => document.activeElement.matches('.dropdown-menu a')));
            await page.keyboard.press('Escape');
            assert.equal(await dropdown.getAttribute('aria-expanded'), 'false');
            assert(await dropdown.evaluate(button => button === document.activeElement));
        }
        await rootButton.focus();
        await capture(scenario === 'prefix' ? 'prefix' : 'keyboard');
        return {initial, firstClicks: true, enterSpace: true, tabOrder: true, focus, refused, focusReturn: true,
            repeatedInit: true, disclosureRequests: requests.length - before, dropdownEscape: scenario !== 'prefix'};
    }
    add('keyboard', await keyboard('stock'));
    add('prefix', await keyboard('prefix'));

    await visit('deep', ready.urls.owner.detail);
    let data = await treeData(), flat = flatten(data);
    const hrefs = await page.locator(`${TOP} a`).evaluateAll(nodes => nodes.map(node => node.getAttribute('href')));
    assert.deepEqual(hrefs, flat.filter(node => node.url).map(node => node.url));
    assert.equal(flat.length, 36);
    assert.equal(await page.locator(`${TOP} .dropdown-menu .dropdown-menu`).count(), 0);
    assert.equal(await page.locator(`${TOP} button`).count(), 1);
    assert.equal(await page.locator(`${TOP} [data-cv-experimental-node="group-5"] > a`).count(), 1);
    assert.equal(data[0].children[0].children[0].children[0].children[0].children[0].children.length, 30);
    assert.equal(await page.locator(`${TREE} img, ${TOP} img`).count(), 0);
    assert.match(await page.locator(`${TREE} a`).first().textContent(), /<img src=x onerror=alert\(1\)>/);
    const beforeExport = JSON.stringify(data);
    await page.locator(`${TOP} button`).first().click();
    assert.equal(JSON.stringify(await treeData()), beforeExport);
    const stockSizing = await page.locator(`${TOP} .dropdown-menu`).evaluate(menu => ({
        maxHeight: getComputedStyle(menu).maxHeight, overflow: getComputedStyle(menu).overflowY,
        whiteSpace: getComputedStyle(menu.querySelector('a')).whiteSpace,
    }));
    assert.deepEqual(stockSizing, {maxHeight: 'none', overflow: 'visible', whiteSpace: 'nowrap'});
    add('deep-projection', {retainedLinks: hrefs.length, exportDepth: 7, oneDropdown: true, escaped: true,
        unchangedExport: true, stockSizing});

    for (const [id, width, zoom] of [['layout-1280', 1280, 1], ['layout-320', 320, 1], ['layout-reflow', 640, 2]]) {
        await page.setViewportSize({width, height: 900});
        await ctx.addCookies([{name: 'django_language', value: 'de', url: base}]);
        // Stress the tree while retaining the example's ordinary Bootstrap navbar.
        await visit('deep-tree', ready.urls.owner.detail);
        if (zoom === 2) await page.evaluate(() => {document.documentElement.style.fontSize = '200%';});
        if (width < 992) {
            const toggle = page.locator('[data-navigation-demo-toggle]');
            assert.equal(await toggle.getAttribute('aria-expanded'), 'false');
            assert.equal(await page.locator(TREE).isVisible(), false);
            await toggle.click();
            await page.locator('#navigation-demo-sidebar.show').waitFor();
            assert.equal(await toggle.getAttribute('aria-expanded'), 'true');
        }
        if (width < 1200) {await page.locator('.navbar-toggler').click(); await page.locator('#navbarCollapse.show').waitFor();}
        await page.locator(`${TOP} button`).first().click();
        // Open every already-rendered branch through the real enhancer.
        for (let i = 0; i < await page.locator(`${TREE} ${TOGGLE}`).count(); i++) {
            const toggle = page.locator(`${TREE} ${TOGGLE}`).nth(i);
            if (await toggle.getAttribute('aria-expanded') === 'false') {await toggle.click(); await waitTransitions();}
        }
        const facts = await page.evaluate(({TREE, TOP, TOGGLE, PANEL}) => {
            const tree = document.querySelector(TREE), top = document.querySelector(TOP), menu = top.querySelector('.dropdown-menu');
            const bounds = menu.getBoundingClientRect();
            const controls = [...tree.querySelectorAll(TOGGLE)].map(button => {
                const rect = button.getBoundingClientRect(), labels = JSON.parse(button.dataset.cvExperimentalToggle);
                const style = getComputedStyle(button), glyph = button.querySelector('span').getBoundingClientRect();
                return {width: rect.width, height: rect.height, glyphWidth: glyph.width, glyphHeight: glyph.height,
                    border: style.borderTopWidth, background: style.backgroundColor, name: button.getAttribute('aria-label'),
                    expected: labels[button.getAttribute('aria-expanded') === 'true' ? 'collapse' : 'expand'],
                    targets: tree.querySelectorAll(`[id="${button.getAttribute('aria-controls')}"]`).length};
            });
            const links = [...tree.querySelectorAll('a')].map(link => {
                const style = getComputedStyle(link); return {text: link.textContent, overflow: style.textOverflow,
                    scroll: link.scrollWidth, client: link.clientWidth, hidden: style.visibility === 'hidden'};
            });
            return {viewport: innerWidth, pageWidth: document.documentElement.scrollWidth, menu: {
                left: bounds.left, right: bounds.right, width: bounds.width, height: bounds.height,
                scroll: menu.scrollHeight, client: menu.clientHeight, overflow: getComputedStyle(menu).overflowY},
                tree: {height: tree.getBoundingClientRect().height, overflow: getComputedStyle(tree).overflowY,
                    indents: [...tree.querySelectorAll(PANEL)].map(panel => parseFloat(getComputedStyle(panel).marginInlineStart))},
                controls, links, language: document.documentElement.lang, fontSize: getComputedStyle(document.documentElement).fontSize,
                metadata: [...tree.querySelectorAll('.small')].map(el => el.textContent),
                scrollX,
                internalOverflow: [...document.querySelectorAll('body *')].filter(el => el.clientWidth && el.scrollWidth > el.clientWidth + 1 && getComputedStyle(el).overflowX === 'visible')
                    .slice(0, 20).map(el => ({tag: el.tagName, class: el.className, scroll: el.scrollWidth, client: el.clientWidth, text: el.textContent.slice(0, 50)})),
                overflowing: [...document.querySelectorAll('body *')].filter(el => {
                    const rect = el.getBoundingClientRect(); return rect.width && rect.right + scrollX > innerWidth + 1;
                }).slice(0, 20).map(el => ({tag: el.tagName, class: el.className,
                    width: el.getBoundingClientRect().width, right: el.getBoundingClientRect().right + scrollX,
                    text: el.textContent.slice(0, 60)}))};
        }, {TREE, TOP, TOGGLE, PANEL});
        (report.layoutObservations ??= {})[id] = facts;
        facts.alignment = await treeAlignment(page);
        facts.metadataPresentation = await metadataPresentation(page);
        assert(facts.pageWidth <= facts.viewport + 1, `${id}: page overflow ${facts.pageWidth}/${facts.viewport}`);
        assert(facts.menu.left >= -1 && facts.menu.right <= facts.viewport + 1 && facts.menu.overflow === 'visible');
        assert(facts.tree.height > 900 && facts.tree.overflow === 'visible', 'Tree must use document scrolling');
        if (width === 320) assert(facts.tree.indents.slice(3).every(value => value === 0));
        assert(facts.controls.every(item => item.width >= 40 && item.height >= 40 && item.name === item.expected && item.targets === 1));
        assert(facts.controls.every(item => item.border === '0px' && item.glyphWidth <= 12 * zoom && item.glyphHeight <= 12 * zoom), 'Small unboxed disclosure glyphs');
        assert(facts.controls.every(item => /zuklappen$/.test(item.name)), 'Localized disclosure missing');
        assert(facts.links.every(link => link.text.length > 20 && link.overflow !== 'ellipsis' && !link.hidden && link.scroll <= link.client + 1));
        assert(facts.metadata.some(text => text.includes('<img src=x')));
        assert.equal(facts.language, 'de');
        facts.reflow = zoom === 2 ? '200% root text size (32px) at a 640 CSS-pixel viewport, effective half of 1280px; deviceScaleFactor unchanged' : '100% text';
        facts.contrast = await contrast(page);
        await page.evaluate(() => scrollTo({top: 0, left: 0, behavior: 'instant'}));
        await capture(id);
        await page.locator(TREE).evaluate(tree => tree.scrollIntoView({behavior: 'instant', block: 'start'}));
        await capture(id + '-tree');
        add(id, facts);
    }
    await page.setViewportSize({width: 1280, height: 900});
    await ctx.addCookies([{name: 'django_language', value: 'en', url: base}]);
    for (const scenario of ['empty', 'one', 'no-match']) {
        await visit(scenario, ready.urls.owner.detail);
        data = await treeData();
        assert.equal(await page.locator(TREE).count(), scenario === 'empty' ? 0 : 1);
        assert.equal(await page.locator(TOP).count(), scenario === 'empty' ? 0 : 1);
        assert.equal(data.length, scenario === 'empty' ? 0 : 1);
        assert.equal(await page.locator(`${TREE} button, ${TOP} button, ${TREE} i, ${TOP} i`).count(), 0);
        if (scenario === 'no-match') assert.equal(await page.locator('[data-cv-experimental-navigation] [aria-current]').count(), 0);
        add(scenario, {nodes: data.length, wrappers: scenario === 'empty' ? 0 : 2, toggles: 0, optionalIcons: 0, labels: data.map(node => node.label)});
    }
    await visit('stock', ready.urls.emptyOwner.detail);
    assert.equal(await page.locator(`${TREE} a`).count(), 1);
    assert.equal(await page.locator(`${TREE} button`).count(), 0);
    assert(await page.locator('main p').filter({hasText: 'This questionnaire has no pages yet.'}).count());
    add('empty-owner', {leaf: true, toggles: 0, explanation: true});

    await visit('equal-pk', ready.urls.question.review);
    data = flatten(await treeData());
    for (const id of ['equal-other-scope', 'equal-other-viewset', 'literal-prefix']) {
        const node = data.find(node => node.id === id); assert(!node.active && !node.current_page && !node.active_ancestor);
    }
    assert(data.find(node => node.id === 'collection').active_ancestor);
    assert(data.find(node => node.id === 'exact-named').current_page);
    add('equal-pk', {distinctScope: true, distinctViewSet: true, collectionSection: true, exactNamed: true, literalPrefixInactive: true});

    for (const scenario of ['theme', 'overrides']) {
        await visit(scenario);
        assert.equal(await page.locator('[data-browser-structure]').count(), 1);
        assert.equal(await page.locator('[data-browser-top]').count(), 1);
        assert.equal(await page.locator(`${TREE}.browser-${scenario === 'theme' ? 'theme' : 'project'}-wrapper`).count(), 1);
        assert.equal(await page.locator(`${TREE} [data-browser-content]`).count(), 7);
        assert(await page.locator(`${TOP} [data-browser-content]`).count() > 20);
        add(scenario, {treeStructure: true, topStructure: true, treeContent: 7, topContent: true,
            classLayer: scenario === 'theme' ? 'theme replaces default' : 'project replaces theme'});
    }

    await visit();
    await page.emulateMedia({reducedMotion: 'reduce'});
    const reduced = await page.locator(`${TREE} ${TOGGLE}`).first().evaluate(button => {
        button.click(); const panel = document.getElementById(button.getAttribute('aria-controls'));
        return {duration: getComputedStyle(panel).transitionDuration, media: matchMedia('(prefers-reduced-motion: reduce)').matches};
    });
    assert(reduced.media && reduced.duration.split(',').every(value => parseFloat(value) === 0));
    await waitTransitions();
    add('reduced-motion', reduced);
    await page.emulateMedia({reducedMotion: 'no-preference'});

    const cdp = await ctx.newCDPSession(page);
    for (const scenario of ['no-js', 'missing-adapter', 'failed-adapter']) {
        if (scenario === 'no-js') await cdp.send('Emulation.setScriptExecutionDisabled', {value: true});
        await visit(scenario);
        if (scenario === 'failed-adapter') {
            env.expectedError = 'injected-adapter';
            await page.evaluate(() => {cv.adapters.collapse.toggle = () => {throw new Error('injected-adapter');};});
            await page.locator(`${TREE} ${TOGGLE}`).first().click();
        }
        const facts = await page.locator(TREE).evaluate(tree => ({
            visibleLinks: [...tree.querySelectorAll('a')].filter(a => a.getClientRects().length > 0).length,
            links: tree.querySelectorAll('a').length,
            hiddenControls: [...tree.querySelectorAll('button')].every(button => button.hidden),
            visiblePanels: [...tree.querySelectorAll('[data-cv-experimental-panel]')].every(panel => getComputedStyle(panel).display !== 'none'),
        }));
        assert.equal(facts.visibleLinks, 7); assert.equal(facts.links, 7);
        assert(facts.hiddenControls && facts.visiblePanels);
        facts.alignment = await treeAlignment(page);
        facts.metadata = await metadataPresentation(page);
        if (scenario === 'no-js') await cdp.send('Emulation.setScriptExecutionDisabled', {value: false});
        await capture(scenario);
        add(scenario, facts);
        env.expectedError = null;
    }

    for (const scenario of ['entry', 'empty-entry']) {
        const receipts = [];
        for (const reflow of [false, true]) {
            await page.setViewportSize({width: reflow ? 640 : 320, height: 900});
            await ctx.addCookies([{name: 'django_language', value: 'de', url: base}]);
            await visit(scenario === 'entry' ? 'stock' : 'empty-entry', ready.urls.entry);
            if (reflow) await page.evaluate(() => {document.documentElement.style.fontSize = '200%';});
            const link = scenario === 'entry' ? page.locator('main table tbody tr td:nth-child(2) a').first()
                : page.getByRole('link', {name: 'Startseite der Beispiele', exact: true});
            assert(await link.isVisible());
            const dims = await page.evaluate(() => ({viewport: innerWidth, width: document.documentElement.scrollWidth}));
            assert(dims.width <= dims.viewport + 1);
            const before = requests.length;
            await link.evaluate(node => node.scrollIntoView({behavior: 'instant', block: 'center'}));
            await capture(scenario + (reflow ? '-reflow' : ''));
            await link.click();
            await page.waitForURL(base + (scenario === 'entry' ? ready.urls.owner.detail : '/'));
            const observed = requests.slice(before);
            assert(observed.some(item => item.type === 'document'));
            assert(!observed.some(item => ['fetch', 'xhr'].includes(item.type)));
            receipts.push({reflow, ...dims, ordinaryNavigation: true});
        }
        add(scenario, {receipts, translated: true, reachable: true});
    }
    await page.setViewportSize({width: 1280, height: 900});
    await ctx.addCookies([{name: 'django_language', value: 'en', url: base}, {name: 'navigation_scenario', value: 'stock', url: base}]);
    // Login again through the real form as the seeded nonsuperuser for denial semantics.
    await login(page, base, 'alice');
    for (const scenario of ['denied-group', 'denied-prune']) {
        await visit(scenario, ready.urls.owner.detail);
        data = await treeData();
        assert(!JSON.stringify(data).includes(ready.urls.owner.update));
        assert.equal(await page.locator('[data-cv-experimental-node="denied-leaf"]').count(), 0);
        if (scenario === 'denied-group') {
            assert.equal(data[0].url, null); assert.equal(data[0].children.length, 1);
            assert.equal(await page.locator(`${TREE} [data-cv-experimental-node="denied-parent"] > a`).count(), 0);
            assert.equal(await page.locator(`${TREE} a`).count(), 1);
        } else {assert.deepEqual(data, []); assert.equal(await page.locator(`${TREE}, ${TOP}`).count(), 0);}
        add(scenario, {retained: flatten(data).length, deniedURLAbsent: true, grouping: scenario === 'denied-group'});
    }
    const errorStatuses = [];
    for (const scenario of ['provider-error', 'configuration-error', 'reversal-error']) {
        await ctx.addCookies([{name: 'navigation_scenario', value: scenario, url: base}]);
        env.expectedError = 'http-500';
        const response = await page.goto(base + ready.urls.owner.detail);
        assert.equal(response.status(), 500);
        assert.equal(await page.locator(`${TREE}, ${TOP}`).count(), 0);
        errorStatuses.push({scenario, status: response.status()});
        env.expectedError = null;
    }
    add('errors', {errorStatuses, neverEmptySuccess: true});
    await ctx.addCookies([{name: 'navigation_scenario', value: 'stock', url: base}]);
    await login(page, base, 'ungranted');
    env.expectedError = 'http-403';
    assert.equal((await page.goto(base + ready.urls.owner.detail)).status(), 403);
    env.expectedError = null;
    await login(page, base);
    env.expectedError = 'http-404';
    assert.equal((await page.goto(base + ready.urls.owner.detail.replace('/101/', '/999999/'))).status(), 404);
    env.expectedError = null;
    await page.goBack(); await page.reload();
    await ctx.clearCookies();
    const anonymous = await page.goto(base + ready.urls.owner.detail);
    assert.equal(anonymous.status(), 200); assert.equal(new URL(page.url()).pathname, '/login/');
    assert(new URL(page.url()).searchParams.has('next'));
    add('destinations', {denied: 403, missing: 404, anonymousLogin: true, backReload: true});
}
async function acceptanceCases(env, add, visit) {
    const {page, ready, capture, requests, base} = env;
    const ownerKeys = ['detail', 'preview', 'workflow', 'history'];
    const ownerHrefs = ownerKeys.map(key => ready.urls.owner[key]);
    const nav = async () => ({ownerHrefs: await page.locator('.navigation-demo-owner nav a').evaluateAll(nodes => nodes.map(a => a.getAttribute('href'))),
        expectedOwnerHrefs: ownerHrefs, ownerActive: await page.locator('.navigation-demo-owner nav .active').count()});
    const opener = url => page.locator(`.navigation-demo-content .card-header a[data-cv-modal="true"][href="${url}"]`);
    const faq = 'Can I finish this later? Your saved answers remain available in Preview. If you are currently editing an answer, close Help and save before leaving. Where can I see all my answers together? Open Preview on the questionnaire to read your saved answers together, including questions you have not answered yet.';
    const faqText = () => page.locator('#cv-modal .navigation-demo-help').evaluate(node => node.textContent.replace(/\s+/g, ' ').trim());
    async function openHelp(url) {
        await opener(url).click();
        await page.locator('#cv-modal.show').waitFor({state: 'visible'});
        await page.waitForFunction(() => document.getElementById('cv-modal').contains(document.activeElement));
        return {url: await page.locator('#cv-modal').getAttribute('data-cv-url'), expectedURL: url,
            heading: (await page.locator('#cv-modal .modal-title').innerText()).trim(), faq: await faqText(), expectedFAQ: faq};
    }
    async function closeHelp(url, method = 'button') {
        // Register before dismissal. The adapter restores focus on completed hide.
        await page.evaluate(() => {
            window.navigationHelpHidden = false;
            document.getElementById('cv-modal').addEventListener('hidden.bs.modal', () => {window.navigationHelpHidden = true;}, {once: true});
        });
        if (method === 'Escape') await page.keyboard.press('Escape');
        else await page.locator('#cv-modal [data-cv-modal-dismiss]').first().click();
        await page.waitForFunction(() => window.navigationHelpHidden && getComputedStyle(document.getElementById('cv-modal')).display === 'none');
        await page.waitForFunction(url => document.activeElement?.matches(`[data-cv-modal="true"][href="${url}"]`), url);
        return {hidden: await page.locator('#cv-modal').isHidden(), focusReturned: await opener(url).evaluate(node => node === document.activeElement)};
    }
    await visit();
    const states = [];
    for (const width of [1280, 375]) {
        await page.setViewportSize({width, height: 900});
        if (width < 1200) {await page.locator('.navbar-toggler').click(); await page.locator('#navbarCollapse.show').waitFor();}
        const toggle = page.locator(`${TOP} button`).filter({hasText: 'Experimental'});
        const closed = await toggle.evaluate(node => ({active: node.classList.contains('active'), color: getComputedStyle(node).color,
            expectedColor: getComputedStyle(node.closest('.navbar')).getPropertyValue('--bs-navbar-active-color').trim(),
            decoration: getComputedStyle(node).textDecorationLine, sectionText: node.querySelector('.visually-hidden').textContent.trim(),
            current: node.getAttribute('aria-current'), expanded: node.getAttribute('aria-expanded')}));
        // Normalize Bootstrap's CSS token through the browser's own color parser.
        closed.expectedColor = await page.evaluate(color => {const node = document.createElement('span'); node.style.color = color;
            document.body.append(node); const resolved = getComputedStyle(node).color; node.remove(); return resolved;}, closed.expectedColor);
        await capture(width === 1280 ? 'menu-section-active' : 'menu-section-mobile');
        await toggle.click();
        const entries = await page.locator(`${TOP} .dropdown-menu.show .active`).evaluateAll(nodes => nodes.map(node => ({
            active: node.classList.contains('active'), decoration: getComputedStyle(node).textDecorationLine,
            current: node.getAttribute('aria-current'), color: getComputedStyle(node).color, background: getComputedStyle(node).backgroundColor,
        })));
        const colors = await contrast(page);
        for (const entry of entries) entry.ratio = Math.min(...colors.map(item => item.ratio));
        states.push({width, closed, open: {expanded: await toggle.getAttribute('aria-expanded'), entries}});
        await capture(width === 1280 ? 'menu-section-open' : 'menu-section-mobile-open');
        await page.keyboard.press('Escape');
    }
    const menuFacts = {...await nav(), states,
        treeCurrent: await page.locator(`${TREE} [data-cv-experimental-node="question-answer:${ready.ids.question}"] > a`).getAttribute('aria-current')};
    await page.setViewportSize({width: 1280, height: 900});
    await visit('section-group');
    await page.locator(`${TOP} button`).click();
    menuFacts.groups = await page.locator(`${TOP} .dropdown-header.active`).evaluateAll(nodes => nodes.map(node => {
        const clone = node.cloneNode(true); clone.classList.remove('active'); node.parentElement.append(clone);
        const expectedColor = getComputedStyle(clone).color; clone.remove();
        return {active: node.classList.contains('active'), color: getComputedStyle(node).color, expectedColor,
            decoration: getComputedStyle(node).textDecorationLine, current: node.getAttribute('aria-current')};
    }));
    const groupContrast = await contrast(page);
    for (const group of menuFacts.groups) group.ratio = Math.min(...groupContrast.map(item => item.ratio));
    await capture('menu-section-groups');
    add('menu-section-active', menuFacts);
    await visit();
    const sections = [];
    for (const key of ownerKeys) {
        const expectedOwner = await page.locator('.navigation-demo-owner .cv-navbar-identity').textContent();
        await page.locator(`.navigation-demo-owner nav a[href="${ready.urls.owner[key]}"]`).click();
        await page.waitForURL(base + ready.urls.owner[key]);
        const text = await page.locator('.navigation-demo-content > .card-body').innerText();
        sections.push({key, url: new URL(page.url()).pathname, expectedURL: ready.urls.owner[key],
            activeHrefs: await page.locator('.navigation-demo-owner nav a.active').evaluateAll(nodes => nodes.map(node => node.getAttribute('href'))),
            owner: await page.locator('.navigation-demo-owner .cv-navbar-identity').textContent(), expectedOwner,
            heading: (await page.locator(key === 'detail' ? 'h1' : '.navigation-demo-content .card-body h2').first().innerText()).trim(),
            illustrative: /illustrative workflow|sample changes illustrate a history/.test(text)});
        if (key === 'preview') {
            const pages = await page.locator('.navigation-demo-content .card-body section').evaluateAll(nodes => nodes.map(node => ({
                title: node.querySelector('h3').textContent.trim(), questions: [...node.querySelectorAll('dt')].map(dt => ({
                    label: dt.textContent.trim(), answer: dt.nextElementSibling.textContent.trim()}))})));
            add('preview-readout', {pages, expectedPages: ready.preview}); await capture('preview-readout');
        }
    }
    const headingScale = [], priorViewport = page.viewportSize();
    for (const key of ['preview', 'workflow', 'history']) {
        for (const language of ['en', 'de']) {
            await page.context().addCookies([{name: 'django_language', value: language, url: base}]);
            for (const width of [1280, 375]) {
                await page.setViewportSize({width, height: 900});
                await visit('stock', ready.urls.owner[key]);
                await page.evaluate(() => document.fonts.ready);
                const measured = await page.evaluate(() => {
                    const headings = selector => [...document.querySelectorAll(selector)].map(node => ({
                        tag: node.tagName, fontSize: Number.parseFloat(getComputedStyle(node).fontSize),
                    }));
                    return {width: window.innerWidth, language: document.documentElement.lang,
                        panel: headings('.navigation-demo-content > .card-header h1'),
                        section: headings('.navigation-demo-content > .card-body > h2'),
                        pages: headings('.navigation-demo-content > .card-body > section h3')};
                });
                assert.equal(measured.width, width); assert.equal(measured.language, language);
                const screenshot = `heading-${key}-${language}-${width}`;
                // Bring the content into the viewport; mobile teaching copy precedes the card.
                await page.locator('.navigation-demo-content').scrollIntoViewIfNeeded();
                await capture(screenshot);
                headingScale.push({key, ...measured, screenshot});
            }
        }
    }
    await page.context().addCookies([{name: 'django_language', value: 'en', url: base}]);
    await page.setViewportSize(priorViewport);
    add('owner-sections', {sections, headingScale});
    const instances = [];
    for (const entity of ['question', 'secondQuestion', 'page']) {
        await visit('stock', ready.urls[entity].update);
        const expectedReturnURL = page.url(), result = await openHelp(ready.urls[entity].help);
        await closeHelp(ready.urls[entity].help);
        instances.push({...result, expectedHeading: ready.headings[entity], returnURL: page.url(), expectedReturnURL});
    }
    await visit('stock', ready.urls.page.help);
    const direct = {url: new URL(page.url()).pathname, expectedURL: ready.urls.page.help,
        heading: (await page.locator('h1').innerText()).trim(), expectedHeading: ready.headings.page,
        faq: await page.locator('.navigation-demo-content .navigation-demo-help').evaluate(node => node.textContent.replace(/\s+/g, ' ').trim()),
        expectedFAQ: faq, fullPage: await page.locator('html body main h1').isVisible()};
    add('help-instances', {instances, direct});
    const savedState = () => JSON.parse(cp.execFileSync(ready.runtime.pythonPath, ['-c',
        'import json,sqlite3,sys; c=sqlite3.connect("file:"+sys.argv[1]+"/db.sqlite3?mode=ro",uri=True); r=c.execute("SELECT answer,is_answered FROM navigation_demo_questionanswer WHERE id=?",(sys.argv[2],)).fetchone(); print(json.dumps({"answer":r[0],"checked":bool(r[1])}))',
        ready.database, String(ready.ids.question)], {encoding: 'utf8'}));
    const formState = async () => ({url: page.url(), answer: await page.locator('[name="answer"]').inputValue(),
        checked: await page.locator('[name="is_answered"]').isChecked()});
    const rounds = [];
    for (const [width, close] of [[1280, 'button'], [375, 'Escape']]) {
        await page.setViewportSize({width, height: 900}); await visit();
        const savedBefore = savedState(), draft = `Unsaved browser draft ${width}\nKeep this second line <&>`;
        await page.locator('[name="answer"]').fill(draft);
        await page.locator('[name="is_answered"]').setChecked(!savedBefore.checked);
        const before = await formState(), start = requests.length;
        await openHelp(ready.urls.question.help);
        await capture(width === 1280 ? 'help-draft-preservation' : 'help-draft-mobile');
        const lifecycle = await closeHelp(ready.urls.question.help, close);
        rounds.push({width, close, before, after: await formState(), expectedURL: base + ready.urls.question.update, draft,
            savedBefore, savedAfter: savedState(), helpURL: base + ready.urls.question.help, requests: requests.slice(start), ...lifecycle});
    }
    add('help-draft-preservation', {rounds});
    await page.setViewportSize({width: 1280, height: 900});
    await login(page, base, 'readonly'); await visit('stock', ready.urls.question.detail);
    const readonly = {...await nav(), editHrefs: await page.locator('.navigation-demo-content .card-header a')
        .evaluateAll(nodes => nodes.filter(node => /\/update\/$/.test(node.getAttribute('href'))).map(node => node.getAttribute('href'))),
        helpURL: await opener(ready.urls.question.help).getAttribute('href'), expectedHelpURL: ready.urls.question.help,
        helpVisible: await opener(ready.urls.question.help).isVisible(), authenticatedUser: 'readonly', sections: []};
    const helpResult = await openHelp(ready.urls.question.help); await closeHelp(ready.urls.question.help);
    readonly.helpHeading = helpResult.heading; readonly.expectedHelpHeading = ready.headings.question;
    for (const key of ownerKeys) {await visit('stock', ready.urls.owner[key]); readonly.sections.push(new URL(page.url()).pathname);}
    add('readonly-owner-navigation', readonly);
    await login(page, base); await visit();
}
async function main(argv = process.argv.slice(2)) {
    const opts = options(argv), started = Date.now();
    fs.mkdirSync(path.dirname(path.resolve(opts.output)), {recursive: true});
    const report = {status: 'running', captured: new Date().toISOString(), command: [process.execPath, __filename, ...argv],
        revision: cp.execFileSync('git', ['rev-parse', 'HEAD'], {cwd: root, encoding: 'utf8'}).trim(), sourceHashes: sourceHashes(),
        runtime: {node: process.version}, cases: [], network: [], console: [], failures: [], screenshots: [],
        humanJudgment: 'Maintainer visual/screen-reader acceptance remains separate from automated browser measurements.'};
    let server, browser, ctx;
    try {
        const python = runtime('CV_NAVIGATION_PYTHON', [path.join(root, '.nox/examples-3-12-django-6-0/bin/python')], true);
        const playwright = runtime('CV_NAVIGATION_PLAYWRIGHT', cached(path.join(os.homedir(), '.npm/_npx'), 'node_modules/playwright'));
        const chromium = runtime('CV_NAVIGATION_CHROMIUM', cached(path.join(os.homedir(), '.cache/ms-playwright'), 'chrome-linux64/chrome'), true);
        const loaded = assets(process.env.CV_NAVIGATION_ASSETS_DIR);
        report.cachedAssets = [...loaded].map(([url, {body, ...value}]) => ({url, ...value}));
        server = await startOwned(python, ['tests/browser/experimental_navigation_server.py']);
        Object.assign(report.runtime, server.ready.runtime, {playwright: require(path.join(playwright, 'package.json')).version, playwrightPath: playwright, chromiumPath: chromium});
        assert.equal(server.ready.database, server.directory);
        browser = await require(playwright).chromium.launch({executablePath: chromium, headless: true, args: ['--disable-background-networking']});
        report.runtime.chromium = browser.version();
        const base = `http://127.0.0.1:${server.ready.ready}`;
        ctx = await makeContext(browser, loaded, report, base);
        const pending = [], requests = [], page = await ctx.newPage();
        const env = {page, ctx, browser, base, ready: server.ready, report, requests, loaded, expectedError: null};
        page.on('request', request => requests.push({url: request.url(), type: request.resourceType(), method: request.method(), modal: request.headers()['x-cv-modal'] ?? null}));
        page.on('requestfailed', request => report.failures.push(`Request failed: ${request.url()} ${request.failure()?.errorText}`));
        page.on('pageerror', error => report.failures.push(`Page error: ${error.message}`));
        page.on('dialog', async dialog => {report.failures.push(`Unexpected dialog: ${dialog.message()}`); await dialog.dismiss();});
        page.on('console', message => {
            const text = message.text();
            const expected = env.expectedError && (text.includes(env.expectedError) || (env.expectedError.startsWith('http-') && text.includes(env.expectedError.slice(5))));
            report.console.push({type: message.type(), text, expected: expected ? env.expectedError : null});
            if (message.type() === 'error' && !expected) report.failures.push(text);
        });
        page.on('response', response => pending.push((async () => {
            const url = response.url(), item = {url, status: response.status(), type: response.request().resourceType(), expected: env.expectedError};
            if (loaded.has(url)) {item.sha256 = sha(await response.body()); assert.equal(item.sha256, loaded.get(url).sha256);}
            const source = experimentalAssets[new URL(url).pathname];
            if (source) {
                item.sha256 = sha(await response.body());
                assert.equal(item.sha256, sha(fs.readFileSync(path.join(root, source))));
            }
            report.network.push(item);
            assert(response.status() < 400 || item.expected === `http-${response.status()}`, `Unexpected HTTP ${response.status()}: ${url}`);
        })().catch(error => report.failures.push(error.message))));
        const capture = async id => {
            // Focused and full reports in one output directory must retain their own capture bytes.
            const relative = `screenshots/${opts.case}/${id}.png`, filename = path.resolve(path.dirname(opts.output), relative);
            fs.mkdirSync(path.dirname(filename), {recursive: true});
            await page.evaluate(() => new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve))));
            await page.screenshot({path: filename, fullPage: false});
            report.screenshots.push({case: id, path: relative, sha256: sha(fs.readFileSync(filename))});
        };
        env.capture = capture;
        await runCases(env, opts.case);
        await Promise.all(pending);
        report.requests = requests;
        assert.deepEqual(report.failures, []);
        report.status = 'passed';
    } catch (error) {
        report.status = 'failed'; report.error = error.stack;
        if (error.cleanup) report.cleanup = error.cleanup;
        if (error.logs) report.serverLogs = error.logs;
    } finally {
        for (const [stage, operation] of [
            ['browser', async () => {if (browser) await browser.close();}],
            ['server', async () => {if (server) {report.cleanup = await cleanupServer(server); report.serverLogs = server.logs();}}],
        ]) {
            try {await operation();} catch (error) {report.failures.push(`${stage}: ${error.message}`); report.status = 'failed';}
        }
        report.durationSeconds = (Date.now() - started) / 1000;
        if (report.status === 'passed') {
            try {validateEvidence(report, opts.case, opts.output);} catch (error) {report.status = 'failed'; report.error = error.stack;}
        }
        report.durationSeconds = (Date.now() - started) / 1000;
        fs.writeFileSync(opts.output, JSON.stringify(report, null, 2) + '\n');
        console.log(JSON.stringify({status: report.status, cases: report.cases.length, durationSeconds: report.durationSeconds, output: opts.output, error: report.error}));
        if (report.status !== 'passed') process.exitCode = 1;
    }
    return report;
}
module.exports = {options, declarations, assets, sourceHashes, requiredCases, uiMappings, validateEvidence, startOwned, cleanupServer, main};
if (require.main === module) main().catch(error => {console.error(error.stack); process.exitCode = 1;});
