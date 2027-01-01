import { expect, test } from 'vitest';

import type { Order } from '@api/types';

import { isFinished, isLate, isUnderWay, pauseFor, stateOf } from './order';

const order = (status: Order['status'], step: Order['step']) =>
  ({ status, step }) as Order;

test.each([
  [order('pending', null), 'pending', true, false],
  [order('paid', 'making'), 'making', true, false],
  [order('paid', 'on_the_way'), 'on_the_way', true, false],
  [order('paid', 'delivered'), 'delivered', false, true],
  [order('paid', null), 'digital', false, true],
  [order('refunding', null), 'refunding', false, false],
  [order('refunded', null), 'refunded', false, true],
])('%o is %s', (given, state, underWay, finished) => {
  expect(stateOf(given)).toBe(state);
  expect(isUnderWay(given)).toBe(underWay);
  expect(isFinished(given)).toBe(finished);
});

test('money is looked for less often with time, and after ten minutes it is late', () => {
  const created_at = '2026-01-01T12:00:00Z';
  const pending = { ...order('pending', null), created_at };
  const after = (minutes: number) => Date.parse(created_at) + minutes * 60_000;

  const pauses = [0, 5, 11].map((minutes) => pauseFor(pending, after(minutes)));
  expect(pauses).toEqual([...pauses].sort((a, b) => a - b));
  expect(new Set(pauses).size).toBe(3);

  expect(isLate(pending, after(9))).toBe(false);
  expect(isLate(pending, after(11))).toBe(true);
  expect(isLate({ ...pending, status: 'paid' }, after(11))).toBe(false);
});
