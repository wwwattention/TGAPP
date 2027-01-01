import { afterEach, beforeEach, expect, test, vi } from 'vitest';

import { api, ApiError } from '@api/client';
import type { Method } from '@api/types';
import { type InvoiceStatus, openInvoice } from '@telegram/webApp';

import { pay } from './pay';

vi.mock('@telegram/webApp', () => ({ initData: '', openInvoice: vi.fn() }));
vi.mock('@session/remember', () => ({ recall: () => null, remember: vi.fn() }));
vi.mock('@i18n/language', () => ({ language: () => 'en' }));

const get = vi.spyOn(api, 'get');
const post = vi.spyOn(api, 'post');

const order = (method: Method, status: string) => ({ code: 'a1', method, status });
const buy = (method: Method) =>
  pay({ items: [{ slug: 'latte', quantity: 1 }], method }, false);

async function payInWindow(method: 'card' | 'stars', closedAs: InvoiceStatus) {
  post.mockResolvedValue({
    order: order(method, 'pending'),
    invoice_link: 'https://t.me/$x',
  });
  vi.mocked(openInvoice).mockResolvedValue(closedAs);
  const payment = buy(method);
  await vi.runAllTimersAsync();
  return (await payment).result;
}

beforeEach(() => vi.useFakeTimers());
afterEach(() => {
  vi.useRealTimers();
  vi.resetAllMocks();
});

test('bonuses are paid at once, without a window', async () => {
  post.mockResolvedValue({ order: order('bonuses', 'paid') });

  expect((await buy('bonuses')).result).toBe('paid');
  expect(openInvoice).not.toHaveBeenCalled();
});

test('the order is paid only when the server says so', async () => {
  get
    .mockResolvedValueOnce(order('card', 'pending'))
    .mockResolvedValueOnce(order('card', 'paid'));

  expect(await payInWindow('card', 'paid')).toBe('paid');
  expect(get).toHaveBeenCalledTimes(2);
});

test('a closed window is a cancelled payment', async () => {
  expect(await payInWindow('card', 'cancelled')).toBe('cancelled');
  expect(get).not.toHaveBeenCalled();
});

test('a lost network does not turn a payment into a failure', async () => {
  get
    .mockRejectedValueOnce(new ApiError(0, 'offline'))
    .mockResolvedValue(order('stars', 'paid'));

  expect(await payInWindow('stars', 'paid')).toBe('paid');
});

test('a payment nobody has confirmed yet is pending', async () => {
  get.mockResolvedValue(order('stars', 'pending'));

  expect(await payInWindow('stars', 'paid')).toBe('pending');
});

test('an old attempt that cannot be paid any more makes place for a new one', async () => {
  post
    .mockResolvedValueOnce({ order: order('ton', 'pending') })
    .mockResolvedValueOnce({ order: order('ton', 'paid') });

  expect((await buy('ton')).result).toBe('paid');

  const keys = post.mock.calls.map(([, body]) => (body as { key: string }).key);
  expect(keys[0]).not.toBe(keys[1]);
});
