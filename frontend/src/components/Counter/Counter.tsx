import { useRef } from 'react';

import { Icon } from '@components/Icon/Icon';
import { useMessages } from '@i18n/messages';
import { haptic } from '@telegram/webApp';

import styles from './Counter.module.css';

interface Props {
  title: string;
  value: number;
  min?: number;
  max: number;
  onChange: (value: number) => void;
  /** The one in the sheet stands next to a big button and is as tall. */
  tall?: boolean;
}

/** A plus that grows into minus, number, plus. */
export function Counter({ title, value, min = 0, max, onChange, tall }: Props) {
  const { menu } = useMessages();
  const plus = useRef<HTMLButtonElement>(null);
  const empty = value === 0;

  function change(next: number) {
    haptic.tap();
    onChange(next);
    // The minus disappears with the last piece, the focus must not go with it.
    if (next === 0) plus.current?.focus();
  }

  return (
    <div className={`${styles.counter} ${tall ? styles.tall : ''}`}>
      {!empty && (
        <>
          <button
            type="button"
            aria-label={menu.less(title)}
            disabled={value <= min}
            onClick={() => change(value - 1)}
          >
            <Icon name="minus" />
          </button>
          <output key={value} aria-live="polite">
            {value}
          </output>
        </>
      )}
      <button
        ref={plus}
        type="button"
        aria-label={empty ? `${menu.add}: ${title}` : menu.more(title)}
        disabled={value >= max}
        onClick={() => change(value + 1)}
      >
        <Icon name="plus" />
      </button>
    </div>
  );
}
