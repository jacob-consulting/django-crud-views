'use strict';
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const test = require('node:test');
const cp = require('node:child_process');
const os = require('node:os');
const crypto = require('node:crypto');
// Before the runner exists there is no evidence gate. Exercise that missing
// behavior as an assertion, rather than treating an import error as RED.
const runnerPath = path.join(__dirname, 'experimental-navigation.cjs');
const runner = fs.existsSync(runnerPath) ? require(runnerPath) : {validateEvidence: value => value};

test('rejects a passing report with no executed smoke case', () => {
    assert.throws(() => runner.validateEvidence({status: 'passed', cases: []}, 'smoke'), /Missing case: smoke/);
});

test('all selection requires responsive and failure scenarios for every UI consideration', () => {
    assert(runner.requiredCases('all').includes('layout-320'), 'Full acceptance must include actual 320px layout');
    assert.equal(Object.keys(runner.uiMappings()).length, 25);
    for (const cases of Object.values(runner.uiMappings())) {
        assert(cases.length && cases.every(id => runner.requiredCases('all').includes(id)));
    }
});

test('rejects invalid selection and missing option values', () => {
    for (const args of [['--case', 'nothing'], ['--case'], ['--output', '--case'], ['--unknown', 'x']]) {
        assert.throws(() => runner.options(args));
    }
});

test('startup failure and timeout stop only the owned child and remove its directory', async () => {
    for (const [script, timeout, message] of [
        ['process.stderr.write("injected startup failure"); process.exit(2)', 3000, /startup failed/],
        ['setInterval(() => {}, 1000)', 150, /timed out/],
    ]) {
        await assert.rejects(runner.startOwned(process.execPath, ['-e', script, '--'], timeout), error => {
            assert.match(error.message, message);
            assert(error.cleanup.stopped && error.cleanup.databaseRemoved);
            assert(!fs.existsSync(error.cleanup.directory));
            assert.throws(() => process.kill(error.cleanup.pid, 0), /ESRCH/);
            return true;
        });
    }
});

test('missing runtime and missing assets produce nonpassing evidence without spawning a server', () => {
    const directory = fs.mkdtempSync(path.join(os.tmpdir(), 'cv-navigation-negative-'));
    try {
        for (const variable of ['CV_NAVIGATION_PYTHON', 'CV_NAVIGATION_ASSETS_DIR']) {
            const output = path.join(directory, `${variable}.json`);
            const result = cp.spawnSync(process.execPath, [runnerPath, '--case', 'smoke', '--output', output], {
                env: {...process.env, [variable]: path.join(directory, 'missing')}, encoding: 'utf8', timeout: 10000,
            });
            assert.equal(result.status, 1, result.stderr);
            const report = JSON.parse(fs.readFileSync(output));
            assert.equal(report.status, 'failed');
            assert.equal(report.cases.length, 0);
            assert.equal(report.cleanup, undefined);
            assert(report.error.includes('missing'));
        }
    } finally {fs.rmSync(directory, {recursive: true, force: true});}
});

test('evidence rejects missing or contradictory smoke, source, asset, screenshot and cleanup receipts', () => {
    // Synthetic records only exercise the validator; the CLI always captures a real browser.
    const directory = fs.mkdtempSync(path.join(os.tmpdir(), 'cv-navigation-evidence-'));
    const output = path.join(directory, 'report.json'), image = path.join(directory, 'unit-fixture.png');
    fs.writeFileSync(image, 'validator fixture bytes');
    const root = path.resolve(__dirname, '../..');
    const baseline = {
        status: 'passed', cases: [{id: 'smoke', passed: true, facts: {login: true, sameOwner: true,
            currentEntity: true, hiddenDescendants: 2, disclosureRequests: 0}}], failures: [],
        cleanup: {stopped: true, databaseRemoved: true}, runtime: {settingsPath: path.join(root, 'examples/bootstrap5/project/settings.py'),
            packagePath: path.join(root, 'src/crud_views/__init__.py'),
            experimentalPackagePath: path.join(root, 'src/crud_views_experimental/__init__.py'),
            python: 'test', django: 'test', playwright: 'test', chromium: 'test', node: 'test'},
        network: [...runner.declarations().map(spec => ({url: spec.url, status: 200, sha256: '1'.repeat(64)})),
            ...['tree.js', 'navigation.css'].map(name => ({url: `/static/crud_views_experimental/navigation/${name}`,
                status: 200, sha256: crypto.createHash('sha256').update(fs.readFileSync(path.join(root,
                    `src/crud_views_experimental/static/crud_views_experimental/navigation/${name}`))).digest('hex')}))],
        screenshots: [{case: 'smoke', path: 'unit-fixture.png', sha256: crypto.createHash('sha256').update(fs.readFileSync(image)).digest('hex')}],
        sourceHashes: runner.sourceHashes(),
    };
    try {
        runner.validateEvidence(baseline, 'smoke', output);
        for (const change of [
            r => {r.cases = [];}, r => {r.cases[0].passed = false;}, r => {r.cases.push(r.cases[0]);},
            r => {r.cases[0].facts.disclosureRequests = 1;}, r => {r.cases[0].facts.hiddenDescendants = 0;},
            r => {r.cases[0].facts.login = false;}, r => {r.cases[0].facts.sameOwner = false;},
            r => {r.failures.push('unexpected error');}, r => {r.cleanup.stopped = false;},
            r => {r.cleanup.databaseRemoved = false;}, r => {r.runtime.settingsPath = '/installed/project/settings.py';},
            r => {r.runtime.experimentalPackagePath = '/installed/crud_views_experimental/__init__.py';},
            r => {delete r.runtime.experimentalPackagePath;},
            r => {r.network.at(-1).sha256 = '0'.repeat(64);}, r => {r.network.at(-2).sha256 = '0'.repeat(64);},
            r => {r.network.at(-1).status = 404;},
            r => {r.network.at(-2).url = '/static/wrong-owner/tree.js';},
            r => {r.network.shift();}, r => {r.network.pop();}, r => {r.screenshots = [];},
            r => {r.screenshots[0].sha256 = '0'.repeat(64);}, r => {r.sourceHashes = {};},
        ]) {
            const mutated = structuredClone(baseline); change(mutated);
            assert.throws(() => runner.validateEvidence(mutated, 'smoke', output));
        }
        assert.throws(() => runner.validateEvidence(baseline, 'all', output), /Missing case/);
        const all = structuredClone(baseline);
        all.ui = runner.uiMappings();
        all.cases = runner.requiredCases('all').map(id => ({id, passed: true,
            facts: id === 'smoke' ? baseline.cases[0].facts : {witness: true, reflow: '200% unit fixture'},
            criteria: Object.fromEntries(Object.entries(all.ui).filter(([, ids]) => ids.includes(id))
                .map(([criterion]) => [criterion, [id === 'smoke' ? 'login' : 'witness']]))}));
        all.screenshots = ['smoke', 'layout-1280', 'layout-320', 'layout-reflow', 'keyboard', 'entry', 'empty-entry']
            .map(id => ({...baseline.screenshots[0], case: id}));
        runner.validateEvidence(all, 'all', output);
        for (const change of [
            r => {delete r.ui['E3.error'];},
            r => {r.ui['E3.error'] = ['smoke'];},
            r => {delete r.cases.find(item => item.id === 'layout-320').criteria['E4.long-text'];},
            r => {r.cases.find(item => item.id === 'layout-320').criteria['E4.long-text'] = ['unobserved'];},
            r => {r.screenshots = r.screenshots.filter(item => item.case !== 'keyboard');},
        ]) {
            const mutated = structuredClone(all); change(mutated);
            assert.throws(() => runner.validateEvidence(mutated, 'all', output));
        }
    } finally {fs.rmSync(directory, {recursive: true, force: true});}
});

test('source receipts include tracked and nonignored untracked app files within bounded roots', () => {
    const directory = fs.mkdtempSync(path.join(os.tmpdir(), 'cv-navigation-source-'));
    try {
        cp.execFileSync('git', ['init', '-q'], {cwd: directory});
        fs.mkdirSync(path.join(directory, 'src/crud_views_experimental'), {recursive: true});
        const tracked = 'src/crud_views_experimental/__init__.py';
        const fresh = 'src/crud_views_experimental/new_module.py';
        const ignored = 'src/crud_views_experimental/runtime.py';
        fs.writeFileSync(path.join(directory, '.gitignore'), 'runtime.py\n');
        for (const file of [tracked, fresh, ignored, 'unrelated.py']) fs.writeFileSync(path.join(directory, file), file);
        cp.execFileSync('git', ['add', tracked], {cwd: directory});
        const first = runner.sourceHashes(directory);
        assert.deepEqual(Object.keys(first).sort(), [tracked, fresh].sort());
        fs.appendFileSync(path.join(directory, fresh), '\nchanged');
        assert.notEqual(runner.sourceHashes(directory)[fresh], first[fresh]);
        assert.equal(runner.sourceHashes(directory)[tracked], first[tracked]);
    } finally {fs.rmSync(directory, {recursive: true, force: true});}
});
