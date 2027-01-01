import { Icon } from '@components/Icon/Icon';

import styles from './Checklist.module.css';
import { type TaskId, TASKS } from './tasks';

export const Checklist = ({ done }: { done: ReadonlySet<TaskId> }) => (
  <section className={styles.checklist}>
    <h1>Try everything</h1>
    <p>
      Your Mini App in a pretend Telegram. No bot, no phone, no real money. Each line
      names the file to open next.
    </p>
    <ul>
      {(Object.keys(TASKS) as TaskId[]).map((id) => (
        <li key={id}>
          <span
            className={`${styles.box} ${done.has(id) ? styles.done : ''}`}
            role="img"
            aria-label={done.has(id) ? 'Done' : 'Not done yet'}
          >
            {done.has(id) && <Icon name="check" />}
          </span>
          <div>
            <strong>{TASKS[id].title}</strong>
            <small>{TASKS[id].file}</small>
          </div>
        </li>
      ))}
    </ul>
    <p>
      <a href="/admin/shop/order/" target="_blank" rel="noopener">
        Open the admin
      </a>
      , login 1, password admin
    </p>
  </section>
);
