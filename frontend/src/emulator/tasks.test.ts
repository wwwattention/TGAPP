import { expect, test } from 'vitest';

import { TASKS, tasksDoneBy } from './tasks';

const call = (path: string, answer: unknown, status = 200) =>
  tasksDoneBy({ method: 'GET', path, answer, status });

test('an order counts once it is paid', () => {
  expect(call('orders/a1/', { method: 'card', status: 'pending' })).toEqual([]);
  expect(call('orders/a1/', { method: 'card', status: 'paid' })).toEqual(['card']);
  expect(call('orders/', { order: { method: 'ton', status: 'paid' } })).toEqual(['ton']);
});

test('what was done in the admin is seen in the list of orders', () => {
  const results = [
    { method: 'stars', status: 'refunded', step: null },
    { method: 'card', status: 'paid', step: 'delivered' },
  ];
  expect(call('orders/', { results })).toEqual(['refund', 'card', 'delivered']);
});

test('a refusal proves nothing', () => {
  expect(call('orders/', { code: 'not_sold' }, 409)).toEqual([]);
});

// Only the names, nothing is loaded.
const files = Object.keys(
  import.meta.glob(['../../../backend/shop/services/*.py', '../styles/*.css']),
).map((path) => path.replace(/^(\.\.\/)+/, ''));

test.each(Object.values(TASKS))('the file of "$title" exists', ({ file }) => {
  expect(files.some((path) => file.endsWith(path))).toBe(true);
});
