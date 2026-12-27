import assert from 'node:assert/strict'
import { z as v3 } from 'zod3'
import { z as v4 } from 'zod4'

// Each pair keeps the program and input fixed. The last two are controls.
const cases = [
  ['default after trim', z => z.string().trim().default(' tea ').parse(undefined), 'tea', ' tea '],
  ['optional field default', z => z.object({ page: z.number().default(1).optional() }).parse({}), {}, { page: 1 }],
  ['partial enum record', z => z.record(z.enum(['read', 'write']), z.boolean()).safeParse({ read: true }).success, true, false],
  ['integer above safe range', z => z.number().int().safeParse(2 ** 53).success, true, false],
  ['ordinary integer', z => z.number().int().safeParse(42).success, true, true],
  ['explicit string', z => z.string().trim().default(' tea ').parse(' milk '), 'milk', 'milk']
]

for (const [name, run, oldValue, newValue] of cases) {
  const before = run(v3)
  const after = run(v4)
  assert.deepEqual(before, oldValue, name + ' on 3.25.76')
  assert.deepEqual(after, newValue, name + ' on 4.1.12')
  console.log(name, JSON.stringify(before), '->', JSON.stringify(after))
}

// Two ways to retain the earlier behavior under v4.
assert.equal(v4.string().trim().prefault(' tea ').parse(undefined), 'tea')
assert.deepEqual(v4.partialRecord(v4.enum(['read', 'write']), v4.boolean()).parse({ read: true }), { read: true })
