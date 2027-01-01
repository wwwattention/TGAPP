import type { Order } from '@api/types';
import { cart, clearCart, sameCart } from '@cart/cart';
import { haptic } from '@telegram/webApp';

import { pay, type Payment, type Purchase } from './pay';

export interface Running {
  waiting: boolean;
  /** The screen the payment was started from. */
  path: string;
  /** Why it did not work: how it ended or what was thrown. */
  problem: { result: Payment['result'] } | { error: unknown } | null;
}

export interface Sent {
  order: Order;
  path: string;
  /** False when the buyer has put together another cart meanwhile. */
  cartIsSame: boolean;
}

const listeners = new Set<() => void>();
const sentListeners = new Set<(sent: Sent) => void>();
let state: Running = { waiting: false, path: '', problem: null };

export const running = () => state;

export function onRunningChange(notify: () => void) {
  listeners.add(notify);
  return () => listeners.delete(notify);
}

/** The money has left, also when the server has not seen it yet. */
export function onSent(notify: (sent: Sent) => void) {
  sentListeners.add(notify);
  return () => void sentListeners.delete(notify);
}

function set(next: Partial<Running>) {
  state = { ...state, ...next };
  listeners.forEach((notify) => notify());
}

interface Options {
  path: string;
  emulator: boolean;
  /** Runs after the payment, before anybody hears about the end of it. */
  refresh: () => Promise<void>;
}

/**
 * One payment for the whole app. It lives above the screens: the wallet stays open when the
 * buyer goes back, and a second payment must not start next to it.
 */
export async function run(purchase: Purchase, { path, emulator, refresh }: Options) {
  if (state.waiting) return;
  set({ waiting: true, path, problem: null });
  const before = cart();
  const fromCart = purchase.items.every((item) => before[item.slug] === item.quantity);
  try {
    const { result, order } = await pay(purchase, emulator);
    if (result === 'paid' || result === 'pending') {
      if (result === 'paid') haptic.success();
      await refresh();
      const cartIsSame = sameCart(before, cart());
      set({ waiting: false });
      sentListeners.forEach((notify) => notify({ order, path, cartIsSame }));
      if (fromCart && cartIsSame) clearCart();
    } else {
      if (result !== 'cancelled') haptic.error();
      set({ waiting: false, problem: { result } });
    }
  } catch (error) {
    haptic.error();
    // The menu, the ways to pay or the bonuses may have changed since the last answer.
    await refresh();
    set({ waiting: false, problem: { error } });
  }
}
