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
        assert(['--case', '--output'].includes(argv[i]) && argv[i + 1] && !argv[i + 1].startsWith('--'), 'Use --case smoke|all --output PATH');
        result[argv[i].slice(2)] = argv[i + 1];
    }
    assert(['smoke', 'all'].includes(result.case), 'Use --case smoke|all');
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
    };
}
function requiredCases(selection) {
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
    const smoke = report.cases.find(item => item.id === 'smoke');
    assert(smoke.facts.login && smoke.facts.sameOwner && smoke.facts.currentEntity && smoke.facts.hiddenDescendants > 0);
    assert.equal(smoke.facts.disclosureRequests, 0);
    for (const [url, source] of Object.entries(experimentalAssets)) {
        const expected = sha(fs.readFileSync(path.join(root, source)));
        assert(report.network.some(item => new URL(item.url, 'http://localhost').pathname === url
            && item.status === 200 && item.sha256 === expected), `Missing or changed packaged asset: ${url}`);
    }
    for (const item of report.screenshots) {
        assert.equal(sha(fs.readFileSync(path.resolve(path.dirname(output), item.path))), item.sha256, 'Screenshot changed');
    }
    assert(report.screenshots.some(item => item.case === 'smoke'), 'Missing smoke screenshot');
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
        for (const id of ['layout-1280', 'layout-320', 'layout-reflow', 'keyboard', 'entry', 'empty-entry']) {
            assert(report.screenshots.some(item => item.case === id), `Missing screenshot: ${id}`);
        }
        assert(report.cases.find(item => item.id === 'layout-reflow').facts.reflow.includes('200%'));
    }
}
function sourceHashes(sourceRoot = root) {
    const files = cp.execFileSync('git', ['ls-files', '--cached', '--others', '--exclude-standard', '-z', '--',
        'src/crud_views_experimental', 'examples/bootstrap5/navigation_demo', 'examples/bootstrap5/project',
        'tests/browser/experimental-navigation.cjs', 'tests/browser/experimental_navigation_server.py',
        'tests/browser/experimental-navigation.test.cjs'], {cwd: sourceRoot, encoding: 'utf8'}).split('\0').filter(Boolean);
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
        return [...document.querySelectorAll('[data-cv-experimental-navigation] a, [data-cv-experimental-navigation] button, [data-cv-experimental-navigation] .small')]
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
async function runCases(env, selection) {
    const {page, ctx, ready, report, capture, requests, base} = env;
    const add = (id, facts) => {
        const criteria = Object.fromEntries(Object.entries(uiMappings()).filter(([, ids]) => ids.includes(id))
            .map(([criterion]) => [criterion, Object.keys(facts)]));
        report.cases.push({id, facts, criteria, passed: true});
    };
    add('smoke', await smoke(env));
    if (selection === 'smoke') return;
    report.ui = uiMappings();
    async function visit(scenario = 'stock', url = ready.urls.question.update) {
        await ctx.addCookies([{name: 'navigation_scenario', value: scenario, url: base}]);
        const response = await page.goto(base + url);
        assert.equal(response.status(), 200);
        return response;
    }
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
                ['detail', 'update', 'review'].map(key => ready.urls.owner[key]));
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
        page.on('request', request => requests.push({url: request.url(), type: request.resourceType(), method: request.method()}));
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
            const relative = `screenshots/${id}.png`, filename = path.resolve(path.dirname(opts.output), relative);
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
