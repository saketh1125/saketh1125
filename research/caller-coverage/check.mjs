// Run with Node 24+. Optional argument: GitNexus dist/cli/index.js
import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { mkdirSync, mkdtempSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { dirname, join, resolve } from 'node:path';
import { pathToFileURL } from 'node:url';

const cli = process.argv[2] && resolve(process.argv[2]);
const root = mkdtempSync(join(tmpdir(), 'caller-coverage-'));
const callers = ['web/cart', 'ops/reports', 'ops/weekly', 'shipping/shipping'];
const variants = {
  expression: 'export default price;',
  clause: 'export { price as default };',
};

async function fixture(dir, ext, statement, changed) {
  function fn(name, args, body) {
    return ext === 'mjs'
      ? 'export const ' + name + ' = (' + args + ') => ' + body + ';\n'
      : 'export function ' + name + '(' + args + ') { return ' + body + '; }\n';
  }
  const reference = (binding, path) => 'import ' + binding + ' from "' + path + '.' + ext + '";\n';
  const files = {
    'pricing/total': fn(
      'total',
      'lines',
      'lines.reduce((s,n) => s+n, 0)' + (changed ? ' + 1' : ''),
    ),
    'pricing/index': reference('{ total as price }', './total') + statement,
    'web/cart':
      reference('orderTotal', '../pricing/index') + fn('render', '', 'orderTotal([20, 50])'),
    'ops/reports': reference('sum', '../pricing/index') + fn('render', '', 'sum([30, 10])'),
    'ops/weekly': reference('{ render as today }', './reports') + fn('render', '', '7 * today()'),
    'shipping/shipping': fn('total', 'boxes', '5 * boxes') + fn('render', '', 'total(4)'),
  };
  for (const [name, code] of Object.entries(files)) {
    const path = join(dir, name + '.' + ext);
    mkdirSync(dirname(path), { recursive: true });
    writeFileSync(path, code);
  }
  writeFileSync(join(dir, 'package.json'), '{"type":"module"}\n');
  // Separate directories give each version an independent Node module cache entry.
  const outputs = [];
  for (const caller of callers) {
    const mod = await import(pathToFileURL(join(dir, caller + '.' + ext)).href);
    outputs.push(mod.render());
  }
  return outputs;
}

function impact(dir, ext, name) {
  const env = { ...process.env, GITNEXUS_HOME: join(root, 'registry'), NO_COLOR: '1' };
  // Avoid inheriting a surrounding repository or a user's commit hooks.
  for (const key of ['GIT_DIR', 'GIT_INDEX_FILE', 'GIT_WORK_TREE', 'GIT_COMMON_DIR'])
    delete env[key];
  const run = (exe, args) =>
    execFileSync(exe, args, {
      cwd: dir,
      env,
      encoding: 'utf8',
      stdio: 'pipe',
      timeout: 120000,
    });
  const git = (...args) => run('git', ['-c', 'core.hooksPath=' + join(root, 'no-hooks'), ...args]);
  git('init', '-q', '--template=');
  git('add', '-f', '.');
  git(
    '-c',
    'user.name=Fixture',
    '-c',
    'user.email=test@example.invalid',
    'commit',
    '--no-gpg-sign',
    '-qm',
    'fixture',
  );
  run(process.execPath, [
    cli,
    'analyze',
    '--index-only',
    '--no-share',
    '--skip-fts',
    '--name',
    name,
  ]);
  const file = 'pricing/total.' + ext;
  const raw = run(process.execPath, [
    cli,
    'impact',
    'total',
    '-f',
    file,
    '-r',
    name,
    '--depth',
    '2',
  ]);
  const result = JSON.parse(raw);
  assert.equal(result.error, undefined);
  assert.equal(result.target.filePath, file);
  assert.equal(result.target.name, 'total');
  assert.equal(typeof result.impactedCount, 'number');
  const rows = Object.values(result.byDepth ?? {}).flat();
  assert.equal(rows.length, result.impactedCount);
  return rows.map((r) => [r.depth, r.filePath, r.name, r.relationType].join(' ')).sort();
}

let misses = 0;
try {
  for (const ext of ['mjs', 'ts', 'js']) {
    for (const [kind, statement] of Object.entries(variants)) {
      const name = ext + '-' + kind;
      const dir = join(root, name);
      const before = await fixture(dir, ext, statement, false);
      const after = await fixture(dir + '-changed', ext, statement, true);
      assert.deepEqual(before, [70, 40, 280, 20]);
      assert.deepEqual(after, [71, 41, 287, 20]);
      const expected = callers
        .flatMap((caller, i) =>
          before[i] === after[i]
            ? []
            : [[i === 2 ? 2 : 1, caller + '.' + ext, 'render', 'CALLS'].join(' ')],
        )
        .sort();
      const row = { name, before, after, expected };
      if (cli) {
        row.actual = impact(dir, ext, name);
        row.pass = JSON.stringify(row.actual) === JSON.stringify(expected);
        if (!row.pass) misses++;
      }
      console.log(JSON.stringify(row));
    }
  }
} finally {
  rmSync(root, { recursive: true, force: true, maxRetries: 5, retryDelay: 250 });
}
if (misses) process.exitCode = 1;
