import { useEffect, useEffectEvent } from 'react';

import { botMessages } from './devApi';
import { personById } from './people';

const PAUSE_MS = 3000;

/** The bot has no chat here, so its new messages go to the log. */
export function useBotMessages(onMessage: (text: string) => void) {
  const report = useEffectEvent(onMessage);
  useEffect(() => {
    // What was sent before the page has opened is not news.
    let last: string | null = null;

    async function look() {
      if (document.hidden) return;
      const messages = await botMessages().catch(() => null);
      if (!messages) return;
      const known = last;
      last = messages.at(-1)?.sent_at ?? '';
      if (known === null) return;
      for (const { chat_id, text, sent_at } of messages) {
        const to = personById(chat_id)?.name ?? 'the admin';
        if (sent_at > known) report(`To ${to}: ${text}`);
      }
    }

    void look();
    const timer = setInterval(() => void look(), PAUSE_MS);
    return () => clearInterval(timer);
  }, []);
}
