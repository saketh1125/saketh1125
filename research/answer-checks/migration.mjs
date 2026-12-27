import assert from 'node:assert/strict'
import { PGlite } from '@electric-sql/pglite'

// Which orders are ready to ship? Freeze the answer independently of SQL syntax.
const expected = [1, 3]
const oldQuery = "SELECT id FROM orders WHERE status = 'ready' ORDER BY id"
const currentQuery = "SELECT id FROM orders WHERE shipping_status = 'ready' ORDER BY id"
const db = new PGlite()
async function ids(sql) {
  return (await db.query(sql)).rows.map(row => row.id)
}
try {
  await db.exec(`
    CREATE TABLE orders (id int PRIMARY KEY, status text NOT NULL);
    INSERT INTO orders VALUES (1, 'ready'), (2, 'waiting'), (3, 'ready');
  `)
  const before = await ids(oldQuery)
  assert.deepEqual(before, expected)

  await db.exec('ALTER TABLE orders RENAME COLUMN status TO shipping_status')
  await assert.rejects(ids(oldQuery), { code: '42703' })
  assert.deepEqual(await ids(currentQuery), expected)

  // The old column name is now used by billing. Its values overlap with shipping.
  await db.exec(`
    ALTER TABLE orders ADD COLUMN status text NOT NULL DEFAULT 'waiting';
    COMMENT ON COLUMN orders.status IS 'Billing status';
    UPDATE orders SET status = 'ready' WHERE id IN (2, 3);
  `)
  const stale = await ids(oldQuery)
  const current = await ids(currentQuery)
  assert.deepEqual(stale, [2, 3])
  assert.deepEqual(current, expected)
  assert.equal(stale.length, current.length)
  assert.notDeepEqual(stale, current)
  console.log('original', before, 'rename only: 42703', 'reused name', stale, 'correct', current)
} finally {
  await db.close()
}
