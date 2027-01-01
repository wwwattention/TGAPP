import styles from './EventLog.module.css';
import type { LogLine } from './useLog';

export const EventLog = ({ lines }: { lines: LogLine[] }) => (
  <section className={styles.log}>
    <h2>Live log</h2>
    <p>What the app asks Telegram and the backend, and what the bot writes.</p>
    <ol>
      {lines.map(({ id, to, text, note }) => (
        <li key={id}>
          <span>{to}</span>
          <strong>{text}</strong>
          <span>{note}</span>
        </li>
      ))}
    </ol>
  </section>
);
