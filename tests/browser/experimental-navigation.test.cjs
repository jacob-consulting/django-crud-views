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
    assert.equal(Object.keys(runner.uiMappings()).length, 31);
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
        const newFacts = JSON.parse(JSON.stringify(acceptanceFacts()));
        for (const [id, facts] of Object.entries(newFacts)) {
            const item = all.cases.find(item => item.id === id);
            assert(item, `Missing required acceptance case: ${id}`);
            item.facts = facts;
            for (const criterion of Object.keys(item.criteria)) item.criteria[criterion] = Object.keys(facts);
        }
        all.screenshots = ['smoke', 'layout-1280', 'layout-320', 'layout-reflow', 'keyboard', 'entry', 'empty-entry',
            'menu-section-active', 'menu-section-open', 'preview-readout', 'help-draft-preservation',
            ...newFacts['owner-sections'].headingScale.map(item => item.screenshot)]
            .map(id => ({...baseline.screenshots[0], case: id}));
        runner.validateEvidence(all, 'all', output);
        // Every required fact is necessary, including nested before/after observations.
        const leaves = value => Object.entries(value).flatMap(([key, child]) =>
            child !== null && typeof child === 'object' && Object.keys(child).length
                ? leaves(child).map(tail => [key, ...tail]) : [[key]]);
        for (const [id, facts] of Object.entries(newFacts)) {
            for (const keys of leaves(facts)) {
                const mutated = structuredClone(all);
                let target = mutated.cases.find(item => item.id === id).facts;
                for (const key of keys.slice(0, -1)) target = target[key];
                delete target[keys.at(-1)];
                assert.throws(() => runner.validateEvidence(mutated, 'all', output), `${id}/${keys.join('.')}`);
            }
            const generic = structuredClone(all);
            generic.cases.find(item => item.id === id).facts = {witness: true};
            assert.throws(() => runner.validateEvidence(generic, 'all', output), id);
        }
        for (const change of [
            r => {delete r.ui['E3.error'];},
            r => {r.ui['E3.error'] = ['smoke'];},
            r => {delete r.cases.find(item => item.id === 'layout-320').criteria['E4.long-text'];},
            r => {r.cases.find(item => item.id === 'layout-320').criteria['E4.long-text'] = ['unobserved'];},
            r => {r.screenshots = r.screenshots.filter(item => item.case !== 'keyboard');},
            ...['menu-section-active', 'menu-section-open', 'preview-readout', 'help-draft-preservation']
                .map(id => r => {r.screenshots = r.screenshots.filter(item => item.case !== id);}),
            r => {r.cases.find(item => item.id === 'help-draft-preservation').facts.rounds[0].after.answer = 'lost';},
            r => {r.cases.find(item => item.id === 'help-draft-preservation').facts.rounds[0].requests.push({method: 'POST', url: '/edit/'});},
            r => {r.cases.find(item => item.id === 'help-draft-preservation').facts.rounds[0].savedAfter.checked = true;},
            r => {r.cases.find(item => item.id === 'menu-section-active').facts.states[0].closed.decoration = 'underline';},
            r => {r.cases.find(item => item.id === 'owner-sections').facts.sections[0].url = '/wrong-owner/';},
            r => {r.cases.find(item => item.id === 'help-instances').facts.instances[1].heading = 'Wrong instance';},
        ]) {
            const mutated = structuredClone(all); change(mutated);
            assert.throws(() => runner.validateEvidence(mutated, 'all', output));
        }
        const scales = report => report.cases.find(item => item.id === 'owner-sections').facts.headingScale;
        const headingChanges = [
            ['missing measurements', r => {delete r.cases.find(item => item.id === 'owner-sections').facts.headingScale;}],
            ['duplicate combination', r => {scales(r)[1] = structuredClone(scales(r)[0]);}],
            ['wrong viewport', r => {scales(r)[0].width = 320;}],
            ['wrong locale', r => {scales(r)[0].language = 'fr';}],
            ['wrong section', r => {scales(r)[0].key = 'detail';}],
            ['empty Preview pages', r => {scales(r)[0].pages = [];}],
            ['flattened page outline', r => {scales(r)[0].pages[0].tag = 'H2';}],
            ['wrong panel tag', r => {scales(r)[0].panel[0].tag = 'H3';}],
            ['wrong section tag', r => {scales(r)[0].section[0].tag = 'H3';}],
            ['missing panel', r => {scales(r)[0].panel = [];}],
            ['extra section', r => {scales(r)[0].section.push(scales(r)[0].section[0]);}],
            ['equal panel and section', r => {scales(r)[0].section[0].fontSize = 28;}],
            ['inverted panel and section', r => {scales(r)[0].section[0].fontSize = 32;}],
            ['equal section and page', r => {scales(r)[0].pages[0].fontSize = 24;}],
            ['inverted section and page', r => {scales(r)[0].pages[0].fontSize = 28;}],
            ['unrelated screenshot', r => {scales(r)[0].screenshot = 'smoke';}],
        ];
        for (const part of ['panel', 'section', 'pages']) {
            for (const invalid of [0, -1, null, '24', NaN, Infinity]) {
                headingChanges.push([`${part} invalid size ${invalid}`, r => {scales(r)[0][part][0].fontSize = invalid;}]);
            }
        }
        for (const [index, item] of scales(all).entries()) {
            headingChanges.push([`missing combination ${item.screenshot}`, r => {scales(r).splice(index, 1);}]);
            headingChanges.push([`missing screenshot ${item.screenshot}`, r => {
                r.screenshots = r.screenshots.filter(shot => shot.case !== item.screenshot);
            }]);
        }
        for (const [reason, change] of headingChanges) {
            const mutated = structuredClone(all); change(mutated);
            assert.throws(() => runner.validateEvidence(mutated, 'all', output), reason);
        }
    } finally {fs.rmSync(directory, {recursive: true, force: true});}
});

function acceptanceFacts() {
    const ownerHrefs = ['detail', 'preview', 'workflow', 'history'].map(key => `/owner/101/${key}/`);
    const nav = {ownerHrefs, expectedOwnerHrefs: ownerHrefs, ownerActive: 0};
    const help = index => ({url: `/owner/101/page/1/question/${index}/help/`,
        expectedURL: `/owner/101/page/1/question/${index}/help/`, heading: `Help for Question ${index}`,
        expectedHeading: `Help for Question ${index}`, faq: 'Illustrative FAQ', expectedFAQ: 'Illustrative FAQ',
        returnURL: `/question/${index}/edit/`, expectedReturnURL: `/question/${index}/edit/`});
    const before = {url: '/edit/', answer: 'Unsaved\nsecond line', checked: true};
    return {
        'menu-section-active': {...nav, treeCurrent: 'page', groups: [{active: true, color: 'rgb(108, 117, 125)',
            expectedColor: 'rgb(108, 117, 125)', current: null, decoration: 'none', ratio: 4.6}], states: [1280, 375].map(width => ({width,
            closed: {active: true, color: 'rgb(255, 255, 255)', expectedColor: 'rgb(255, 255, 255)',
                decoration: 'none', sectionText: 'Current section', current: null, expanded: 'false'},
            open: {expanded: 'true', entries: [{active: true, decoration: 'none', current: null,
                color: 'rgb(255, 255, 255)', background: 'rgb(13, 110, 253)', ratio: 4.5}]}}))},
        'owner-sections': {sections: ['detail', 'preview', 'workflow', 'history'].map((key, index) => ({key,
            url: ownerHrefs[index], expectedURL: ownerHrefs[index], activeHrefs: [ownerHrefs[index]],
            owner: 'Example owner', expectedOwner: 'Example owner',
            heading: key[0].toUpperCase() + key.slice(1), illustrative: ['workflow', 'history'].includes(key)})),
            headingScale: ['preview', 'workflow', 'history'].flatMap(key => ['en', 'de'].flatMap(language =>
                [1280, 375].map(width => ({key, language, width, screenshot: `heading-${key}-${language}-${width}`,
                    panel: [{tag: 'H1', fontSize: 28}], section: [{tag: 'H2', fontSize: 24}],
                    pages: key === 'preview' ? [{tag: 'H3', fontSize: 20}] : []}))))},
        'preview-readout': {pages: [{title: 'First', questions: [{label: 'One', answer: 'Saved'}, {label: 'Two', answer: 'Not answered'}]}],
            expectedPages: [{title: 'First', questions: [{label: 'One', answer: 'Saved'}, {label: 'Two', answer: 'Not answered'}]}]},
        'help-instances': {instances: [help(1), help(2), {...help(3), url: '/owner/101/page/1/help/', expectedURL: '/owner/101/page/1/help/'}],
            direct: {url: '/owner/101/page/1/help/', expectedURL: '/owner/101/page/1/help/', heading: 'Help for Page',
                expectedHeading: 'Help for Page', faq: 'Illustrative FAQ', expectedFAQ: 'Illustrative FAQ', fullPage: true}},
        'help-draft-preservation': {rounds: [1280, 375].map((width, index) => ({width, close: index ? 'Escape' : 'button',
            before, after: before, expectedURL: '/edit/', draft: before.answer,
            savedBefore: {answer: '', checked: false}, savedAfter: {answer: '', checked: false},
            helpURL: '/help/', requests: [{url: '/help/', method: 'GET', modal: 'true'}], hidden: true, focusReturned: true}))},
        'readonly-owner-navigation': {...nav, editHrefs: [], helpURL: '/help/', expectedHelpURL: '/help/',
            helpHeading: 'Help for Question', expectedHelpHeading: 'Help for Question', authenticatedUser: 'readonly',
            sections: ownerHrefs, helpVisible: true},
    };
}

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
