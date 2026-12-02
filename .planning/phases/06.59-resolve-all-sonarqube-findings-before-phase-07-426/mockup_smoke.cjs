'use strict';
// Phase-local browser proof: actual HTML over HTTP; exact pinned CDN bytes, never a CSS substitute.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const http = require('node:http');
const crypto = require('node:crypto');
const cp = require('node:child_process');
const root = path.resolve(__dirname, '../../..');
const sha = bytes => crypto.createHash('sha256').update(bytes).digest('hex');
const cssUrl = 'https://cdn.jsdelivr.net/npm/@tabler/core@1.6.1/dist/css/tabler.min.css';
const files = {
    access: 'superpowers/specs/2026-11-14-access-trace-mockup.html',
    manage: 'superpowers/specs/2026-11-14-manage-page-mockup.html',
    bulk: 'superpowers/specs/2026-11-16-bulk-actions-mockup.html',
};
function options() {
    const args = process.argv.slice(2), result = {};
    for (let i = 0; i < args.length; i += 2) {
        assert(['--case', '--output'].includes(args[i]) && args[i + 1], 'Use --case access-manage|bulk --output PATH');
        result[args[i].slice(2)] = args[i + 1];
    }
    assert(['access-manage', 'bulk'].includes(result.case) && result.output, 'Missing case/output');
    return result;
}
async function semantics(page) {
    const facts = await page.evaluate(() => ({
        labels: [...document.querySelectorAll('label')].map(label => ({
            text: label.textContent.trim(), target: label.control?.id || '',
        })),
        inputs: [...document.querySelectorAll('input,select')].map(input => ({
            id: input.id, labels: input.labels.length,
        })),
        tables: [...document.querySelectorAll('table')].map(table => ({
            headers: [...table.querySelectorAll(':scope > thead th,:scope > tbody > tr > th')]
                .map(th => ({text: th.textContent.trim(), scope: th.scope})),
            role: table.getAttribute('role'),
        })),
    }));
    assert(facts.labels.every(label => label.text && label.target), 'Each real label must target an identified control');
    assert(facts.inputs.every(input => input.id && input.labels), 'Each input must have a label');
    assert(facts.tables.length && facts.tables.every(table => table.role === 'presentation' ||
        table.headers.some(header => header.text && ['row', 'col'].includes(header.scope))), 'Data tables need meaningful scoped headers');
    return facts;
}
async function accessManage(page, id, observe) {
    const facts = await semantics(page);
    if (id === 'access') {
        assert.equal(facts.inputs.length, 4);
        for (const input of facts.inputs) {
            await page.locator(`label[for="${input.id}"]`).click();
            assert.equal(await page.locator(`#${input.id}`).evaluate(el => el === document.activeElement), true);
        }
        const detail = page.locator('details.cv-res').first();
        assert.equal(await detail.getAttribute('open'), null);
        await detail.locator('summary').click();
        assert.notEqual(await detail.getAttribute('open'), null);
        await page.locator('input').first().fill('another-user');
        await page.getByRole('button', {name: 'Check', exact: true}).first().click();
        assert.equal(await page.locator('input').first().inputValue(), 'another-user');
        assert.equal(new URL(page.url()).search, '');
        facts.controls = 'four labels focus their inputs; native disclosure opens; static Check preserves entered value without submission';
    } else {
        const toggle = page.locator('#show-defaults'), defaults = page.locator('#cv-view-detail tr.dflt').first();
        assert.equal(await toggle.isChecked(), false);
        assert.equal(await defaults.isVisible(), false);
        await toggle.check();
        assert.equal(await defaults.isVisible(), true);
        await toggle.uncheck();
        assert.equal(await defaults.isVisible(), false);
        const detail = page.locator('#cv-view-list');
        await detail.locator('summary').click();
        assert.notEqual(await detail.getAttribute('open'), null);
        facts.controls = 'Show defaults toggles actual row visibility both ways; native disclosure opens';
    }
    const css = await page.locator('link[rel="stylesheet"]').evaluate(link => ({
        href: link.href, integrity: link.integrity, crossorigin: link.crossOrigin,
        sheetLoaded: Boolean(link.sheet),
        cardDisplay: getComputedStyle(document.querySelector('.card')).display,
        bodyFont: getComputedStyle(document.body).fontFamily,
        themeColor: getComputedStyle(document.documentElement).getPropertyValue('--tblr-primary').trim(),
    }));
    assert.equal(css.href, cssUrl);
    assert.equal(css.integrity, observe.integrity);
    assert.equal(css.crossorigin, 'anonymous');
    assert.equal(css.sheetLoaded, true);
    assert.equal(css.cardDisplay, 'flex');
    assert(css.themeColor && css.bodyFont);
    assert(observe.network.some(item => item.url === cssUrl && item.status === 200 && item.sha256 === observe.stylesheet.sha256));
    facts.stylesheet = css;
    return facts;
}
async function bulk(page) {
    const checks = [];
    const snapshots = [];
    async function checkpoint(description) {
        const tree = await page.locator('#app').evaluate(app => {
            function visit(node) {
                if (node.nodeType === Node.TEXT_NODE) return node.textContent.trim().replace(/\s+/g, ' ') || null;
                if (node.nodeType !== Node.ELEMENT_NODE) return null;
                return {tag: node.tagName, attrs: [...node.attributes].map(a => [a.name, a.value]).sort(),
                    checked: node.checked, disabled: node.disabled, indeterminate: node.indeterminate,
                    children: [...node.childNodes].map(visit).filter(value => value !== null)};
            }
            return visit(app);
        });
        checks.push(description);
        snapshots.push({description, dom_sha256: sha(JSON.stringify(tree))});
    }
    const record = n => page.locator(`[data-record="${n}"]`);
    const text = selector => page.locator(selector).textContent();
    const reset = () => page.locator('#reset').click();
    async function selected(n) {
        assert.equal((await text('.count')).trim(), `${n} selected`);
    }
    async function review() {
        await page.locator('#action').selectOption('delete');
        assert.equal(await page.locator('#review').isEnabled(), true);
        await page.locator('#review').click();
    }
    async function targets() {
        return page.locator('.targets tbody tr td.name').allTextContents();
    }
    await selected(0);
    await page.locator('#action').selectOption('delete');
    assert.equal(await page.locator('#review').isDisabled(), true);
    assert.equal(await page.locator('#prev').isDisabled(), true);
    assert.equal(await page.locator('#action option').allTextContents().then(x => x.join('|')), 'Choose bulk action…|Delete selected');
    await checkpoint('empty selection disables Continue; exact action choices; first-page Previous disabled');
    await record(2).check(); await selected(1); await review();
    assert.deepEqual(await targets(), ['Ben OkaforAuthor #002']);
    assert.equal(await page.locator('#delete').isDisabled(), true);
    await page.locator('#back').click(); await selected(1);
    await checkpoint('single selection review; confirmation initially disabled; Cancel retains selection');
    // Click order differs from original record order, including across pages.
    await page.locator('#next').click(); await record(8).check();
    await page.locator('#prev').click(); await record(1).check(); await selected(3);
    await review();
    assert.deepEqual(await targets(), ['Ada MercerAuthor #001', 'Ben OkaforAuthor #002', 'Hugo SilvaAuthor #008']);
    assert.equal((await text('.summary')).replace(/\s+/g, ' ').trim(), '3selected authors2related books');
    await page.locator('details > summary').click();
    assert(await page.locator('details').getAttribute('open') !== null);
    await page.locator('#back').click();
    await checkpoint('multiple/cross-page selection persists; review freezes original record order and book totals; related disclosure works');
    await page.locator('#layout').selectOption('cards'); await selected(3);
    assert.equal(await page.locator('.record-card').count(), 6);
    assert.equal(await record(1).isChecked(), true);
    await page.locator('#select-page').check(); await selected(7);
    await page.locator('#select-page').uncheck(); await selected(1);
    await checkpoint('card/table layout preserves selection; page checkbox adds/removes only current page');
    await page.locator('#query').fill('  Ada  ');
    await page.locator('#filters button[type="submit"]').click();
    await selected(0); assert.equal(await record(1).count(), 1);
    await page.locator('#select-all').click(); await selected(1);
    await page.locator('#clear-filter').click(); await selected(0);
    await page.locator('#status').selectOption('Published');
    await page.locator('#filters button[type="submit"]').click();
    assert((await text('.filter .end')).includes('8 matching records'));
    await checkpoint('trimmed search/status filters work, applying/resetting filters clears selection');
    await reset(); await page.locator('#maximum').fill('2'); await page.locator('#maximum').press('Tab');
    assert.equal(await page.locator('#select-all').isDisabled(), true);
    await record(1).check(); await record(2).check(); await record(3).check();
    await page.locator('#action').selectOption('delete');
    assert.equal(await page.locator('#review').isDisabled(), true);
    assert((await text('.notice.error')).includes('maximum is 2'));
    await record(3).uncheck(); await review(); await page.locator('#back').click();
    await page.locator('#maximum').fill(''); await page.locator('#maximum').press('Tab');
    assert.equal(await page.locator('#maximum').inputValue(), '');
    assert.equal(await page.locator('#select-all').isEnabled(), true);
    await page.locator('#select-all').click(); await selected(24);
    assert((await text('.selection')).includes('All 24 matching records are selected.'));
    await page.locator('#allow-all').uncheck(); await selected(24);
    assert.equal(await page.locator('#select-all').count(), 0);
    await page.locator('#clear').click(); await selected(0);
    await page.locator('#select-page').check(); await selected(6);
    assert((await text('.selection')).includes('All 6 records on this page are selected.'));
    await checkpoint('finite maximum disables select-all/review on overflow; boundary allowed; empty maximum unbounded; select-all independent of page/manual selection');
    await page.locator('#enabled').uncheck();
    assert.equal(await page.locator('[data-record],#action,#review').count(), 0);
    await page.locator('#enabled').check(); await selected(0);
    await checkpoint('disabled feature removes bulk controls; toggling feature clears selection');
    for (const [scenario, message] of [['protected', 'published books are protected'], ['permission', 'no longer have permission']]) {
        await reset(); await page.locator('#scenario').selectOption(scenario);
        await record(4).check(); await review();
        assert.equal((await text('h2')).trim(), 'Deletion blocked');
        assert((await text('.notice.error')).includes(message));
        assert.equal(await page.locator('#delete,#confirm-check').count(), 0);
        await page.locator('#back').click(); await selected(1);
        assert((await text('.heading .pill')).includes('24 records'));
        await checkpoint(`${scenario} blocks whole operation, hides confirmation/delete and retains all data and selection on Back`);
    }
    await reset(); await record(4).check(); await review();
    await page.locator('#scenario').selectOption('protected');
    assert.equal((await text('h2')).trim(), 'Deletion blocked');
    await page.locator('#scenario').selectOption('eligible');
    assert.equal((await text('h2')).trim(), 'Review deletion');
    await checkpoint('scenario changes during review retain confirmation screen and recompute blocking lazily');
    await page.locator('#scenario').selectOption('changed');
    await page.locator('#confirm-check').check(); await page.locator('#delete').click();
    assert((await text('.notice.error')).includes('became protected after this review'));
    assert.equal(await page.locator('#delete').count(), 0);
    await page.locator('#scenario').selectOption('eligible');
    assert.equal((await text('h2')).trim(), 'Review deletion');
    assert.equal(await page.locator('#delete').isDisabled(), true);
    await page.locator('#back').click();
    assert((await text('.heading .pill')).includes('24 records'));
    await checkpoint('changed-after-review rejection deletes nothing; control change clears stale finalError unconditionally and rerenders');
    await reset(); await record(1).check(); await record(2).check(); await review();
    await page.locator('#confirm-check').check(); assert.equal(await page.locator('#delete').isEnabled(), true);
    await page.locator('#confirm-check').uncheck(); assert.equal(await page.locator('#delete').isDisabled(), true);
    await page.locator('#confirm-check').check(); await page.locator('#delete').click();
    assert((await text('.notice.success')).includes('2 authors and 2 related books deleted'));
    assert((await text('.heading .pill')).includes('22 records'));
    await selected(0); assert.equal(await record(1).count(), 0); assert.equal(await record(2).count(), 0);
    await checkpoint('confirmation checkbox controls delete; successful delete removes frozen records only, updates totals and clears selection');
    await reset(); await page.locator('#query').fill('absent'); await page.locator('#filters button[type="submit"]').click();
    assert((await text('.empty')).includes('No authors match'));
    assert.equal(await page.locator('#next').isDisabled(), true);
    assert.equal(await page.locator('#select-all').count(), 0);
    await checkpoint('empty filter result, no select-all, disabled pagination');
    await reset(); await record(2).check(); await review(); // Leave a real review visible in the screenshot.
    return {checks, snapshots, count: checks.length};
}
async function main() {
    const opts = options();
    const playwrightPath = process.env.CV_MOCKUP_PLAYWRIGHT;
    const executablePath = process.env.CV_MOCKUP_CHROMIUM;
    assert(playwrightPath && fs.existsSync(playwrightPath) && executablePath && fs.existsSync(executablePath), 'Required existing browser paths missing');
    const {chromium} = require(playwrightPath);
    const report = {status: 'running', cases: [], failures: [], network: [], screenshots: [],
        runtime: {node: process.version, playwright: require(path.join(playwrightPath, 'package.json')).version, executablePath},
        source_hashes: {}, captured_at: new Date().toISOString()};
    let browser, server;
    try {
        let stylesheet, integrity;
        if (opts.case === 'access-manage') {
            const bytes = cp.execFileSync('curl', ['-fLsS', cssUrl], {maxBuffer: 8 * 1024 * 1024});
            integrity = 'sha384-' + crypto.createHash('sha384').update(bytes).digest('base64');
            stylesheet = {url: cssUrl, sha256: sha(bytes), size: bytes.length,
                transport: 'Exact pinned URL fetched by curl with TLS verification; same bytes fulfilled to Chromium with CORS for deterministic SRI verification'};
            report.stylesheet = stylesheet;
            report.cssBytes = bytes; // Runtime only, removed before serializing.
        }
        const ids = opts.case === 'access-manage' ? ['access', 'manage'] : ['bulk'];
        const html = Object.fromEntries(ids.map(id => [id, process.env.CV_MOCKUP_BASELINE_REVISION
            ? cp.execFileSync('git', ['show', `${process.env.CV_MOCKUP_BASELINE_REVISION}:${files[id]}`])
            : fs.readFileSync(path.join(root, files[id]))]));
        if (process.env.CV_MOCKUP_BASELINE_REVISION) report.baseline_revision = process.env.CV_MOCKUP_BASELINE_REVISION;
        server = http.createServer((request, response) => {
            const id = ids.find(name => request.url === '/' + files[name]);
            if (!id) { response.writeHead(404); response.end(); return; }
            response.writeHead(200, {'Content-Type': 'text/html; charset=utf-8'});
            response.end(html[id]);
        });
        await new Promise(resolve => server.listen(0, '127.0.0.1', resolve));
        browser = await chromium.launch({executablePath, headless: true, args: ['--no-sandbox']});
        report.runtime.chromium = browser.version();
        for (const id of ids) {
            const page = await browser.newPage({viewport: {width: 1280, height: 900}});
            const errors = [];
            page.on('pageerror', error => errors.push(error.message));
            page.on('console', message => { if (/integrity|stylesheet|CORS/i.test(message.text()) && message.type() === 'error') errors.push(message.text()); });
            if (stylesheet) {
                await page.route(cssUrl, route => route.fulfill({status: 200, contentType: 'text/css',
                    headers: {'access-control-allow-origin': '*'}, body: report.cssBytes}));
                page.on('response', async response => {
                    if (response.url() === cssUrl) report.network.push({url: response.url(), status: response.status(), sha256: sha(await response.body())});
                });
            }
            await page.goto(`http://127.0.0.1:${server.address().port}/${files[id]}`, {waitUntil: 'networkidle'});
            report.source_hashes[files[id]] = sha(html[id]);
            const facts = id === 'bulk' ? await bulk(page) : await accessManage(page, id, {integrity, stylesheet, network: report.network});
            assert.deepEqual(errors, [], 'Browser script/SRI errors');
            const screenshot = await page.screenshot();
            assert(screenshot.length > 1000);
            const screenshotPath = path.join(require('node:os').tmpdir(), 'cv0659-plan14-screenshots', sha(screenshot) + '.png');
            fs.mkdirSync(path.dirname(screenshotPath), {recursive: true});
            fs.writeFileSync(screenshotPath, screenshot);
            report.screenshots.push({id, sha256: sha(screenshot), path: screenshotPath});
            report.cases.push({id, passed: true, facts, errors});
            await page.close();
        }
        if (stylesheet) {
            const page = await browser.newPage();
            const errors = [];
            page.on('console', message => { if (/integrity/i.test(message.text())) errors.push(message.text()); });
            await page.route(cssUrl, route => route.fulfill({status: 200, contentType: 'text/css',
                headers: {'access-control-allow-origin': '*'}, body: Buffer.concat([report.cssBytes, Buffer.from('\n/* tamper probe */')])}));
            await page.goto(`http://127.0.0.1:${server.address().port}/${files.access}`, {waitUntil: 'networkidle'});
            assert.equal(await page.locator('link[rel="stylesheet"]').evaluate(link => link.sheet === null), true);
            assert(errors.some(message => /blocked|failed/i.test(message)), 'Chromium must reject tampered stylesheet bytes');
            report.sri_rejection = {passed: true, modifiedResponseSha256: sha(Buffer.concat([report.cssBytes, Buffer.from('\n/* tamper probe */')])),
                sheetLoaded: false, console: errors};
            await page.close();
        }
        assert.equal(report.cases.length, ids.length);
        assert.equal(report.screenshots.length, ids.length);
        report.status = 'passed';
    } catch (error) {
        report.status = 'failed'; report.failures.push(error.stack); process.exitCode = 1;
    } finally {
        if (browser) await browser.close();
        if (server) await new Promise(resolve => server.close(resolve));
        report.cleanup = {browserClosed: !browser || !browser.isConnected(), serverClosed: !server || !server.listening};
        delete report.cssBytes;
        fs.writeFileSync(opts.output, JSON.stringify(report, null, 2) + '\n');
        console.log(JSON.stringify({status: report.status, count: report.cases.length, failures: report.failures, output: opts.output}));
    }
}
main().catch(error => { console.error(error); process.exitCode = 1; });
