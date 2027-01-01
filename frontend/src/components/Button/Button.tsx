import type { ComponentProps } from 'react';

import styles from './Button.module.css';

interface Props extends ComponentProps<'button'> {
  look?: 'action' | 'quiet';
}

export function Button({ look = 'action', ...rest }: Props) {
  return (
    <button type="button" className={`${styles.button} ${styles[look]}`} {...rest} />
  );
}
