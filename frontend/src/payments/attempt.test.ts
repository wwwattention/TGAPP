import { beforeEach, expect, test, vi } from 'vitest';

import type { Purchase } from './pay';

const storage = new Map<string, string>();
vi.stubGlobal('localStorage', {
  getItem: (key: string) => storage.get(key) ?? null,
  setItem: (key: string, value: string) => storage.set(key, value),
});
vi.mock('@telegram/webApp', () => ({
  webApp: { initDataUnsafe: { user: { id: 7 } } },
}));

const latte: Purchase = {
  items: [{ slug: 'latte', quantity: 1 }],
  method: 'bonuses',
  address: 'Home',
};
const guide: Purchase = { items: [{ slug: 'guide', quantity: 1 }], method: 'stars' };

/** The module keeps nothing but the storage, like after a reload of the app. */
const load = () => {
  vi.resetModules();
  return import('./attempt');
};

beforeEach(() => storage.clear());

test('a retry has the same key, also after a reload', async () => {
  const { keyOf } = await load();
  const key = keyOf(latte);
  expect(keyOf({ ...latte })).toBe(key);
  const { keyOf: keyAfter, unfinishedPurchase } = await load();
  expect(unfinishedPurchase()).toEqual(latte);
  expect(keyAfter(latte)).toBe(key);
});

test.each([
  { items: [{ slug: 'latte', quantity: 2 }] },
  { method: 'card' as const },
  { address: 'Work' },
  { comment: 'Ring twice' },
])('%o makes a new attempt', async (change) => {
  const { keyOf } = await load();
  expect(keyOf(latte)).not.toBe(keyOf({ ...latte, ...change }));
});

test('the same purchase after a payment is a new one', async () => {
  const { keyOf, endAttempt } = await load();
  const key = keyOf(latte);
  endAttempt(latte);
  expect(keyOf(latte)).not.toBe(key);
});

test('buying the guide does not forget the attempt with the cart', async () => {
  const { keyOf } = await load();
  const key = keyOf(latte);
  keyOf(guide);
  expect(keyOf(latte)).toBe(key);
});
