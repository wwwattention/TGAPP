import { beforeEach, expect, test, vi } from 'vitest';

import { cart, clearCart, setQuantity } from '@cart/cart';

import { pay, type Payment, type Purchase } from './pay';
import { onSent, run, running } from './running';

vi.mock('./pay', () => ({ pay: vi.fn() }));
vi.mock('@session/remember', () => ({
  recall: (_: string, otherwise: unknown) => otherwise,
  remember: vi.fn(),
}));
vi.mock('@telegram/webApp', () => ({ haptic: { success: vi.fn(), error: vi.fn() } }));

const latte: Purchase = { items: [{ slug: 'latte', quantity: 1 }], method: 'ton' };
const options = { path: '/order', emulator: false, refresh: () => Promise.resolve() };

/** The wallet is open until the test closes it. */
function openWallet() {
  let close!: (result: Payment['result']) => void;
  vi.mocked(pay).mockReturnValue(
    new Promise((resolve) => {
      close = (result) => resolve({ result, order: { code: 'a1' } } as Payment);
    }),
  );
  return (result: Payment['result']) => close(result);
}

beforeEach(() => {
  vi.mocked(pay).mockReset();
  clearCart();
  setQuantity('latte', 1);
});

test('a second payment does not start while the first one runs', async () => {
  const close = openWallet();
  const first = run(latte, options);
  await run(latte, options);

  expect(pay).toHaveBeenCalledTimes(1);
  expect(running().waiting).toBe(true);

  close('pending');
  await first;
  expect(running().waiting).toBe(false);
  expect(cart()).toEqual({});
});

test('a cart put together meanwhile stays', async () => {
  const heard = vi.fn();
  const stop = onSent(heard);
  const close = openWallet();
  const payment = run(latte, options);
  setQuantity('donut', 2);
  close('paid');
  await payment;
  stop();

  expect(cart()).toEqual({ latte: 1, donut: 2 });
  expect(heard).toHaveBeenCalledWith(expect.objectContaining({ cartIsSame: false }));
});

test('buying the guide leaves the cart alone', async () => {
  const close = openWallet();
  const guide: Purchase = { items: [{ slug: 'guide', quantity: 1 }], method: 'stars' };
  const payment = run(guide, options);
  close('paid');
  await payment;

  expect(cart()).toEqual({ latte: 1 });
});

test('a cancelled payment keeps the cart and says why', async () => {
  const close = openWallet();
  const payment = run(latte, options);
  close('cancelled');
  await payment;

  expect(running().problem).toEqual({ result: 'cancelled' });
  expect(cart()).toEqual({ latte: 1 });
});
