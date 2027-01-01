/**
 * Speaks to the Mini App the way Telegram Web does.
 *
 * telegram-web-app.js, when it runs in a frame, posts {eventType, eventData} to
 * the parent window and listens for the same shape back. The app therefore runs
 * Telegram's real script and does not know that it is being emulated.
 */
import type { InvoiceStatus } from '@telegram/webApp';

export type Theme = 'light' | 'dark';

/** How the payment window can end. */
export type InvoiceAnswer = Exclude<InvoiceStatus, 'pending'>;

export const THEMES: Record<Theme, Record<string, string>> = {
  light: { bg_color: '#ffffff', text_color: '#000000', secondary_bg_color: '#f1f1f4' },
  dark: { bg_color: '#17212b', text_color: '#f5f5f5', secondary_bg_color: '#232e3c' },
};

/** What the app has told Telegram about its big bottom button. */
export interface PhoneButton {
  is_visible: boolean;
  is_active?: boolean;
  is_progress_visible?: boolean;
  text?: string;
  color?: string;
  text_color?: string;
}

export type FramePart = 'header' | 'page' | 'bottom';

export interface HostHandlers {
  onBackButton: (visible: boolean) => void;
  onMainButton: (button: PhoneButton) => void;
  onInvoice: (slug: string) => void;
  onHaptic: (data: {
    type: string;
    impact_style?: string;
    notification_type?: string;
  }) => void;
  onColor: (part: FramePart, color: string) => void;
  onLink: (url: string) => void;
  onClose: () => void;
  /** Everything the app has asked for, to show in a log. */
  onEvent: (name: string, data: unknown) => void;
}

type EventData = Record<string, unknown>;

export function createHost(
  frame: () => Window | null,
  theme: () => Theme,
  on: HostHandlers,
) {
  const send = (eventType: string, eventData: EventData = {}) =>
    frame()?.postMessage(JSON.stringify({ eventType, eventData }), location.origin);

  /** The app names either a colour or a part of the theme. */
  const colorOf = ({ color, color_key }: EventData) =>
    (color as string | undefined) ?? THEMES[theme()][color_key as string];

  const replies: Record<string, (data: EventData) => void> = {
    web_app_request_theme: () => send('theme_changed', { theme_params: THEMES[theme()] }),
    web_app_request_viewport: () =>
      send('viewport_changed', { is_expanded: true, is_state_stable: true }),
    web_app_request_safe_area: () =>
      send('safe_area_changed', { top: 0, bottom: 0, left: 0, right: 0 }),
    web_app_request_content_safe_area: () =>
      send('content_safe_area_changed', { top: 0, bottom: 0, left: 0, right: 0 }),
    web_app_setup_back_button: (data) => on.onBackButton(data.is_visible === true),
    web_app_setup_main_button: (data) => on.onMainButton(data as unknown as PhoneButton),
    web_app_open_invoice: (data) => on.onInvoice(String(data.slug)),
    web_app_trigger_haptic_feedback: (data) =>
      on.onHaptic(data as Parameters<HostHandlers['onHaptic']>[0]),
    web_app_set_header_color: (data) => on.onColor('header', colorOf(data)),
    web_app_set_background_color: (data) => on.onColor('page', colorOf(data)),
    web_app_set_bottom_bar_color: (data) => on.onColor('bottom', colorOf(data)),
    web_app_open_tg_link: (data) => on.onLink(`https://t.me${String(data.path_full)}`),
    web_app_open_link: (data) => on.onLink(String(data.url)),
    web_app_close: () => on.onClose(),
  };

  function receive(event: MessageEvent) {
    if (event.source !== frame() || typeof event.data !== 'string') return;
    let message: { eventType?: string; eventData?: EventData | '' };
    try {
      message = JSON.parse(event.data) as typeof message;
    } catch {
      return;
    }
    if (!message.eventType) return;
    const data = message.eventData || {};
    on.onEvent(message.eventType, data);
    replies[message.eventType]?.(data);
  }

  return {
    listen() {
      window.addEventListener('message', receive);
      return () => window.removeEventListener('message', receive);
    },
    changeTheme: () => send('theme_changed', { theme_params: THEMES[theme()] }),
    pressBack: () => send('back_button_pressed'),
    pressMainButton: () => send('main_button_pressed'),
    closeInvoice: (slug: string, status: InvoiceAnswer) =>
      send('invoice_closed', { slug, status }),
  };
}

/** The address Telegram would open: launch parameters travel in the hash. */
export function launchUrl(initData: string, theme: Theme): string {
  const params = new URLSearchParams({
    tgWebAppData: initData,
    tgWebAppVersion: '9.1',
    tgWebAppPlatform: 'web',
    tgWebAppThemeParams: JSON.stringify(THEMES[theme]),
  });
  return `/#${params}`;
}
