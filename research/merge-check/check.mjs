// Contract for this toy API: the report lists a ticket iff its current status is closed.
// The checker is given the API, not a list of new states or expected failures.
import { createTicket, actions } from './ticket.mjs';
import { closedIds } from './report.mjs';

const queue = [{ ticket: createTicket(7), steps: [] }];
const seen = new Set();
const witnesses = [];
for (const {ticket, steps} of queue) {
  const state = JSON.stringify(ticket);
  if (seen.has(state)) continue;
  seen.add(state);
  if (seen.size > 64) throw new Error('State budget reached. Result incomplete.');
  const expected = ticket.status === 'closed' ? [ticket.id] : [];
  const actual = closedIds([ticket]);
  if (JSON.stringify(actual) !== JSON.stringify(expected)) {
    witnesses.push({steps, ticket, expected, actual});
  }
  for (const [name, transition] of Object.entries(actions)) {
    const next = transition(structuredClone(ticket));
    queue.push({ticket: next, steps: [...steps, name]});
  }
}
console.log(JSON.stringify({states: seen.size, witnesses}));
