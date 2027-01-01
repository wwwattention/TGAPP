import {
  useEffect,
  useEffectEvent,
  useLayoutEffect,
  useRef,
  useSyncExternalStore,
} from 'react';

import { token } from './colors';
import { takeMainButton } from './mainButton';
import { paintFrame, webApp } from './webApp';

function onThemeChange(notify: () => void) {
  webApp.onEvent('themeChanged', notify);
  return () => webApp.offEvent('themeChanged', notify);
}

const useTheme = () => useSyncExternalStore(onThemeChange, () => webApp.colorScheme);

/** Follows the theme of Telegram: sets data-theme on <html>. */
export function useTelegramTheme() {
  const theme = useTheme();
  // Before the effects of the screens, they read the colours of this theme.
  useLayoutEffect(() => {
    document.documentElement.dataset.theme = theme;
  }, [theme]);
}

type Surface = 'paper' | 'field' | 'accent';

/** Paints Telegram's header like the top of the screen, and its bottom bar like the page. */
export function useFrame(header: Surface, page: Surface = 'paper') {
  const theme = useTheme();
  useEffect(() => {
    paintFrame(token(`--${header}`), token(`--${page}`));
    document.documentElement.style.setProperty('--header', `var(--${header})`);
  }, [header, page, theme]);
}

interface MainButton {
  text: string;
  onClick: () => void;
  loading?: boolean;
  disabled?: boolean;
}

/** Telegram's own big button under the app. Null hides it. */
export function useMainButton(button: MainButton | null) {
  const theme = useTheme();
  const taken = useRef<ReturnType<typeof takeMainButton>>(null);
  const press = useEffectEvent(() => button?.onClick());
  const shown = button !== null;
  const { text = '', loading = false, disabled = false } = button ?? {};

  useEffect(() => {
    if (!shown) return;
    const mine = takeMainButton(() => press());
    taken.current = mine;
    return () => mine.release();
  }, [shown]);

  useEffect(() => {
    if (!shown) return;
    const [color, textColor] = [token('--button'), token('--on-button')];
    taken.current?.show({ text, color, textColor, loading, disabled });
  }, [shown, text, loading, disabled, theme]);
}

/** Shows Telegram's back button while there is somewhere to go back to. */
export function useBackButton(onBack: (() => void) | null) {
  const handle = useEffectEvent(() => onBack?.());
  const shown = onBack !== null;
  useEffect(() => {
    if (!shown || !webApp.isVersionAtLeast('6.1')) return;
    const click = () => handle();
    webApp.BackButton.onClick(click);
    webApp.BackButton.show();
    return () => {
      webApp.BackButton.offClick(click);
      webApp.BackButton.hide();
    };
  }, [shown]);
}
