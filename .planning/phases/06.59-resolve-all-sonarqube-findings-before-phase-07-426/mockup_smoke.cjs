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
        server = http.createServer((request, response) => {
            const id = ids.find(name => request.url === '/' + files[name]);
            if (!id) { response.writeHead(404); response.end(); return; }
            response.writeHead(200, {'Content-Type': 'text/html; charset=utf-8'});
            response.end(fs.readFileSync(path.join(root, files[id])));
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
            report.source_hashes[files[id]] = sha(fs.readFileSync(path.join(root, files[id])));
            const facts = await accessManage(page, id, {integrity, stylesheet, network: report.network});
            assert.deepEqual(errors, [], 'Browser script/SRI errors');
            const screenshot = await page.screenshot();
            assert(screenshot.length > 1000);
            report.screenshots.push({id, sha256: sha(screenshot), png_base64: screenshot.toString('base64')});
            report.cases.push({id, passed: true, facts, errors});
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
