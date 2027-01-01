import { webApp } from './webApp';

export interface MainButtonState {
  text: string;
  color: string;
  textColor: string;
  loading: boolean;
  disabled: boolean;
}

let owner: symbol | null = null;

/**
 * Telegram has one button for the whole app. A screen takes it and gives it back.
 * When the next screen takes it at once, the button changes its text and does not blink.
 */
export function takeMainButton(onClick: () => void) {
  const me = Symbol('screen');
  owner = me;
  const button = webApp.MainButton;
  button.onClick(onClick);

  return {
    show({ text, color, textColor, loading, disabled }: MainButtonState) {
      button.setParams({
        text,
        color,
        text_color: textColor,
        is_visible: true,
        is_active: !disabled,
      });
      if (loading) button.showProgress();
      else if (!disabled) button.hideProgress();
    },
    release() {
      button.offClick(onClick);
      button.hideProgress();
      if (owner === me) owner = null;
      queueMicrotask(() => owner ?? button.setParams({ is_visible: false }));
    },
  };
}
