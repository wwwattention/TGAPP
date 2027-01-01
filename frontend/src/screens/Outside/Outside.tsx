import type { AppConfig } from '@api/types';
import { useResource } from '@api/useResource';
import { Poster } from '@components/Poster/Poster';
import { useMessages } from '@i18n/messages';

import styles from './Outside.module.css';

/** What a person sees in a plain browser, where Telegram cannot say who they are. */
export function Outside() {
  const { outside } = useMessages();
  const { data: config } = useResource<AppConfig>('config/');

  if (import.meta.env.DEV && config?.emulator) {
    location.replace('/emulator.html');
    return null;
  }
  return (
    <main className={styles.outside}>
      <Poster title={outside.title} text={outside.text} art="order">
        {config?.bot_username && (
          <a href={`https://t.me/${config.bot_username}`}>{outside.button}</a>
        )}
      </Poster>
    </main>
  );
}
