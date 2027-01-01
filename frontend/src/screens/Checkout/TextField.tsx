import { type Ref, useId } from 'react';

import styles from './TextField.module.css';

interface Props {
  ref?: Ref<HTMLInputElement>;
  label: string;
  placeholder: string;
  autoComplete: string;
  value: string;
  error?: string | null;
  onChange: (value: string) => void;
}

export function TextField({ label, error, onChange, ...input }: Props) {
  const id = useId();
  return (
    <div className={styles.field}>
      <label htmlFor={id}>{label}</label>
      <input
        {...input}
        id={id}
        maxLength={500}
        enterKeyHint="done"
        aria-invalid={Boolean(error)}
        aria-describedby={error ? `${id}-error` : undefined}
        onChange={(event) => onChange(event.target.value)}
        onKeyDown={(event) => event.key === 'Enter' && event.currentTarget.blur()}
      />
      {error && <p id={`${id}-error`}>{error}</p>}
    </div>
  );
}
