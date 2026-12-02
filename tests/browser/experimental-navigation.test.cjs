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
    assert.equal(Object.keys(runner.uiMappings()).length, 34);
    assert.deepEqual(Object.keys(runner.uiMappings()).filter(key => key.startsWith('P06.58.')),
        ['P06.58.AC-01', 'P06.58.AC-02', 'P06.58.AC-03']);
    assert.deepEqual(runner.uiMappings()['AC3.menu'], ['menu-section-active']);
    assert.deepEqual(runner.uiMappings()['AC4.preview'], ['preview-readout']);
    for (const cases of Object.values(runner.uiMappings())) {
        assert(cases.length && cases.every(id => runner.requiredCases('all').includes(id)));
    }
});

test('rejects invalid selection and missing option values', () => {
    for (const args of [['--case', 'nothing'], ['--case'], ['--output', '--case'], ['--unknown', 'x']]) {
        assert.throws(() => runner.options(args));
    }
});

test('styles selection accepts exactly two focused cases, also required by all, with smoke unchanged', () => {
    assert.deepEqual(runner.options(['--case', 'styles', '--output', '/tmp/styles.json']), {case: 'styles', output: '/tmp/styles.json'});
    assert.deepEqual(runner.requiredCases('styles'), ['styles-stock', 'styles-theme']);
    assert.deepEqual(runner.requiredCases('smoke'), ['smoke']);
    assert(runner.requiredCases('all').includes('layout-320'));
    for (const id of runner.requiredCases('styles')) assert(runner.requiredCases('all').includes(id));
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

function smokeEvidence(image) {
    const root = path.resolve(__dirname, '../..');
    return {
        status: 'passed', durationSeconds: 1, cases: [{id: 'smoke', passed: true, facts: {login: true, sameOwner: true,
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
}

// Every observed leaf must be needed, including nullable root indentation and nested keyboard state.
const leaves = value => Object.entries(value).flatMap(([key, child]) =>
    child !== null && typeof child === 'object' && Object.keys(child).length
        ? leaves(child).map(tail => [key, ...tail]) : [[key]]);

test('evidence rejects missing or contradictory smoke, source, asset, screenshot and cleanup receipts', () => {
    // Synthetic records only exercise the validator; the CLI always captures a real browser.
    const directory = fs.mkdtempSync(path.join(os.tmpdir(), 'cv-navigation-evidence-'));
    const output = path.join(directory, 'report.json'), image = path.join(directory, 'unit-fixture.png');
    fs.writeFileSync(image, 'validator fixture bytes');
    const baseline = smokeEvidence(image);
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
        addStyleEvidence(all);
        runner.validateEvidence(all, 'all', output);
        rejectStyleMutations(all, 'all', output);
        // Every required fact is necessary, including nested before/after observations.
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

function styleFacts(themed) {
    const typography = {fontSize: themed ? '14px' : '16px', fontWeight: '400', lineHeight: themed ? '17.5px' : '24px'};
    const edge = themed ? 52 : 76;
    const row = {...typography, padding: themed ? '4px 8px' : '8px 16px', minBlockSize: themed ? '32px' : '40px', labelEdge: edge};
    return {login: true, session: true, anonymousFixture: false, anonymousPath: '/login/',
        fixture: themed ? 'styles-theme' : 'styles-stock', stylesheetOrder: ['bootstrap', 'theme', 'stock'],
        ordinarySelectors: true, ordinaryPriority: true, demoStyles: false,
        measurements: [1280, 320].map(viewport => ({viewport, rootFontSize: '16px',
            wrapper: {...typography, fontWeight: themed ? '300' : '400'},
            group: {...row, fontWeight: themed ? '400' : '500', decoration: themed ? 'none' : 'underline'},
            link: {...row, decoration: 'none'}, ancestor: {...row, decoration: 'underline', fontWeight: '500', sectionText: 'Current section'},
            toggle: {padding: themed ? '2px' : '8px', minInlineSize: themed ? '28px' : '40px', minBlockSize: themed ? '28px' : '40px',
                width: themed ? 28 : 40, height: themed ? 28 : 42},
            listMarginBottom: '0px', panelIndent: '16px',
            grid: {gutter: themed ? 28 : 40, gap: themed ? '4px' : '8px', align: themed ? 'center' : 'start', display: 'grid'},
            alignment: [{id: 'ordinary-group', leaf: false, x: edge, parentX: null, indent: null},
                {id: 'nested-group', leaf: false, x: edge + 16, parentX: edge, indent: 16},
                {id: 'long-link', leaf: true, x: edge + 32, parentX: edge + 16, indent: 16},
                {id: 'ordinary-link', leaf: true, x: edge, parentX: null, indent: null},
                {id: 'current-group', leaf: false, x: edge, parentX: null, indent: null}],
            pageWidth: viewport, longLabel: {height: 80, lineHeight: typography.lineHeight, clientWidth: 100, scrollWidth: 100,
                whiteSpace: 'normal', overflowWrap: 'anywhere'}, unsafeElements: 0})),
        keyboard: {tabPresses: 1, activeElement: true, focus: {width: '2px', style: 'solid', color: 'rgb(0, 0, 0)', offset: '2px'},
            states: [{key: 'initial', visible: true, expanded: 'true'}, {key: 'Space', visible: false, expanded: 'false'},
                {key: 'Enter', visible: true, expanded: 'true'}], disclosureRequests: 0}};
}

function addStyleEvidence(report) {
    report.cases = report.cases.filter(item => !runner.requiredCases('styles').includes(item.id));
    for (const id of runner.requiredCases('styles')) {
        const facts = styleFacts(id === 'styles-theme');
        report.cases.push({id, passed: true, facts,
            criteria: Object.fromEntries(Object.entries(runner.uiMappings()).filter(([, ids]) => ids.includes(id))
                .map(([criterion]) => [criterion, Object.keys(facts)]))});
        for (const width of [1280, 320]) report.screenshots.push({...report.screenshots[0], case: `${id}-${width}`});
    }
}

function rejectStyleMutations(baseline, selection, output) {
    const reject = (reason, change) => {
        const mutated = structuredClone(baseline); change(mutated);
        assert.throws(() => runner.validateEvidence(mutated, selection, output), `${selection}: ${reason}`);
    };
    for (const id of runner.requiredCases('styles')) {
        const facts = report => report.cases.find(item => item.id === id).facts;
        for (const keys of leaves(facts(baseline))) {
            reject(`${id} missing ${keys.join('.')}`, report => {
                let target = facts(report);
                for (const key of keys.slice(0, -1)) target = target[key];
                delete target[keys.at(-1)];
            });
        }
        for (const [reason, change] of [
            ['missing case', r => {r.cases = r.cases.filter(item => item.id !== id);}],
            ['duplicate case', r => {r.cases.push(r.cases.find(item => item.id === id));}],
            ['nonpassing case', r => {r.cases.find(item => item.id === id).passed = false;}],
            ['generic witness', r => {r.cases.find(item => item.id === id).facts = {witness: true};}],
            ['empty measurements', r => {facts(r).measurements = [];}],
            ['duplicate viewport', r => {facts(r).measurements[1] = structuredClone(facts(r).measurements[0]);}],
            ['stylesheet order', r => {facts(r).stylesheetOrder.reverse();}],
            ['DOM-specific selector', r => {facts(r).ordinarySelectors = false;}],
            ['important declaration', r => {facts(r).ordinaryPriority = false;}],
            ['demo rules', r => {facts(r).demoStyles = true;}],
            ['lost session', r => {facts(r).session = false;}],
            ['anonymous bypass', r => {facts(r).anonymousFixture = true;}],
            ['no native Tab', r => {facts(r).keyboard.tabPresses = 0;}],
            ['no native focus', r => {facts(r).keyboard.activeElement = false;}],
            ['focus width', r => {facts(r).keyboard.focus.width = '0px';}],
            ['focus style', r => {facts(r).keyboard.focus.style = 'none';}],
            ['focus offset', r => {facts(r).keyboard.focus.offset = '-2px';}],
            ['transparent focus', r => {facts(r).keyboard.focus.color = 'rgba(0, 0, 0, 0)';}],
            ['empty focus color', r => {facts(r).keyboard.focus.color = ' ';}],
            ['initial visibility', r => {facts(r).keyboard.states[0].visible = false;}],
            ['Space visibility', r => {facts(r).keyboard.states[1].visible = true;}],
            ['Enter visibility', r => {facts(r).keyboard.states[2].visible = false;}],
            ['Space ARIA', r => {facts(r).keyboard.states[1].expanded = 'true';}],
            ['Enter ARIA', r => {facts(r).keyboard.states[2].expanded = 'false';}],
            ['reversed states', r => {for (const state of facts(r).keyboard.states) {
                state.visible = !state.visible; state.expanded = String(state.visible);
            }}],
            ['disclosure request', r => {facts(r).keyboard.disclosureRequests = 1;}],
        ]) reject(`${id} ${reason}`, change);
        for (let index = 0; index < 2; index++) {
            for (const [key, value] of [
                ['group.padding', '0px'], ['link.padding', '0px'], ['ancestor.padding', '0px'],
                ['group.minBlockSize', '0px'], ['link.minBlockSize', '0px'],
                ['group.decoration', id === 'styles-theme' ? 'underline' : 'none'], ['ancestor.decoration', 'none'],
                ['group.fontWeight', '900'], ['ancestor.fontWeight', '400'],
                ['toggle.padding', '6px 12px'], ['toggle.minInlineSize', '0px'], ['toggle.minBlockSize', '0px'],
                ['toggle.width', 0], ['toggle.height', 40], ['listMarginBottom', '16px'], ['panelIndent', '0px'],
                ['grid.gutter', 0], ['grid.gap', '0px'], ['grid.align', 'end'], ['grid.display', 'block'],
                ['wrapper.fontSize', '12px'], ['wrapper.fontWeight', '900'], ['wrapper.lineHeight', '12px'],
                ['group.fontSize', '12px'], ['link.fontSize', '12px'], ['ancestor.fontSize', '12px'],
                ['group.lineHeight', '12px'], ['link.lineHeight', '12px'], ['ancestor.lineHeight', '12px'],
                ['longLabel.lineHeight', '0px'], ['longLabel.height', 1], ['longLabel.scrollWidth', 1000],
                ['longLabel.whiteSpace', 'nowrap'], ['longLabel.overflowWrap', 'normal'],
                ['alignment.0.indent', 16], ['alignment.1.indent', 0], ['alignment.1.parentX', null],
                ['alignment.2.x', 0], ['alignment.2.leaf', false], ['alignment.3.id', 'unrelated'],
                ['pageWidth', 2000], ['unsafeElements', 1],
            ]) {
                reject(`${id}/${index} wrong ${key}`, r => {
                    let target = facts(r).measurements[index];
                    const keys = key.split('.');
                    for (const key of keys.slice(0, -1)) target = target[key];
                    target[keys.at(-1)] = value;
                });
            }
            for (const [reason, change] of [
                ['equally wrong label edges', m => {m.group.labelEdge = m.link.labelEdge = m.ancestor.labelEdge = 100;}],
                ['equally wrong gutter/target', m => {m.grid.gutter = m.toggle.width = 20;}],
                ['equally wrong text size', m => {m.wrapper.fontSize = m.group.fontSize = m.link.fontSize = '10px';}],
                ['equally wrong indentation', m => {m.alignment[1].indent = 0; m.alignment[1].x = m.alignment[1].parentX;}],
                ['empty alignment', m => {m.alignment = [];}],
                ['duplicate alignment row', m => {m.alignment.push(m.alignment[0]);}],
                ['equally empty label widths', m => {m.longLabel.clientWidth = m.longLabel.scrollWidth = 0;}],
            ]) reject(`${id}/${index} ${reason}`, r => change(facts(r).measurements[index]));
            for (const key of ['pageWidth', 'longLabel.height', 'longLabel.clientWidth', 'longLabel.scrollWidth', 'alignment.1.parentX']) {
                for (const value of [null, '100', NaN, Infinity, -1]) {
                    reject(`${id}/${index} invalid ${key}: ${value}`, r => {
                        let target = facts(r).measurements[index];
                        const keys = key.split('.');
                        for (const key of keys.slice(0, -1)) target = target[key];
                        target[keys.at(-1)] = value;
                    });
                }
            }
        }
    }
    for (const [reason, change] of [
        ['changed asset', r => {r.network.at(-1).sha256 = '0'.repeat(64);}],
        ['missing asset', r => {r.network.pop();}],
        ['changed fixture source', r => {r.sourceHashes['tests/browser/templates/experimental_navigation/styles.html'] = '0'.repeat(64);}],
        ['missing fixture source', r => {delete r.sourceHashes['tests/browser/templates/experimental_navigation/styles.html'];}],
        ['missing duration', r => {delete r.durationSeconds;}], ['invalid duration', r => {r.durationSeconds = 0;}],
        ...baseline.screenshots.filter(shot => shot.case.startsWith('styles-')).map(shot => [
            `missing ${shot.case}`, r => {r.screenshots = r.screenshots.filter(item => item.case !== shot.case);},
        ]),
    ]) reject(reason, change);
    if (selection === 'all') {
        for (const criterion of ['P06.58.AC-01', 'P06.58.AC-02', 'P06.58.AC-03']) {
            reject(`missing ${criterion} mapping`, r => {delete r.ui[criterion];});
            reject(`wrong ${criterion} mapping`, r => {r.ui[criterion] = ['smoke'];});
            for (const id of runner.uiMappings()[criterion]) {
                reject(`missing ${criterion}/${id} evidence`, r => {delete r.cases.find(item => item.id === id).criteria[criterion];});
                reject(`unknown ${criterion}/${id} evidence`, r => {r.cases.find(item => item.id === id).criteria[criterion] = ['unobserved'];});
            }
        }
    }
}

test('focused styles evidence rejects every missing observation and wrong style value without requiring smoke', () => {
    const directory = fs.mkdtempSync(path.join(os.tmpdir(), 'cv-navigation-styles-'));
    const output = path.join(directory, 'report.json'), image = path.join(directory, 'unit-fixture.png');
    fs.writeFileSync(image, 'synthetic style validator bytes');
    const baseline = smokeEvidence(image);
    baseline.cases = [];
    addStyleEvidence(baseline);
    baseline.screenshots = baseline.screenshots.filter(item => item.case !== 'smoke');
    try {
        runner.validateEvidence(baseline, 'styles', output);
        assert(!baseline.cases.some(item => item.id === 'smoke'));
        rejectStyleMutations(baseline, 'styles', output);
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
