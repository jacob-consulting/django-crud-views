'use strict';
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const test = require('node:test');
// Before the runner exists there is no evidence gate. Exercise that missing
// behavior as an assertion, rather than treating an import error as RED.
const runnerPath = path.join(__dirname, 'experimental-navigation.cjs');
const runner = fs.existsSync(runnerPath) ? require(runnerPath) : {validateEvidence: value => value};

test('rejects a passing report with no executed smoke case', () => {
    assert.throws(() => runner.validateEvidence({status: 'passed', cases: []}, 'smoke'), /Missing case: smoke/);
});
