import type { Checkout, Order, Page } from '@api/types';

import type { ApiCall } from './watchApi';

export const TASKS = {
  card: {
    title: 'Order a coffee and pay by card',
    file: 'backend/shop/services/card.py',
  },
  ton: { title: 'Pay for an order with Gram', file: 'backend/shop/services/ton.py' },
  stars: { title: 'Buy the guide for Stars', file: 'backend/shop/services/stars.py' },
  refund: { title: 'Refund it in the admin', file: 'backend/shop/services/refunds.py' },
  delivered: {
    title: 'Move an order to Delivered in the admin',
    file: 'backend/shop/services/orders.py',
  },
  invite: { title: 'Invite a friend', file: 'backend/shop/services/bonuses.py' },
  theme: { title: 'Switch the theme', file: 'frontend/src/styles/tokens.css' },
};

export type TaskId = keyof typeof TASKS;

function doneByOrder({ method, status, step }: Order): TaskId[] {
  if (status === 'refunding' || status === 'refunded') return ['refund'];
  if (status !== 'paid') return [];
  const done: TaskId[] = method === 'bonuses' ? [] : [method];
  return step === 'delivered' ? [...done, 'delivered'] : done;
}

/** Which tasks an answer of the server proves to be done. */
export function tasksDoneBy({ path, status, answer }: ApiCall): TaskId[] {
  if (!path.startsWith('orders/') || status >= 400) return [];
  if (typeof answer !== 'object' || !answer) return [];
  if ('results' in answer) return (answer as Page<Order>).results.flatMap(doneByOrder);
  return doneByOrder('order' in answer ? (answer as Checkout).order : (answer as Order));
}
