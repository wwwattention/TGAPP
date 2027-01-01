/**
 * The part of https://core.telegram.org/bots/webapps that the app uses.
 * Add a line here when you need more.
 */
export interface WebApp {
  initData: string;
  initDataUnsafe: { user?: { id: number; language_code?: string } };
  colorScheme: 'light' | 'dark';
  platform: string;
  isVersionAtLeast(version: string): boolean;
  ready(): void;
  expand(): void;
  requestFullscreen(): void;
  disableVerticalSwipes(): void;
  setHeaderColor(color: string): void;
  setBackgroundColor(color: string): void;
  setBottomBarColor(color: string): void;
  onEvent(event: 'themeChanged', handler: () => void): void;
  offEvent(event: 'themeChanged', handler: () => void): void;
  openInvoice(url: string, onClose: (status: InvoiceStatus) => void): void;
  openTelegramLink(url: string): void;
  BackButton: {
    show(): void;
    hide(): void;
    onClick(handler: () => void): void;
    offClick(handler: () => void): void;
  };
  MainButton: {
    setParams(params: MainButtonParams): void;
    showProgress(leaveActive?: boolean): void;
    hideProgress(): void;
    onClick(handler: () => void): void;
    offClick(handler: () => void): void;
  };
  HapticFeedback: {
    impactOccurred(style: 'light' | 'medium' | 'heavy' | 'rigid' | 'soft'): void;
    notificationOccurred(type: 'error' | 'success' | 'warning'): void;
    selectionChanged(): void;
  };
}

export interface MainButtonParams {
  text?: string;
  color?: string;
  text_color?: string;
  is_visible?: boolean;
  is_active?: boolean;
}

export type InvoiceStatus = 'paid' | 'cancelled' | 'failed' | 'pending';

declare global {
  interface Window {
    Telegram?: { WebApp: WebApp };
  }
}

const app = window.Telegram?.WebApp;

/** Signed by Telegram, the server checks it. Empty in a plain browser. */
export const initData = app?.initData ?? '';

export const isInTelegram = Boolean(initData);

/** Only this module reads window.Telegram. Check isInTelegram before the first use. */
export const webApp = app as WebApp;

function supports(version: string) {
  return isInTelegram && webApp.isVersionAtLeast(version);
}

export const haptic = {
  tap: () => supports('6.1') && webApp.HapticFeedback.impactOccurred('light'),
  select: () => supports('6.1') && webApp.HapticFeedback.selectionChanged(),
  success: () => supports('6.1') && webApp.HapticFeedback.notificationOccurred('success'),
  error: () => supports('6.1') && webApp.HapticFeedback.notificationOccurred('error'),
};

export function openInvoice(link: string): Promise<InvoiceStatus> {
  return new Promise((resolve) => webApp.openInvoice(link, resolve));
}

/** Opens the list of chats, the user picks who gets the link. */
export function share(url: string, text: string) {
  const query = new URLSearchParams({ url, text });
  webApp.openTelegramLink(`https://t.me/share/url?${query}`);
}

const PHONES = ['ios', 'android', 'android_x'];

export function start() {
  webApp.ready();
  webApp.expand();
  // On a computer the app stays a window, a phone screen would look stretched there.
  if (supports('8.0') && PHONES.includes(webApp.platform)) webApp.requestFullscreen();
  // Without this a swipe down inside a list closes the whole app.
  if (supports('7.7')) webApp.disableVerticalSwipes();
}

/** The parts of Telegram around the app: the header, what shows behind it, the bottom bar. */
export function paintFrame(header: string, page: string) {
  if (supports('6.1')) {
    webApp.setHeaderColor(header);
    webApp.setBackgroundColor(page);
  }
  if (supports('7.10')) webApp.setBottomBarColor(page);
}
