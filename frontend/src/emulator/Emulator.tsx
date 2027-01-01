import { useState } from 'react';

import { Checklist } from './Checklist';
import { describe } from './describe';
import styles from './Emulator.module.css';
import { EventLog } from './EventLog';
import type { Theme } from './host';
import { Phone } from './Phone';
import { Settings } from './Settings';
import { TASKS, tasksDoneBy } from './tasks';
import { useBotMessages } from './useBotMessages';
import { useLaunch } from './useLaunch';
import { useLog } from './useLog';
import { useTasks } from './useTasks';

export function Emulator() {
  const [theme, setTheme] = useState<Theme>('light');
  const [panelOpen, setPanelOpen] = useState(false);
  const { done, complete } = useTasks();
  const { lines, write } = useLog();
  const launch = useLaunch(theme);
  const { guest, open } = launch;
  useBotMessages((text) => write({ to: 'Bot', text }));

  function changeTheme(next: Theme) {
    document.documentElement.dataset.theme = next;
    setTheme(next);
    complete('theme');
  }

  return (
    <div className={styles.emulator}>
      <button
        type="button"
        className={styles.toggle}
        aria-expanded={panelOpen}
        onClick={() => setPanelOpen(!panelOpen)}
      >
        {panelOpen
          ? 'Back to the phone'
          : `Try everything: ${done.size} of ${Object.keys(TASKS).length}`}
      </button>

      <div className={styles.stage}>
        <div className={styles.phone}>
          <Phone
            launch={launch}
            theme={theme}
            onInvited={() => complete('invite')}
            onTelegram={(name, data) =>
              write({ to: 'Telegram', ...describe(name, data) })
            }
            onApi={(call) => {
              const text = `${call.method} ${call.path}`;
              write({ to: 'API', text, note: String(call.status) });
              tasksDoneBy(call).forEach(complete);
            }}
          />
        </div>
      </div>

      <div className={`${styles.panel} ${panelOpen ? styles.open : ''}`}>
        <Checklist done={done} />
        <div>
          <Settings
            theme={theme}
            onTheme={changeTheme}
            language={guest.language}
            onLanguage={(language) => open({ ...guest, language })}
            person={guest.person}
            onPerson={(person) => open({ person, language: guest.language })}
          />
          <EventLog lines={lines} />
        </div>
      </div>
    </div>
  );
}
