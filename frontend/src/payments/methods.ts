import type { AppConfig, Method, User } from '@api/types';

/** Bonuses are offered only when they cover the whole order. */
export const methodsFor = (total: number, config: AppConfig, user: User): Method[] =>
  config.methods.filter((method) => method !== 'bonuses' || user.bonuses >= total);

/** Rounded up to 0.01 TON like on the server, which has the last word. */
export function tonEstimate(cents: number, rate: string | null): number | null {
  if (!rate) return null;
  // Without the small step back 3.90 could become 3.91: floats are not exact.
  return Math.ceil(cents / Number(rate) - 1e-6) / 100;
}
