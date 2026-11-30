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
function requiredCases() {return ['smoke'];}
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
    for (const key of ['python', 'django', 'playwright', 'chromium', 'node']) assert(report.runtime[key], `Missing runtime ${key}`);
    for (const spec of declarations()) assert(report.network.some(item => item.url === spec.url && item.status === 200 && item.sha256), `Missing asset: ${spec.url}`);
    const smoke = report.cases.find(item => item.id === 'smoke');
    assert(smoke.facts.login && smoke.facts.sameOwner && smoke.facts.currentEntity && smoke.facts.hiddenDescendants > 0);
    assert.equal(smoke.facts.disclosureRequests, 0);
    assert(report.network.some(item => item.url.endsWith('/experimental/navigation/tree.js') && item.sha256), 'Missing packaged enhancer');
    for (const item of report.screenshots) {
        assert.equal(sha(fs.readFileSync(path.resolve(path.dirname(output), item.path))), item.sha256, 'Screenshot changed');
    }
    assert(report.screenshots.some(item => item.case === 'smoke'), 'Missing smoke screenshot');
}
function sourceHashes() {
    const files = cp.execFileSync('git', ['ls-files', 'src/crud_views/experimental', 'src/crud_views/static/crud_views/experimental',
        'src/crud_views/templates/crud_views/experimental', 'examples/bootstrap5/navigation_demo', 'examples/bootstrap5/project'], {cwd: root, encoding: 'utf8'}).trim().split('\n');
    files.push('tests/browser/experimental-navigation.cjs', 'tests/browser/experimental_navigation_server.py', 'tests/browser/experimental-navigation.test.cjs');
    return Object.fromEntries([...new Set(files)].map(file => [file, sha(fs.readFileSync(path.join(root, file)))]));
}
async function login(page, base, user = 'browser') {
    const response = await page.goto(base + '/login/');
    assert.equal(response.status(), 200);
    await page.locator('[name="username"]').fill(user);
    await page.locator('[name="password"]').fill('browser-only-password');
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
    return {login: true, sameOwner: true, currentEntity: true, hiddenDescendants, disclosureRequests: requests.length - before,
        owner: data[0].id, questionURL: page.url(), exportedNodes: json.length};
}
async function runCases(env, selection) {
    env.report.cases.push({id: 'smoke', facts: await smoke(env), passed: true});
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
        page.on('request', request => requests.push({url: request.url(), type: request.resourceType(), method: request.method()}));
        page.on('requestfailed', request => report.failures.push(`Request failed: ${request.url()} ${request.failure()?.errorText}`));
        page.on('pageerror', error => report.failures.push(`Page error: ${error.message}`));
        page.on('console', message => {report.console.push({type: message.type(), text: message.text()}); if (message.type() === 'error') report.failures.push(message.text());});
        page.on('response', response => pending.push((async () => {
            const url = response.url(), item = {url, status: response.status(), type: response.request().resourceType()};
            if (loaded.has(url)) {item.sha256 = sha(await response.body()); assert.equal(item.sha256, loaded.get(url).sha256);}
            if (url.endsWith('/experimental/navigation/tree.js')) {
                item.sha256 = sha(await response.body());
                assert.equal(item.sha256, sha(fs.readFileSync(path.join(root, 'src/crud_views/static/crud_views/experimental/navigation/tree.js'))));
            }
            report.network.push(item);
            assert(response.status() < 400, `Unexpected HTTP ${response.status()}: ${url}`);
        })().catch(error => report.failures.push(error.message))));
        const capture = async id => {
            const relative = `screenshots/${id}.png`, filename = path.resolve(path.dirname(opts.output), relative);
            fs.mkdirSync(path.dirname(filename), {recursive: true});
            await page.screenshot({path: filename, fullPage: true});
            report.screenshots.push({case: id, path: relative, sha256: sha(fs.readFileSync(filename))});
        };
        await runCases({page, ctx, browser, base, ready: server.ready, report, capture, requests, loaded}, opts.case);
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
module.exports = {options, declarations, assets, requiredCases, validateEvidence, startOwned, cleanupServer, main};
if (require.main === module) main().catch(error => {console.error(error.stack); process.exitCode = 1;});
