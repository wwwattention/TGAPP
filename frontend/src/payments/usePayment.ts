import { useEffect, useEffectEvent, useSyncExternalStore } from 'react';
import { useLocation } from 'react-router';

import type { Order } from '@api/types';
import { errorText, type Messages, useMessages } from '@i18n/messages';
import { useSession } from '@session/context';

import type { Purchase } from './pay';
import {
  onRunningChange,
  onSent,
  run,
  type Running,
  running,
  type Sent,
} from './running';

/** Runs whenever money has left, wherever the buyer has started to pay. */
export function useOnSent(handler: (sent: Sent) => unknown) {
  const handle = useEffectEvent(handler);
  useEffect(() => onSent((sent) => void handle(sent)), []);
}

/**
 * `waiting` is true on every screen while a payment runs. `handler` runs when the money has
 * left, also before the server has seen it, and only if the buyer is on this screen.
 */
export function usePayment(handler: (order: Order) => unknown) {
  const t = useMessages();
  const { pathname } = useLocation();
  const { config, refresh } = useSession();
  const { waiting, path, problem } = useSyncExternalStore(onRunningChange, running);

  useOnSent((sent) => {
    if (sent.path === pathname && sent.cartIsSame) return handler(sent.order);
  });

  return {
    waiting,
    problem: path === pathname ? problemText(t, problem) : null,
    start: (purchase: Purchase) =>
      run(purchase, { path: pathname, emulator: config.emulator, refresh }),
  };
}

function problemText(t: Messages, problem: Running['problem']) {
  if (!problem) return null;
  if ('error' in problem) return errorText(t, problem.error);
  const { result } = problem;
  return result === 'paid' || result === 'pending' ? null : t.payment[result];
}
