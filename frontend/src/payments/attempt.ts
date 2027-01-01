import type { Method } from '@api/types';
import { recall, remember } from '@session/remember';

import type { Purchase } from './pay';

interface Attempt {
  purchase: Purchase;
  key: string;
}

/** Also in memory: a phone with a full storage must not pay twice either. */
const attempts = new Map<string, Attempt>();

const nameOf = (method: Method) => (method === 'stars' ? 'attempt-stars' : 'attempt');

const lastOf = (method: Method) =>
  attempts.get(nameOf(method)) ?? recall<Attempt | null>(nameOf(method), null);

const textOf = ({ items, method, address, comment }: Purchase) =>
  JSON.stringify([items, method, address, comment]);

/** Goods that were not paid to the end. The form starts from here, also after a reload. */
export const unfinishedPurchase = () => lastOf('card')?.purchase;

/**
 * One key for one attempt to buy. The answer to a payment can get lost on the way, then the
 * same purchase with the same key finds the order that already exists.
 */
export function keyOf(purchase: Purchase): string {
  const last = lastOf(purchase.method);
  if (last && textOf(last.purchase) === textOf(purchase)) return last.key;
  const attempt = { purchase, key: crypto.randomUUID() };
  attempts.set(nameOf(purchase.method), attempt);
  remember(nameOf(purchase.method), attempt);
  return attempt.key;
}

/** The money has left. The same purchase is a new one from now on. */
export function endAttempt({ method }: Purchase) {
  attempts.delete(nameOf(method));
  remember(nameOf(method), null);
}
