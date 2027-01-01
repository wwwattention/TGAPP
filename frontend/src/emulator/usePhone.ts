import { useEffect, useEffectEvent, useRef, useState } from 'react';

import {
  createHost,
  type FramePart,
  type InvoiceAnswer,
  type PhoneButton,
  type Theme,
} from './host';
import { type ApiCall, watchApi } from './watchApi';

export interface PhoneState {
  back: boolean;
  closed: boolean;
  colors: Partial<Record<FramePart, string>>;
  button: PhoneButton;
  /** The slug of the open payment window. */
  invoice: string;
  /** The link that is being sent to a friend. */
  shared: string;
}

const FRESH: PhoneState = {
  back: false,
  closed: false,
  colors: {},
  button: { is_visible: false },
  invoice: '',
  shared: '',
};

interface Handlers {
  onTelegram: (name: string, data: unknown) => void;
  onApi: (call: ApiCall) => void;
}

/** Everything Telegram does around the app: header, buttons, payment and share sheets. */
export function usePhone(url: string | null, theme: Theme, handlers: Handlers) {
  const frame = useRef<HTMLIFrameElement>(null);
  const host = useRef<ReturnType<typeof createHost>>(null);
  const [state, setState] = useState({ ...FRESH, url });
  const change = (part: Partial<PhoneState>) => setState((old) => ({ ...old, ...part }));

  const currentTheme = useEffectEvent(() => theme);
  const onApi = useEffectEvent(handlers.onApi);
  const onEvent = useEffectEvent((name: string, data: unknown) => {
    // Telegram's script says this first, before the app has sent any request.
    const app = frame.current?.contentWindow as (Window & typeof globalThis) | null;
    if (name === 'iframe_ready' && app) watchApi(app, (call) => onApi(call));
    handlers.onTelegram(name, data);
  });

  if (state.url !== url) setState({ ...FRESH, url });

  useEffect(() => {
    host.current = createHost(
      () => frame.current?.contentWindow ?? null,
      () => currentTheme(),
      {
        onBackButton: (back) => change({ back }),
        onMainButton: (button) => change({ button }),
        onInvoice: (invoice) => change({ invoice }),
        onHaptic: () => shake(frame.current),
        onColor: (part, color) =>
          setState((old) => ({ ...old, colors: { ...old.colors, [part]: color } })),
        onLink: (link) => {
          const { pathname, searchParams } = new URL(link);
          if (pathname === '/share/url')
            change({ shared: searchParams.get('url') ?? '' });
          else window.open(link, '_blank', 'noopener');
        },
        onClose: () => change({ closed: true }),
        onEvent: (name, data) => onEvent(name, data),
      },
    );
    return host.current.listen();
  }, []);

  useEffect(() => host.current?.changeTheme(), [theme]);

  return {
    frame,
    state,
    pressBack: () => host.current?.pressBack(),
    pressMainButton: () => host.current?.pressMainButton(),
    close: () => change({ closed: true }),
    closeShare: () => change({ shared: '' }),
    closeInvoice: (status: InvoiceAnswer) => {
      host.current?.closeInvoice(state.invoice, status);
      change({ invoice: '' });
    },
  };
}

/** A phone buzzes in the hand, a picture of a phone can only tremble. */
function shake(element: HTMLElement | null) {
  if (matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  element?.animate({ translate: ['0', '2px', '-2px', '1px', '0'] }, 120);
}
