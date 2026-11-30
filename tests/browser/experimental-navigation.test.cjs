'use strict';
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const test = require('node:test');
const cp = require('node:child_process');
const os = require('node:os');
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
