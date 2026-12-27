"""Run with Python 3.10+, Git 2.38+ and Node 22+. No packages or network needed."""
import json
import os
import re
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
TICKETS = """export function createTicket(id) {
  return { id, status: 'open', closedAt: null }
}
export const actions = {
  close: t => t.status === 'open' ? { ...t, status: 'closed', closedAt: 42 } : t,
%s}
"""
TEST = """import assert from 'node:assert/strict'
import test from 'node:test'
import { createTicket, actions } from './ticket.mjs'
"""
BASE = {
    'ticket.mjs': TICKETS % '',
    'base.test.mjs': TEST + """test('close an open ticket', () => {
  const ticket = createTicket(1)
  assert.equal(ticket.status, 'open')
  assert.deepEqual(actions.close(ticket), {id: 1, status: 'closed', closedAt: 42})
})
""",
}
PRODUCERS = {
    'pause': (
        "t.status === 'open' ? { ...t, status: 'paused' } : t",
        "assert.equal(actions.pause(createTicket(1)).status, 'paused')",
    ),
    'archive': (
        "t.status === 'closed' ? { ...t, status: 'archived' } : t",
        "assert.deepEqual(actions.archive(actions.close(createTicket(1))), "
        "{id: 1, status: 'archived', closedAt: 42})",
    ),
    'tag': (
        "{ ...t, tagged: true }",
        "assert.deepEqual(actions.tag(createTicket(1)), {...createTicket(1), tagged: true})",
    ),
}
REPORTS = {
    'non-open': "t.status !== 'open'",
    'timestamp': 't.closedAt != null',
    'exact': "t.status === 'closed'",
}
REPORT_TEST = TEST + """import { closedIds } from './report.mjs'
test('list tickets currently closed', () => {
  const tickets = [createTicket(2), actions.close(createTicket(3))]
  assert.deepEqual(closedIds(tickets), [3])
})
"""


def experiment(root):
    env = {k: v for k, v in os.environ.items() if not k.startswith('GIT_')}
    env.update(GIT_CONFIG_NOSYSTEM='1', GIT_CONFIG_GLOBAL=os.devnull,
               GIT_AUTHOR_NAME='Example', GIT_AUTHOR_EMAIL='test@example.invalid',
               GIT_COMMITTER_NAME='Example', GIT_COMMITTER_EMAIL='test@example.invalid')

    def run(*args):
        p = subprocess.run(args, cwd=root, env=env, capture_output=True, text=True, timeout=30)
        if p.returncode:
            raise RuntimeError(f"{args} failed\n{p.stdout}\n{p.stderr}")
        return p.stdout.strip()

    def git(*args):
        return run('git', *args)

    def commit(branch, files):
        if branch != 'main':
            git('switch', '-qc', branch, 'main')
        for name, code in files.items():
            (root/name).write_text(code, encoding='utf8')
        git('add', '--', *files)
        git('commit', '-qm', branch)

    def tests(count):
        tap = run('node', '--test', '--test-reporter=tap',
                  *sorted(p.name for p in root.glob('*.test.mjs')))
        if not re.search(rf'^# pass {count}$', tap, re.M) or '# fail 0' not in tap:
            raise RuntimeError(tap)

    def explore():
        check = (HERE/'check.mjs').read_text(encoding='utf8')
        return json.loads(run('node', '--input-type=module', '-e', check))

    git('init', '--template=', '-q', '-b', 'main')
    commit('main', BASE)
    tests(1)
    for name, (body, assertion) in PRODUCERS.items():
        commit(name, {
            'ticket.mjs': TICKETS % f'  {name}: t => ({body}),\n',
            'action.test.mjs': TEST + f"test('{name}', () => {{ {assertion} }})\n",
        })
        tests(2)
    for name, rule in REPORTS.items():
        commit(name, {
            'report.mjs': f'export function closedIds(ts) {{ return ts.filter(t => {rule}).map(t => t.id) }}\n',
            'report.test.mjs': REPORT_TEST,
        })
        tests(2)
        if explore()['witnesses']:
            raise AssertionError('Report already failed on its parent')

    observations = []
    for action in PRODUCERS:
        for report in REPORTS:
            git('switch', '--detach', '-q', report)
            git('merge', '--no-ff', '-qm', 'combine', action)
            parents = git('show', '-s', '--format=%P').split()
            if parents != [git('rev-parse', report), git('rev-parse', action)] or git('ls-files', '-u'):
                raise AssertionError('Expected a clean two-parent merge')
            tests(3)
            row = dict(action=action, report=report, passed=3, **explore())
            observations.append(row)
    return observations


if __name__ == '__main__':
    with TemporaryDirectory(prefix='merge-check-') as folder:
        rows = experiment(Path(folder))
    for row in rows:
        print(json.dumps(row, separators=(',', ':')))
    # Separate expectations check the measurement. They are never given to check.mjs.
    observed = {(r['action'], r['report']): [w['steps'] for w in r['witnesses']]
                for r in rows if r['witnesses']}
    if len(rows) != 9 or observed != {
        ('pause', 'non-open'): [['pause']],
        ('archive', 'non-open'): [['close', 'archive']],
        ('archive', 'timestamp'): [['close', 'archive']],
    }:
        raise AssertionError(observed)
