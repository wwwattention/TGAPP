import { beforeEach, expect, test, vi } from 'vitest';

import type { Product } from '@api/types';

const storage = new Map<string, string>();
vi.stubGlobal('localStorage', {
  getItem: (key: string) => storage.get(key) ?? null,
  setItem: (key: string, value: string) => storage.set(key, value),
});
vi.mock('@telegram/webApp', () => ({
  webApp: { initDataUnsafe: { user: { id: 7 } } },
}));

const goods = (slug: string, price: number) =>
  ({ slug, price, kind: 'goods' }) as Product;
const menu = [goods('latte', 450), goods('croissant', 340)];

/** The module reads the storage when it loads, like after a reload of the app. */
const load = () => {
  vi.resetModules();
  return import('./cart');
};

beforeEach(() => storage.clear());

test('the total counts every piece', async () => {
  const { cart, linesOf, setQuantity, totalOf } = await load();
  setQuantity('latte', 2);
  setQuantity('croissant', 1);
  expect(totalOf(linesOf(cart(), menu))).toBe(1240);
});

test('zero takes the line away', async () => {
  const { cart, setQuantity } = await load();
  setQuantity('latte', 1);
  setQuantity('latte', 0);
  expect(cart()).toEqual({});
});

test('there is no more than the server accepts', async () => {
  const { cart, setQuantity } = await load();
  setQuantity('latte', 21);
  expect(cart()).toEqual({ latte: 20 });
});

test('the cart survives a reload', async () => {
  (await load()).setQuantity('latte', 2);
  expect((await load()).cart()).toEqual({ latte: 2 });
});

test('goods that are no longer sold drop out', async () => {
  const { linesOf } = await load();
  expect(linesOf({ latte: 1, tea: 3 }, menu)).toEqual([
    { product: menu[0], quantity: 1 },
  ]);
});

test('a broken record in the storage is an empty cart', async () => {
  storage.set('cart:7', '{oops');
  expect((await load()).cart()).toEqual({});
});
