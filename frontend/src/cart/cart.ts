import type { Product } from '@api/types';
import { recall, remember } from '@session/remember';

/** Slugs and quantities only: names and prices always come from the server. */
export type Cart = Readonly<Record<string, number>>;

export interface CartLine {
  product: Product;
  quantity: number;
}

/** The server refuses more. */
export const MAX_QUANTITY = 20;

const NAME = 'cart';
const listeners = new Set<() => void>();
let current = recall<Cart>(NAME, {});

export const cart = () => current;

export function onCartChange(notify: () => void) {
  listeners.add(notify);
  return () => listeners.delete(notify);
}

function save(next: Cart) {
  current = next;
  remember(NAME, next);
  listeners.forEach((notify) => notify());
}

export function setQuantity(slug: string, quantity: number) {
  // In place, so a line does not jump to the end of the order.
  const next = { ...current, [slug]: Math.min(quantity, MAX_QUANTITY) };
  if (quantity <= 0) delete next[slug];
  save(next);
}

export const sameCart = (a: Cart, b: Cart) =>
  Object.keys(a).length === Object.keys(b).length &&
  Object.entries(a).every(([slug, quantity]) => b[slug] === quantity);

export const clearCart = () => save({});

/** What can still be bought: goods that are no longer sold drop out. */
export const linesOf = (items: Cart, products: Product[]): CartLine[] =>
  Object.entries(items).flatMap(([slug, quantity]) => {
    const product = products.find((one) => one.slug === slug && one.kind === 'goods');
    return product ? [{ product, quantity }] : [];
  });

export const totalOf = (lines: CartLine[]) =>
  lines.reduce((sum, { product, quantity }) => sum + (product.price ?? 0) * quantity, 0);
