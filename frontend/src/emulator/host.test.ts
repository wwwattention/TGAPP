import { beforeEach, expect, test, vi } from 'vitest';

import { createHost, type HostHandlers, launchUrl, THEMES } from './host';

const postMessage = vi.fn<(message: string) => void>();
const app = { postMessage } as unknown as Window;
let page: EventTarget;

function startHost(handlers: Partial<HostHandlers> = {}) {
  const silent: HostHandlers = {
    onBackButton: vi.fn(),
    onMainButton: vi.fn(),
    onInvoice: vi.fn(),
    onHaptic: vi.fn(),
    onColor: vi.fn(),
    onLink: vi.fn(),
    onClose: vi.fn(),
    onEvent: vi.fn(),
  };
  const host = createHost(
    () => app,
    () => 'dark',
    { ...silent, ...handlers },
  );
  host.listen();
  return host;
}

/** What telegram-web-app.js does inside the frame. */
function appSays(eventType: string, eventData: unknown = '', source = app) {
  const data = JSON.stringify({ eventType, eventData });
  page.dispatchEvent(Object.assign(new Event('message'), { data, source }));
}

const lastAnswer = () => JSON.parse(postMessage.mock.lastCall![0]) as unknown;

beforeEach(() => {
  page = new EventTarget();
  vi.stubGlobal('window', page);
  vi.stubGlobal('location', { origin: 'http://localhost' });
  postMessage.mockClear();
});

test('the app asks for the theme and gets the current one', () => {
  startHost();
  appSays('web_app_request_theme');
  expect(lastAnswer()).toEqual({
    eventType: 'theme_changed',
    eventData: { theme_params: THEMES.dark },
  });
});

test('an invoice is opened by its slug and closed with a status', () => {
  const onInvoice = vi.fn();
  const host = startHost({ onInvoice });

  appSays('web_app_open_invoice', { slug: 'dev-a1' });
  expect(onInvoice).toHaveBeenCalledWith('dev-a1');

  host.closeInvoice('dev-a1', 'paid');
  expect(lastAnswer()).toEqual({
    eventType: 'invoice_closed',
    eventData: { slug: 'dev-a1', status: 'paid' },
  });
});

test('the main button is drawn by Telegram and pressed in Telegram', () => {
  const onMainButton = vi.fn();
  const host = startHost({ onMainButton });

  const button = { is_visible: true, is_active: true, text: 'Pay $4.50' };
  appSays('web_app_setup_main_button', button);
  expect(onMainButton).toHaveBeenCalledWith(button);

  host.pressMainButton();
  expect(lastAnswer()).toEqual({ eventType: 'main_button_pressed', eventData: {} });
});

test('a colour can be named by its part of the theme', () => {
  const onColor = vi.fn();
  startHost({ onColor });

  appSays('web_app_set_header_color', { color_key: 'bg_color' });
  appSays('web_app_set_header_color', { color: '#b9a5ff' });

  expect(onColor.mock.calls).toEqual([
    ['header', THEMES.dark.bg_color],
    ['header', '#b9a5ff'],
  ]);
});

test('messages of other windows are ignored', () => {
  const onEvent = vi.fn();
  startHost({ onEvent });
  appSays('web_app_close', '', {} as Window);
  expect(onEvent).not.toHaveBeenCalled();
});

test('the launch address carries init data the way Telegram does', () => {
  const params = new URLSearchParams(launchUrl('user=1&hash=ab', 'light').split('#')[1]);
  expect(params.get('tgWebAppData')).toBe('user=1&hash=ab');
  expect(JSON.parse(params.get('tgWebAppThemeParams')!)).toEqual(THEMES.light);
});
