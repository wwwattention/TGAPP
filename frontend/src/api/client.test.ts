import { afterEach, expect, test, vi } from 'vitest';

import { api } from './client';

vi.mock('@telegram/webApp', () => ({ initData: 'signed' }));
vi.mock('@i18n/language', () => ({ language: () => 'ru' }));

const answer = (status: number, body: string) =>
  vi.stubGlobal('fetch', vi.fn().mockResolvedValue(new Response(body, { status })));

afterEach(() => vi.unstubAllGlobals());

test('every request carries the signature of Telegram and the language', async () => {
  answer(200, '{"bonuses":5}');

  expect(await api.get('me/')).toEqual({ bonuses: 5 });

  const [url, request] = vi.mocked(fetch).mock.calls[0];
  expect(url).toBe('/api/me/');
  expect(request?.headers).toMatchObject({
    Authorization: 'tma signed',
    'Accept-Language': 'ru',
  });
});

test('a refusal keeps the code of the server', async () => {
  answer(409, '{"code":"already_owned"}');
  await expect(api.post('orders/')).rejects.toMatchObject({
    status: 409,
    code: 'already_owned',
  });
});

test('an error page instead of JSON is an unknown error', async () => {
  answer(502, '<html>Bad gateway</html>');
  await expect(api.get('me/')).rejects.toMatchObject({ status: 502, code: 'unknown' });
});

test('no network is offline', async () => {
  vi.stubGlobal('fetch', vi.fn().mockRejectedValue(new TypeError('Failed to fetch')));
  await expect(api.get('me/')).rejects.toMatchObject({ status: 0, code: 'offline' });
});
