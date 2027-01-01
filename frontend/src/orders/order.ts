import type { Order, Step } from '@api/types';

export const STEPS: Step[] = ['making', 'on_the_way', 'delivered'];

/** Money that has not been seen yet, or goods that have not arrived. */
export const isUnderWay = ({ status, step }: Order) =>
  status === 'pending' || (step !== null && step !== 'delivered');

/** Nothing changes by itself any more, so there is no need to ask the server. */
export const isFinished = ({ status, step }: Order) =>
  status === 'refunded' || (status === 'paid' && (step === null || step === 'delivered'));

const MINUTE = 60_000;

/** After so long a payment is not just slow. */
const LATE = 10 * MINUTE;

const age = ({ created_at }: Order, now: number) => now - Date.parse(created_at);

export const isLate = (order: Order, now: number) =>
  order.status === 'pending' && age(order, now) > LATE;

/** How long to wait before asking the server again. Money is looked for less and less often. */
export function pauseFor(order: Order, now: number): number {
  if (order.status !== 'pending') return 8_000;
  if (age(order, now) < MINUTE) return 2_000;
  return isLate(order, now) ? 30_000 : 6_000;
}

export type OrderState = 'pending' | 'refunding' | 'refunded' | 'digital' | Step;

/** One word for what to tell the buyer. */
export const stateOf = ({ status, step }: Order): OrderState =>
  status === 'paid' ? (step ?? 'digital') : status;
