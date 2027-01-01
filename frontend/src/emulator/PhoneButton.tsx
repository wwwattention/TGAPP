import type { PhoneButton as State } from './host';
import styles from './PhoneButton.module.css';

interface Props {
  state: State;
  /** The colour of the bar under the button. */
  bar?: string;
  onPress: () => void;
}

/** The main button: the app only names it, Telegram draws it. */
export function PhoneButton({ state, bar, onPress }: Props) {
  if (!state.is_visible) return null;
  return (
    <div className={styles.bar} style={{ background: bar }}>
      <button
        type="button"
        disabled={!state.is_active}
        style={{ background: state.color, color: state.text_color }}
        onClick={onPress}
      >
        {state.is_progress_visible && <span className={styles.progress} />}
        {state.text}
      </button>
    </div>
  );
}
